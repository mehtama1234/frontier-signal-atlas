#!/usr/bin/env python3
"""Validator and Markdown renderer for White-Space Collision Bet Memos in analysis/bets/."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BETS_DIR = ROOT / "analysis" / "bets"
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"

FUNDAMENTAL_LIMITS = {
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
}


def validate_bet(path: Path, valid_themes: set[str], valid_trends: set[str]) -> list[str]:
    b = json.loads(path.read_text(encoding="utf-8"))
    errors: list[str] = []
    for req in ["id", "slug", "title", "hypothesis", "why_unexplored_white_space", "two_week_prototype", "kill_criteria"]:
        if len(str(b.get(req, "")).strip()) < 10:
            errors.append(f"{req}: required substantive field")
    if b.get("review_status") != "draft_awaiting_meaning_review":
        errors.append("review_status must remain 'draft_awaiting_meaning_review'")
    if b.get("claims_allowed") is not False:
        errors.append("claims_allowed must remain false")
    lims = b.get("colliding_limits", [])
    if not isinstance(lims, list) or len(lims) != 2 or len(set(lims)) != 2:
        errors.append("colliding_limits must contain exactly 2 distinct fundamental limits")
    else:
        for l in lims:
            if l not in FUNDAMENTAL_LIMITS:
                errors.append(f"invalid colliding limit: {l}")
    for th in b.get("themes_bridged", []):
        if th not in valid_themes:
            errors.append(f"unknown theme_id: {th}")
    if len(b.get("themes_bridged", [])) < 2:
        errors.append("themes_bridged must link at least 2 themes")
    for tr in b.get("related_trends", []):
        if tr not in valid_trends:
            errors.append(f"unknown trend slug: {tr}")
    if len(b.get("course_theorems_bounding_it", [])) < 2:
        errors.append("course_theorems_bounding_it must list at least 2 course mechanisms")
    return errors


def render_bet(path: Path) -> str:
    b = json.loads(path.read_text(encoding="utf-8"))
    lines = [
        f"# {b['title']}",
        "",
        f"> **Review Gate**: `review_status: {b['review_status']}` · `claims_allowed: {str(b['claims_allowed']).lower()}` · **Colliding Limits**: `{b['colliding_limits'][0]}` × `{b['colliding_limits'][1]}`",
        "",
        f"**Hypothesis**: {b['hypothesis']}",
        "",
        f"**Why this is white space**: {b['why_unexplored_white_space']}",
        "",
        "**Course mechanisms bounding the bet**:",
    ]
    for item in b["course_theorems_bounding_it"]:
        lines.append(f"- `{item['repo']}` — **{item['mechanism']}**: {item['bound']}")
    lines.extend([
        "",
        f"**2-Week Falsifiable Prototype**: {b['two_week_prototype']}",
        "",
        f"**Kill Criteria (Disproof Test)**: {b['kill_criteria']}",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Collision Bet Memo Validator & Renderer")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate-all")
    sub.add_parser("render-all")
    args = parser.parse_args()

    tax = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    valid_themes = {t["id"] for t in tax["themes"]}
    valid_trends = {s["slug"] for t in tax["themes"] for s in t["subthemes"]}
    files = sorted(BETS_DIR.glob("*.json"))
    if not files:
        print("ERROR: no bet memos found in analysis/bets/", file=sys.stderr)
        return 1

    if args.cmd == "validate-all":
        failed = 0
        for f in files:
            errs = validate_bet(f, valid_themes, valid_trends)
            if errs:
                failed += 1
                print(f"FAIL {f.name}:", file=sys.stderr)
                for e in errs:
                    print(f"  - {e}", file=sys.stderr)
        if failed:
            return 1
        print(f"bet_gate: all {len(files)}/{len(files)} collision bet memos valid (0 errors)")
        return 0

    for f in files:
        f.with_suffix(".md").write_text(render_bet(f), encoding="utf-8")
    print(f"rendered {len(files)} Markdown bet memos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
