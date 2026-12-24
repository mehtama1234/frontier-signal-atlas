#!/usr/bin/env python3
"""Plain-words layer for the slide decks.

The deck generators (scripts/build_decks.py and scripts/build_conference_kit.py) first build each slide from the
repo's records, then replace its wording with the plain-words version kept in scripts/deck_words/. This module
loads those files and checks them, so a rewrite can never bring in a number the records do not hold.

Checks, run on every build:
  * every number in the plain text also appears in the record text it replaces (no new figures);
  * no comparison markers ("like a", "as if", "imagine", ...), since the decks say what a thing is and does;
  * no circular result words, and every sentence at 25 words or fewer.

Run it by hand to lint the files and list numbers that still lack an evidence label:
    python3 scripts/deck_plain.py lint            # all files
    python3 scripts/deck_plain.py lint topics/ai_for_science_bio_and_materials.json
    python3 scripts/deck_plain.py check-topic ai_for_science_bio_and_materials   # builds one deck in memory
    python3 scripts/deck_plain.py check-deck deck-02-fabric-os-memory-and-hardware  # same for a presenter deck

Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
WORDS_DIR = ROOT / "scripts" / "deck_words"

# The evidence labels a number may carry. "Illustrative" is for drawings only.
LABELS = ("Measured", "Simulated", "Planning estimate", "Assumed", "Not known", "Illustrative")

# Words that compare one thing to another instead of saying what it is.
COMPARISON_MARKERS = (
    r"\blike an? \b", r"\bas if\b", r"\bas though\b", r"\bimagine\b", r"\bpicture an? \b", r"\bthink of\b",
    r"\bsimilar to\b", r"\bakin to\b", r"\bjust as\b", r"\bmetaphor", r"\banalog(y|ies)\b", r"\bresembles?\b",
    r"\bworks like\b", r"\bacts like\b", r"\bthe same way\b", r"\bkind of like\b",
)
# Figures of speech the older slides used. A hit is a warning: a record title or a product name may keep one.
FIGURATIVE_WORDS = (
    r"\bwalls?\b", r"\bnorth stars?\b", r"\bairlocks?\b", r"\bfences?\b", r"\bflywheels?\b", r"\bmoats?\b",
    r"\bfunnel\b", r"\bsilver bullet", r"\bdrown", r"\bhype\b", r"\bvaporware\b", r"\bladder\b", r"\bcockpit\b",
    r"\bsweet spot\b", r"\bgame\b", r"\bheadwinds?\b", r"\bplaybook\b",
)
CIRCULAR_RESULT_WORDS = (
    "more robust", "more efficient", "works better", "better performance", "higher accuracy", "more scalable",
)
FILLER_HEDGES = (r"\bbasically\b", r"\bsimply\b", r"\breally\b", r"\bvery\b", r"\bquite\b", r"\bjust\b", r"\bliterally\b")

MAX_SENTENCE_WORDS = 25

NUM_RE = re.compile(r"\d+(?:[.,]\d+)*")
# A number that counts something (not part of a name such as lab01, WP-00, GPT-4 or a year).
COUNT_RE = re.compile(r"(?<![\w.\-/])\d+(?:[.,]\d+)*(?:\s?%|x\b)?(?![A-Za-wyz])")
YEAR_RE = re.compile(r"^(19|20)\d\d$")


def numbers_in(text: str) -> set[str]:
    """Every digit group in the text, with thousands separators removed."""
    return {n.replace(",", "") for n in NUM_RE.findall(text or "")}


def flatten(value: Any) -> str:
    """All text inside a slide, a record or an override, joined."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(flatten(v) for v in value.values())
    if isinstance(value, (list, tuple)):
        return "\n".join(flatten(v) for v in value)
    if value is None:
        return ""
    return str(value)


def new_numbers(plain: Any, source: Any, allowed: Iterable[str] = ()) -> list[str]:
    """Numbers in the plain text that the source text does not hold."""
    have = numbers_in(flatten(source)) | {str(a) for a in allowed}
    return sorted(numbers_in(flatten(plain)) - have)


def sentences(text: str) -> list[str]:
    text = re.sub(r"`[^`]*`", "code", text or "")
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text.strip())
    return [p for p in parts if p.strip()]


def word_count(sentence: str) -> int:
    return len([w for w in re.split(r"\s+", sentence) if re.search(r"[A-Za-z0-9]", w)])


def unlabelled_counts(text: str) -> list[str]:
    """Sentences that hold a count but no evidence label."""
    out = []
    for s in sentences(re.sub(r"`[^`]*`", "", text or "")):
        counts = [c for c in COUNT_RE.findall(s) if not YEAR_RE.match(c.strip())]
        if counts and not any(lbl in s for lbl in LABELS):
            out.append(s)
    return out


def lint_text(text: str) -> tuple[list[str], list[str]]:
    """Errors and warnings for one piece of plain text."""
    errors: list[str] = []
    warnings: list[str] = []
    low = (text or "").lower()
    for pat in COMPARISON_MARKERS:
        m = re.search(pat, low)
        if m:
            errors.append(f"comparison marker '{m.group(0).strip()}'")
    for phrase in CIRCULAR_RESULT_WORDS:
        if phrase in low:
            errors.append(f"circular result words '{phrase}'")
    for s in sentences(text):
        n = word_count(s)
        if n > MAX_SENTENCE_WORDS:
            errors.append(f"sentence of {n} words: {s[:90]}")
    for pat in FIGURATIVE_WORDS:
        m = re.search(pat, low)
        if m:
            warnings.append(f"figure of speech? '{m.group(0)}'")
    for pat in FILLER_HEDGES:
        m = re.search(pat, low)
        if m:
            warnings.append(f"filler word '{m.group(0)}'")
    for s in unlabelled_counts(text):
        warnings.append(f"number without a label: {s[:90]}")
    return errors, warnings


COUNTS_PATH = WORDS_DIR.parent.parent / "data" / "repo-counts.json"
COUNT_TOKEN_RE = re.compile(r"\{count:([a-z_]+)\}")


def repo_counts() -> dict[str, Any]:
    """The Measured counts written by scripts/repo_counts.py."""
    return json.loads(COUNTS_PATH.read_text(encoding="utf-8"))


def fill_counts(value: Any, counts: dict[str, Any] | None = None) -> Any:
    """Replace {count:key} tokens with the value from data/repo-counts.json ({count:counted_on} gives the date)."""
    counts = counts if counts is not None else repo_counts()

    def one(text: str) -> str:
        def sub(m: re.Match[str]) -> str:
            if m.group(1) not in counts:
                raise SystemExit(f"deck_plain: unknown count token {m.group(0)}")
            return str(counts[m.group(1)])

        return COUNT_TOKEN_RE.sub(sub, text)

    if isinstance(value, str):
        return one(value)
    if isinstance(value, list):
        return [fill_counts(v, counts) for v in value]
    if isinstance(value, dict):
        return {k: fill_counts(v, counts) for k, v in value.items()}
    return value


def load(rel: str) -> dict[str, Any] | None:
    """A plain-words file, with {count:key} tokens filled from data/repo-counts.json."""
    path = WORDS_DIR / rel
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return fill_counts(data) if COUNT_TOKEN_RE.search(json.dumps(data)) else data


def require_no_new_numbers(where: str, plain: Any, source: Any, allowed: Iterable[str] = ()) -> None:
    extra = new_numbers(plain, source, allowed)
    if extra:
        raise SystemExit(f"deck_plain: {where} brings in numbers the records do not hold: {extra}")


def require_clean(where: str, plain: Any) -> None:
    errors, _ = lint_text(flatten(plain))
    if errors:
        raise SystemExit(f"deck_plain: {where}: " + "; ".join(errors[:6]))


def apply_slide(slide: dict[str, Any], override: dict[str, Any] | None, where: str, deck_source: Any = None) -> dict[str, Any]:
    """Replace a built slide's words with its plain version, after the checks."""
    if not override:
        return slide
    small = {str(i) for i in range(0, 11)}
    require_no_new_numbers(where, override, [slide, deck_source, repo_counts()], allowed=small)
    require_clean(where, override)
    out = dict(slide)
    for key in ("kicker", "title", "subtitle", "bullets", "speaker_notes"):
        if key in override:
            out[key] = override[key]
    return out


def _lint_file(path: Path) -> tuple[int, int]:
    data = json.loads(path.read_text(encoding="utf-8"))
    n_err = n_warn = 0

    def walk(value: Any, trail: str) -> None:
        nonlocal n_err, n_warn
        if isinstance(value, dict):
            for k, v in value.items():
                walk(v, f"{trail}.{k}")
        elif isinstance(value, list):
            for i, v in enumerate(value):
                walk(v, f"{trail}[{i}]")
        elif isinstance(value, str):
            errors, warnings = lint_text(value)
            for e in errors:
                print(f"ERROR {path.relative_to(WORDS_DIR)} {trail}: {e}")
            for w in warnings:
                print(f"warn  {path.relative_to(WORDS_DIR)} {trail}: {w}")
            n_err += len(errors)
            n_warn += len(warnings)

    walk(data, "")
    return n_err, n_warn


def check_topic(tid: str) -> int:
    """Build one topic deck in memory (nothing is written) and run the conference kit's checks on it."""
    import build_conference_kit as kit

    fl, _, _, hashes = kit.load_sources()
    topic = next(t for t in fl["topics"] if t["id"] == tid)
    text = kit.build_topic_deck(topic, hashes["frontier-landscape.json"])
    problems = []
    for name, hits in (
        ("cliches", kit.find_cliches(text)),
        ("analogy markers", kit.find_analogies(text)),
        ("vague phrases", kit.find_vague_phrases(text)),
        ("unexplained terms", kit.find_unexplained_terms(text)),
    ):
        if hits:
            problems.append(f"{name}: {sorted(set(map(str, hits)))}")
    avg_w, max_w, worst = kit.measure_prose_readability(text)
    if avg_w > 24.0:
        problems.append(f"average sentence {avg_w:.1f} words > 24")
    if max_w > 35:
        problems.append(f"longest sentence {max_w} words > 35: {worst[:90]}")
    missing = [s["slug"] for s in topic["subtopics"] if s["slug"] not in ((load(f"topics/{tid}.json") or {}).get("subtopics") or {})]
    if missing:
        problems.append(f"subtopics with no plain words yet: {missing}")
    for p in problems:
        print("ERROR", p)
    print(f"check-topic {tid}: {len(problems)} problems (avg sentence {avg_w:.1f} words, longest {max_w})")
    return 1 if problems else 0


def check_deck(slug: str) -> int:
    """Build one presenter deck in memory with its plain words (nothing is written) and print it."""
    import build_decks

    decks, earlier = build_decks.build_all_decks()
    deck = next(d for d in decks + earlier if d["slug"] == slug)
    print(build_decks.render_deck_md(deck))
    plain = load(f"decks/{slug}.json") or {}
    missing = [str(s["number"]) for s in deck["slides"] if str(s["number"]) not in (plain.get("slides") or {})]
    n_err, n_warn = _lint_file(WORDS_DIR / f"decks/{slug}.json") if plain else (0, 0)
    if missing:
        print(f"ERROR slides with no plain words yet: {missing}")
    print(f"check-deck {slug}: built; {n_err} lint errors, {n_warn} warnings, {len(missing)} slides missing")
    return 1 if (missing or n_err) else 0


def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[1] == "check-deck":
        return check_deck(argv[2])
    if len(argv) >= 3 and argv[1] == "check-topic":
        return check_topic(argv[2])
    if len(argv) < 2 or argv[1] != "lint":
        print(__doc__)
        return 2
    targets = [WORDS_DIR / a for a in argv[2:]] or sorted(WORDS_DIR.rglob("*.json"))
    total_e = total_w = 0
    for t in targets:
        e, w = _lint_file(t)
        total_e += e
        total_w += w
    print(f"deck_plain lint: {len(targets)} files, {total_e} errors, {total_w} warnings")
    return 1 if total_e else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
