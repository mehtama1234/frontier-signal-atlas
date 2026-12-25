#!/usr/bin/env python3
"""Strict public-facing editorial audit across ALL 24 flagship decks, pitch decks, whitepapers,
handouts, and explorers in frontier-signal-atlas.

Fails if ANY internal workflow cliché, raw repo filename, or unexplained technical acronym
appears in visible public HTML prose.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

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


def get_targets() -> list[Path]:
    targets = [
        SITE / "startup-landscape-deck.html",
        SITE / "startup-landscape-whitepaper.html",
        SITE / "startup-patent-explorer.html",
        SITE / "startup-landscape-handout.html",
    ]
    targets.extend(sorted((SITE / "whitepapers").glob("wp-*.html")))
    targets.extend(sorted((SITE / "decks").glob("deck-*.html")))
    return [p for p in targets if p.is_file()]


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
    targets = get_targets()
    total_issues = 0
    for p in targets:
        issues = audit_file(p)
        status = "PASS" if not issues else f"FAIL ({len(issues)})"
        rel = str(p.relative_to(SITE))
        print(f"{rel:62s} {status}")
        for i in issues:
            print(f"  - {i}")
        total_issues += len(issues)
    if total_issues:
        print(f"\nAUDIT FAILED: {total_issues} total issues across {len(targets)} public writeups.")
        return 1
    print(f"\nAUDIT PASSED: {len(targets)}/{len(targets)} public decks, pitch decks, whitepapers & guides clean (0 clichés, 0 acronyms).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
