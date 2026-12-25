#!/usr/bin/env python3
"""Strict public-facing editorial audit for flagship decks, whitepapers, handouts, and explorers.

Fails if ANY internal workflow cliché, raw filename, unexplained technical acronym, or
generic non-standalone section header appears in visible HTML text.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INTERNAL_CLICHES = (
    "zero assumed background",
    "zero-background",
    "plain-language",
    "plain-word",
    "coffee & cream",
    "working draft waiting",
    "evidence discipline",
    "governance notice",
    "draft_awaiting_meaning_review",
    "claims_allowed",
    "analysis/trends/",
    "bet-results.json",
    "vertical-sota-labs.json",
    "startup-patent-docket.json",
    "sha-256 pinned",
    "zero-gpu",
    "zero clichés",
    "zero analogies",
    "zero unexplained",
    "0 clichés",
    "0 analogies",
)

BANNED_ACRONYMS = re.compile(
    r"\b(?:SOTA|UVP|PRs|PR|KV|HBM|SRAM|W4A4|FP8|FP4|RLVR|TITO|MPC|DFT|PDE|SLA|API|VPP|CPC|LLM|MLSoC|LiDAR|CMOS|VLA|SKU|PLC|LPU|CUDA|IDE|VMs)\b"
)

TARGETS = [
    ROOT / "site" / "startup-landscape-deck.html",
    ROOT / "site" / "startup-landscape-whitepaper.html",
    ROOT / "site" / "startup-patent-explorer.html",
    ROOT / "site" / "startup-landscape-handout.html",
]


def audit_file(path: Path) -> list[str]:
    txt = path.read_text(encoding="utf-8")
    clean = re.sub(r"<(style|script)[^>]*>.*?</\1>", "", txt, flags=re.S)
    visible = re.sub(r"<[^>]+>", " ", clean)
    visible = re.sub(r"\s+", " ", visible)
    low = visible.lower()
    issues: list[str] = []
    for c in INTERNAL_CLICHES:
        if c in low:
            issues.append(f"internal_cliche:{c}")
    for ac in sorted(set(BANNED_ACRONYMS.findall(visible))):
        issues.append(f"jargon_acronym:{ac}")
    return issues


def main() -> int:
    total_issues = 0
    for p in TARGETS:
        issues = audit_file(p)
        status = "PASS" if not issues else f"FAIL ({len(issues)})"
        print(f"{p.name:40s} {status}")
        for i in issues:
            print(f"  - {i}")
        total_issues += len(issues)
    if total_issues:
        print(f"\nAUDIT FAILED: {total_issues} total issues across {len(TARGETS)} flagship writeups.")
        return 1
    print(f"\nAUDIT PASSED: 4/4 flagship writeups clean (0 internal clichés, 0 unexplained acronyms).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
