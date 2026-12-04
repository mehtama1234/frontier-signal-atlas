#!/usr/bin/env python3
"""Verify the integrity and internal links of a paired hardware run bundle.

This is a read-only package verifier. It does not execute bundled commands,
authenticate the operator/reviewer, prove the host is physical, or validate the
scientific truth of the workload or result.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath


MANIFEST_SCHEMA = "signal-desk-hardware-run-v1"
INDEX_SCHEMA = "signal-desk-artifact-index-v1"
REPORT_SCHEMA = "signal-desk-hardware-bundle-verification-v1"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
GIT_REVISION_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _json_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path: Path, errors: list[str]) -> dict | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_json_object)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        errors.append(f"cannot read valid JSON from {path.name}: {type(exc).__name__}: {exc}")
        return None
    if not isinstance(value, dict):
        errors.append(f"{path.name} must contain a JSON object")
        return None
    return value


def _artifact_path(root: Path, relative: str) -> Path | None:
    if not isinstance(relative, str) or not relative:
        return None
    posix = PurePosixPath(relative)
    if posix.is_absolute() or any(part in ("", ".", "..") for part in posix.parts):
        return None
    # The package format is portable and uses forward slashes on every OS.
    if "\\" in relative or ":" in posix.parts[0]:
        return None
    path = root.joinpath(*posix.parts)
    current = root
    for part in posix.parts:
        current = current / part
        if current.is_symlink():
            return None
    try:
        path.resolve(strict=True).relative_to(root.resolve(strict=True))
    except (OSError, ValueError):
        return None
    if path.is_symlink() or not path.is_file():
        return None
    return path


def verify_bundle(root: Path) -> dict:
    """Return a stable verification report without modifying the bundle."""
    errors: list[str] = []
    warnings: list[str] = [
        "Integrity checks do not prove the experiment is scientifically valid.",
        "Host type and corpus-review fields are operator attestations, not authenticated identity.",
        "A hardware_measurement label is a claim requiring independent review of the retained evidence.",
    ]
    root = root.resolve()
    if not root.is_dir():
        return {
            "schema_version": REPORT_SCHEMA,
            "verification_status": "invalid",
            "evidence_claim": "unknown",
            "bundle_sha256": None,
            "verified_files": [],
            "errors": ["bundle path is not a directory"],
            "warnings": warnings,
        }

    manifest_path = root / "manifest.json"
    measurements_path = root / "measurements.json"
    index_path = root / "artifact-index.json"
    required_files = (manifest_path, measurements_path, index_path)
    for path in required_files:
        if not path.is_file() or path.is_symlink():
            errors.append(f"required regular file is missing: {path.name}")

    manifest = load_json(manifest_path, errors) if manifest_path.is_file() and not manifest_path.is_symlink() else None
    measurements = load_json(measurements_path, errors) if measurements_path.is_file() and not measurements_path.is_symlink() else None
    index = load_json(index_path, errors) if index_path.is_file() and not index_path.is_symlink() else None

    if manifest is not None:
        if manifest.get("schema_version") != MANIFEST_SCHEMA:
            errors.append(f"manifest schema_version must be {MANIFEST_SCHEMA}")
        run_id = manifest.get("run_id")
        if not isinstance(run_id, str) or not run_id.strip():
            errors.append("manifest run_id must be a non-empty string")
        evidence = manifest.get("evidence_class")
        if evidence not in ("unknown", "hardware_measurement"):
            errors.append("hardware run manifest evidence_class must be unknown or hardware_measurement")
        host_attestation = manifest.get("host_attestation")
        if host_attestation not in ("unknown", "virtual", "physical"):
            errors.append("manifest host_attestation must be unknown, virtual, or physical")
        runtime = manifest.get("runtime")
        source = runtime.get("source_code") if isinstance(runtime, dict) else None
        if not isinstance(source, dict):
            errors.append("manifest runtime.source_code must be an object")
            source = {}
        revision = source.get("repository_revision")
        clean = source.get("repository_clean")
        if evidence == "hardware_measurement":
            if host_attestation != "physical":
                errors.append("hardware_measurement requires host_attestation=physical")
            if clean is not True:
                errors.append("hardware_measurement requires repository_clean=true")
            if not isinstance(revision, str) or not GIT_REVISION_RE.fullmatch(revision):
                errors.append("hardware_measurement requires a full pinned Git revision")
        elif host_attestation == "physical" and clean is True and isinstance(revision, str) and GIT_REVISION_RE.fullmatch(revision):
            errors.append("manifest evidence_class contradicts physical attestation and clean pinned source")
        if evidence == "unknown":
            warnings.append("Evidence remains unknown; verification will not upgrade its classification.")
        elif evidence == "hardware_measurement":
            warnings.append("Hardware classification repeats an operator claim and does not authenticate host identity.")

    expected_run_id = manifest.get("run_id") if manifest else None
    if measurements is not None and measurements.get("manifest_run_id") != expected_run_id:
        errors.append("measurements manifest_run_id does not match manifest run_id")
    runs = measurements.get("runs") if measurements else None
    if measurements is not None and not isinstance(runs, list):
        errors.append("measurements runs must be an array")
        runs = []
    if index is not None:
        if index.get("schema_version") != INDEX_SCHEMA:
            errors.append(f"artifact index schema_version must be {INDEX_SCHEMA}")
        if index.get("manifest_run_id") != expected_run_id:
            errors.append("artifact index manifest_run_id does not match manifest run_id")
        if manifest is not None and index.get("evidence_class") != manifest.get("evidence_class"):
            errors.append("artifact index evidence_class does not match manifest evidence_class")

    artifacts = index.get("artifacts") if index else None
    if not isinstance(artifacts, dict):
        errors.append("artifact index artifacts must be an object")
        artifacts = {}
    if "manifest.json" not in artifacts or "measurements.json" not in artifacts:
        errors.append("artifact index must cover manifest.json and measurements.json")

    verified_files: list[dict] = []
    for relative, metadata in sorted(artifacts.items()):
        path = _artifact_path(root, relative)
        if path is None:
            errors.append(f"artifact path is unsafe, missing, or not a regular file: {relative!r}")
            continue
        if not isinstance(metadata, dict):
            errors.append(f"artifact metadata must be an object: {relative}")
            continue
        expected_hash = metadata.get("sha256")
        expected_bytes = metadata.get("bytes")
        actual_bytes = path.stat().st_size
        actual_hash = sha256_file(path)
        if not isinstance(expected_hash, str) or not SHA256_RE.fullmatch(expected_hash):
            errors.append(f"artifact has invalid sha256: {relative}")
        elif expected_hash != actual_hash:
            errors.append(f"artifact sha256 mismatch: {relative}")
        if not isinstance(expected_bytes, int) or isinstance(expected_bytes, bool) or expected_bytes < 0:
            errors.append(f"artifact has invalid byte count: {relative}")
        elif expected_bytes != actual_bytes:
            errors.append(f"artifact byte count mismatch: {relative}")
        verified_files.append({"path": relative, "bytes": actual_bytes, "sha256": actual_hash})

    actual_content = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and not path.is_symlink() and path != index_path
    }
    indexed_content = set(artifacts)
    if actual_content != indexed_content:
        missing = sorted(actual_content - indexed_content)
        absent = sorted(indexed_content - actual_content)
        if missing:
            errors.append("unindexed bundle files: " + ", ".join(missing))
        if absent:
            errors.append("indexed bundle files missing from package: " + ", ".join(absent))

    for position, run in enumerate(runs or []):
        if not isinstance(run, dict):
            errors.append(f"measurement run {position} must be an object")
            continue
        for path_field, hash_field in (("stdout_path", "stdout_sha256"), ("stderr_path", "stderr_sha256")):
            relative = run.get(path_field)
            expected_hash = run.get(hash_field)
            path = _artifact_path(root, relative) if isinstance(relative, str) else None
            if path is None:
                errors.append(f"measurement run {position} has unsafe or missing {path_field}")
                continue
            if relative not in artifacts:
                errors.append(f"measurement run {position} {path_field} is not covered by artifact index")
            if not isinstance(expected_hash, str) or not SHA256_RE.fullmatch(expected_hash):
                errors.append(f"measurement run {position} has invalid {hash_field}")
            elif sha256_file(path) != expected_hash:
                errors.append(f"measurement run {position} {hash_field} does not match its raw log")
            metadata = artifacts.get(relative)
            if isinstance(metadata, dict) and metadata.get("sha256") != expected_hash:
                errors.append(f"measurement run {position} {path_field} hash does not match artifact index")

    if manifest is not None:
        runtime = manifest.get("runtime")
        source = runtime.get("source_code") if isinstance(runtime, dict) else None
        if isinstance(source, dict):
            script_hash = source.get("script_sha256")
            if not isinstance(script_hash, str) or not SHA256_RE.fullmatch(script_hash):
                errors.append("manifest source_code.script_sha256 must be a lowercase SHA-256")
        workload = manifest.get("workload")
        if not isinstance(workload, dict):
            errors.append("manifest workload must be an object")
        else:
            workload_source = workload.get("source")
            if not isinstance(workload_source, dict) or not SHA256_RE.fullmatch(str(workload_source.get("sha256", ""))):
                errors.append("manifest workload.source.sha256 must be a lowercase SHA-256")
        models = manifest.get("models")
        if not isinstance(models, dict) or not all(
            isinstance(models.get(label), dict)
            and isinstance(models[label].get("sha256"), str)
            and SHA256_RE.fullmatch(models[label]["sha256"])
            and isinstance(models[label].get("bytes"), int)
            and not isinstance(models[label].get("bytes"), bool)
            and models[label]["bytes"] > 0
            for label in ("target", "draft")
        ):
            errors.append("manifest target and draft models require SHA-256 and positive byte counts")
    for path in root.rglob("*"):
        if path.is_symlink():
            errors.append(f"bundle must not contain symlinks: {path.relative_to(root).as_posix()}")

    # The root commits to every indexed byte and the index file, without the
    # circularity of putting a root digest inside that same index.
    digest_material = {
        "artifact_index_sha256": sha256_file(index_path) if index_path.is_file() else None,
        "artifacts": verified_files,
    }
    bundle_sha256 = sha256_bytes(
        json.dumps(digest_material, sort_keys=True, separators=(",", ":")).encode("utf-8")
    )
    claim = manifest.get("evidence_class", "unknown") if manifest else "unknown"
    return {
        "schema_version": REPORT_SCHEMA,
        "verification_status": "integrity_valid" if not errors else "invalid",
        "evidence_claim": claim,
        "trust_status": "requires_independent_review",
        "bundle_sha256": bundle_sha256,
        "verified_files": verified_files,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path, help="directory containing manifest.json and artifact-index.json")
    parser.add_argument("--report", type=Path, help="write the report to this path instead of stdout")
    args = parser.parse_args(argv)
    report = verify_bundle(args.bundle)
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.report:
        args.report.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0 if report["verification_status"] == "integrity_valid" else 1


if __name__ == "__main__":
    raise SystemExit(main())
