#!/usr/bin/env python3
"""Validator, scaffolder, and Markdown renderer for Paper Finding Cards (`analysis/papers/*.json`).

Enforces:
  - Evidence pinning (`source_ref`, `source_sha256`, `inspection_scope`).
  - Honest draft gate (`review_status`, `claims_allowed`).
  - 5-Part Finding Kernel (`core_claim`, `mechanism_delta`, `fundamental_limit`,
    `verified_vs_unverified`, `product_implication`).
  - Zero marketing clichés and verified cross-links to `taxonomy.json`, `trends/`, `bets/`, and North-Star IDs.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPERS_DIR = ROOT / "analysis" / "papers"
TRENDS_DIR = ROOT / "analysis" / "trends"
BETS_DIR = ROOT / "analysis" / "bets"
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"

LIMITS = {
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
}
NORTH_STARS = {
    "atlas-os",
    "fabric-os",
    "agent-os",
    "world-action-os",
    "autonomous-science-os",
}
SCOPES = {"complete_source_read", "selected_sections_read"}
LENSES = {"academia", "industrial_lab", "industry"}
BANNED_CLICHES = [
    "revolutionary",
    "paradigm shift",
    "state-of-the-art",
    "holistic",
    "unlocks",
    "seamless",
    "game-changer",
    "synergy",
]


def _load_refs() -> tuple[set[str], set[str], set[str]]:
    tax = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    theme_ids = {t["id"] for t in tax["themes"]}
    trend_slugs = {p.stem for p in TRENDS_DIR.glob("*.json")}
    bet_slugs = {p.stem for p in BETS_DIR.glob("*.json")}
    return theme_ids, trend_slugs, bet_slugs


def validate_paper(path: Path, theme_ids: set[str], trend_slugs: set[str], bet_slugs: set[str]) -> list[str]:
    errs: list[str] = []
    try:
        p = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"{path.name}: invalid JSON ({exc})"]

    required_str = [
        "slug",
        "title",
        "venue_or_source",
        "lens",
        "source_ref",
        "source_sha256",
        "inspection_scope",
        "review_status",
        "core_claim",
        "mechanism_delta",
        "fundamental_limit",
        "product_implication",
    ]
    for k in required_str:
        if not isinstance(p.get(k), str) or not p[k].strip():
            errs.append(f"{path.name}: missing or empty '{k}'")

    if p.get("slug") != path.stem:
        errs.append(f"{path.name}: slug {p.get('slug')!r} != filename stem {path.stem!r}")
    if p.get("lens") not in LENSES:
        errs.append(f"{path.name}: lens {p.get('lens')!r} not in {sorted(LENSES)}")
    if p.get("inspection_scope") not in SCOPES:
        errs.append(f"{path.name}: inspection_scope {p.get('inspection_scope')!r} not in {sorted(SCOPES)}")
    if not re.fullmatch(r"[0-9a-fA-F]{16,64}", str(p.get("source_sha256", ""))):
        errs.append(f"{path.name}: source_sha256 must be 16-64 hex chars")
    if p.get("fundamental_limit") not in LIMITS:
        errs.append(f"{path.name}: fundamental_limit {p.get('fundamental_limit')!r} invalid")
    if p.get("review_status") == "draft_awaiting_meaning_review" and p.get("claims_allowed") is not False:
        errs.append(f"{path.name}: draft packet must have claims_allowed=false")

    vvu = p.get("verified_vs_unverified")
    if not isinstance(vvu, dict) or not str(vvu.get("establishes", "")).strip() or not str(vvu.get("does_not_establish", "")).strip():
        errs.append(f"{path.name}: verified_vs_unverified must have non-empty establishes and does_not_establish")

    for tid in p.get("theme_ids", []):
        if tid not in theme_ids:
            errs.append(f"{path.name}: unknown theme_id {tid!r}")
    if not p.get("trend_slugs"):
        errs.append(f"{path.name}: must link at least 1 trend_slug")
    for ts in p.get("trend_slugs", []):
        if ts not in trend_slugs:
            errs.append(f"{path.name}: unknown trend_slug {ts!r}")
    for bs in p.get("bet_slugs", []):
        if bs not in bet_slugs:
            errs.append(f"{path.name}: unknown bet_slug {bs!r}")
    if not p.get("north_star_ids"):
        errs.append(f"{path.name}: must link at least 1 north_star_id")
    for ns in p.get("north_star_ids", []):
        if ns not in NORTH_STARS:
            errs.append(f"{path.name}: unknown north_star_id {ns!r}")

    prose = " ".join(
        [
            str(p.get("core_claim", "")),
            str(p.get("mechanism_delta", "")),
            str(p.get("product_implication", "")),
            str((vvu or {}).get("establishes", "")),
            str((vvu or {}).get("does_not_establish", "")),
        ]
    )
    for c in BANNED_CLICHES:
        if re.search(rf"\b{re.escape(c)}\b", prose, flags=re.IGNORECASE):
            errs.append(f"{path.name}: banned cliché {c!r}")
    return errs


def render_paper_md(p: dict) -> str:
    vvu = p["verified_vs_unverified"]
    lines = [
        f"# Paper Finding: {p['title']}",
        "",
        f"- **Slug:** `{p['slug']}` | **Year:** `{p.get('year', '')}` | **Lens:** `{p['lens']}` | **Venue / Source:** {p['venue_or_source']}",
        f"- **Fundamental Limit:** `{p['fundamental_limit']}` | **North-Star OS:** {', '.join(f'`{x}`' for x in p['north_star_ids'])}",
        f"- **Pinned Provenance:** `{p['source_ref']}` (`sha256:{p['source_sha256'][:12]}`, `{p['inspection_scope']}`)",
        f"- **Review Gate:** `{p['review_status']}` (`claims_allowed: {str(p['claims_allowed']).lower()}`)",
        "",
        "## 5-Part Finding Kernel",
        f"1. **Core Claim:** {p['core_claim']}",
        f"2. **Mechanism Delta:** {p['mechanism_delta']}",
        f"3. **What It Establishes:** {vvu['establishes']}",
        f"4. **What It Does Not Establish:** {vvu['does_not_establish']}",
        f"5. **Product Implication:** {p['product_implication']}",
        "",
        "## Linked Atlas Nodes",
        f"- **Themes:** {', '.join(f'`{x}`' for x in p.get('theme_ids', []))}",
        f"- **Trends:** {', '.join(f'`{x}`' for x in p.get('trend_slugs', []))}",
        f"- **Collision Bets:** {', '.join(f'`{x}`' for x in p.get('bet_slugs', [])) or 'none'}",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate and render Paper Finding Cards.")
    ap.add_argument("cmd", choices=["validate-all", "render-all"])
    args = ap.parse_args()

    theme_ids, trend_slugs, bet_slugs = _load_refs()
    files = sorted(PAPERS_DIR.glob("*.json"))
    if not files:
        print("paper_gate: no paper finding JSON files found in analysis/papers/", file=sys.stderr)
        return 1

    if args.cmd == "validate-all":
        all_errs: list[str] = []
        for f in files:
            all_errs.extend(validate_paper(f, theme_ids, trend_slugs, bet_slugs))
        if all_errs:
            for e in all_errs:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        print(f"paper_gate: all {len(files)}/{len(files)} paper finding cards valid (0 errors)")
        return 0

    for f in files:
        p = json.loads(f.read_text(encoding="utf-8"))
        f.with_suffix(".md").write_text(render_paper_md(p), encoding="utf-8")
    print(f"rendered {len(files)} Markdown paper finding briefs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
