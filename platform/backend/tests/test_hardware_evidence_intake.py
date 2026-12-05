import hashlib
import hmac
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


def test_reviewed_bundle_flows_through_least_privilege_roles_to_draft_site(client, tmp_path, monkeypatch, caplog):
    from app.config import settings

    tokens = {
        "submitter": "submitter-test-token-long-enough-for-policy-0001",
        "reader": "reader-test-token-long-enough-for-policy-00002",
        "reviewer": "reviewer-test-token-long-enough-for-policy-0003",
        "candidate-author": "candidate-author-test-token-long-enough-00004",
        "publisher": "publisher-test-token-long-enough-for-policy-0005",
        "general-writer": "general-writer-test-token-long-enough-policy-0006",
    }
    policy = {
        "version": 1,
        "principals": {
            "test.submitter": {"token": tokens["submitter"], "capabilities": ["evidence.submit"]},
            "test.reader": {"token": tokens["reader"], "capabilities": ["evidence.read"]},
            "test.reviewer": {"token": tokens["reviewer"], "capabilities": ["evidence.read", "evidence.review"]},
            "test.candidate-author": {"token": tokens["candidate-author"], "capabilities": ["candidate.author"]},
            "test.publisher": {"token": tokens["publisher"], "capabilities": ["candidate.publish"]},
            "test.general-writer": {"token": tokens["general-writer"], "capabilities": ["api.mutate"]},
        },
    }
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", None)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    client.app.dependency_overrides.pop(authenticated_reviewer, None)

    def auth(role):
        return {"Authorization": f"Bearer {tokens[role]}"}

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
        headers={"Content-Type": "application/zip", **auth("submitter")},
    )
    bundle = uploaded.json()
    assert uploaded.status_code == 200, uploaded.text

    reader_can_read = client.get(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}", headers=auth("reader")
    )
    assert reader_can_read.status_code == 200
    reader_can_list = client.get("/api/v1/atlas/hardware-evidence", headers=auth("reader"))
    assert reader_can_list.status_code == 200
    submitter_cannot_read = client.get(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}", headers=auth("submitter")
    )
    assert submitter_cannot_read.status_code == 403
    reader_cannot_upload = client.post(
        "/api/v1/atlas/hardware-evidence",
        content=_valid_bundle_zip(),
        headers={"Content-Type": "application/zip", **auth("reader")},
    )
    assert reader_cannot_upload.status_code == 403
    reader_cannot_mutate_other_atlas_routes = client.post(
        "/api/v1/atlas/watchlist/evaluate", headers=auth("reader"), json={}
    )
    assert reader_cannot_mutate_other_atlas_routes.status_code == 403
    submitter_cannot_use_unmapped_evidence_write = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/unmapped-action",
        headers=auth("submitter"), json={},
    )
    assert submitter_cannot_use_unmapped_evidence_write.status_code == 403
    general_writer_cannot_review = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/reviews",
        headers=auth("general-writer"),
        json={"bundle_sha256": bundle["bundle_sha256"],
              "verification_report_sha256": bundle["verification_report_sha256"],
              "decision": "accept", "rationale": "General mutation is not evidence review."},
    )
    assert general_writer_cannot_review.status_code == 403
    general_writer_reaches_general_mutation_validation = client.post(
        "/api/v1/atlas/watchlist/evaluate", headers=auth("general-writer"), json={}
    )
    assert general_writer_reaches_general_mutation_validation.status_code == 422
    reader_cannot_review = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/reviews",
        headers=auth("reader"),
        json={"bundle_sha256": bundle["bundle_sha256"],
              "verification_report_sha256": bundle["verification_report_sha256"],
              "decision": "accept", "rationale": "Reader role must not review."},
    )
    assert reader_cannot_review.status_code == 403
    submitter_cannot_review = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/reviews",
        headers=auth("submitter"),
        json={"bundle_sha256": bundle["bundle_sha256"],
              "verification_report_sha256": bundle["verification_report_sha256"],
              "decision": "accept", "rationale": "Submit capability is not review capability."},
    )
    assert submitter_cannot_review.status_code == 403

    accepted = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/reviews",
        headers=auth("reviewer"),
        json={"bundle_sha256": bundle["bundle_sha256"],
              "verification_report_sha256": bundle["verification_report_sha256"],
              "decision": "accept", "rationale": "Accepted fixture protocol for integration coverage."},
    )
    assert accepted.status_code == 200, accepted.text
    review = accepted.json()

    reviewer_cannot_author = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/watchlist-candidates",
        headers=auth("reviewer"),
        json={"signal_id": "TEST-HW-SIGNAL", "proposed_status": "watching",
              "condition": "speculative", "metric": "mean_elapsed_s",
              "rationale": "Reviewer does not have candidate.author.", "idempotency_key": "reviewer-denied"},
    )
    assert reviewer_cannot_author.status_code == 403

    candidate_response = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/watchlist-candidates",
        headers=auth("candidate-author"),
        json={"signal_id": "TEST-HW-SIGNAL", "proposed_status": "watching",
              "condition": "speculative", "metric": "mean_elapsed_s",
              "rationale": "Candidate for separate Atlas review.", "idempotency_key": "candidate-1"},
    )
    assert candidate_response.status_code == 200, candidate_response.text
    candidate = candidate_response.json()
    author_cannot_read_evidence = client.get(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}", headers=auth("candidate-author")
    )
    assert author_cannot_read_evidence.status_code == 403
    assert candidate["observed_value"] == 1.5
    assert candidate["unit"] == "seconds"
    assert candidate["canonical_status_changed"] is False
    assert candidate["hardware_evidence_link"]["bundle_sha256"] == bundle["bundle_sha256"]
    assert candidate["hardware_evidence_link"]["verification_report_sha256"] == bundle["verification_report_sha256"]
    assert candidate["hardware_evidence_link"]["review_id"] == review["id"]
    replay = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/watchlist-candidates",
        headers=auth("candidate-author"),
        json={"signal_id": "TEST-HW-SIGNAL", "proposed_status": "watching",
              "condition": "speculative", "metric": "mean_elapsed_s",
              "rationale": "Candidate for separate Atlas review.", "idempotency_key": "candidate-1"},
    )
    assert replay.status_code == 200
    assert replay.json()["idempotent_replay"] is True
    assert replay.json()["id"] == candidate["id"]
    conflict = client.post(
        f"/api/v1/atlas/hardware-evidence/{bundle['id']}/watchlist-candidates",
        headers=auth("candidate-author"),
        json={"signal_id": "TEST-HW-SIGNAL", "proposed_status": "watching",
              "condition": "speculative", "metric": "quality_passes",
              "rationale": "Candidate for separate Atlas review.", "idempotency_key": "candidate-1"},
    )
    assert conflict.status_code == 409

    author_cannot_publish = client.post(
        "/api/v1/atlas/watchlist/observations/proposals",
        headers=auth("candidate-author"),
        json={"observation_ids": [candidate["id"]]},
    )
    assert author_cannot_publish.status_code == 403
    proposal_response = client.post(
        "/api/v1/atlas/watchlist/observations/proposals",
        headers=auth("publisher"),
        json={"observation_ids": [candidate["id"]]},
    )
    assert proposal_response.status_code == 200, proposal_response.text
    publisher_cannot_use_general_mutation = client.post(
        "/api/v1/atlas/watchlist/evaluate", headers=auth("publisher"), json={}
    )
    assert publisher_cannot_use_general_mutation.status_code == 403
    proposal = proposal_response.json()
    assert proposal["payload"]["version"] == "1.2"
    published_candidate = proposal["payload"]["entries"][0]
    hardware_link = published_candidate["hardware_evidence_link"]
    assert hardware_link["bundle_sha256"] == bundle["bundle_sha256"]
    assert hardware_link["verification_report_sha256"] == bundle["verification_report_sha256"]
    assert hardware_link["review_id"] == review["id"]
    assert hardware_link["reviewer_id"] == "test.reviewer"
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

    log_entries = [json.loads(record.message) for record in caplog.records if record.name == "signal_desk.api"]
    denied_reader_review = next(
        entry for entry in log_entries
        if entry.get("actor") == "test.reader" and entry.get("authorization") == {
            "capability": "evidence.review", "decision": "deny"
        }
    )
    assert denied_reader_review["status"] == 403
    log_text = "\n".join(record.message for record in caplog.records if record.name == "signal_desk.api")
    assert all(token not in log_text for token in tokens.values())
    assert "Reader role must not review." not in log_text


def test_tenant_policy_isolates_identical_hardware_evidence_through_proposals(client, monkeypatch):
    from app.config import settings

    roles = {}
    principals = {}
    capabilities = {
        "submit": ["evidence.submit"],
        "reader": ["evidence.read", "candidate.read"],
        "reviewer": ["evidence.review", "candidate.read"],
        "author": ["candidate.author", "candidate.read"],
        "publisher": ["candidate.publish", "candidate.read"],
    }
    for tenant in ("alpha", "beta"):
        for role, grants in capabilities.items():
            principal = f"{tenant}.{role}"
            token = f"tenant-isolation-{tenant}-{role}-bearer-token-long-enough-000000"
            roles[(tenant, role)] = token
            principals[principal] = {"token": token, "tenant_id": tenant, "capabilities": grants}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "reviewer_tokens_json", None)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps({"version": 2, "principals": principals}))
    client.app.dependency_overrides.pop(authenticated_reviewer, None)

    def auth(tenant, role):
        return {"Authorization": f"Bearer {roles[(tenant, role)]}"}

    signal_id = "TENANT-ISOLATION-SIGNAL"
    with client.sessions() as db:
        db.add(WatchlistSignal(
            id=signal_id, theme_slug="tenant-test", kpi="candidate seconds",
            baseline_dec_2026="unknown", bull_confirmation_2027="reviewed measurement",
            bear_disproof_2027="failed quality check", cadence="per run", status="watch",
        ))
        db.commit()

    archive = _valid_bundle_zip()
    bundles = {}
    for tenant in ("alpha", "beta"):
        result = client.post(
            "/api/v1/atlas/hardware-evidence", content=archive,
            headers={"Content-Type": "application/zip", **auth(tenant, "submit")},
        )
        assert result.status_code == 200, result.text
        bundles[tenant] = result.json()
    assert bundles["alpha"]["bundle_sha256"] == bundles["beta"]["bundle_sha256"]
    assert bundles["alpha"]["id"] != bundles["beta"]["id"]
    assert [row["id"] for row in client.get(
        "/api/v1/atlas/hardware-evidence", headers=auth("alpha", "reader")
    ).json()] == [bundles["alpha"]["id"]]
    assert client.get(
        f"/api/v1/atlas/hardware-evidence/{bundles['alpha']['id']}", headers=auth("beta", "reader")
    ).status_code == 404
    assert client.get(
        f"/api/v1/atlas/hardware-evidence/{bundles['alpha']['id']}/archive", headers=auth("beta", "reader")
    ).status_code == 404
    assert client.post(
        f"/api/v1/atlas/hardware-evidence/{bundles['alpha']['id']}/reviews",
        json={"bundle_sha256": bundles["alpha"]["bundle_sha256"],
              "verification_report_sha256": bundles["alpha"]["verification_report_sha256"],
              "decision": "accept", "rationale": "Cross-tenant probe."},
        headers=auth("beta", "reviewer"),
    ).status_code == 404
    assert client.post(
        f"/api/v1/atlas/hardware-evidence/{bundles['alpha']['id']}/watchlist-candidates",
        json={"signal_id": signal_id, "proposed_status": "watching", "condition": "baseline",
              "metric": "mean_elapsed_s", "rationale": "Cross-tenant probe."},
        headers=auth("beta", "author"),
    ).status_code == 404

    candidates = {}
    proposals = {}
    for tenant, bundle in bundles.items():
        reviewed = client.post(
            f"/api/v1/atlas/hardware-evidence/{bundle['id']}/reviews",
            json={"bundle_sha256": bundle["bundle_sha256"],
                  "verification_report_sha256": bundle["verification_report_sha256"],
                  "decision": "accept", "rationale": "Tenant-scoped independent review."},
            headers=auth(tenant, "reviewer"),
        )
        assert reviewed.status_code == 200, reviewed.text
        candidate = client.post(
            f"/api/v1/atlas/hardware-evidence/{bundle['id']}/watchlist-candidates",
            json={"signal_id": signal_id, "proposed_status": "watching", "condition": "baseline",
                  "metric": "mean_elapsed_s", "rationale": "Tenant-scoped candidate."},
            headers=auth(tenant, "author"),
        )
        assert candidate.status_code == 200, candidate.text
        candidates[tenant] = candidate.json()
        proposal = client.post(
            "/api/v1/atlas/watchlist/observations/proposals",
            json={"observation_ids": [candidate.json()["id"]], "idempotency_key": "same-tenant-key"},
            headers=auth(tenant, "publisher"),
        )
        assert proposal.status_code == 200, proposal.text
        proposals[tenant] = proposal.json()

    assert proposals["alpha"]["id"] != proposals["beta"]["id"]
    assert [row["id"] for row in client.get(
        "/api/v1/atlas/watchlist/observations/proposals", headers=auth("alpha", "reader")
    ).json()] == [proposals["alpha"]["id"]]
    assert client.get(
        f"/api/v1/atlas/watchlist/observations/proposals/{proposals['alpha']['id']}",
        headers=auth("beta", "reader"),
    ).status_code == 404
    assert client.post(
        "/api/v1/atlas/watchlist/observations/proposals",
        json={"observation_ids": [candidates["alpha"]["id"]]}, headers=auth("beta", "publisher"),
    ).status_code == 404
    private_ids = {item["id"] for item in candidates.values()}
    for tenant in ("alpha", "beta"):
        visible = client.get(
            f"/api/v1/atlas/watchlist/{signal_id}/observations", headers=auth(tenant, "reader")
        ).json()
        assert {item["id"] for item in visible} & private_ids == {candidates[tenant]["id"]}
    tenant_site = build_watchlist({"themes": []}, {}, {"signals": []}, {}, proposals["alpha"]["payload"])
    assert bundles["alpha"]["id"] in tenant_site
    assert bundles["beta"]["id"] not in tenant_site
    assert "Tenant-scoped candidate." not in tenant_site

    for tenant, proposal in proposals.items():
        event = {
            "report_key": "same-delivery-key", "snapshot_sha256": proposal["snapshot_sha256"],
            "base_revision": proposal["base_revision"],
            "status": "published" if tenant == "alpha" else "validated",
            "branch": f"draft/{tenant}-tenant-test",
            **({
                "commit": "d" * 40,
                "pull_request_url": "https://github.com/mehtama1234/frontier-signal-atlas/pull/321",
            } if tenant == "alpha" else {}),
        }
        result = client.post(
            f"/api/v1/atlas/publication/watchlist_observation_candidates/{proposal['id']}/events",
            json=event, headers=auth(tenant, "publisher"),
        )
        assert result.status_code == 200, result.text

    from app.config import settings
    monkeypatch.setattr(settings, "github_webhook_secret", "tenant-webhook-test-secret")
    ci_payload = {
        "repository": {"full_name": "mehtama1234/frontier-signal-atlas"},
        "workflow_run": {
            "id": 987654,
            "name": "Tenant candidate validation",
            "event": "pull_request",
            "status": "completed",
            "conclusion": "success",
            "head_sha": "d" * 40,
            "updated_at": "2026-12-05T12:00:00Z",
            "head_repository": {"full_name": "mehtama1234/frontier-signal-atlas"},
            "pull_requests": [{
                "number": 321,
                "head": {"sha": "d" * 40},
                "base": {"repo": {"full_name": "mehtama1234/frontier-signal-atlas"}},
            }],
        },
    }
    raw_body = json.dumps(ci_payload, separators=(",", ":")).encode()
    signature = "sha256=" + hmac.new(
        b"tenant-webhook-test-secret", raw_body, hashlib.sha256,
    ).hexdigest()
    ci_result = client.post(
        "/api/v1/atlas/webhooks/github/workflow-run",
        content=raw_body,
        headers={
            "x-github-event": "workflow_run",
            "x-github-delivery": "72d3162e-cc78-11e3-81ab-4c9367dc0963",
            "x-hub-signature-256": signature,
        },
    )
    assert ci_result.status_code == 202 and ci_result.json()["recorded"] == 1
    alpha_events = client.get(
        f"/api/v1/atlas/publication/watchlist_observation_candidates/{proposals['alpha']['id']}/events",
        headers=auth("alpha", "reader"),
    ).json()
    beta_events = client.get(
        f"/api/v1/atlas/publication/watchlist_observation_candidates/{proposals['beta']['id']}/events",
        headers=auth("beta", "reader"),
    ).json()
    assert alpha_events[-1]["event"]["observation"] == "github_hmac_authenticated_workflow_run"
    assert all(event["event"].get("observation") != "github_hmac_authenticated_workflow_run" for event in beta_events)
    assert client.get(
        f"/api/v1/atlas/publication/watchlist_observation_candidates/{proposals['alpha']['id']}/events",
        headers=auth("beta", "reader"),
    ).status_code == 404
    assert client.post(
        f"/api/v1/atlas/publication/watchlist_observation_candidates/{proposals['alpha']['id']}/events",
        json={"report_key": "cross-tenant", "snapshot_sha256": proposals["alpha"]["snapshot_sha256"],
              "base_revision": proposals["alpha"]["base_revision"], "status": "validated", "branch": "probe"},
        headers=auth("beta", "publisher"),
    ).status_code == 404
