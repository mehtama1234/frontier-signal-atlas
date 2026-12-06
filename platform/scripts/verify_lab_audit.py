#!/usr/bin/env python3
"""Verify digest layers in a downloaded Signal Desk tenant lab audit export."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


def canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def verify(document: Any) -> dict[str, Any]:
    errors: list[str] = []

    def check_digest(path: str, value: Any, key: str) -> None:
        if not isinstance(value, dict):
            errors.append(f"{path}: expected object")
            return
        claimed = value.get(key)
        body = {name: part for name, part in value.items() if name != key}
        if not isinstance(claimed, str) or claimed != digest(body):
            errors.append(f"{path}.{key}: digest mismatch or missing")

    if not isinstance(document, dict):
        return {"valid": False, "errors": ["$: expected JSON object"], "evidence_class": None}
    payload, manifest = document.get("payload"), document.get("manifest")
    if not isinstance(payload, dict):
        errors.append("payload: expected object")
        payload = {}
    if not isinstance(manifest, dict):
        errors.append("manifest: expected object")
        manifest = {}
    if payload.get("format") != "signal-desk-lab-audit-payload-v1" or payload.get("schema_version") != 1:
        errors.append("payload.format: unsupported audit payload format or schema version")
    if manifest.get("format") != "signal-desk-lab-audit-manifest-v1":
        errors.append("manifest.format: unsupported audit manifest format")
    if manifest.get("digest_algorithm") != "sha256" or manifest.get("canonicalization") != "utf8-json-sort-keys-compact-v1":
        errors.append("manifest.canonicalization: unsupported digest contract")

    entries = payload.get("entries")
    if not isinstance(entries, list):
        errors.append("payload.entries: expected array")
        entries = []
    for index, entry in enumerate(entries):
        entry_path = f"payload.entries[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{entry_path}: expected object")
            continue
        check_digest(entry_path, entry, "entry_sha256")
        if entry.get("tenant_id") != payload.get("tenant_id"):
            errors.append(f"{entry_path}.tenant_id: differs from payload tenant")
        events = entry.get("events", [])
        if not isinstance(events, list):
            errors.append(f"{entry_path}.events: expected array")
        else:
            for event_index, event in enumerate(events):
                check_digest(f"{entry_path}.events[{event_index}]", event, "event_sha256")
        result = entry.get("result")
        if result is not None:
            result_path = f"{entry_path}.result"
            if not isinstance(result, dict):
                errors.append(f"{result_path}: expected object or null")
            else:
                if result.get("evidence_class") != "deterministic_local_lab_simulation":
                    errors.append(f"{result_path}.evidence_class: unexpected or missing evidence class")
                if result.get("metrics_sha256") != digest(result.get("metrics")):
                    errors.append(f"{result_path}.metrics_sha256: digest mismatch or missing")
    if payload.get("evidence_class") != "deterministic_local_lab_simulation":
        errors.append("payload.evidence_class: unexpected or missing evidence class")

    if manifest.get("entries_sha256") != digest(entries):
        errors.append("manifest.entries_sha256: digest mismatch or missing")
    if manifest.get("payload_sha256") != digest(payload):
        errors.append("manifest.payload_sha256: digest mismatch or missing")
    check_digest("manifest", manifest, "manifest_sha256")

    event_count = sum(len(entry.get("events", [])) for entry in entries if isinstance(entry, dict) and isinstance(entry.get("events", []), list))
    disposition_ids = {
        entry["disposition"].get("id")
        for entry in entries
        if isinstance(entry, dict) and isinstance(entry.get("disposition"), dict)
    }
    disposition_ids.discard(None)
    disposition_count = len(disposition_ids)
    for key, actual in (("included_execution_count", len(entries)), ("included_event_count", event_count), ("included_disposition_count", disposition_count)):
        if manifest.get(key) != actual:
            errors.append(f"manifest.{key}: does not match payload ({actual})")
    expected_truncated = False
    for included, total in (("included_execution_count", "total_tenant_execution_count"), ("included_event_count", "total_tenant_event_count"), ("included_disposition_count", "total_tenant_disposition_count")):
        if not isinstance(manifest.get(included), int) or not isinstance(manifest.get(total), int):
            errors.append(f"manifest.{included}/{total}: expected integer counts")
            continue
        if isinstance(manifest.get(included), int) and isinstance(manifest.get(total), int):
            if manifest[total] < manifest[included]:
                errors.append(f"manifest.{total}: smaller than included count")
            expected_truncated = expected_truncated or manifest[total] > manifest[included]
    if not isinstance(manifest.get("truncated"), bool) or manifest.get("truncated") != expected_truncated:
        errors.append("manifest.truncated: does not match included and total counts")

    return {
        "valid": not errors,
        "errors": errors,
        "evidence_class": payload.get("evidence_class"),
        "included_execution_count": len(entries),
        "included_event_count": event_count,
        "included_disposition_count": disposition_count,
        "truncated": manifest.get("truncated"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="downloaded lab-audit JSON file")
    args = parser.parse_args()
    try:
        with args.archive.open(encoding="utf-8") as source:
            document = json.load(source, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f"invalid JSON number {value}")))
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"valid": False, "errors": [f"$ : cannot read valid JSON ({exc})"]}, ensure_ascii=False))
        return 1
    report = verify(document)
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
