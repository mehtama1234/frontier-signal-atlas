#!/usr/bin/env python3
"""Append-only Live Evidence & Falsification Signal Ledger CLI."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER_PATH = ROOT / "data" / "signal-ledger.json"
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"
TRENDS_DIR = ROOT / "analysis" / "trends"

VALID_INSTITUTIONS = {"academia", "industrial_lab", "industry", "course_anchor"}
VALID_DIRECTIONS = {"baseline", "strengthens", "weakens", "triggers_disproof"}


def load_taxonomy_slugs() -> set[str]:
    tax = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    return {sub["slug"] for t in tax["themes"] for sub in t["subthemes"]}


def compute_trend_status(signals: list[dict]) -> dict[str, dict]:
    by_slug: dict[str, list[dict]] = {}
    for s in signals:
        by_slug.setdefault(s["trend_slug"], []).append(s)
    out: dict[str, dict] = {}
    for slug, items in by_slug.items():
        counts = Counter(i["direction"] for i in items)
        if counts["triggers_disproof"] > 0:
            drift = "disproof_triggered"
        elif counts["weakens"] >= 2 or (counts["weakens"] > counts["strengthens"]):
            drift = "watch_drift"
        elif counts["strengthens"] > 0:
            drift = "strengthening"
        else:
            drift = "baseline_pinned"
        out[slug] = {
            "count": len(items),
            "counts": dict(counts),
            "drift_status": drift,
            "latest_date": max(i["date"] for i in items),
        }
    return out


def cmd_seed(_: argparse.Namespace) -> int:
    tax = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    signals = []
    for theme in tax["themes"]:
        for sub in theme["subthemes"]:
            slug = sub["slug"]
            t = json.loads((TRENDS_DIR / f"{slug}.json").read_text(encoding="utf-8"))
            signals.append({
                "signal_id": f"sig:{slug}:001",
                "trend_slug": slug,
                "date": "2026-11-29",
                "institution_type": "course_anchor",
                "direction": "baseline",
                "source": f"{t['source_repo']}/{t['source_path']}",
                "source_sha256": t["source_sha256"],
                "summary": f"Baseline mechanism pinned from {t['source_repo']} ({t['why_ladder']['fundamental_limit']}).",
                "falsification_note": t["why_ladder"]["disproof_test"],
            })
    payload = {
        "version": "1.0",
        "policy": "Append-only signal log. Every entry pins a source and declares whether it is baseline, strengthens, weakens, or triggers_disproof.",
        "signals": signals,
    }
    LEDGER_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"seeded {len(signals)} baseline signals -> {LEDGER_PATH}")
    return 0


def cmd_validate(_: argparse.Namespace) -> int:
    if not LEDGER_PATH.exists():
        print(f"ERROR: missing {LEDGER_PATH}", file=sys.stderr)
        return 1
    data = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    slugs = load_taxonomy_slugs()
    errors: list[str] = []
    seen_slugs: set[str] = set()
    for i, s in enumerate(data.get("signals", [])):
        if s.get("trend_slug") not in slugs:
            errors.append(f"signals[{i}].trend_slug unknown: {s.get('trend_slug')}")
        else:
            seen_slugs.add(s["trend_slug"])
        if s.get("institution_type") not in VALID_INSTITUTIONS:
            errors.append(f"signals[{i}].institution_type invalid: {s.get('institution_type')}")
        if s.get("direction") not in VALID_DIRECTIONS:
            errors.append(f"signals[{i}].direction invalid: {s.get('direction')}")
        for req in ["signal_id", "date", "source", "source_sha256", "summary", "falsification_note"]:
            if not str(s.get(req, "")).strip():
                errors.append(f"signals[{i}].{req} required")
    missing = sorted(slugs - seen_slugs)
    if missing:
        errors.append(f"trends missing baseline signal: {missing}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(f"signal_ledger: valid ({len(data['signals'])} signals covering {len(seen_slugs)}/{len(slugs)} trends)")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    data = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    slugs = load_taxonomy_slugs()
    if args.trend not in slugs:
        print(f"ERROR: unknown trend slug '{args.trend}'", file=sys.stderr)
        return 1
    existing = [s for s in data["signals"] if s["trend_slug"] == args.trend]
    sig_id = f"sig:{args.trend}:{len(existing) + 1:03d}"
    entry = {
        "signal_id": sig_id,
        "trend_slug": args.trend,
        "date": args.date or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "institution_type": args.institution,
        "direction": args.direction,
        "source": args.source,
        "source_sha256": args.sha256,
        "summary": args.summary.strip(),
        "falsification_note": args.note.strip(),
    }
    data["signals"].append(entry)
    LEDGER_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"added {sig_id} ({args.direction}) -> {LEDGER_PATH}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Live Evidence & Falsification Signal Ledger CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seed").set_defaults(func=cmd_seed)
    sub.add_parser("validate").set_defaults(func=cmd_validate)

    p_add = sub.add_parser("add")
    p_add.add_argument("--trend", required=True)
    p_add.add_argument("--institution", required=True, choices=sorted(VALID_INSTITUTIONS))
    p_add.add_argument("--direction", required=True, choices=sorted(VALID_DIRECTIONS))
    p_add.add_argument("--source", required=True)
    p_add.add_argument("--sha256", required=True)
    p_add.add_argument("--summary", required=True)
    p_add.add_argument("--note", required=True)
    p_add.add_argument("--date", default="")
    p_add.set_defaults(func=cmd_add)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
