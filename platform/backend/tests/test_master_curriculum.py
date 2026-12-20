"""Tests for the Master End-to-End Course Curriculum (docs/MASTER_COURSE_CURRICULUM.md)."""

from __future__ import annotations

import hashlib
import json
import pathlib
import re
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
COURSE_CONSTELLATION_PATH = (
    REPO_ROOT / "platform" / "frontend" / "src" / "data" / "course-constellation.json"
)
FRONTIER_LANDSCAPE_PATH = (
    REPO_ROOT / "platform" / "frontend" / "src" / "data" / "frontier-landscape.json"
)
CURRICULUM_PATH = REPO_ROOT / "docs" / "MASTER_COURSE_CURRICULUM.md"
SCRIPT_PATH = REPO_ROOT / "scripts" / "build_master_curriculum.py"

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
BANNED_VAGUE_WORDS = (
    "works better",
    "more robust",
    "more efficient",
    "better performance",
    "higher accuracy",
    "more scalable",
)
BANNED_ANALOGY_PHRASES = (
    "imagine a",
    "imagine an",
    "picture a",
    "picture an",
    "think of it like",
    "just like a",
    "like a",
    "like an",
    "chef",
    "kitchen",
    "pantry",
    "grading machine",
    "shower-temperature",
    "shower temperature",
    "hot water",
    "bake sale",
    "train station",
    "analogy",
    "analogies",
)
BANNED_REGEX = re.compile(
    "|".join(re.escape(term) for term in BANNED_CLICHES),
    flags=re.IGNORECASE,
)
VAGUE_REGEX = re.compile(
    r"\b(?:" + "|".join(re.escape(term) for term in BANNED_VAGUE_WORDS) + r")\b",
    flags=re.IGNORECASE,
)
ANALOGY_REGEX = re.compile(
    r"\b(?:" + "|".join(re.escape(term) for term in BANNED_ANALOGY_PHRASES) + r")\b",
    flags=re.IGNORECASE,
)

EXPECTED_MODULES = (
    ("Module 1: Information & Representation", "information"),
    ("Module 2: Waiting, Movement & Silicon Roofline", "waiting_or_movement"),
    ("Module 3: Boundary Constraints & Safety Envelopes", "boundary_constraint"),
    ("Module 4: Feedback, Delay & Control", "feedback_or_delay"),
    ("Module 5: Sample Support & Generalization", "sample_support"),
    ("Module 6: Incentives, Verifiers & Autonomous Agents", "incentive_or_proxy_gap"),
)

EXPECTED_ROOFLINE_FAMILIES = (
    ("Serving", "ElasticServe"),
    ("Quantization", "BitSmith"),
    ("Edge / MCU", "TinyForge"),
    ("Cluster", "ClusterCoPilot"),
    ("Visual / Multimodal", "FastGen"),
)


def _sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_curriculum_exists_and_contains_all_six_modules() -> None:
    assert CURRICULUM_PATH.is_file(), f"Missing {CURRICULUM_PATH}"
    text = CURRICULUM_PATH.read_text(encoding="utf-8")

    for title, limit_key in EXPECTED_MODULES:
        assert f"### {title}" in text, f"Missing module heading: {title}"
        assert f"`{limit_key}`" in text, f"Missing limit key: {limit_key}"

    for family_label, workspace in EXPECTED_ROOFLINE_FAMILIES:
        assert family_label in text, f"Missing RooflineOS family label: {family_label}"
        assert workspace in text, f"Missing RooflineOS workspace: {workspace}"


def test_zero_banned_cliches_and_claims_boundary() -> None:
    text = CURRICULUM_PATH.read_text(encoding="utf-8")
    hits = BANNED_REGEX.findall(text)
    assert not hits, f"Banned cliches found in MASTER_COURSE_CURRICULUM.md: {hits}"
    vague_hits = VAGUE_REGEX.findall(text)
    assert not vague_hits, f"Banned vague circular words found in MASTER_COURSE_CURRICULUM.md: {vague_hits}"
    analogy_hits = ANALOGY_REGEX.findall(text)
    assert not analogy_hits, f"Banned analogy phrases found in MASTER_COURSE_CURRICULUM.md: {analogy_hits}"
    assert "claims_allowed: false" in text
    assert "## 7. What This Curriculum Does Not Claim" in text


def test_pinned_sha256_hashes_and_real_counts() -> None:
    text = CURRICULUM_PATH.read_text(encoding="utf-8")
    cc = _load_json(COURSE_CONSTELLATION_PATH)
    fl = _load_json(FRONTIER_LANDSCAPE_PATH)

    assert _sha256(COURSE_CONSTELLATION_PATH) in text
    assert _sha256(FRONTIER_LANDSCAPE_PATH) in text

    cc_summary = cc["summary"]
    fl_summary = fl["summary"]

    assert f"{cc_summary['total_repos']} repositories" in text
    assert f"{cc_summary['total_packets']} Why-Ladder MML briefs" in text
    assert f"{cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']} zero cliches" in text
    assert f"{cc_summary['total_labs']} Zero-GPU labs" in text
    assert f"{fl_summary['total_topics']} frontier topics ({fl_summary['total_subtopics']} subtopics)" in text
    assert "21 Whitepapers" in text
    assert "21 Slide Decks" in text
    assert "5 RooflineOS hardware families" in text

    # Verify all 44 repo names and all 20 topic whitepaper/deck links appear
    for repo in cc["repos"]:
        assert f"`{repo['name']}`" in text, f"Missing repo in curriculum: {repo['name']}"

    for topic in fl["topics"]:
        tid = topic["id"]
        assert f"docs/whitepapers/{tid}.md" in text
        assert f"docs/decks/{tid}-deck.md" in text
        assert (REPO_ROOT / "docs" / "whitepapers" / f"{tid}.md").is_file()
        assert (REPO_ROOT / "docs" / "decks" / f"{tid}-deck.md").is_file()


def test_cli_verify_only_exits_zero() -> None:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), "--verify-only"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"--verify-only failed:\n{proc.stderr}\n{proc.stdout}"
    assert "Verification PASSED" in proc.stdout
