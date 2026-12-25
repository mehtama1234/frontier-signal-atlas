#!/usr/bin/env python3
"""Recursive plain-language and provenance auditor for Frontier Signal Atlas Markdown files.

Audits every `.md` file (excluding `INDEX.md`) across:
  - docs/stage/*.md
  - docs/whitepapers/*.md
  - docs/decks/*.md
  - whitepapers/*.md
  - decks/*.md
  - docs/MASTER_COURSE_CURRICULUM.md

Checks (after stripping YAML frontmatter, HTML comments, `> ...` quote lines,
`*Visual ...*` lines, `SHA-256` / `Evidence Pin` lines, and backticked `` `code` ``):
  1. Zero banned clichés
  2. Zero analogies / metaphors
  3. Zero vague circular result words
  4. Zero unexplained ML/CS jargon
  5. Preserves `claims_allowed: false` (checked on raw file text)
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
from dataclasses import dataclass

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

TARGETS: tuple[tuple[str, pathlib.Path, bool], ...] = (
    ("docs/stage", REPO_ROOT / "docs" / "stage", True),
    ("docs/whitepapers", REPO_ROOT / "docs" / "whitepapers", True),
    ("docs/decks", REPO_ROOT / "docs" / "decks", True),
    ("whitepapers", REPO_ROOT / "whitepapers", True),
    ("decks", REPO_ROOT / "decks", True),
    ("docs/MASTER_COURSE_CURRICULUM.md", REPO_ROOT / "docs" / "MASTER_COURSE_CURRICULUM.md", False),
)

BANNED_CLICHES: tuple[str, ...] = (
    "revolutionary",
    "paradigm shift",
    "state-of-the-art",
    "holistic",
    "unlocks",
    "seamless",
    "game-changer",
    "synergy",
    "cutting-edge",
    "transformative",
    "next-gen",
    "best-in-class",
    "world-class",
    "supercharge",
    "leverage",
)

BANNED_ANALOGIES: tuple[str, ...] = (
    "like a",
    "imagine a",
    "picture a",
    "chef",
    "kitchen",
    "pantry",
    "vase",
    "lighthouse",
    "blueprint",
)

BANNED_VAGUE: tuple[str, ...] = (
    "more robust",
    "more efficient",
    "works better",
    "better performance",
    "higher accuracy",
    "more scalable",
)

BANNED_JARGON: tuple[str, ...] = (
    "backpropagation",
    "gradient descent",
    "transformer",
    "attention head",
    "quantization",
    "kv-cache",
    "softmax",
    "autoregressive",
    "latent space",
    "embedding",
    "token",
    "hallucination",
    "hyperparameter",
    "overfitting",
    "stochastic",
    "heuristic",
    "manifold",
    "eigenvalue",
    "tensor",
    "kernel",
    "inference engine",
    "distillation",
    "fine-tuning",
    "rlhf",
    "lora",
    "moe",
    "rag",
    "gqa",
    "rope",
    "flashattention",
    "speculative decoding",
    "mechanistic",
)


def _compile_word_list(terms: tuple[str, ...]) -> re.Pattern[str]:
    ordered = sorted(terms, key=len, reverse=True)
    pattern = r"(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(t) for t in ordered) + r")(?![A-Za-z0-9_])"
    return re.compile(pattern, flags=re.IGNORECASE)


CLICHE_RE = _compile_word_list(BANNED_CLICHES)
ANALOGY_RE = _compile_word_list(BANNED_ANALOGIES)
VAGUE_RE = _compile_word_list(BANNED_VAGUE)
JARGON_RE = _compile_word_list(BANNED_JARGON)

FRONTMATTER_RE = re.compile(r"\A---\r?\n.*?\r?\n---\r?\n?", flags=re.DOTALL)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", flags=re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
VISUAL_LINE_RE = re.compile(r"^\*Visual\b.*\*$", flags=re.IGNORECASE)
EVIDENCE_LINE_RE = re.compile(r"(?:SHA-256|Evidence Pin)", flags=re.IGNORECASE)


def strip_non_prose(text: str) -> str:
    """Remove frontmatter, HTML comments, quote/visual/evidence lines, and inline code."""
    cleaned = FRONTMATTER_RE.sub("", text)
    cleaned = HTML_COMMENT_RE.sub("", cleaned)

    kept_lines: list[str] = []
    for line in cleaned.splitlines():
        stripped = line.strip()
        if stripped.startswith(">"):
            continue
        if VISUAL_LINE_RE.match(stripped):
            continue
        if EVIDENCE_LINE_RE.search(line):
            continue
        kept_lines.append(INLINE_CODE_RE.sub(" ", line))
    return "\n".join(kept_lines)


def _unique_matches(rx: re.Pattern[str], text: str) -> list[str]:
    seen: list[str] = []
    for m in rx.finditer(text):
        tok = m.group(0).lower()
        if tok not in seen:
            seen.append(tok)
    return seen


@dataclass
class FileAuditResult:
    group: str
    path: pathlib.Path
    cliches: list[str]
    analogies: list[str]
    vague: list[str]
    jargon: list[str]
    claims_gated: bool

    @property
    def passed(self) -> bool:
        return (
            not self.cliches
            and not self.analogies
            and not self.vague
            and not self.jargon
            and self.claims_gated
        )


def audit_file(group: str, path: pathlib.Path) -> FileAuditResult:
    raw = path.read_text(encoding="utf-8")
    claims_gated = "claims_allowed: false" in raw
    prose = strip_non_prose(raw)
    return FileAuditResult(
        group=group,
        path=path,
        cliches=_unique_matches(CLICHE_RE, prose),
        analogies=_unique_matches(ANALOGY_RE, prose),
        vague=_unique_matches(VAGUE_RE, prose),
        jargon=_unique_matches(JARGON_RE, prose),
        claims_gated=claims_gated,
    )


def collect_files() -> list[tuple[str, list[pathlib.Path]]]:
    collected: list[tuple[str, list[pathlib.Path]]] = []
    for label, target, is_dir in TARGETS:
        if is_dir:
            if target.is_dir():
                files = sorted(p for p in target.glob("*.md") if p.name != "INDEX.md")
            else:
                files = []
        else:
            files = [target] if target.is_file() else []
        collected.append((label, files))
    return collected


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit canonical Markdown files across docs/stage, docs/whitepapers, docs/decks, whitepapers, decks, and MASTER_COURSE_CURRICULUM.md."
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit 1 if any audited file fails any check, printing exact filenames and hits.",
    )
    args = parser.parse_args()

    groups = collect_files()
    all_results: list[FileAuditResult] = []
    failures: list[FileAuditResult] = []

    print(
        f"{'Directory / File':<34} | {'Files':>5} | {'Pass':>5} | {'Fail':>5} | "
        f"{'Cliche':>6} | {'Analog':>6} | {'Vague':>5} | {'Jargon':>6} | {'Gate':>4}"
    )
    print("-" * 103)

    for label, files in groups:
        group_results = [audit_file(label, p) for p in files]
        all_results.extend(group_results)
        passed = sum(1 for r in group_results if r.passed)
        failed = len(group_results) - passed
        cliche_n = sum(1 for r in group_results if r.cliches)
        analog_n = sum(1 for r in group_results if r.analogies)
        vague_n = sum(1 for r in group_results if r.vague)
        jargon_n = sum(1 for r in group_results if r.jargon)
        gate_fail_n = sum(1 for r in group_results if not r.claims_gated)
        failures.extend(r for r in group_results if not r.passed)

        print(
            f"{label:<34} | {len(group_results):>5} | {passed:>5} | {failed:>5} | "
            f"{cliche_n:>6} | {analog_n:>6} | {vague_n:>5} | {jargon_n:>6} | {gate_fail_n:>4}"
        )

    total_files = len(all_results)
    total_pass = sum(1 for r in all_results if r.passed)
    total_fail = total_files - total_pass
    print("-" * 103)
    print(
        f"{'TOTAL':<34} | {total_files:>5} | {total_pass:>5} | {total_fail:>5} | "
        f"{sum(1 for r in all_results if r.cliches):>6} | "
        f"{sum(1 for r in all_results if r.analogies):>6} | "
        f"{sum(1 for r in all_results if r.vague):>5} | "
        f"{sum(1 for r in all_results if r.jargon):>6} | "
        f"{sum(1 for r in all_results if not r.claims_gated):>4}"
    )

    if failures:
        print("\nFailing files:")
        for r in failures:
            rel = r.path.relative_to(REPO_ROOT)
            parts: list[str] = []
            if r.cliches:
                parts.append(f"cliches={r.cliches}")
            if r.analogies:
                parts.append(f"analogies={r.analogies}")
            if r.vague:
                parts.append(f"vague={r.vague}")
            if r.jargon:
                parts.append(f"jargon={r.jargon}")
            if not r.claims_gated:
                parts.append("missing claims_allowed: false")
            print(f"  - {rel}: " + "; ".join(parts))

    if args.strict and failures:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
