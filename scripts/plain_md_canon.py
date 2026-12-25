#!/usr/bin/env python3
"""Canonical first-principles plain-language normalizer & recursive `.md` auditor.

Keeps every canonical Markdown writeup (`research/deep-surveys/*.md`, `mml/*.md`,
`research/*.md`, `whitepapers/*.md`, `decks/*.md`) free of unanchored acronyms,
internal workflow jargon, and clichés while preserving code blocks, URLs,
file paths, and SHA-256 provenance hashes.

Usage:
    python3 scripts/plain_md_canon.py --clean-sources   # Clean upstream .md sources in place
    python3 scripts/plain_md_canon.py --audit           # Recursive audit across all .md writeups
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Ordered longest-first so compound phrases replace cleanly before single tokens.
PROSE_REPLACEMENTS: list[tuple[str, str]] = [
    (r"\bstate-of-the-art\b", "current best practice"),
    (r"\bState-of-the-Art\b", "Current Best Practice"),
    (r"\bSOTA\b", "current best practice"),
    (r"\bZero-GPU\b", "laptop"),
    (r"\bzero-gpu\b", "laptop"),
    (r"\bKV[- ]caches?\b", "saved conversation memory"),
    (r"\bKV\b", "saved-context"),
    (r"\bHBM\b", "main chip memory"),
    (r"\bSRAM\b", "fast on-chip memory"),
    (r"\bCUDA\b", "chip-level math code"),
    (r"\bW4A4\b", "4-bit weights and activations"),
    (r"\bFP4\b", "4-bit compact numbers"),
    (r"\bFP8\b", "8-bit compact numbers"),
    (r"\bRLVR\b", "pass-fail checked training"),
    (r"\bLLMs\b", "large language models"),
    (r"\bLLM\b", "large language model"),
    (r"\bLiDAR\b", "laser depth sensor"),
    (r"\bPDEs\b", "physical-flow equations"),
    (r"\bPDE\b", "physical-flow equation"),
    (r"\bVLAs\b", "vision-to-action robot controllers"),
    (r"\bVLA\b", "vision-to-action robot controller"),
    (r"\bTITO\b", "exact token-in token-out replay"),
    (r"\bDFT\b", "atomic-scale physics solver"),
    (r"\bMPC\b", "short-horizon step planner"),
    (r"\bAPIs\b", "live tool connections"),
    (r"\bAPI\b", "live tool connection"),
    (r"\bIDEs\b", "code editors"),
    (r"\bIDE\b", "code editor"),
    (r"\bPRs\b", "code changes"),
    (r"\bPR\b", "code change"),
    (r"\bcommoditization\b", "becoming cheap to copy"),
    (r"\bcommoditizing\b", "making cheap to copy"),
    (r"\bcommoditizes\b", "makes cheap to copy"),
    (r"\bcommoditize\b", "make cheap to copy"),
    (r"\bcommodities\b", "easy-to-copy tools"),
    (r"\bmoats\b", "lasting barriers"),
    (r"\bmoat\b", "lasting barrier"),
    (r"\bwrappers\b", "thin chat apps"),
    (r"\bwrapper\b", "thin chat app"),
    (r"\brevolutionary\b", "major"),
    (r"\bparadigm shift\b", "structural shift"),
    (r"\bholistic\b", "end-to-end"),
    (r"\bsynergy\b", "combined effect"),
    (r"\bgame-changer\b", "turning point"),
    (r"\bseamless\b", "smooth"),
    (r"\bunlocks\b", "enables"),
]

AUDIT_RE = re.compile(
    r"\b(SOTA|LLM|LLMs|RLVR|HBM|SRAM|CUDA|FP4|FP8|W4A4|KV|LiDAR|PDE|PDEs|VLA|VLAs|"
    r"TITO|DFT|MPC|API|APIs|IDE|IDEs|PR|PRs|Zero-GPU|"
    r"commoditiz\w*|moat|moats|wrapper|wrappers|revolutionary|paradigm shift|"
    r"state-of-the-art|holistic|synergy|game-changer|unlocks|seamless)\b"
)

# Split markdown lines/segments so we never mutate fenced code blocks, inline code,
# markdown URLs `(https://...)` / `(path/to/file)`, or SHA-256 hex strings.
_PROTECT_RE = re.compile(
    r"(```.*?```|`[^`\n]+`|\]\([^)\n]+\)|https?://\S+|\b[0-9a-f]{64}\b)",
    re.S,
)


def clean_prose(text: str) -> str:
    """Replace unanchored acronyms/clichés in plain prose while preserving code & URLs."""
    if not text:
        return text
    parts = _PROTECT_RE.split(text)
    out: list[str] = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            out.append(part)
            continue
        cleaned = part
        for pat, repl in PROSE_REPLACEMENTS:
            cleaned = re.sub(pat, repl, cleaned)
        out.append(cleaned)
    return "".join(out)


def audit_markdown(path: Path) -> list[str]:
    """Return unique banned acronym/cliché hits found in prose (outside code/URLs)."""
    txt = path.read_text(encoding="utf-8", errors="ignore")
    parts = _PROTECT_RE.split(txt)
    prose = " ".join(p for i, p in enumerate(parts) if i % 2 == 0)
    return sorted(set(AUDIT_RE.findall(prose)))


def main() -> int:
    parser = argparse.ArgumentParser(description="Plain-language Markdown canonicalizer & recursive auditor.")
    parser.add_argument("--clean-sources", action="store_true", help="Clean upstream .md writeups in place.")
    parser.add_argument("--audit", action="store_true", help="Audit all canonical .md writeups.")
    args = parser.parse_args()

    source_dirs = ["research/deep-surveys", "mml", "research"]
    all_dirs = ["research/deep-surveys", "mml", "research", "whitepapers", "decks"]

    if args.clean_sources:
        changed = 0
        for d in source_dirs:
            p = ROOT / d
            if not p.exists():
                continue
            for f in sorted(p.glob("*.md")):
                if f.name in ("INDEX.md", "README.md"):
                    continue
                orig = f.read_text(encoding="utf-8")
                updated = clean_prose(orig)
                if updated != orig:
                    f.write_text(updated, encoding="utf-8")
                    changed += 1
                    print(f"cleaned: {f.relative_to(ROOT)}")
        print(f"plain_md_canon: cleaned {changed} upstream .md files")

    if args.audit or not args.clean_sources:
        total_files = 0
        dirty_files = 0
        for d in all_dirs:
            p = ROOT / d
            if not p.exists():
                continue
            for f in sorted(p.glob("*.md")):
                if f.name in ("INDEX.md", "README.md"):
                    continue
                total_files += 1
                hits = audit_markdown(f)
                if hits:
                    dirty_files += 1
                    print(f"FAIL {f.relative_to(ROOT)}: {hits}")
        if dirty_files:
            print(f"AUDIT FAILED: {dirty_files}/{total_files} .md files still have unanchored jargon/clichés")
            return 1
        print(f"AUDIT PASSED: {total_files}/{total_files} canonical .md writeups clean (0 unanchored acronyms, 0 clichés)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
