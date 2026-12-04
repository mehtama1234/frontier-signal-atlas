import hashlib
import io
import json
import zipfile
from app.db.models import HardwareEvidenceBundleRecord, HardwareEvidenceReviewRecord
from app.services.reviewer_auth import authenticated_reviewer


def _valid_bundle_zip() -> bytes:
    run_id = "fixture-run-001"
    stdout = b"fixture answer\n"
    stderr = b""
    digest = lambda value: hashlib.sha256(value).hexdigest()
    measurements = {
        "manifest_run_id": run_id,
        "summary": {},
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
