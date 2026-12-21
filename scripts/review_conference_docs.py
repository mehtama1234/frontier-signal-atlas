#!/usr/bin/env python3
"""Standalone per-document editorial reviewer for all 42 conference whitepapers & slide decks.

Scores every individual document on:
- Unexplained technical terms (must be 0)
- Average prose sentence length (must be <= 24.0 words)
- Maximum prose sentence length (must be <= 35 words)
- Banned marketing cliches (must be 0)
- Stealth analogies (must be 0)
- Vague circular phrases (must be 0)
- Provenance gate (`claims_allowed: false` preserved)

Writes a full per-document audit report to `docs/CONFERENCE_EDITORIAL_AUDIT.md`.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_conference_kit import (  # noqa: E402
    find_analogies,
    find_cliches,
    find_unexplained_terms,
    find_vague_phrases,
    measure_prose_readability,
)


def audit_all_conference_docs() -> tuple[list[dict], bool]:
    docs = sorted(
        list((ROOT / "docs" / "whitepapers").glob("*.md"))
        + list((ROOT / "docs" / "decks").glob("*.md"))
    )
    docs = [d for d in docs if d.name != "INDEX.md"]

    rows: list[dict] = []
    all_ok = True
    for path in docs:
        text = path.read_text(encoding="utf-8")
        cliches = find_cliches(text)
        analogies = find_analogies(text)
        vague = find_vague_phrases(text)
        unexplained = find_unexplained_terms(text)
        avg_w, max_w, *_ = measure_prose_readability(text)
        claims_gated = "claims_allowed: false" in text

        passed = (
            len(cliches) == 0
            and len(analogies) == 0
            and len(vague) == 0
            and len(unexplained) == 0
            and avg_w <= 24.0
            and max_w <= 35
            and claims_gated
        )
        if not passed:
            all_ok = False
        rows.append(
            {
                "path": str(path.relative_to(ROOT)),
                "unexplained_terms": len(unexplained),
                "avg_sent_words": avg_w,
                "max_sent_words": max_w,
                "cliches": len(cliches),
                "analogies": len(analogies),
                "vague_phrases": len(vague),
                "claims_gated": claims_gated,
                "status": "PASS" if passed else "FAIL",
            }
        )
    return rows, all_ok


def render_audit_markdown(rows: list[dict], all_ok: bool) -> str:
    passed_count = sum(1 for r in rows if r["status"] == "PASS")
    worst_avg = max((r["avg_sent_words"] for r in rows), default=0.0)
    worst_max = max((r["max_sent_words"] for r in rows), default=0)
    total_unexplained = sum(r["unexplained_terms"] for r in rows)

    lines = [
        "# Conference Editorial Audit Report (Per-Document Review)",
        "",
        f"> **Overall Status:** `{'PASS' if all_ok else 'FAIL'}` ({passed_count}/{len(rows)} documents passed all gates)",
        "> **Review Gate:** `claims_allowed: false` | Automated zero-background, zero-analogy, readability audit",
        f"> **Summary Metrics:** Unexplained Terms = `{total_unexplained}` | Worst Avg Sentence = `{worst_avg}w` (gate `<= 24.0w`) | Worst Max Sentence = `{worst_max}w` (gate `<= 35w`)",
        "",
        "| Document | Unexplained Terms | Avg Sent (w) | Max Sent (w) | Clichés | Analogies | Vague | `claims_allowed: false` | Status |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |",
    ]
    for r in rows:
        lines.append(
            f"| `{r['path']}` | {r['unexplained_terms']} | {r['avg_sent_words']} | {r['max_sent_words']} | "
            f"{r['cliches']} | {r['analogies']} | {r['vague_phrases']} | {'Yes' if r['claims_gated'] else 'No'} | **{r['status']}** |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    rows, all_ok = audit_all_conference_docs()
    out_path = ROOT / "docs" / "CONFERENCE_EDITORIAL_AUDIT.md"
    out_path.write_text(render_audit_markdown(rows, all_ok), encoding="utf-8")
    passed_count = sum(1 for r in rows if r["status"] == "PASS")
    print(f"Editorial audit complete: {passed_count}/{len(rows)} documents PASSED -> {out_path}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
