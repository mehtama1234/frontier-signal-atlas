#!/usr/bin/env python3
"""Exhaustive, zero-mercy Everyday-Words & Zero-Internal-Numbers Auditor and Cleaner.

Targets ALL 60+ heavy engineering/academic/corporate jargon words AND all internal repo
inventory counts across:
  - content/canonical/*.md
  - docs/stage/*.md
  - whitepapers/*.md, decks/*.md, whitepaper/*.md, slides/*.md
  - site/**/*.html (visible text nodes only; preserves <style>, <script>, tags, URLs)

Preserves YAML frontmatter, fenced code blocks, inline `code`, URLs, and Review Gate lines.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Case-insensitive whole-word replacements from heavy jargon/corporate words -> simple everyday English
EVERYDAY_REPLACEMENTS: list[tuple[str, str]] = [
    # Multi-word phrases first
    (r"\bfail[- ]closed\b", "stop-on-error"),
    (r"\bblast[- ]radius\b", "worst-case damage"),
    (r"\bend[- ]to[- ]end\b", "start to finish"),
    (r"\bwhite[- ]?space\b", "open market"),
    (r"\bcanary rollback\b", "small-test undo"),
    (r"\bcanary rollouts?\b", "small live tests"),
    (r"\bcanary drift\b", "live test drift"),
    (r"\bcanary\b", "small live test"),
    (r"\bpreflight\b", "pre-launch"),
    # Heavy engineering & corporate jargon
    (r"\benterprises\b", "large companies"),
    (r"\benterprise\b", "company"),
    (r"\bbottlenecks\b", "choke points"),
    (r"\bbottleneck\b", "slowest step"),
    (r"\bdeterministically\b", "repeatably"),
    (r"\bdeterministic\b", "exact, repeatable"),
    (r"\balignment\b", "staying true to human goals"),
    (r"\bcalibration\b", "accuracy check"),
    (r"\btelemetry\b", "live readings"),
    (r"\bledgers\b", "signed record books"),
    (r"\bledger\b", "signed record book"),
    (r"\barchitectures\b", "system designs"),
    (r"\barchitecture\b", "system design"),
    (r"\blatency\b", "wait time"),
    (r"\bprovenance\b", "exact source record"),
    (r"\bharnesses\b", "test setups"),
    (r"\bharness\b", "test setup"),
    (r"\bbandwidth\b", "wire speed"),
    (r"\bgovernance\b", "safety oversight"),
    (r"\binference\b", "live answering"),
    (r"\bcommoditizing\b", "turning into cheap look-alikes"),
    (r"\bcommoditize\b", "turn into cheap look-alikes"),
    (r"\boptimization\b", "tuning"),
    (r"\boptimizing\b", "tuning"),
    (r"\boptimize\b", "tune"),
    (r"\bsandboxes\b", "locked test rooms"),
    (r"\bsandbox\b", "locked test room"),
    (r"\bthroughput\b", "output speed"),
    (r"\broofline\b", "chip speed ceiling"),
    (r"\bflywheels\b", "self-feeding loops"),
    (r"\bflywheel\b", "self-feeding loop"),
    (r"\binvariants\b", "unchanging physical rules"),
    (r"\binvariant\b", "unchanging physical rule"),
    (r"\btrajectories\b", "motion paths"),
    (r"\btrajectory\b", "motion path"),
    (r"\bparameters\b", "stored numbers"),
    (r"\bparameter\b", "setting"),
    (r"\binterpretability\b", "seeing inside the model"),
    (r"\bfalsifiable\b", "testable"),
    (r"\bquorum\b", "majority vote"),
    (r"\bprobabilistic\b", "guess-based"),
    (r"\bconfounders\b", "hidden outside causes"),
    (r"\bconfounder\b", "hidden outside cause"),
    (r"\barbitrage\b", "price-gap trading"),
    (r"\bsynthesizable\b", "possible to make in a real lab"),
    (r"\bheuristics\b", "rules of thumb"),
    (r"\bheuristic\b", "rule of thumb"),
    (r"\btaxonomy\b", "category map"),
    (r"\bsubstrate\b", "underlying layer"),
    (r"\borthogonal\b", "independent"),
    (r"\bmanifold\b", "curved shape"),
    (r"\bsurrogates\b", "fast stand-in models"),
    (r"\bsurrogate\b", "fast stand-in model"),
    (r"\bcovariate\b", "input-mix"),
    (r"\bactuators\b", "motors"),
    (r"\bactuator\b", "motor"),
    (r"\bstakeholders\b", "decision makers"),
    (r"\bstakeholder\b", "decision maker"),
    (r"\becosystem\b", "market"),
    (r"\bscalability\b", "ability to grow"),
    (r"\brobustness\b", "reliability under stress"),
    (r"\brobust\b", "reliable under stress"),
    (r"\balgorithms\b", "step-by-step rules"),
    (r"\balgorithm\b", "step-by-step rule"),
    (r"\bempirical\b", "measured"),
    (r"\bcounterfactual\b", "what-if"),
    (r"\bepistemic\b", "missing-fact"),
    (r"\bmechanistic\b", "step-by-step"),
    (r"\bvericoding\b", "test-checked coding"),
    (r"\blint\b", "automated check"),
]

# Purge internal repo inventory numbers that readers do not care about
INTERNAL_NUM_REPLACEMENTS: list[tuple[str, str]] = [
    (r"\b(?:all\s+)?\d+\s+(?:source-pinned\s+|pinned\s+|frontier\s+|counted\s+)?subtopics?\b", "tracked areas"),
    (r"\b(?:all\s+)?\d+\s+(?:source-pinned\s+|pinned\s+|counted\s+)?trends?\b", "tracked failure modes"),
    (r"\b\d+\s+(?:university\s+|course\s+)?repos(?:itories)?\b", "university courses"),
    (r"\b\d+\s+(?:fast\s+|Zero-GPU\s+|local\s+|CPU\s+)?labs?\b", "reproducible local checks"),
    (r"\b\d+\s+(?:course\s+|Why-Ladder\s+|plain-language\s+|clear\s+everyday\s+)?briefs?\b", "first-principles guides"),
    (r"\b\d+\s+courses?\b", "core courses"),
    (r"\b\d+\s+whitepapers?\b", "field guides"),
    (r"\b\d+\s+(?:slide\s+)?decks?\b", "briefings"),
    (r"\b\d+\s+slides?\b", "concise steps"),
    (r"\b\d+\s+benchmarks?\b", "local checks"),
    (r"\b\d+\s+(?:pinned\s+)?papers?\b", "primary papers"),
    (r"\b2026 benchmark\b", "recent benchmark"),
    (r"\b5940 lab\b", "hardware lab"),
    (r"\b768 lab\b", "agent lab"),
]

AUDIT_JARGON_PAT = re.compile(
    r"\b(?:provenance|deterministic|deterministically|telemetry|canary|fail[- ]closed|preflight|"
    r"commoditize|commoditizing|falsifiable|latency|bandwidth|inference|throughput|blast[- ]radius|"
    r"governance|taxonomy|confounders?|arbitrage|calibration|synthesizable|heuristics?|parameters?|"
    r"harnesses?|flywheels?|white[- ]?space|substrate|orthogonal|invariants?|manifold|surrogates?|"
    r"covariate|trajectories|trajectory|actuators?|end[- ]to[- ]end|enterprises?|stakeholders?|"
    r"ecosystem|bottlenecks?|scalability|robustness|robust|architectures?|optimization|optimizing|"
    r"optimize|algorithms?|probabilistic|empirical|counterfactual|epistemic|mechanistic|"
    r"interpretability|alignment|vericoding|roofline|lint|sandboxes?|quorum|ledgers?)\b",
    re.I,
)
AUDIT_NUM_PAT = re.compile(
    r"\b(?:\d+\s+(?:trends?|subtopics?|repos?(?:itories)?|briefs?|packets?|labs?|topics?|whitepapers?|decks?|slides?|pillars?|courses?|modules?|benchmarks?|papers?|routes?|routers?))\b",
    re.I,
)


def _match_case(orig: str, repl: str) -> str:
    if orig.isupper() and len(orig) > 1:
        return repl.upper()
    if orig[0].isupper():
        return repl[0].upper() + repl[1:]
    return repl


def _sub_preserve_case(text: str, pat: str, repl: str) -> str:
    return re.sub(pat, lambda m: _match_case(m.group(0), repl), text, flags=re.I)


def clean_prose(text: str) -> str:
    protected: list[str] = []

    def _stash(m: re.Match[str]) -> str:
        protected.append(m.group(0))
        return f"\x00S{len(protected) - 1}\x00"

    work = re.sub(r"`[^`]+`", _stash, text)
    work = re.sub(r"\]\([^)]+\)", _stash, work)
    work = re.sub(r"https?://\S+", _stash, work)

    for pat, rep in EVERYDAY_REPLACEMENTS:
        work = _sub_preserve_case(work, pat, rep)
    for pat, rep in INTERNAL_NUM_REPLACEMENTS:
        work = _sub_preserve_case(work, pat, rep)

    for idx, val in enumerate(protected):
        work = work.replace(f"\x00S{idx}\x00", val)
    return work


def clean_md_file(path: Path) -> bool:
    orig = path.read_text(encoding="utf-8")
    lines = orig.splitlines(keepends=True)
    out: list[str] = []
    in_fm = in_fence = False
    for i, raw in enumerate(lines):
        s = raw.strip()
        if i == 0 and s == "---":
            in_fm = True
            out.append(raw)
            continue
        if in_fm:
            out.append(raw)
            if s == "---":
                in_fm = False
            continue
        if s.startswith("```"):
            in_fence = not in_fence
            out.append(raw)
            continue
        if in_fence or s.startswith("> **Review Gate:") or s.startswith("> **Status:"):
            out.append(raw)
            continue
        out.append(clean_prose(raw))
    new_txt = "".join(out)
    if new_txt != orig:
        path.write_text(new_txt, encoding="utf-8")
        return True
    return False


def clean_html_file(path: Path) -> bool:
    orig = path.read_text(encoding="utf-8", errors="ignore")
    parts = re.split(r"(<(?:style|script)[^>]*>.*?</(?:style|script)>)", orig, flags=re.S)
    for idx in range(0, len(parts), 2):
        tokens = re.split(r"(<[^>]+>)", parts[idx])
        for ti in range(0, len(tokens), 2):
            if tokens[ti].strip():
                tokens[ti] = clean_prose(tokens[ti])
        parts[idx] = "".join(tokens)
    new_txt = "".join(parts)
    if new_txt != orig:
        path.write_text(new_txt, encoding="utf-8")
        return True
    return False


def collect_md_targets() -> list[Path]:
    out: list[Path] = []
    for sub in ["content/canonical", "docs/stage", "whitepapers", "decks", "slides", "whitepaper"]:
        d = ROOT / sub
        if d.exists():
            out.extend([p for p in sorted(d.glob("*.md")) if p.name != "INDEX.md"])
    return out


def audit_md_targets(paths: list[Path]) -> tuple[Counter, Counter]:
    cj, cn = Counter(), Counter()
    for p in paths:
        t = p.read_text(encoding="utf-8", errors="ignore")
        t = re.sub(r"^---.*?---\s*", "", t, count=1, flags=re.S)
        t = re.sub(r"```.*?```", " ", t, flags=re.S)
        t = re.sub(r"`[^`]+`", " ", t)
        t = re.sub(r"\]\([^)]+\)", "]", t)
        t = re.sub(r"https?://\S+", " ", t)
        for m in AUDIT_JARGON_PAT.findall(t):
            cj[m.lower()] += 1
        for m in AUDIT_NUM_PAT.findall(t):
            cn[m.lower()] += 1
    return cj, cn


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args()

    mds = collect_md_targets()
    htmls = sorted((ROOT / "site").rglob("*.html"))

    bj, bn = audit_md_targets(mds)
    print(f"BEFORE ({len(mds)} .md files): heavy_jargon={sum(bj.values())}, internal_numbers={sum(bn.values())}")

    if not args.check_only:
        md_chg = sum(1 for p in mds if clean_md_file(p))
        html_chg = sum(1 for p in htmls if clean_html_file(p))
        print(f"Cleaned {md_chg} .md files and {html_chg} .html files into pure everyday English.")

    aj, an = audit_md_targets(mds)
    print(f"AFTER  ({len(mds)} .md files): heavy_jargon={sum(aj.values())}, internal_numbers={sum(an.values())}")
    if aj:
        print("  Remaining jargon:", aj.most_common(15))
    if an:
        print("  Remaining internal numbers:", an.most_common(15))
    return 1 if (aj or an) else 0


if __name__ == "__main__":
    raise SystemExit(main())
