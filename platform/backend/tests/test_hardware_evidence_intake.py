import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from app.db.models import HardwareEvidenceBundleRecord, HardwareEvidenceReviewRecord, WatchlistSignal
from app.services.reviewer_auth import authenticated_reviewer
from scripts.build_site import build_watchlist

PUBLISHER = REPO_ROOT / "scripts" / "publish_review_ledger_proposal.py"


def _valid_bundle_zip() -> bytes:
    run_id = "fixture-run-001"
    stdout = b"fixture answer\n"
    stderr = b""
    digest = lambda value: hashlib.sha256(value).hexdigest()
    measurements = {
        "manifest_run_id": run_id,
        "summary": {
            "baseline": {"mean_elapsed_s": 2.0, "quality_passes": 1, "quality_failures": 0,
                         "successes": 1, "failures": 0, "attempts": 1},
            "speculative": {"mean_elapsed_s": 1.5, "quality_passes": 1, "quality_failures": 0,
                            "successes": 1, "failures": 0, "attempts": 1},
        },
        "runs": [{
            "condition": "baseline", "phase": "measured", "status": "ok",
            "stdout_path": "raw/measured-baseline-primary-001.stdout.txt",
            "stdout_sha256": digest(stdout),
            "stderr_path": "raw/measured-baseline-primary-001.stderr.txt",
            "stderr_sha256": digest(stderr),
        }],
    }
    manifest = {
        "schema_version": "signal-desk-hardware-run-v1",
        "run_id": run_id,
        "evidence_class": "unknown",
        "host_attestation": "unknown",
        "runtime": {"source_code": {"script_sha256": "a" * 64,
                                     "repository_revision": None, "repository_clean": None}},
        "workload": {"source": {"sha256": "b" * 64}},
        "models": {"target": {"sha256": "c" * 64, "bytes": 10},
                   "draft": {"sha256": "d" * 64, "bytes": 11}},
    }
    members = {
        "manifest.json": json.dumps(manifest).encode(),
        "measurements.json": json.dumps(measurements).encode(),
        "raw/measured-baseline-primary-001.stdout.txt": stdout,
        "raw/measured-baseline-primary-001.stderr.txt": stderr,
    }
    index = {
        "schema_version": "signal-desk-artifact-index-v1",
        "manifest_run_id": run_id,
        "evidence_class": "unknown",
        "artifacts": {
            name: {"sha256": digest(value), "bytes": len(value)}
            for name, value in members.items()
        },
    }
    members["artifact-index.json"] = json.dumps(index).encode()
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, value in members.items():
            archive.writestr(name, value)
    return output.getvalue()


def test_intake_persists_verified_bundle_and_independent_review(client):
    archive = _valid_bundle_zip()
    response = client.post(
        "/api/v1/atlas/hardware-evidence",
        content=archive,
        headers={"Content-Type": "application/zip"},
    )

    assert response.status_code == 200, response.text
    record = response.json()
    assert record["evidence_class"] == "unknown"
    assert record["review_status"] == "awaiting_review"
    assert record["claims_allowed"] is False
    assert record["idempotent_replay"] is False
    assert len(record["bundle_sha256"]) == len(record["verification_report_sha256"]) == 64
    report_bytes = json.dumps(record["verification_report"], sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(report_bytes).hexdigest() == record["verification_report_sha256"]

    with client.sessions() as db:
        stored = db.get(HardwareEvidenceBundleRecord, record["id"])
        assert stored.archive_bytes == archive
        assert stored.verification_report_json["verification_status"] == "integrity_valid"
        assert db.query(HardwareEvidenceBundleRecord).count() == 1

    replay = client.post(
        "/api/v1/atlas/hardware-evidence",
        content=archive,
        headers={"Content-Type": "application/zip"},
    )
    assert replay.status_code == 200
    assert replay.json()["idempotent_replay"] is True
    assert replay.json()["id"] == record["id"]

    uploader_review = client.post(
        f"/api/v1/atlas/hardware-evidence/{record['id']}/reviews",
        json={"bundle_sha256": record["bundle_sha256"],
              "verification_report_sha256": record["verification_report_sha256"],
              "decision": "accept", "rationale": "Reviewed the package."},
    )
    assert uploader_review.status_code == 409

    client.app.dependency_overrides[authenticated_reviewer] = lambda: "independent-reviewer"
    review = client.post(
        f"/api/v1/atlas/hardware-evidence/{record['id']}/reviews",
        json={"bundle_sha256": record["bundle_sha256"],
              "verification_report_sha256": record["verification_report_sha256"],
              "decision": "accept", "rationale": "Reviewed package bytes and protocol limits."},
    )
    assert review.status_code == 200, review.text
    assert review.json()["claims_allowed"] is False
    assert review.json()["watchlist_status_changed"] is False
    assert review.json()["bundle_sha256"] == record["bundle_sha256"]
    with client.sessions() as db:
        review_rows = db.query(HardwareEvidenceReviewRecord).all()
        assert len(review_rows) == 1
        assert review_rows[0].reviewer == "independent-reviewer"

    fetched = client.get(f"/api/v1/atlas/hardware-evidence/{record['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["review_status"] == "accept"
    download = client.get(f"/api/v1/atlas/hardware-evidence/{record['id']}/archive")
    assert download.status_code == 200
    assert download.content == archive


def test_intake_rejects_tampered_bundle_without_persisting(client):
    archive = bytearray(_valid_bundle_zip())
    source = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(archive), "r") as original:
        contents = {item.filename: original.read(item) for item in original.infolist()}
    contents["raw/measured-baseline-primary-001.stdout.txt"] = b"tampered\n"
    with zipfile.ZipFile(source, "w", compression=zipfile.ZIP_DEFLATED) as forged:
        for name, value in contents.items():
            forged.writestr(name, value)

    response = client.post(
        "/api/v1/atlas/hardware-evidence",
        content=source.getvalue(),
        headers={"Content-Type": "application/zip"},
    )

    assert response.status_code == 422
    assert response.json()["detail"]["report"]["verification_status"] == "invalid"
    with client.sessions() as db:
        assert db.query(HardwareEvidenceBundleRecord).count() == 0


def test_intake_rejects_archive_path_traversal(client):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        archive.writestr("../outside.txt", b"unsafe")
    response = client.post(
        "/api/v1/atlas/hardware-evidence",
        content=output.getvalue(),
        headers={"Content-Type": "application/zip"},
    )
    assert response.status_code == 422


def test_review_requires_exact_stored_bundle_and_report_digests(client):
    response = client.post(
        "/api/v1/atlas/hardware-evidence",
        content=_valid_bundle_zip(),
        headers={"Content-Type": "application/zip"},
    )
    record = response.json()
    client.app.dependency_overrides[authenticated_reviewer] = lambda: "independent-reviewer"
    mismatch = client.post(
        f"/api/v1/atlas/hardware-evidence/{record['id']}/reviews",
        json={"bundle_sha256": "0" * 64,
              "verification_report_sha256": record["verification_report_sha256"],
              "decision": "revise", "rationale": "Wrong bundle digest."},
    )
    assert mismatch.status_code == 409
    with client.sessions() as db:
        assert db.query(HardwareEvidenceReviewRecord).count() == 0


def test_archive_download_checks_persisted_bytes_against_digest(client):
    response = client.post(
        "/api/v1/atlas/hardware-evidence",
        content=_valid_bundle_zip(),
        headers={"Content-Type": "application/zip"},
    )
    record = response.json()
    with client.sessions() as db:
        db.query(HardwareEvidenceBundleRecord).filter_by(id=record["id"]).update(
            {HardwareEvidenceBundleRecord.archive_bytes: b"corrupt"}
        )
        db.commit()

    download = client.get(f"/api/v1/atlas/hardware-evidence/{record['id']}/archive")
    assert download.status_code == 500


def test_reviewed_bundle_flows_into_candidate_proposal_and_site(client, tmp_path):
    with client.sessions() as db:
        db.add(WatchlistSignal(
            id="TEST-HW-SIGNAL", theme_slug="hardware-test", kpi="candidate seconds",
            baseline_dec_2026="unknown", bull_confirmation_2027="reviewed measurement",
            bear_disproof_2027="failed quality check", cadence="per run", status="watch",
        ))
        db.commit()
    uploaded = client.post(
        "/api/v1/atlas/hardware-evidence",
        content=_valid_bundle_zip(),
        headers={"Content-Type": "application/zip"},
    )
    bundle = uploaded.json()
    client.app.dependency_overrides[authenticated_reviewer] = lambda: "independent-reviewer"
    accepted = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/reviews",
        json={"bundle_sha256": bundle["bundle_sha256"],
              "verification_report_sha256": bundle["verification_report_sha256"],
              "decision": "accept", "rationale": "Accepted fixture protocol for integration coverage."},
    )
    assert accepted.status_code == 200, accepted.text
    review = accepted.json()

    client.app.dependency_overrides[authenticated_reviewer] = lambda: "candidate-author"
    candidate_response = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/watchlist-candidates",
        json={"signal_id": "TEST-HW-SIGNAL", "proposed_status": "watching",
              "condition": "speculative", "metric": "mean_elapsed_s",
              "rationale": "Candidate for separate Atlas review.", "idempotency_key": "candidate-1"},
    )
    assert candidate_response.status_code == 200, candidate_response.text
    candidate = candidate_response.json()
    assert candidate["observed_value"] == 1.5
    assert candidate["unit"] == "seconds"
    assert candidate["canonical_status_changed"] is False
    assert candidate["hardware_evidence_link"]["bundle_sha256"] == bundle["bundle_sha256"]
    assert candidate["hardware_evidence_link"]["verification_report_sha256"] == bundle["verification_report_sha256"]
    assert candidate["hardware_evidence_link"]["review_id"] == review["id"]
    replay = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/watchlist-candidates",
        json={"signal_id": "TEST-HW-SIGNAL", "proposed_status": "watching",
              "condition": "speculative", "metric": "mean_elapsed_s",
              "rationale": "Candidate for separate Atlas review.", "idempotency_key": "candidate-1"},
    )
    assert replay.status_code == 200
    assert replay.json()["idempotent_replay"] is True
    assert replay.json()["id"] == candidate["id"]
    conflict = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/watchlist-candidates",
        json={"signal_id": "TEST-HW-SIGNAL", "proposed_status": "watching",
              "condition": "speculative", "metric": "quality_passes",
              "rationale": "Candidate for separate Atlas review.", "idempotency_key": "candidate-1"},
    )
    assert conflict.status_code == 409

    proposal_response = client.post(
        "/api/v1/atlas/watchlist/observations/proposals",
        json={"observation_ids": [candidate["id"]]},
    )
    assert proposal_response.status_code == 200, proposal_response.text
    proposal = proposal_response.json()
    assert proposal["payload"]["version"] == "1.2"
    published_candidate = proposal["payload"]["entries"][0]
    hardware_link = published_candidate["hardware_evidence_link"]
    assert hardware_link["bundle_sha256"] == bundle["bundle_sha256"]
    assert hardware_link["verification_report_sha256"] == bundle["verification_report_sha256"]
    assert hardware_link["review_id"] == review["id"]
    assert hardware_link["reviewer_id"] == "independent-reviewer"
    assert published_candidate["source_url"] is None

    spec = importlib.util.spec_from_file_location("publish_review_ledger_proposal", PUBLISHER)
    publisher = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(publisher)
    publisher.verify_proposal(proposal)

    html = build_watchlist(
        taxonomy={"themes": []}, trends={}, signal_data={"signals": []}, drift_report={},
        observation_candidates=proposal["payload"],
    )
    assert bundle["bundle_sha256"] in html
    assert bundle["verification_report_sha256"] in html
    assert review["id"] in html
    assert "candidate" in html

    proposal_path = tmp_path / "hardware-evidence-proposal.json"
    proposal_path.write_text(json.dumps(proposal), encoding="utf-8")
    validated = subprocess.run(
        [sys.executable, str(PUBLISHER), str(proposal_path), "--repo-root", str(REPO_ROOT)],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    assert validated.returncode == 0, validated.stdout + validated.stderr
    summary_start = validated.stdout.rfind('{\n  "proposal_id"')
    assert summary_start >= 0, validated.stdout
    summary = json.loads(validated.stdout[summary_start:])
    assert summary["published"] is False
    assert summary["snapshot_sha256"] == proposal["snapshot_sha256"]
    assert "data/watchlist-observation-candidates.json" in summary["changed_paths"]
    assert "site/watchlist.html" in summary["changed_paths"]
