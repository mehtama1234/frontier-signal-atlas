import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from verify_lab_audit import canonical_json, verify  # noqa: E402


def hashed(value, key):
    return {**value, key: hashlib.sha256(canonical_json(value)).hexdigest()}


def archive(truncated=False):
    event = hashed({"event_id": "evt-1", "status": "completed"}, "event_sha256")
    metrics = {"tokens_per_second": 15.2}
    source = {
        "execution_id": "job-source", "tenant_id": "tenant-a", "events": [event],
        "result": {"metrics": metrics, "metrics_sha256": hashlib.sha256(canonical_json(metrics)).hexdigest(),
                   "evidence_class": "deterministic_local_lab_simulation"},
        "disposition": {"id": "disp-1", "outcome": "accepted"},
    }
    replay = {"execution_id": "job-replay", "tenant_id": "tenant-a", "events": [], "result": None,
              "disposition": {"id": "disp-1", "outcome": "accepted"}}
    entries = [hashed(source, "entry_sha256"), hashed(replay, "entry_sha256")]
    payload = {"format": "signal-desk-lab-audit-payload-v1", "schema_version": 1,
               "tenant_id": "tenant-a", "evidence_class": "deterministic_local_lab_simulation", "entries": entries}
    core = {"format": "signal-desk-lab-audit-manifest-v1", "digest_algorithm": "sha256",
            "canonicalization": "utf8-json-sort-keys-compact-v1", "payload_sha256": hashlib.sha256(canonical_json(payload)).hexdigest(),
            "entries_sha256": hashlib.sha256(canonical_json(entries)).hexdigest(),
            "included_execution_count": 2, "total_tenant_execution_count": 3 if truncated else 2,
            "included_event_count": 1, "total_tenant_event_count": 1,
            "included_disposition_count": 1, "total_tenant_disposition_count": 1,
            "truncated": truncated, "execution_limit": 500}
    return {"payload": payload, "manifest": hashed(core, "manifest_sha256"), "generated_at": "2026-01-01T00:00:00Z"}


def test_verifies_export_and_unique_replay_disposition_count():
    report = verify(archive())
    assert report["valid"] is True
    assert report["included_disposition_count"] == 1
    assert report["evidence_class"] == "deterministic_local_lab_simulation"


def test_reports_exact_nested_corruption_and_tenant_mismatch():
    document = archive()
    document["payload"]["entries"][0]["events"][0]["status"] = "failed"
    document["payload"]["entries"][1]["tenant_id"] = "tenant-b"
    report = verify(document)
    assert "payload.entries[0].events[0].event_sha256: digest mismatch or missing" in report["errors"]
    assert "payload.entries[1].tenant_id: differs from payload tenant" in report["errors"]
    assert "manifest.payload_sha256: digest mismatch or missing" in report["errors"]


def test_accepts_explicit_truncation_with_consistent_totals():
    report = verify(archive(truncated=True))
    assert report["valid"] is True
    assert report["truncated"] is True


def test_cli_prints_machine_readable_report_and_nonzero_for_tampering(tmp_path):
    path = tmp_path / "audit.json"
    path.write_text(json.dumps(archive()), encoding="utf-8")
    script = Path(__file__).resolve().parents[2] / "scripts" / "verify_lab_audit.py"
    valid = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True, check=False)
    assert valid.returncode == 0
    assert json.loads(valid.stdout)["valid"] is True
    path.write_text("{}", encoding="utf-8")
    invalid = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True, check=False)
    assert invalid.returncode == 1
    assert json.loads(invalid.stdout)["valid"] is False
