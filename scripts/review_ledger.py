#!/usr/bin/env python3
"""CLI for human Meaning Review ledger and spaced-revisit scheduling."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER_PATH = ROOT / "data" / "review-ledger.json"
TRENDS_DIR = ROOT / "analysis" / "trends"

VALID_DECISIONS = {"accept", "revise", "reject"}
VALID_GRADES = {"strong", "partial", "misconception"}
REVISIT_DAYS = {"strong": 45, "partial": 14, "misconception": 3}


def load_ledger() -> dict:
    return json.loads(LEDGER_PATH.read_text(encoding="utf-8"))


def save_ledger(data: dict) -> None:
    LEDGER_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def cmd_validate(_: argparse.Namespace) -> int:
    data = load_ledger()
    errors: list[str] = []
    if not isinstance(data.get("entries"), list):
        errors.append("entries must be a list")
    else:
        for i, e in enumerate(data["entries"]):
            if e.get("decision") not in VALID_DECISIONS:
                errors.append(f"entries[{i}].decision invalid: {e.get('decision')}")
            if e.get("self_grade") not in VALID_GRADES:
                errors.append(f"entries[{i}].self_grade invalid: {e.get('self_grade')}")
            for req in ["packet_id", "reviewer_note", "timestamp_utc", "next_revisit_utc"]:
                if not str(e.get(req, "")).strip():
                    errors.append(f"entries[{i}].{req} required")
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"review_ledger: valid ({len(data['entries'])} recorded reviews)")
    return 0


def cmd_record(args: argparse.Namespace) -> int:
    if args.decision not in VALID_DECISIONS:
        print(f"invalid decision: {args.decision}", file=sys.stderr)
        return 1
    if args.grade not in VALID_GRADES:
        print(f"invalid grade: {args.grade}", file=sys.stderr)
        return 1
    now = datetime.now(timezone.utc)
    revisit = now + timedelta(days=REVISIT_DAYS[args.grade])
    ledger = load_ledger()
    entry = {
        "packet_id": args.id,
        "decision": args.decision,
        "self_grade": args.grade,
        "reviewer_note": args.note.strip(),
        "timestamp_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "next_revisit_utc": revisit.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    ledger["entries"].append(entry)
    save_ledger(ledger)
    print(f"recorded {args.decision} ({args.grade}) for {args.id}; next revisit {entry['next_revisit_utc']}")
    return 0


def cmd_status(_: argparse.Namespace) -> int:
    ledger = load_ledger()
    latest = {e["packet_id"]: e for e in ledger["entries"]}
    trend_files = sorted(TRENDS_DIR.glob("*.json"))
    reviewed = sum(1 for p in trend_files if f"trend:{p.stem}" in latest)
    accepted = sum(1 for e in latest.values() if e["decision"] == "accept")
    print(f"trends: {len(trend_files)} total | {reviewed} reviewed | {accepted} accepted")
    return 0


def cmd_due(_: argparse.Namespace) -> int:
    ledger = load_ledger()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    latest = {e["packet_id"]: e for e in ledger["entries"]}
    due = [e for e in latest.values() if e["next_revisit_utc"] <= now]
    print(f"due for delayed revisit: {len(due)}")
    for e in due:
        print(f"  - {e['packet_id']} ({e['self_grade']}, due {e['next_revisit_utc']})")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Meaning Review & Spaced Revisit Ledger CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate").set_defaults(func=cmd_validate)
    sub.add_parser("status").set_defaults(func=cmd_status)
    sub.add_parser("due").set_defaults(func=cmd_due)

    p_rec = sub.add_parser("record")
    p_rec.add_argument("--id", required=True)
    p_rec.add_argument("--decision", required=True, choices=sorted(VALID_DECISIONS))
    p_rec.add_argument("--grade", required=True, choices=sorted(VALID_GRADES))
    p_rec.add_argument("--note", required=True)
    p_rec.set_defaults(func=cmd_record)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
