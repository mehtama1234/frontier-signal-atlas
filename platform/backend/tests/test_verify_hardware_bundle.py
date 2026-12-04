import hashlib
import importlib.util
import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / "platform" / "experiments" / "extraction-speculative-v4" / "verify_hardware_bundle.py"


def _module():
    spec = importlib.util.spec_from_file_location("verify_hardware_bundle", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_bundle(root: Path, *, evidence="unknown", host="unknown", clean=None):
    raw = root / "raw"
    raw.mkdir(parents=True)
    stdout = raw / "measured-baseline-primary-001.stdout.txt"
    stderr = raw / "measured-baseline-primary-001.stderr.txt"
    stdout.write_text("fixture answer\n", encoding="utf-8")
    stderr.write_text("", encoding="utf-8")
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    run_id = "fixture-run-001"
    measurements = {
        "manifest_run_id": run_id,
        "summary": {},
        "runs": [{
            "condition": "baseline", "phase": "measured", "status": "ok",
            "stdout_path": stdout.relative_to(root).as_posix(),
            "stdout_sha256": digest(stdout),
            "stderr_path": stderr.relative_to(root).as_posix(),
            "stderr_sha256": digest(stderr),
        }],
    }
    (root / "measurements.json").write_text(json.dumps(measurements), encoding="utf-8")
    manifest = {
        "schema_version": "signal-desk-hardware-run-v1",
        "run_id": run_id,
        "evidence_class": evidence,
        "host_attestation": host,
        "runtime": {
            "source_code": {
                "script_sha256": "a" * 64,
                "repository_revision": "b" * 40 if clean is not None else None,
                "repository_clean": clean,
            },
            "llama_cpp": {},
        },
        "workload": {"source": {"sha256": "c" * 64}},
        "models": {
            "target": {"sha256": "d" * 64, "bytes": 10},
            "draft": {"sha256": "e" * 64, "bytes": 11},
        },
    }
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    files = [root / "manifest.json", root / "measurements.json", stdout, stderr]
    index = {
        "schema_version": "signal-desk-artifact-index-v1",
        "manifest_run_id": run_id,
        "evidence_class": evidence,
        "artifacts": {
            path.relative_to(root).as_posix(): {
                "sha256": digest(path), "bytes": path.stat().st_size,
            }
            for path in files
        },
    }
    (root / "artifact-index.json").write_text(json.dumps(index), encoding="utf-8")
    return manifest, measurements, index


def test_verifies_fixture_bundle_without_upgrading_unknown_evidence(tmp_path):
    _write_bundle(tmp_path)

    report = _module().verify_bundle(tmp_path)

    assert report["verification_status"] == "integrity_valid"
    assert report["evidence_claim"] == "unknown"
    assert report["trust_status"] == "requires_independent_review"
    assert len(report["bundle_sha256"]) == 64
    assert len(report["verified_files"]) == 4
    assert not report["errors"]


def test_rejects_tampered_raw_output(tmp_path):
    _write_bundle(tmp_path)
    (tmp_path / "raw" / "measured-baseline-primary-001.stdout.txt").write_text("changed\n")

    report = _module().verify_bundle(tmp_path)

    assert report["verification_status"] == "invalid"
    assert any("sha256 mismatch" in error for error in report["errors"])
    assert any("does not match its raw log" in error for error in report["errors"])


def test_rejects_contradictory_hardware_label_and_run_links(tmp_path):
    manifest, measurements, index = _write_bundle(tmp_path)
    manifest["evidence_class"] = "hardware_measurement"
    manifest["host_attestation"] = "virtual"
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    measurements["manifest_run_id"] = "different-run"
    (tmp_path / "measurements.json").write_text(json.dumps(measurements), encoding="utf-8")
    index["evidence_class"] = "hardware_measurement"
    (tmp_path / "artifact-index.json").write_text(json.dumps(index), encoding="utf-8")

    report = _module().verify_bundle(tmp_path)

    assert report["verification_status"] == "invalid"
    assert any("requires host_attestation=physical" in error for error in report["errors"])
    assert any("manifest_run_id does not match" in error for error in report["errors"])


def test_rejects_path_traversal_in_artifact_index(tmp_path):
    _write_bundle(tmp_path)
    index_path = tmp_path / "artifact-index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    index["artifacts"]["../outside.txt"] = {"sha256": "f" * 64, "bytes": 1}
    index_path.write_text(json.dumps(index), encoding="utf-8")

    report = _module().verify_bundle(tmp_path)

    assert report["verification_status"] == "invalid"
    assert any("unsafe, missing" in error for error in report["errors"])


def test_accepts_only_explicit_operator_hardware_claim_as_unverified_claim(tmp_path):
    _write_bundle(tmp_path, evidence="hardware_measurement", host="physical", clean=True)

    report = _module().verify_bundle(tmp_path)

    assert report["verification_status"] == "integrity_valid"
    assert report["evidence_claim"] == "hardware_measurement"
    assert report["trust_status"] == "requires_independent_review"
    assert any("does not authenticate host identity" in warning for warning in report["warnings"])
