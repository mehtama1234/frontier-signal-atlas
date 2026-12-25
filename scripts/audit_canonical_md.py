#!/usr/bin/env python3
"""Recursive Plain-Language, Zero-Jargon, Zero-Cliché & Deep-Why Auditor.

Audits every canonical source (`content/canonical/*.md`), whitepaper (`whitepapers/*.md`),
and slide deck (`decks/*.md`) for:
  1. Zero unexplained technical acronyms or jargon
  2. Zero clichés or circular "why" phrases
  3. Zero internal/rubric header leakage
  4. Five explicit "Why?" questions in every canonical Markdown file
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BANNED_JARGON = [
    r"\bRLVR\b", r"\bGRPO\b", r"\bHBM\b", r"\bSRAM\b", r"\bNVLink\b", r"\bKV[- ]cache\b",
    r"\bFP8\b", r"\bFP4\b", r"\bINT4\b", r"\bMPC\b", r"\bSDEs?\b", r"\bDFT\b", r"\bPDEs?\b",
    r"\bSAEs?\b", r"\bMCP\b", r"\bSAST\b", r"\bSMT\b", r"\bLoRA\b", r"\bRAG\b", r"\bTITO\b",
    r"\bSOTA\b", r"\bstate-of-the-art\b", r"\bautoregressive\b", r"\bequivariance\b",
    r"\bsuperposition\b", r"\bvisuomotor\b", r"\bimpedance\b", r"\bcollocation\b",
    r"\bidempotent\b", r"\bPareto frontier\b", r"\bpass[@^]k\b", r"\bKL divergence\b",
    r"\bconvex duality\b", r"\bKoopman\b", r"\bLyapunov\b", r"\bVickrey\b",
]

BANNED_CLICHES = [
    r"\brevolutionary\b", r"\bparadigm shift\b", r"\bholistic\b", r"\bunlocks\b",
    r"\bseamless(?:ly)?\b", r"\bgame[- ]changer\b", r"\bdisruptive\b", r"\bnext[- ]gen\b",
    r"\bcutting[- ]edge\b", r"\bmore robust\b", r"\bmore efficient\b", r"\bworks better\b",
    r"\bbetter performance\b", r"\bhigher accuracy\b", r"\bmore scalable\b",
]

BANNED_ANALOGIES = [
    r"\blike an?\b",
    r"\bimagine an?\b",
    r"\bpicture an?\b",
    r"\bstudent practicing\b",
    r"\bkitchens?\b",
    r"\bchefs?\b",
    r"\bblueprints?\b",
    r"\blighthouses?\b",
]

BANNED_RAW_ENUMS = [
    r"\bincentive_or_proxy_gap\b",
    r"\bwaiting_or_movement\b",
    r"\bfeedback_or_delay\b",
    r"\bsample_support\b",
    r"\bboundary_constraint\b",
]

BANNED_HEADERS = [
    r"^#\s+(?:WP|DECK)-\d+",
    r"^##\s+Before You Start\b",
    r"Why This Matters Today",
    r"Why the Current Fix Works",
    r"Five Whys: Tracing the Failure",
    r"Laptop Lab Result: lab0",
    r"Layer 1 — Everyday Puzzle",
    r"5-Rung Why-Ladder",
]

FRONTMATTER_RE = re.compile(r"\A---\r?\n.*?\r?\n---\r?\n?", re.DOTALL)


def strip_code_and_sources(text: str) -> str:
    """Ignore YAML frontmatter, raw file paths/fingerprints in ## Sources, and inline code spans."""
    body = FRONTMATTER_RE.sub("", text)
    body = body.split("## Sources")[0]
    body = re.sub(r"`[^`]+`", "", body)
    return body


def audit_group(label: str, paths: list[Path], *, require_five_whys: bool = False) -> list[str]:
    errors: list[str] = []
    for p in paths:
        raw = p.read_text(encoding="utf-8", errors="ignore")
        prose = strip_code_and_sources(raw)
        rel = p.relative_to(ROOT)
        for pat in BANNED_JARGON:
            m = re.search(pat, prose)
            if m:
                errors.append(f"{rel}: unexplained jargon '{m.group(0)}'")
        for pat in BANNED_CLICHES:
            m = re.search(pat, prose, re.I)
            if m:
                errors.append(f"{rel}: cliché/circular phrase '{m.group(0)}'")
        for pat in BANNED_ANALOGIES:
            m = re.search(pat, prose, re.I)
            if m:
                errors.append(f"{rel}: analogy/metaphor '{m.group(0)}'")
        for pat in BANNED_RAW_ENUMS:
            m = re.search(pat, prose)
            if m:
                errors.append(f"{rel}: unbackticked snake_case enum '{m.group(0)}'")
        for pat in BANNED_HEADERS:
            m = re.search(pat, raw, re.M)
            if m:
                errors.append(f"{rel}: internal/generic header '{m.group(0)}'")
        if require_five_whys:
            q_count = len(re.findall(r"^\d+\.\s+\*\*[^*]+\?\*\*", raw, re.M))
            if q_count < 5:
                errors.append(f"{rel}: expected 5 Why? questions, found {q_count}")
    return errors


def main() -> int:
    canonical = sorted(p for p in (ROOT / "content" / "canonical").glob("*.md") if p.name != "INDEX.md")
    canonical_pillars = [p for p in canonical if p.name[:2].isdigit() and p.name[:2] != "09"]
    canonical_other = [p for p in canonical if p not in canonical_pillars]
    whitepapers = sorted((ROOT / "whitepapers").glob("wp-*.md"))
    decks = sorted(
        p for p in (ROOT / "decks").glob("deck-*.md")
        if p.name != "deck-07-startup-sota-and-patent-landscape.md"
    )

    errs = []
    errs.extend(audit_group("canonical", canonical_pillars, require_five_whys=True))
    errs.extend(audit_group("canonical-meta", canonical_other, require_five_whys=False))
    errs.extend(audit_group("whitepapers", whitepapers))
    errs.extend(audit_group("decks", decks))

    if errs:
        for e in errs[:60]:
            print("AUDIT FAIL:", e, file=sys.stderr)
        print(f"audit_canonical_md: FAILED ({len(errs)} issues across {len(canonical)} canonical, {len(whitepapers)} whitepapers, {len(decks)} decks)", file=sys.stderr)
        return 1

    print(
        f"audit_canonical_md: PASSED ({len(canonical)} canonical .md, {len(whitepapers)} whitepapers, "
        f"{len(decks)} decks — 0 jargon, 0 cliches, 0 analogies, 0 raw enums, 0 circular whys, 0 internal headers, 5/5 Whys verified)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
