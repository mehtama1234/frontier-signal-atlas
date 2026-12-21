"""Tests for the Frontier Signal Atlas Conference Kit (21 whitepapers + 21 decks + 2 indices)."""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
FRONTIER_LANDSCAPE_PATH = (
    REPO_ROOT / "platform" / "frontend" / "src" / "data" / "frontier-landscape.json"
)
COURSE_CONSTELLATION_PATH = (
    REPO_ROOT / "platform" / "frontend" / "src" / "data" / "course-constellation.json"
)
VISION_MAP_PATH = REPO_ROOT / "data" / "vision-map.json"
WHITEPAPERS_DIR = REPO_ROOT / "docs" / "whitepapers"
DECKS_DIR = REPO_ROOT / "docs" / "decks"
SCRIPT_PATH = REPO_ROOT / "scripts" / "build_conference_kit.py"

BANNED_CLICHES = (
    "revolutionary",
    "paradigm shift",
    "state-of-the-art",
    "holistic",
    "unlocks",
    "seamless",
    "game-changer",
    "synergy",
)
BANNED_ANALOGIES = (
    "imagine a ",
    "picture a ",
    "think of it as",
    "think of it like",
    "like a ",
    "grading machine",
    "chef",
    "kitchen",
    "pantry",
    "restaurant",
    "vases",
    "storage shelf",
    "working desk",
    "live sketches",
    "opening cover",
    "old pages",
)
BANNED_VAGUE_PHRASES = (
    "works better",
    "more robust",
    "more efficient",
    "better performance",
    "higher accuracy",
    "more scalable",
)
BANNED_REGEX = re.compile(
    "|".join(re.escape(w) for w in BANNED_CLICHES),
    flags=re.IGNORECASE,
)
BANNED_ANALOGY_REGEX = re.compile(
    "|".join(re.escape(w) for w in BANNED_ANALOGIES),
    flags=re.IGNORECASE,
)
BANNED_VAGUE_REGEX = re.compile(
    "|".join(re.escape(w) for w in BANNED_VAGUE_PHRASES),
    flags=re.IGNORECASE,
)


def _load_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_all_21_whitepapers_and_21_decks_exist() -> None:
    fl = _load_json(FRONTIER_LANDSCAPE_PATH)
    topics = fl["topics"]
    assert len(topics) == 20
    assert sum(len(t["subtopics"]) for t in topics) == 95

    big_wp = WHITEPAPERS_DIR / "00-big-picture-frontier-ai-whitepaper.md"
    assert big_wp.is_file(), f"Missing {big_wp}"
    assert (WHITEPAPERS_DIR / "INDEX.md").is_file()

    for topic in topics:
        wp = WHITEPAPERS_DIR / f"{topic['id']}.md"
        assert wp.is_file(), f"Missing topic whitepaper {wp}"
        deck = DECKS_DIR / f"{topic['id']}-deck.md"
        assert deck.is_file(), f"Missing topic deck {deck}"

    whitepaper_files = [
        p for p in WHITEPAPERS_DIR.glob("*.md") if p.name != "INDEX.md"
    ]
    assert len(whitepaper_files) == 21

    deck_files = [p for p in DECKS_DIR.glob("*.md") if p.name != "INDEX.md"]
    assert len(deck_files) == 21

    assert (DECKS_DIR / "00-big-picture-keynote-deck.md").is_file()
    assert (DECKS_DIR / "INDEX.md").is_file()


def test_zero_banned_cliches_analogies_and_vague_phrases_across_all_44_files() -> None:
    md_files = sorted(
        list(WHITEPAPERS_DIR.glob("*.md")) + list(DECKS_DIR.glob("*.md"))
    )
    assert len(md_files) == 44

    for path in md_files:
        text = path.read_text(encoding="utf-8")
        cliche_hits = BANNED_REGEX.findall(text)
        assert not cliche_hits, f"Banned cliches found in {path.name}: {cliche_hits}"
        analogy_hits = BANNED_ANALOGY_REGEX.findall(text)
        assert not analogy_hits, f"Banned analogy markers found in {path.name}: {analogy_hits}"
        vague_hits = BANNED_VAGUE_REGEX.findall(text)
        assert not vague_hits, f"Banned vague circular phrases found in {path.name}: {vague_hits}"
        assert "Simple Everyday Picture:" not in text, f"Analogy section found in {path.name}"


def test_big_picture_docs_have_no_vision_map_jargon_walls() -> None:
    jargon_walls = (
        "rotational equivariance",
        "topological invariants",
        "optimal-transport flow policies",
        "disaggregated prefill/decode",
        "idempotent Raft state",
        "hysteresis-gated speculative decoding",
        "quorum",
        "prefill",
        "decode",
        "token",
        "hbm",
        "sram",
        "kv cache",
        "rollout",
        "covariate shift",
        "triangulation",
        "mml",
        "invariant",
    )
    for path in (
        WHITEPAPERS_DIR / "00-big-picture-frontier-ai-whitepaper.md",
        DECKS_DIR / "00-big-picture-keynote-deck.md",
    ):
        text = path.read_text(encoding="utf-8")
        for jargon in jargon_walls:
            assert not re.search(
                rf"\b{re.escape(jargon)}\b", text, flags=re.IGNORECASE
            ), f"Unexplained jargon '{jargon}' found in {path.name}"


def test_claims_allowed_false_and_provenance_boundaries_preserved() -> None:
    md_files = sorted(
        list(WHITEPAPERS_DIR.glob("*.md")) + list(DECKS_DIR.glob("*.md"))
    )
    assert len(md_files) == 44
    for path in md_files:
        text = path.read_text(encoding="utf-8")
        assert "claims_allowed: false" in text, f"Missing claims_allowed: false in {path.name}"
        assert re.search(
            r"What This .+ Does Not Show", text
        ), f"Missing 'What This ... Does Not Show' section in {path.name}"


def test_topic_whitepapers_match_all_20_topics_and_95_subtopics() -> None:
    fl = _load_json(FRONTIER_LANDSCAPE_PATH)
    index_text = (WHITEPAPERS_DIR / "INDEX.md").read_text(encoding="utf-8")
    assert "./00-big-picture-frontier-ai-whitepaper.md" in index_text

    seen_subtopics = 0
    for topic in fl["topics"]:
        tid = topic["id"]
        assert f"./{tid}.md" in index_text, f"INDEX.md missing link to {tid}.md"
        wp_text = (WHITEPAPERS_DIR / f"{tid}.md").read_text(encoding="utf-8")
        assert topic["title"] in wp_text
        assert "## 1. Plain-Language Big Picture" in wp_text
        assert "### Plain-English Topic Primer (Zero Background Needed)" in wp_text
        assert "## 2. Deep 5-Whys Breakdown & 3-Lens Triangulation" in wp_text
        assert "## 3. Course Anchors & SHA-256 Source Pins" in wp_text

        for sub in topic["subtopics"]:
            seen_subtopics += 1
            assert sub["title"] in wp_text, f"Missing subtopic '{sub['title']}' in {tid}.md"
            assert sub["source_sha256"] in wp_text, f"Missing SHA-256 in {tid}.md"
            assert sub["anchor_repo"] in wp_text, f"Missing anchor_repo in {tid}.md"
            assert sub["fundamental_limit"] in wp_text

    assert seen_subtopics == 95


def test_big_picture_whitepaper_matches_pinned_counts() -> None:
    fl = _load_json(FRONTIER_LANDSCAPE_PATH)
    cc = _load_json(COURSE_CONSTELLATION_PATH)
    vm = _load_json(VISION_MAP_PATH)

    text = (WHITEPAPERS_DIR / "00-big-picture-frontier-ai-whitepaper.md").read_text(
        encoding="utf-8"
    )
    assert "## Start Here: Zero-Background Primer" in text
    cc_summary = cc["summary"]
    fl_summary = fl["summary"]

    assert str(cc_summary["total_repos"]) in text
    assert str(cc_summary["total_packets"]) in text
    assert f"{cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']}" in text
    assert str(cc_summary["total_labs"]) in text
    assert str(fl_summary["total_topics"]) in text
    assert str(fl_summary["total_subtopics"]) in text
    assert str(vm["north_star_count"]) in text

    for limit_key, count in fl_summary["limit_counts"].items():
        assert limit_key in text
        assert str(count) in text


def test_keynote_deck_structure_and_speaker_notes() -> None:
    deck_text = (DECKS_DIR / "00-big-picture-keynote-deck.md").read_text(
        encoding="utf-8"
    )
    assert deck_text.startswith("---\nmarp: true\n")
    # Remove frontmatter before splitting slides
    body = deck_text.split("\n---\n", 1)[1]
    slides = [s.strip() for s in body.split("\n\n---\n\n") if s.strip()]
    assert len(slides) == 10
    assert "# Start Here: Zero-Background Primer" in slides[1]

    for idx, slide in enumerate(slides, start=1):
        assert "<!-- Speaker Notes:" in slide, f"Slide {idx} missing speaker notes"

    required_headings = [
        "# Frontier Signal Atlas",
        "# Start Here: Zero-Background Primer",
        "# Big Picture Map:",
        "# The 6 Fundamental Limits",
        "# 3-Lens Reality Check:",
        "# 5-Whys Walkthrough:",
        "# Hardware-Bounded Execution & Human Gate",
        "# What This Deck Does Not Show",
        "# Conference Export Checklist",
    ]
    for heading in required_headings:
        assert heading in deck_text, f"Missing keynote slide heading: {heading}"


def test_all_20_topic_decks_structure_speaker_notes_and_provenance() -> None:
    fl = _load_json(FRONTIER_LANDSCAPE_PATH)
    decks_index_text = (DECKS_DIR / "INDEX.md").read_text(encoding="utf-8")
    assert "./00-big-picture-keynote-deck.md" in decks_index_text

    seen_subtopics = 0
    for topic in fl["topics"]:
        tid = topic["id"]
        subtopics = topic["subtopics"]
        assert f"./{tid}-deck.md" in decks_index_text, f"docs/decks/INDEX.md missing link to {tid}-deck.md"

        deck_path = DECKS_DIR / f"{tid}-deck.md"
        assert deck_path.is_file(), f"Missing topic deck {deck_path}"
        deck_text = deck_path.read_text(encoding="utf-8")

        assert deck_text.startswith("---\nmarp: true\n"), f"{deck_path.name} missing Marp frontmatter"
        assert "claims_allowed: false" in deck_text
        assert not BANNED_REGEX.findall(deck_text), f"Banned cliches in {deck_path.name}"

        body = deck_text.split("\n---\n", 1)[1]
        slides = [s.strip() for s in body.split("\n\n---\n\n") if s.strip()]
        expected_slides = 4 + len(subtopics)
        assert len(slides) == expected_slides, (
            f"{deck_path.name} has {len(slides)} slides, expected {expected_slides}"
        )

        for idx, slide in enumerate(slides, start=1):
            assert "<!-- Speaker Notes:" in slide, (
                f"{deck_path.name} slide {idx} missing speaker notes"
            )

        # Slide 1: Title Slide
        assert topic["title"] in slides[0]
        assert "claims_allowed: false" in slides[0]

        # Slide 2: Plain-Language Big Picture + Zero-Background Topic Primer + 2.5D Isometric Cutaway
        assert "# Plain-Language Big Picture:" in slides[1]
        assert "### Plain-English Topic Primer (Zero Background Needed)" in slides[1]
        assert "2.5D Isometric Cutaway" in slides[1]

        # Slide 3: Words Defined Before You Read
        assert "# Words Defined Before You Read" in slides[2]

        # Slides 4..(3+N): One Deep 5-Whys + 3-Lens slide per subtopic
        for sub_idx, sub in enumerate(subtopics):
            seen_subtopics += 1
            sub_slide = slides[3 + sub_idx]
            assert sub["title"] in sub_slide
            assert sub["source_sha256"] in sub_slide
            assert sub["fundamental_limit"] in sub_slide
            assert "Why It Is a Problem:" in sub_slide
            assert "When This Answer Flips:" in sub_slide
            assert "Why the Mechanism Works:" in sub_slide
            assert "Academia vs. Lab vs. Industry Gap:" in sub_slide
            assert "Disproof Test:" in sub_slide
            assert "claims_allowed: false" in sub_slide

        # Final Slide: What This Deck Does Not Show
        final_slide = slides[-1]
        assert "# What This Deck Does Not Show" in final_slide
        assert "claims_allowed: false" in final_slide
        for sub in subtopics:
            assert sub["anchor_repo"] in final_slide

    assert seen_subtopics == 95


def test_cli_verify_only_passes() -> None:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), "--verify-only"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"CLI --verify-only failed: {proc.stderr}\n{proc.stdout}"
    assert "Verification PASSED" in proc.stdout


def test_per_document_editorial_audit_passes_all_42_docs() -> None:
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "review_conference_docs.py")],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"Editorial audit failed: {proc.stderr}\n{proc.stdout}"
    assert "42/42 documents PASSED" in proc.stdout
    audit_md = (REPO_ROOT / "docs" / "CONFERENCE_EDITORIAL_AUDIT.md").read_text(encoding="utf-8")
    assert "`PASS` (42/42 documents passed all gates)" in audit_md

