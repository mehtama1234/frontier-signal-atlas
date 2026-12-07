#!/usr/bin/env python3
"""Validate data/paper-findings.json, render research/paper-findings/INDEX.md, and sync Studio frontend JSON."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "paper-findings.json"
INDEX_MD = ROOT / "research" / "paper-findings" / "INDEX.md"
FRONTEND_DATA = ROOT / "platform" / "frontend" / "src" / "data" / "paper-findings.json"

VALID_LIMITS = {
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
}
VALID_OWNERS = {"AgentOS", "FabricOS", "AtlasOS"}
REQUIRED_FIELDS = [
    "id",
    "title",
    "authors_year",
    "source_ref",
    "theme",
    "subtheme",
    "fundamental_limit",
    "north_star_owner",
    "what_changed",
    "key_mechanism",
    "disproof_boundary",
    "linked_repo",
    "linked_lab",
    "studio_route",
]


def main() -> int:
    payload = json.loads(SRC.read_text(encoding="utf-8"))
    papers = payload.get("papers", [])
    if not isinstance(papers, list) or len(papers) < 10:
        print("ERROR: data/paper-findings.json must contain at least 10 papers", file=sys.stderr)
        return 1

    errors: list[str] = []
    seen_ids: set[str] = set()
    for i, p in enumerate(papers):
        pid = str(p.get("id", f"index:{i}"))
        if pid in seen_ids:
            errors.append(f"duplicate id: {pid}")
        seen_ids.add(pid)
        for f in REQUIRED_FIELDS:
            if not str(p.get(f, "")).strip():
                errors.append(f"{pid}: missing required field '{f}'")
        if p.get("fundamental_limit") not in VALID_LIMITS:
            errors.append(f"{pid}: invalid fundamental_limit '{p.get('fundamental_limit')}'")
        if p.get("north_star_owner") not in VALID_OWNERS:
            errors.append(f"{pid}: invalid north_star_owner '{p.get('north_star_owner')}'")
        if p.get("review_status") != "draft_awaiting_meaning_review":
            errors.append(f"{pid}: review_status must remain 'draft_awaiting_meaning_review'")
        if p.get("claims_allowed") is not False:
            errors.append(f"{pid}: claims_allowed must remain false")

    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    # Render Markdown index
    owner_counts = Counter(p["north_star_owner"] for p in papers)
    lines = [
        "# Paper Findings & North Star Impact Index",
        "",
        "> **Review Gate**: All records remain `review_status: draft_awaiting_meaning_review` (`claims_allowed: false`) until authorized human Meaning Review.",
        "",
        f"**Total papers indexed**: `{len(papers)}` — "
        + " · ".join(f"**{k}**: `{owner_counts[k]}`" for k in ["AgentOS", "FabricOS", "AtlasOS"]),
        "",
        "| Paper | North Star | Fundamental Limit | Theme / Subtheme | Source Ref | Linked Lab |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for p in papers:
        lines.append(
            f"| **{p['title']}** ({p['authors_year']}) | `{p['north_star_owner']}` | `{p['fundamental_limit']}` | "
            f"{p['theme']} — {p['subtheme']} | `{p['source_ref']}` | `{p['linked_repo']}/{p['linked_lab']}` |"
        )
    lines.append("")
    INDEX_MD.parent.mkdir(parents=True, exist_ok=True)
    INDEX_MD.write_text("\n".join(lines), encoding="utf-8")

    # Sync validated JSON into Studio frontend data folder
    FRONTEND_DATA.parent.mkdir(parents=True, exist_ok=True)
    FRONTEND_DATA.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(
        f"validate_paper_findings: {len(papers)} papers valid "
        f"(AgentOS={owner_counts['AgentOS']}, FabricOS={owner_counts['FabricOS']}, AtlasOS={owner_counts['AtlasOS']}); "
        f"rendered {INDEX_MD.relative_to(ROOT)} & synced {FRONTEND_DATA.relative_to(ROOT)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
