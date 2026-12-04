#!/usr/bin/env python3
"""Run paired llama.cpp baseline/speculative measurements with raw provenance.

The operator must attest host_kind=physical before results are classified as
hardware evidence. The default is unknown, including in virtual CI runners.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

QUALITY_CORPUS_SCHEMA = "signal-desk-quality-corpus-v2"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def command_version(binary: str) -> str | None:
    resolved = shutil.which(binary)
    if not resolved:
        return None
    try:
        result = subprocess.run([resolved, "--version"], capture_output=True, text=True, timeout=10)
        return (result.stdout or result.stderr).strip()[:2000] or f"exit={result.returncode}"
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"unavailable: {type(exc).__name__}"


def gpu_inventory() -> dict:
    binary = shutil.which("nvidia-smi")
    if not binary:
        return {"tool": None, "devices": [], "status": "unavailable"}
    try:
        result = subprocess.run(
            [binary, "--query-gpu=name,memory.total,driver_version,uuid",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10,
        )
        devices = [line.strip() for line in result.stdout.splitlines() if line.strip()]
        return {"tool": binary, "devices": devices, "status": "ok" if result.returncode == 0 else "error",
                "stderr": result.stderr.strip()[:1000] or None}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"tool": binary, "devices": [], "status": f"error:{type(exc).__name__}"}


def gpu_telemetry() -> dict:
    """Take an untimed point sample; missing sensors stay explicitly unknown."""
    binary = shutil.which("nvidia-smi")
    sample = {"sampled_at_utc": datetime.now(timezone.utc).isoformat(),
              "tool": binary, "status": "unavailable", "devices": []}
    if not binary:
        return sample
    try:
        result = subprocess.run(
            [binary, "--query-gpu=index,temperature.gpu,power.draw,power.limit",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10,
        )
        sample.update({"status": "ok" if result.returncode == 0 else "error",
                       "devices": [line.strip() for line in result.stdout.splitlines() if line.strip()],
                       "stderr": result.stderr.strip()[:1000] or None})
    except (OSError, subprocess.TimeoutExpired) as exc:
        sample["status"] = f"error:{type(exc).__name__}"
    return sample


def repository_provenance(script_path: Path) -> dict:
    """Capture the code revision before creating run outputs in the worktree."""
    result = {
        "script_sha256": sha256_file(script_path),
        "repository_root": None,
        "repository_revision": None,
        "repository_clean": None,
        "tracked_diff_sha256": None,
        "status": "unavailable",
    }
    try:
        root = subprocess.run(
            ["git", "-C", str(script_path.parent), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True, timeout=5,
        ).stdout.strip()
        revision = subprocess.run(
            ["git", "-C", root, "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True, timeout=5,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "-C", root, "status", "--porcelain"],
            capture_output=True, text=True, check=True, timeout=5,
        ).stdout
        diff = subprocess.run(
            ["git", "-C", root, "diff", "HEAD", "--binary"],
            capture_output=True, check=True, timeout=10,
        ).stdout
        result.update({
            "repository_root": root,
            "repository_revision": revision,
            "repository_clean": not status.strip(),
            "tracked_diff_sha256": hashlib.sha256(diff).hexdigest(),
            "status": "ok",
        })
    except (OSError, subprocess.SubprocessError):
        pass
    return result


def classify_evidence(host_attestation: str, repository_clean: bool | None) -> str:
    # A typed host attestation alone cannot establish which code was measured.
    return "hardware_measurement" if host_attestation == "physical" and repository_clean is True else "unknown"


def validate_selection_protocol(value: object) -> dict:
    if not isinstance(value, dict):
        raise ValueError("selection_protocol must be an object")
    method = value.get("selection_method")
    if not isinstance(method, str) or not method.strip() or len(method) > 500:
        raise ValueError("selection_method must be a non-empty string (max 500 characters)")
    criteria = {}
    for name in ("inclusion_criteria", "exclusion_criteria"):
        items = value.get(name)
        if not isinstance(items, list) or not items or any(
            not isinstance(item, str) or not item.strip() or len(item) > 500
            for item in items
        ):
            raise ValueError(f"{name} must contain non-empty strings (max 500 characters)")
        criteria[name] = [item.strip() for item in items]
    status = value.get("review_status")
    if status not in ("unreviewed", "reviewed"):
        raise ValueError("review_status must be 'unreviewed' or 'reviewed'")
    reviewer_ref = value.get("reviewer_ref")
    reviewed_at = value.get("reviewed_at_utc")
    record_hash = value.get("review_record_sha256")
    if status == "reviewed":
        if not isinstance(reviewer_ref, str) or not reviewer_ref.strip() or len(reviewer_ref) > 128:
            raise ValueError("reviewed corpora require an opaque reviewer_ref")
        if not isinstance(reviewed_at, str):
            raise ValueError("reviewed corpora require reviewed_at_utc")
        try:
            timestamp = datetime.fromisoformat(reviewed_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("reviewed_at_utc must be an ISO-8601 timestamp") from exc
        if timestamp.tzinfo is None or timestamp.utcoffset() != timezone.utc.utcoffset(timestamp):
            raise ValueError("reviewed_at_utc must include a UTC timezone")
        if not isinstance(record_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", record_hash):
            raise ValueError("reviewed corpora require a lowercase review_record_sha256")
    elif any(item is not None for item in (reviewer_ref, reviewed_at, record_hash)):
        raise ValueError("unreviewed corpora must leave reviewer and review record fields null")
    return {
        "selection_method": method.strip(),
        **criteria,
        "review_status": status,
        "reviewer_ref": reviewer_ref.strip() if isinstance(reviewer_ref, str) else None,
        "reviewed_at_utc": reviewed_at,
        "review_record_sha256": record_hash,
    }


def validate_ground_truth(value: object) -> dict:
    if not isinstance(value, dict):
        raise ValueError("ground_truth must be an object")
    kind = value.get("kind")
    if kind == "source_verified":
        source_ref = value.get("source_ref")
        source_hash = value.get("source_sha256")
        locator = value.get("locator")
        if not isinstance(source_ref, str) or not source_ref.strip() or len(source_ref) > 256:
            raise ValueError("source_verified ground truth requires an opaque source_ref")
        if not isinstance(source_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", source_hash):
            raise ValueError("source_verified ground truth requires lowercase source_sha256")
        if not isinstance(locator, str) or not locator.strip() or len(locator) > 500:
            raise ValueError("source_verified ground truth requires a source locator")
        return {
            "kind": kind, "source_ref": source_ref.strip(),
            "source_sha256": source_hash, "locator": locator.strip(),
            "generation_method": None, "seed": None,
        }
    if kind == "synthetic":
        method = value.get("generation_method")
        seed = value.get("seed")
        if not isinstance(method, str) or not method.strip() or len(method) > 500:
            raise ValueError("synthetic ground truth requires generation_method")
        if seed is not None and (not isinstance(seed, str) or len(seed) > 128):
            raise ValueError("synthetic ground truth seed must be a string of at most 128 characters")
        return {
            "kind": kind, "source_ref": None, "source_sha256": None,
            "locator": None, "generation_method": method.strip(), "seed": seed,
        }
    raise ValueError("ground_truth kind must be 'source_verified' or 'synthetic'")


def run_once(condition: str, argv: list[str], index: int, phase: str,
             output_dir: Path, prompt: str, expected: str | None, timeout_s: int,
             example_id: str = "primary", prompt_ref: str | None = None) -> dict:
    raw_dir = output_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    stdout_path = raw_dir / f"{phase}-{condition}-{example_id}-{index:03d}.stdout.txt"
    stderr_path = raw_dir / f"{phase}-{condition}-{example_id}-{index:03d}.stderr.txt"
    telemetry_before = gpu_telemetry()
    started = time.perf_counter()
    status = "ok"
    returncode = None
    stdout = ""
    stderr = ""
    try:
        result = subprocess.run(
            argv, input=prompt, capture_output=True, text=True, timeout=timeout_s, check=False
        )
        stdout, stderr, returncode = result.stdout, result.stderr, result.returncode
        if returncode:
            status = "failed"
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        status = "timeout"
    except OSError as exc:
        stderr = f"{type(exc).__name__}: {exc}"
        status = "launch_error"
    elapsed = time.perf_counter() - started
    telemetry_after = gpu_telemetry()
    stdout_path.write_text(stdout, encoding="utf-8")
    stderr_path.write_text(stderr, encoding="utf-8")
    recorded_argv = list(argv)
    if prompt_ref:
        prompt_arg = recorded_argv.index("-f") + 1
        recorded_argv[prompt_arg] = prompt_ref
    return {
        "condition": condition, "phase": phase, "index": index, "example_id": example_id,
        "status": status, "returncode": returncode,
        "elapsed_s": round(elapsed, 6),
        "quality_check": (expected in stdout) if expected else None,
        "gpu_telemetry_before": telemetry_before,
        "gpu_telemetry_after": telemetry_after,
        "argv": recorded_argv,
        "prompt_materialization": "temporary file reconstructed from pinned corpus"
        if prompt_ref else "source prompt file",
        "stdout_path": str(stdout_path.relative_to(output_dir)),
        "stderr_path": str(stderr_path.relative_to(output_dir)),
        "stdout_sha256": sha256_file(stdout_path),
        "stderr_sha256": sha256_file(stderr_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target-gguf", required=True, type=Path)
    parser.add_argument("--draft-gguf", required=True, type=Path)
    parser.add_argument("--prompt-file", type=Path,
                        help="single-example prompt file; use with --expected-output")
    parser.add_argument("--quality-corpus", type=Path,
                        help="JSON object with schema_version and examples [{id,prompt,expected_output}]")
    parser.add_argument("--expected-output", help="literal answer fragment for a single-example quality check")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--host-kind", choices=("physical", "virtual", "unknown"), default="unknown",
                        help="physical is an operator attestation; default keeps evidence unclassified")
    parser.add_argument("--workload-id", default="extraction-span-v1")
    parser.add_argument("--quantization", default="unknown")
    parser.add_argument("--llama-cli", default="llama-cli")
    parser.add_argument("--llama-speculative", default="llama-speculative")
    parser.add_argument("--context", type=int, default=2048)
    parser.add_argument("--tokens", type=int, default=128)
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--draft-max", type=int, default=4)
    parser.add_argument("--draft-p-min", type=float, default=0.5)
    parser.add_argument("--warmups", type=int, default=1)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    for name, value, minimum in (("context", args.context, 1), ("tokens", args.tokens, 1),
                                 ("threads", args.threads, 1), ("draft-max", args.draft_max, 1),
                                 ("warmups", args.warmups, 0), ("repeats", args.repeats, 1),
                                 ("timeout", args.timeout, 1)):
        if value < minimum:
            parser.error(f"--{name} must be >= {minimum}")
    if bool(args.prompt_file) == bool(args.quality_corpus):
        parser.error("provide exactly one of --prompt-file or --quality-corpus")
    if args.quality_corpus and args.expected_output:
        parser.error("--expected-output is only valid with --prompt-file")
    target, draft = (p.resolve() for p in (args.target_gguf, args.draft_gguf))
    prompt_path = args.prompt_file.resolve() if args.prompt_file else None
    corpus_path = args.quality_corpus.resolve() if args.quality_corpus else None
    input_paths = [target, draft] + ([prompt_path] if prompt_path else []) + ([corpus_path] if corpus_path else [])
    missing = [str(p) for p in input_paths if not p.is_file()]
    if missing:
        parser.error("input files do not exist: " + ", ".join(missing))
    baseline_bin, candidate_bin = shutil.which(args.llama_cli), shutil.which(args.llama_speculative)
    if not baseline_bin or not candidate_bin:
        parser.error("both llama-cli and llama-speculative binaries must be installed")
    code_provenance = repository_provenance(Path(__file__).resolve())
    if corpus_path:
        try:
            corpus_bytes = corpus_path.read_bytes()
            corpus = json.loads(corpus_bytes)
            if not isinstance(corpus, dict) or corpus.get("schema_version") != QUALITY_CORPUS_SCHEMA:
                raise ValueError("unsupported or missing schema_version")
            selection_protocol = validate_selection_protocol(corpus.get("selection_protocol"))
            examples = corpus.get("examples")
            if not isinstance(examples, list) or not examples:
                raise ValueError("examples must be a non-empty list")
            ids = set()
            for example in examples:
                if not isinstance(example, dict):
                    raise ValueError("each example must be an object")
                example_id = example.get("id")
                if not isinstance(example_id, str) or not example_id or len(example_id) > 64 or any(
                    char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-"
                    for char in example_id
                ):
                    raise ValueError("example id must be a unique filename-safe token (1-64 characters)")
                if example_id in ids:
                    raise ValueError(f"duplicate example id: {example_id}")
                ids.add(example_id)
                if not isinstance(example.get("prompt"), str) or not example["prompt"].strip():
                    raise ValueError(f"{example_id}: prompt must be a non-empty string")
                if not isinstance(example.get("expected_output"), str) or not example["expected_output"]:
                    raise ValueError(f"{example_id}: expected_output must be a non-empty string")
                try:
                    example["ground_truth"] = validate_ground_truth(example.get("ground_truth"))
                except ValueError as exc:
                    raise ValueError(f"{example_id}: {exc}") from exc
            workload_examples = examples
            workload_sha256 = hashlib.sha256(corpus_bytes).hexdigest()
            repository_root = code_provenance.get("repository_root")
            if repository_root:
                try:
                    workload_location = str(corpus_path.relative_to(Path(repository_root)))
                except ValueError:
                    workload_location = str(corpus_path)
            else:
                workload_location = str(corpus_path)
            workload_source = {"path": workload_location, "path_name": corpus_path.name,
                               "sha256": workload_sha256,
                               "schema_version": corpus["schema_version"]}
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            parser.error(f"invalid --quality-corpus: {exc}")
    else:
        prompt = prompt_path.read_text(encoding="utf-8")
        workload_examples = [{"id": "primary", "prompt": prompt,
                              "expected_output": args.expected_output}]
        workload_sha256 = sha256_file(prompt_path)
        workload_source = {"path_name": prompt_path.name, "sha256": workload_sha256}
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    def make_commands(prompt_file: Path) -> dict[str, list[str]]:
        return {
            "baseline": [baseline_bin, "-m", str(target), "-c", str(args.context),
                         "-n", str(args.tokens), "-t", str(args.threads),
                         "--cache-reuse", "256", "--temp", "0", "-f", str(prompt_file)],
            "speculative": [candidate_bin, "-m", str(target), "-md", str(draft),
                            "--draft-max", str(args.draft_max), "--draft-p-min", str(args.draft_p_min),
                            "-c", str(args.context), "-n", str(args.tokens), "-t", str(args.threads),
                            "--cache-reuse", "256", "--temp", "0", "-f", str(prompt_file)],
        }
    runs = []
    with tempfile.TemporaryDirectory(prefix="signal-desk-prompts-") as prompt_temp:
        prompt_temp = Path(prompt_temp)
        for example in workload_examples:
            prompt_file = prompt_path
            if prompt_file is None:
                prompt_file = prompt_temp / f"{example['id']}.txt"
                prompt_file.write_text(example["prompt"], encoding="utf-8")
            example["prompt_sha256"] = sha256_file(prompt_file)
            example_commands = make_commands(prompt_file)
            for i in range(args.warmups):
                for condition in ("baseline", "speculative"):
                    runs.append(run_once(condition, example_commands[condition], i + 1, "warmup", output_dir,
                                         example["prompt"], example.get("expected_output"), args.timeout,
                                         example_id=example["id"],
                                         prompt_ref=f"<quality-corpus-example:{example['id']}>" if corpus_path else None))
        for i in range(args.repeats):
            order = ("baseline", "speculative") if i % 2 == 0 else ("speculative", "baseline")
            for example in workload_examples:
                prompt_file = prompt_path or prompt_temp / f"{example['id']}.txt"
                example_commands = make_commands(prompt_file)
                for condition in order:
                    runs.append(run_once(condition, example_commands[condition], i + 1, "measured", output_dir,
                                         example["prompt"], example.get("expected_output"), args.timeout,
                                         example_id=example["id"],
                                         prompt_ref=f"<quality-corpus-example:{example['id']}>" if corpus_path else None))
    binary_paths = {"llama_cli": Path(baseline_bin), "llama_speculative": Path(candidate_bin)}
    evidence_class = classify_evidence(args.host_kind, code_provenance["repository_clean"])
    manifest = {
        "schema_version": "signal-desk-hardware-run-v1",
        "run_id": str(uuid4()),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "evidence_class": evidence_class,
        "host_attestation": args.host_kind,
        "evidence_classification_reason": (
            "physical host attested and source worktree clean"
            if evidence_class == "hardware_measurement"
            else "requires both a physical host attestation and a clean, revision-pinned source worktree"
        ),
        "host": {"hostname": platform.node(), "platform": platform.platform(),
                 "machine": platform.machine(), "processor": platform.processor(),
                 "cpu_count": os.cpu_count(), "gpu_inventory": gpu_inventory()},
        "runtime": {
            "source_code": code_provenance,
            "llama_cpp": {name: {"path": str(path), "version": command_version(str(path)),
                                  "sha256": sha256_file(path)} for name, path in binary_paths.items()},
        },
        "models": {
            "target": {"path_name": target.name, "sha256": sha256_file(target),
                       "bytes": target.stat().st_size, "quantization": args.quantization},
            "draft": {"path_name": draft.name, "sha256": sha256_file(draft),
                      "bytes": draft.stat().st_size, "quantization": args.quantization},
        },
        "workload": {"id": args.workload_id, "source": workload_source,
                     "selection_protocol": selection_protocol if corpus_path else None,
                     "example_count": len(workload_examples),
                     "examples": [{"id": item["id"], "prompt_sha256": item["prompt_sha256"],
                                   "expected_output_sha256": hashlib.sha256(item["expected_output"].encode()).hexdigest()
                                   if item.get("expected_output") else None,
                                   "ground_truth": item.get("ground_truth")} for item in workload_examples],
                     "context": args.context, "max_output_tokens": args.tokens,
                     "threads": args.threads, "draft_max": args.draft_max,
                     "draft_p_min": args.draft_p_min,
                     "expected_output_check": "literal_substring" if any(
                         item.get("expected_output") for item in workload_examples
                     ) else "not_configured"},
        "protocol": {"warmups_per_condition": args.warmups, "repeats_per_condition": args.repeats,
                     "timeout_seconds": args.timeout, "order": "alternating baseline-first/speculative-first"},
    }
    summary = {}
    for condition in ("baseline", "speculative"):
        selected = [r for r in runs if r["condition"] == condition and r["phase"] == "measured"]
        successful = [r["elapsed_s"] for r in selected if r["status"] == "ok"]
        summary[condition] = {
            "attempts": len(selected), "successes": len(successful),
            "failures": len(selected) - len(successful),
            "quality_passes": sum(r["quality_check"] is True for r in selected),
            "quality_failures": sum(r["quality_check"] is False for r in selected),
            "example_count": len(workload_examples),
            "quality_by_example": {
                item["id"]: {
                    "attempts": sum(r["example_id"] == item["id"] for r in selected),
                    "passes": sum(r["example_id"] == item["id"] and r["quality_check"] is True for r in selected),
                    "failures": sum(r["example_id"] == item["id"] and r["quality_check"] is False for r in selected),
                }
                for item in workload_examples
            },
            "mean_elapsed_s": round(statistics.mean(successful), 6) if successful else None,
            "stdev_elapsed_s": round(statistics.stdev(successful), 6) if len(successful) > 1 else None,
            "all_elapsed_s": successful,
        }
    if not any(item.get("expected_output") for item in workload_examples):
        quality_assessment = {
            "review_status": "not_configured",
            "note": "No literal quality checks were configured for this workload.",
        }
    elif not corpus_path or selection_protocol["review_status"] == "unreviewed":
        quality_assessment = {
            "review_status": "unreviewed",
            "note": "Literal checks are descriptive only until corpus selection is independently reviewed.",
        }
    else:
        quality_assessment = {
            "review_status": "attested_reviewed",
            "note": "Review metadata is an unauthenticated attestation; verify the retained record and reviewer independence before making claims.",
        }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (output_dir / "measurements.json").write_text(
        json.dumps({"manifest_run_id": manifest["run_id"], "quality_assessment": quality_assessment,
                    "summary": summary, "runs": runs}, indent=2) + "\n",
        encoding="utf-8",
    )
    artifact_paths = [output_dir / "manifest.json", output_dir / "measurements.json"]
    artifact_paths.extend(sorted((output_dir / "raw").glob("*")))
    artifact_index = {
        "schema_version": "signal-desk-artifact-index-v1",
        "manifest_run_id": manifest["run_id"],
        "evidence_class": evidence_class,
        "artifacts": {
            str(path.relative_to(output_dir)): {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
            for path in artifact_paths
        },
    }
    (output_dir / "artifact-index.json").write_text(
        json.dumps(artifact_index, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"output_dir": str(output_dir), "evidence_class": manifest["evidence_class"],
                      "quality_assessment": quality_assessment,
                      "artifact_index": str(output_dir / "artifact-index.json"),
                      "summary": summary}, indent=2))
    expected_runs_per_condition = args.repeats * len(workload_examples)
    runs_complete = all(v["successes"] == expected_runs_per_condition for v in summary.values())
    quality_complete = all(
        run["quality_check"] is True
        for run in runs if run["phase"] == "measured"
    ) if any(item.get("expected_output") for item in workload_examples) else True
    return 0 if runs_complete and quality_complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
