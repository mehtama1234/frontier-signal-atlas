"""Tests for the Frontier Signal Atlas Conference Kit (21 whitepapers + keynote deck)."""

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
BANNED_REGEX = re.compile(
    "|".join(re.escape(w) for w in BANNED_CLICHES),
    flags=re.IGNORECASE,
)


def _load_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_all_21_whitepapers_and_keynote_deck_exist() -> None:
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

    whitepaper_files = [
        p for p in WHITEPAPERS_DIR.glob("*.md") if p.name != "INDEX.md"
    ]
    assert len(whitepaper_files) == 21

    assert (DECKS_DIR / "00-big-picture-keynote-deck.md").is_file()
    assert (DECKS_DIR / "INDEX.md").is_file()


def test_zero_banned_cliches_across_all_generated_markdown() -> None:
    md_files = sorted(
        list(WHITEPAPERS_DIR.glob("*.md")) + list(DECKS_DIR.glob("*.md"))
    )
    assert len(md_files) == 24

    for path in md_files:
        text = path.read_text(encoding="utf-8")
        hits = BANNED_REGEX.findall(text)
        assert not hits, f"Banned cliches found in {path.name}: {hits}"


def test_claims_allowed_false_and_provenance_boundaries_preserved() -> None:
    md_files = sorted(
        list(WHITEPAPERS_DIR.glob("*.md")) + list(DECKS_DIR.glob("*.md"))
    )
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
    assert len(slides) == 9

    for idx, slide in enumerate(slides, start=1):
        assert "<!-- Speaker Notes:" in slide, f"Slide {idx} missing speaker notes"

    required_headings = [
        "# Frontier Signal Atlas",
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
