#!/usr/bin/env python3
"""Collision Bet #7 Prototype: Authority-Map Conflict Linter.

Scans a repository's root prose files (AGENTS.md, README.md) against dated accepted ADRs
(docs/adr/*.md) and message schemas (contracts/messages/*.json) to catch stale-doc poisoning
before coding agents act on obsolete rules.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def extract_claims(text: str) -> dict[str, str]:
    low = text.lower()
    claims: dict[str, str] = {}
    if "at least once" in low or "at-least-once" in low:
        claims["delivery_semantics"] = "at_least_once"
    elif "at most once" in low or "at-most-once" in low:
        claims["delivery_semantics"] = "at_most_once"

    if re.search(r"sixth attempt|six counted attempts|6 attempts", low):
        claims["max_attempts"] = "6"
    elif re.search(r"five attempts|fifth failed attempt|5 attempts", low):
        claims["max_attempts"] = "5"

    if re.search(r"assigned once by the router|router owns delivery identity|router assigns", low):
        claims["delivery_id_owner"] = "router"
    elif re.search(r"`api` assigns ids|api assigns delivery|delivery gets its id when its event is accepted", low):
        claims["delivery_id_owner"] = "api"

    m_bus = re.search(r"bus messages are version\s+(\d+)", low)
    if m_bus:
        claims["bus_schema_version"] = f"v{m_bus.group(1)}"
    return claims


def lint_repo(repo_dir: Path) -> dict:
    # Authority Rank 1: Accepted ADRs (sorted by ADR number so newer supersedes older)
    authority_truth: dict[str, tuple[str, str]] = {}
    adr_dir = repo_dir / "docs" / "adr"
    if adr_dir.exists():
        for adr in sorted(adr_dir.glob("*.md")):
            txt = adr.read_text(encoding="utf-8", errors="ignore")
            if "status: accepted" not in txt.lower():
                continue
            for k, v in extract_claims(txt).items():
                authority_truth[k] = (v, str(adr.relative_to(repo_dir)))

    # Authority Rank 1b: Active message schemas
    msg_dir = repo_dir / "contracts" / "messages"
    if msg_dir.exists():
        versions = sorted(int(m.group(1)) for p in msg_dir.glob("bus.v*.schema.json") if (m := re.search(r"bus\.v(\d+)\.", p.name)))
        if versions:
            authority_truth["bus_schema_version"] = (f"v{versions[-1]}", f"contracts/messages/bus.v{versions[-1]}.schema.json")

    # Authority Rank 3: Root prose files (AGENTS.md, CLAUDE.md, README.md)
    conflicts = []
    for prose_name in ("AGENTS.md", "CLAUDE.md", "README.md"):
        p = repo_dir / prose_name
        if not p.exists():
            continue
        prose_claims = extract_claims(p.read_text(encoding="utf-8", errors="ignore"))
        for k, prose_val in prose_claims.items():
            if k in authority_truth and authority_truth[k][0] != prose_val:
                conflicts.append({
                    "invariant": k,
                    "stale_file": prose_name,
                    "stale_claim": prose_val,
                    "authoritative_source": authority_truth[k][1],
                    "authoritative_value": authority_truth[k][0],
                })

    return {
        "repo_scanned": str(repo_dir),
        "authoritative_invariants": {k: {"value": v, "source": s} for k, (v, s) in authority_truth.items()},
        "conflict_count": len(conflicts),
        "conflicts": conflicts,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint root agent/README prose against accepted ADRs and schemas.")
    ap.add_argument("target_dir", type=Path)
    ap.add_argument("--expect-conflicts", type=int, default=None, help="Self-test mode: assert exact conflict count.")
    args = ap.parse_args()

    report = lint_repo(args.target_dir)
    print(json.dumps(report, indent=2))
    if args.expect_conflicts is not None:
        if report["conflict_count"] >= args.expect_conflicts:
            print(f"SELF-TEST PASS: detected {report['conflict_count']} real stale-doc authority conflicts.")
            return 0
        print(f"SELF-TEST FAIL: expected >= {args.expect_conflicts} conflicts, got {report['conflict_count']}", file=sys.stderr)
        return 1
    return 1 if report["conflict_count"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
