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
import shutil
import statistics
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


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


def run_once(condition: str, argv: list[str], index: int, phase: str,
             output_dir: Path, prompt: str, expected: str | None, timeout_s: int) -> dict:
    raw_dir = output_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    stdout_path = raw_dir / f"{phase}-{condition}-{index:03d}.stdout.txt"
    stderr_path = raw_dir / f"{phase}-{condition}-{index:03d}.stderr.txt"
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
    return {
        "condition": condition, "phase": phase, "index": index,
        "status": status, "returncode": returncode,
        "elapsed_s": round(elapsed, 6),
        "quality_check": (expected in stdout) if expected else None,
        "gpu_telemetry_before": telemetry_before,
        "gpu_telemetry_after": telemetry_after,
        "argv": argv,
        "stdout_path": str(stdout_path.relative_to(output_dir)),
        "stderr_path": str(stderr_path.relative_to(output_dir)),
        "stdout_sha256": sha256_file(stdout_path),
        "stderr_sha256": sha256_file(stderr_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target-gguf", required=True, type=Path)
    parser.add_argument("--draft-gguf", required=True, type=Path)
    parser.add_argument("--prompt-file", required=True, type=Path)
    parser.add_argument("--expected-output", help="literal answer fragment for a basic quality check")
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
    target, draft, prompt_path = (p.resolve() for p in (args.target_gguf, args.draft_gguf, args.prompt_file))
    missing = [str(p) for p in (target, draft, prompt_path) if not p.is_file()]
    if missing:
        parser.error("input files do not exist: " + ", ".join(missing))
    baseline_bin, candidate_bin = shutil.which(args.llama_cli), shutil.which(args.llama_speculative)
    if not baseline_bin or not candidate_bin:
        parser.error("both llama-cli and llama-speculative binaries must be installed")
    code_provenance = repository_provenance(Path(__file__).resolve())
    prompt = prompt_path.read_text(encoding="utf-8")
    candidate_argv = [candidate_bin, "-m", str(target), "-md", str(draft),
                      "--draft-max", str(args.draft_max), "--draft-p-min", str(args.draft_p_min),
                      "-c", str(args.context), "-n", str(args.tokens), "-t", str(args.threads),
                      "--cache-reuse", "256", "--temp", "0", "-f", str(prompt_path)]
    baseline_argv = [baseline_bin, "-m", str(target), "-c", str(args.context),
                     "-n", str(args.tokens), "-t", str(args.threads),
                     "--cache-reuse", "256", "--temp", "0", "-f", str(prompt_path)]
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    commands = {"baseline": baseline_argv, "speculative": candidate_argv}
    runs = []
    for i in range(args.warmups):
        for condition in ("baseline", "speculative"):
            runs.append(run_once(condition, commands[condition], i + 1, "warmup", output_dir,
                                 prompt, args.expected_output, args.timeout))
    for i in range(args.repeats):
        order = ("baseline", "speculative") if i % 2 == 0 else ("speculative", "baseline")
        for condition in order:
            runs.append(run_once(condition, commands[condition], i + 1, "measured", output_dir,
                                 prompt, args.expected_output, args.timeout))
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
        "workload": {"id": args.workload_id, "prompt_sha256": sha256_file(prompt_path),
                     "prompt_bytes": prompt_path.stat().st_size,
                     "context": args.context, "max_output_tokens": args.tokens,
                     "threads": args.threads, "draft_max": args.draft_max,
                     "draft_p_min": args.draft_p_min,
                     "expected_output_check": "literal_substring" if args.expected_output else "not_configured",
                     "expected_output": args.expected_output},
        "protocol": {"warmups_per_condition": args.warmups, "repeats_per_condition": args.repeats,
                     "timeout_seconds": args.timeout, "order": "alternating baseline-first/speculative-first"},
    }
    summary = {}
    for condition in commands:
        selected = [r for r in runs if r["condition"] == condition and r["phase"] == "measured"]
        successful = [r["elapsed_s"] for r in selected if r["status"] == "ok"]
        summary[condition] = {
            "attempts": len(selected), "successes": len(successful),
            "failures": len(selected) - len(successful),
            "quality_passes": sum(r["quality_check"] is True for r in selected),
            "quality_failures": sum(r["quality_check"] is False for r in selected),
            "mean_elapsed_s": round(statistics.mean(successful), 6) if successful else None,
            "stdev_elapsed_s": round(statistics.stdev(successful), 6) if len(successful) > 1 else None,
            "all_elapsed_s": successful,
        }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (output_dir / "measurements.json").write_text(
        json.dumps({"manifest_run_id": manifest["run_id"], "summary": summary, "runs": runs}, indent=2) + "\n",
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
                      "artifact_index": str(output_dir / "artifact-index.json"),
                      "summary": summary}, indent=2))
    runs_complete = all(v["successes"] == args.repeats for v in summary.values())
    quality_complete = (
        not args.expected_output
        or all(v["quality_passes"] == args.repeats for v in summary.values())
    )
    return 0 if runs_complete and quality_complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
