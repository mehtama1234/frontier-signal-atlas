#!/usr/bin/env python3
"""Verify digest layers in a downloaded Signal Desk tenant lab audit export."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.services.lab_audit_verifier import verify  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="downloaded lab-audit JSON file")
    args = parser.parse_args()
    try:
        with args.archive.open(encoding="utf-8") as source:
            document = json.load(source, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f"invalid JSON number {value}")))
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"valid": False, "errors": [f"$: cannot read valid JSON ({exc})"]}, ensure_ascii=False))
        return 1
    report = verify(document)
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
