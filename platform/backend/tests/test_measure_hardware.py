import importlib.util
import json
import os
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / "platform" / "experiments" / "extraction-speculative-v4" / "measure_hardware.py"


def _module():
    spec = importlib.util.spec_from_file_location("measure_hardware", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_hardware_harness_records_raw_provenance_without_claiming_hardware(
    tmp_path, monkeypatch
):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name in ("llama-cli", "llama-speculative"):
        binary = bin_dir / name
        binary.write_text(
            "#!/usr/bin/env python3\n"
            "import sys\n"
            "print('fixture llama.cpp') if '--version' in sys.argv else print('S2 fixture answer')\n",
            encoding="utf-8",
        )
        binary.chmod(0o755)
    target = tmp_path / "target.gguf"
    draft = tmp_path / "draft.gguf"
    prompt = tmp_path / "prompt.txt"
    target.write_bytes(b"synthetic target file")
    draft.write_bytes(b"synthetic draft file")
    prompt.write_text("Synthetic prompt", encoding="utf-8")
    output = tmp_path / "output"
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(SCRIPT), "--target-gguf", str(target), "--draft-gguf", str(draft),
            "--prompt-file", str(prompt), "--expected-output", "S2",
            "--output-dir", str(output), "--warmups", "0", "--repeats", "2",
        ],
    )

    module = _module()
    telemetry_samples = iter([
        {"status": "ok", "devices": ["0, 51, 72.4, 250.0"]},
        {"status": "ok", "devices": ["0, 52, 73.1, 250.0"]},
    ] * 6)
    monkeypatch.setattr(module, "gpu_telemetry", lambda: next(telemetry_samples))
    assert module.main() == 0
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    measurements = json.loads((output / "measurements.json").read_text(encoding="utf-8"))
    assert manifest["evidence_class"] == "unknown"
    assert manifest["runtime"]["source_code"]["script_sha256"]
    assert manifest["runtime"]["source_code"]["status"] == "ok"
    assert len(manifest["models"]["target"]["sha256"]) == 64
    assert measurements["summary"]["baseline"]["quality_passes"] == 2
    assert measurements["summary"]["speculative"]["successes"] == 2
    for run in measurements["runs"]:
        assert len(run["stdout_sha256"]) == 64
        assert (output / run["stdout_path"]).is_file()
        assert run["gpu_telemetry_before"]["status"] == "ok"
        assert run["gpu_telemetry_after"]["status"] == "ok"
    artifact_index = json.loads((output / "artifact-index.json").read_text(encoding="utf-8"))
    assert artifact_index["manifest_run_id"] == manifest["run_id"]
    for relative_path, artifact in artifact_index["artifacts"].items():
        assert module.sha256_file(output / relative_path) == artifact["sha256"]


def test_hardware_classification_requires_clean_revision_pinned_code():
    classify = _module().classify_evidence
    assert classify("physical", True) == "hardware_measurement"
    assert classify("physical", False) == "unknown"
    assert classify("physical", None) == "unknown"
    assert classify("virtual", True) == "unknown"


def test_selection_protocol_requires_provenance_for_reviewed_corpora():
    validate = _module().validate_selection_protocol
    protocol = {
        "selection_method": "stratified by task type",
        "inclusion_criteria": ["verifiable single-fact extraction"],
        "exclusion_criteria": ["private source or unavailable ground truth"],
        "review_status": "reviewed",
        "reviewer_ref": "reviewer:atlas-001",
        "reviewed_at_utc": "2026-12-04T12:00:00Z",
        "review_record_sha256": "a" * 64,
    }
    assert validate(protocol)["review_status"] == "reviewed"
    protocol["review_record_sha256"] = None
    try:
        validate(protocol)
    except ValueError as exc:
        assert "review_record_sha256" in str(exc)
    else:
        raise AssertionError("reviewed corpus without a review record was accepted")


def test_ground_truth_provenance_requires_source_pin_or_synthetic_method():
    validate = _module().validate_ground_truth
    source_ground_truth = {
        "kind": "source_verified", "source_ref": "dataset:contract-17",
        "source_sha256": "b" * 64, "locator": "page:4, paragraph:2",
    }
    assert validate(source_ground_truth)["source_sha256"] == "b" * 64
    assert validate({"kind": "synthetic", "generation_method": "authored fixture"})["kind"] == "synthetic"
    source_ground_truth["source_sha256"] = None
    try:
        validate(source_ground_truth)
    except ValueError as exc:
        assert "source_sha256" in str(exc)
    else:
        raise AssertionError("source-verified answer without a source pin was accepted")


def test_hardware_harness_runs_paired_quality_corpus(tmp_path, monkeypatch):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name in ("llama-cli", "llama-speculative"):
        binary = bin_dir / name
        binary.write_text(
            "#!/usr/bin/env python3\n"
            "import sys\n"
            "print('fixture llama.cpp') if '--version' in sys.argv else print('answer alpha beta')\n",
            encoding="utf-8",
        )
        binary.chmod(0o755)
    target, draft = tmp_path / "target.gguf", tmp_path / "draft.gguf"
    target.write_bytes(b"target")
    draft.write_bytes(b"draft")
    corpus = tmp_path / "corpus.json"
    corpus.write_text(json.dumps({
        "schema_version": "signal-desk-quality-corpus-v2",
        "selection_protocol": {
            "selection_method": "deterministic fixture selection",
            "inclusion_criteria": ["examples test literal output checking"],
            "exclusion_criteria": ["cases outside the fixture harness contract"],
            "review_status": "unreviewed",
            "reviewer_ref": None,
            "reviewed_at_utc": None,
            "review_record_sha256": None,
        },
        "examples": [
            {"id": "alpha", "prompt": "ask alpha", "expected_output": "alpha",
             "ground_truth": {"kind": "synthetic", "generation_method": "authored fixture"}},
            {"id": "beta", "prompt": "ask beta", "expected_output": "beta",
             "ground_truth": {"kind": "synthetic", "generation_method": "authored fixture"}},
        ],
    }), encoding="utf-8")
    output = tmp_path / "output"
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")
    monkeypatch.setattr(sys, "argv", [
        str(SCRIPT), "--target-gguf", str(target), "--draft-gguf", str(draft),
        "--quality-corpus", str(corpus), "--output-dir", str(output),
        "--warmups", "0", "--repeats", "1",
    ])
    module = _module()
    monkeypatch.setattr(module, "gpu_telemetry", lambda: {"status": "unavailable", "devices": []})

    assert module.main() == 0
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    measurements = json.loads((output / "measurements.json").read_text(encoding="utf-8"))
    assert manifest["workload"]["selection_protocol"]["review_status"] == "unreviewed"
    assert manifest["workload"]["selection_protocol"]["inclusion_criteria"] == [
        "examples test literal output checking"
    ]
    assert all(
        example["ground_truth"]["kind"] == "synthetic"
        for example in manifest["workload"]["examples"]
    )
    assert measurements["quality_assessment"]["review_status"] == "unreviewed"
    assert "independently reviewed" in measurements["quality_assessment"]["note"]
    assert manifest["workload"]["example_count"] == 2
    assert len(manifest["workload"]["source"]["sha256"]) == 64
    assert len(measurements["runs"]) == 4
    assert {r["example_id"] for r in measurements["runs"]} == {"alpha", "beta"}
    assert all(r["quality_check"] is True for r in measurements["runs"])
    assert all(len(r["stdout_sha256"]) == 64 for r in measurements["runs"])
    assert all("<quality-corpus-example:" in r["argv"][-1] for r in measurements["runs"])

    corpus_data = json.loads(corpus.read_text(encoding="utf-8"))
    corpus_data["examples"][1]["expected_output"] = "required phrase that is absent"
    corpus.write_text(json.dumps(corpus_data), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", [
        str(SCRIPT), "--target-gguf", str(target), "--draft-gguf", str(draft),
        "--quality-corpus", str(corpus), "--output-dir", str(tmp_path / "failed-output"),
        "--warmups", "0", "--repeats", "1",
    ])
    assert module.main() == 1
    failed = json.loads((tmp_path / "failed-output" / "measurements.json").read_text(encoding="utf-8"))
    assert all(run["quality_check"] is False for run in failed["runs"] if run["example_id"] == "beta")
