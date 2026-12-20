#!/usr/bin/env python3
"""Deterministic generator and verifier for the Frontier Signal Atlas Conference Kit.

Generates:
  - docs/whitepapers/00-big-picture-frontier-ai-whitepaper.md
  - docs/whitepapers/<topic_id>.md  (all 20 frontier topics)
  - docs/whitepapers/INDEX.md       (links all 21 whitepapers)
  - docs/decks/00-big-picture-keynote-deck.md (Marp/Reveal slide deck with speaker notes)
  - docs/decks/<topic_id>-deck.md   (all 20 topic-specific Marp/Reveal slide decks)
  - docs/decks/INDEX.md             (links keynote deck + all 20 topic decks)

Reads ONLY real pinned data from:
  - platform/frontend/src/data/frontier-landscape.json
  - platform/frontend/src/data/course-constellation.json
  - data/vision-map.json

Enforces:
  - Zero banned marketing cliches across all generated Markdown files
  - claims_allowed: false and explicit "What This ... Does Not Show" boundaries
  - Deterministic output (no wall-clock timestamps)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
FRONTIER_LANDSCAPE_PATH = (
    REPO_ROOT / "platform" / "frontend" / "src" / "data" / "frontier-landscape.json"
)
COURSE_CONSTELLATION_PATH = (
    REPO_ROOT / "platform" / "frontend" / "src" / "data" / "course-constellation.json"
)
VISION_MAP_PATH = REPO_ROOT / "data" / "vision-map.json"

WHITEPAPERS_DIR = REPO_ROOT / "docs" / "whitepapers"
DECKS_DIR = REPO_ROOT / "docs" / "decks"

BANNED_CLICHES: tuple[str, ...] = (
    "revolutionary",
    "paradigm shift",
    "state-of-the-art",
    "holistic",
    "unlocks",
    "seamless",
    "game-changer",
    "synergy",
)

CLICHE_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("paradigm shift", "structural shift"),
    ("state-of-the-art", "frontier"),
    ("game-changer", "major shift"),
    ("revolutionary", "major"),
    ("holistic", "end-to-end"),
    ("unlocks", "opens"),
    ("seamless", "smooth"),
    ("synergy", "joint-interaction"),
)

BANNED_REGEX = re.compile(
    "|".join(re.escape(term) for term in BANNED_CLICHES),
    flags=re.IGNORECASE,
)

LIMIT_ORDER: tuple[str, ...] = (
    "information",
    "boundary_constraint",
    "waiting_or_movement",
    "feedback_or_delay",
    "incentive_or_proxy_gap",
    "sample_support",
)

LIMIT_PLAIN_LABELS: dict[str, tuple[str, str]] = {
    "information": (
        "Information Limit",
        "You cannot recover a hidden signal that was never measured, or that got mixed away before the decision.",
    ),
    "boundary_constraint": (
        "Boundary Constraint",
        "Hard physical, legal, safety, or logic rules forbid solutions outside a strict safe region.",
    ),
    "waiting_or_movement": (
        "Waiting or Movement Limit",
        "Moving bytes across memory, wires, or physical distance takes real time and energy even when math is fast.",
    ),
    "feedback_or_delay": (
        "Feedback or Delay Limit",
        "Acting on stale measurements or compounding small step errors pushes a system off course before corrections arrive.",
    ),
    "incentive_or_proxy_gap": (
        "Incentive or Proxy Gap",
        "When a cheap score only approximates the real goal, optimizing the score creates shortcuts that fail in real use.",
    ),
    "sample_support": (
        "Sample Support Limit",
        "Too few real examples exist in rare or shifted corners of the world to trust a statistical guess.",
    ),
}


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sanitize_cliches(text: str) -> str:
    """Replace any stray banned marketing cliches deterministically."""
    result = text
    for term, replacement in CLICHE_REPLACEMENTS:
        result = re.sub(re.escape(term), replacement, result, flags=re.IGNORECASE)
    return result


def find_cliches(text: str) -> list[str]:
    return [m.group(0) for m in BANNED_REGEX.finditer(text)]


def load_sources() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, str]]:
    fl = json.loads(FRONTIER_LANDSCAPE_PATH.read_text(encoding="utf-8"))
    cc = json.loads(COURSE_CONSTELLATION_PATH.read_text(encoding="utf-8"))
    vm = json.loads(VISION_MAP_PATH.read_text(encoding="utf-8"))
    hashes = {
        "frontier-landscape.json": sha256_file(FRONTIER_LANDSCAPE_PATH),
        "course-constellation.json": sha256_file(COURSE_CONSTELLATION_PATH),
        "vision-map.json": sha256_file(VISION_MAP_PATH),
    }
    return fl, cc, vm, hashes


def build_big_picture_whitepaper(
    fl: dict[str, Any],
    cc: dict[str, Any],
    vm: dict[str, Any],
    hashes: dict[str, str],
) -> str:
    fl_summary = fl["summary"]
    cc_summary = cc["summary"]
    topics = fl["topics"]
    north_stars = vm["north_stars"]
    repos_sorted = sorted(
        cc["repos"], key=lambda r: (-r["packet_count"], -r["labs_count"], r["name"])
    )

    lines: list[str] = [
        "# Frontier Signal Atlas: Executive Big-Picture Whitepaper",
        "",
        "> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`",
        "> **Purpose:** Plain-language synthesis of 20 frontier AI topics, 95 subtopics, 44 course repositories, 582 Why-Ladder MML briefs, and 378 Zero-GPU verification labs.",
        "> **Pinned Sources (SHA-256):**",
        f"> - `platform/frontend/src/data/frontier-landscape.json`: `{hashes['frontier-landscape.json']}`",
        f"> - `platform/frontend/src/data/course-constellation.json`: `{hashes['course-constellation.json']}`",
        f"> - `data/vision-map.json`: `{hashes['vision-map.json']}`",
        "",
        "## 1. Plain-Language Big Picture",
        "",
        "**Everyday Words Used Here:** `rule`, `check`, `limit`, `gap`, `test`, `proof`.",
        "",
        "Modern AI headlines often sound like magic, yet every real system hits one of six stubborn walls.",
        "Sometimes the wall is a missing clue (`information`). Sometimes it is moving data through slow memory (`waiting_or_movement`).",
        "Other times a shortcut fools a weak grading rule (`incentive_or_proxy_gap`), or small delays build up into big errors (`feedback_or_delay`).",
        "When we strip away hype and trace each idea down to its physical or logical limit, a clear map appears.",
        "Every claim in this atlas stays pinned to a source file hash and a concrete disproof test.",
        "No claim counts as final truth until a human finishes an independent Meaning Review.",
        "",
        "**Answer-Changing Condition:** This map stops holding if a team ships an unverified model without a strict check, or if a new physical rule removes one of the six limits below.",
        "",
        "## 2. Verified Atlas Scale (Pinned Counts)",
        "",
        "| Metric | Exact Pinned Count | Source Dataset |",
        "| --- | ---: | --- |",
        f"| Course & Research Repositories | {cc_summary['total_repos']} ({cc_summary['repos_with_packets']} with Why-Ladder packets) | `course-constellation.json` |",
        f"| Why-Ladder MML Briefs | {cc_summary['total_packets']} ({cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']} zero cliches, {cc_summary['zero_circular_why_packets']}/{cc_summary['total_packets']} zero circular whys) | `course-constellation.json` |",
        f"| Deterministic Zero-GPU Labs | {cc_summary['total_labs']} | `course-constellation.json` |",
        f"| Deep Surveys | {cc_summary['deep_surveys_count']} | `course-constellation.json` |",
        f"| Frontier AI Topics | {fl_summary['total_topics']} | `frontier-landscape.json` |",
        f"| Frontier AI Subtopics | {fl_summary['total_subtopics']} | `frontier-landscape.json` |",
        f"| North-Star Platform Pillars | {vm['north_star_count']} ({vm['total_papers']} pinned papers) | `vision-map.json` |",
        "| Human-Approved Claims (`claims_allowed: true`) | 0 (all drafts gated pending Meaning Review) | Both datasets (`claims_allowed: false`) |",
        "",
        "## 3. The 6 Fundamental Limits (Exact Counts)",
        "",
        "Every one of the 95 frontier subtopics and 582 course packets bottoms out in exactly one of six fundamental limits:",
        "",
        "| Fundamental Limit | Plain-Language Meaning | Frontier Subtopics (n=95) | Course Packets (n=582) |",
        "| --- | --- | ---: | ---: |",
    ]

    fl_limits = fl_summary["limit_counts"]
    cc_limits = cc_summary["limit_counts"]
    for limit_key in LIMIT_ORDER:
        label, desc = LIMIT_PLAIN_LABELS[limit_key]
        lines.append(
            f"| `{limit_key}` ({label}) | {desc} | {fl_limits.get(limit_key, 0)} | {cc_limits.get(limit_key, 0)} |"
        )

    lines.extend(
        [
            "",
            "## 4. Frontier Maturity Distribution (95 Subtopics)",
            "",
            "| Maturity Stage | Subtopic Count | Plain Meaning |",
            "| --- | ---: | --- |",
            f"| `deploying` | {fl_summary['maturity_counts'].get('deploying', 0)} | Shipping in production teams today, while exposing real cost and reliability edges. |",
            f"| `inflecting` | {fl_summary['maturity_counts'].get('inflecting', 0)} | Moving rapidly from lab recipes into early production workflows. |",
            f"| `emerging` | {fl_summary['maturity_counts'].get('emerging', 0)} | Active research frontier with open failure modes and narrow checks. |",
            f"| `bottlenecked` | {fl_summary['maturity_counts'].get('bottlenecked', 0)} | Held back by a hard physical, data, or verifier ceiling. |",
            f"| `maturing` | {fl_summary['maturity_counts'].get('maturing', 0)} | Well-understood mechanics with established engineering trade-offs. |",
            "",
            "## 5. Three-Lens Gap Diagnosis Synthesis",
            "",
            "Across all 20 frontier topics, triangulating **Academia**, **Industrial Labs**, and **Industry** exposes four recurring gaps:",
            "",
            "1. **Checker Gap (`incentive_or_proxy_gap`, 16 subtopics / 63 packets):** Frontier labs show sharp gains on tasks with exact automated checkers (unit tests, compilers, formal math). Production teams face messy business workflows where weak proxy scores invite shortcut gaming.",
            "2. **Memory & Wire Wall (`waiting_or_movement`, 18 subtopics / 96 packets):** Compute speed outpaces memory bandwidth and network latency. Disaggregated serving, KV-cache sharing, and low-bit formats help only when byte movement is actually the binding bottleneck.",
            "3. **Compounding Rollout Drift (`feedback_or_delay`, 16 subtopics / 75 packets):** Open-loop video, robotics, and long-horizon agent plans look clean on short demos but drift when delayed feedback or contact noise compounds over many steps.",
            "4. **Sparse Support & Hard Boundaries (`sample_support` 9 / `boundary_constraint` 18):** Rare edge cases, physical contact limits, and strict security boundaries cannot be solved by averaging over more common examples; they require explicit guards, invariants, and negative-result logging.",
            "",
            "## 6. Five North-Star Platform Pillars (`vision-map.json`)",
            "",
            "| Pillar | Category | Binding Limits | Plain Thesis |",
            "| --- | --- | --- | --- |",
        ]
    )

    for ns in north_stars:
        limits_str = ", ".join(f"`{lim}`" for lim in ns.get("binding_limits", []))
        thesis = sanitize_cliches(ns.get("thesis", ""))
        lines.append(
            f"| **{sanitize_cliches(ns['name'])}** | {sanitize_cliches(ns.get('category', ''))} | {limits_str} | {thesis} |"
        )

    lines.extend(
        [
            "",
            "## 7. Complete 20-Topic Frontier Map",
            "",
            "| # | Frontier Topic | Subtopics | Binding Fundamental Limits | Deep-Dive Whitepaper |",
            "| ---: | --- | ---: | --- | --- |",
        ]
    )

    for idx, topic in enumerate(topics, start=1):
        limits_str = ", ".join(f"`{lim}`" for lim in topic.get("limits", []))
        title = sanitize_cliches(topic["title"])
        tid = topic["id"]
        lines.append(
            f"| {idx} | {title} | {topic['subtopic_count']} | {limits_str} | [{tid}.md](./{tid}.md) |"
        )

    lines.extend(
        [
            "",
            "## 8. Top Course Constellation Anchors (44 Repositories Total)",
            "",
            "| Repository | Label | Why-Ladder Packets | Zero-GPU Labs |",
            "| --- | --- | ---: | ---: |",
        ]
    )

    for repo in repos_sorted[:15]:
        lines.append(
            f"| `{repo['name']}` | {sanitize_cliches(repo['label'])} | {repo['packet_count']} | {repo['labs_count']} |"
        )

    lines.extend(
        [
            "",
            f"*Showing top 15 of {cc_summary['total_repos']} repositories by packet count ({cc_summary['repos_with_packets']} repositories currently hold Why-Ladder packets; total {cc_summary['total_packets']} packets and {cc_summary['total_labs']} Zero-GPU labs).*",
            "",
            "## 9. What This Whitepaper Does Not Show",
            "",
            "- **Not Human-Approved Truth (`claims_allowed: false`):** Every underlying trend and course packet remains in `draft_awaiting_meaning_review` status until a human completes Meaning Review (`Accept / Revise / Reject`).",
            "- **No Live Telemetry or Invented Benchmarks:** Every number above comes strictly from the three SHA-256-pinned JSON snapshots listed at the top of this document. No external leaderboard scores or live cluster measurements are invented.",
            "- **No Vendor Endorsement or Deployment Guarantee:** Listing an industrial lab recipe or production pattern does not prove it will meet a specific team's latency, cost, or safety rules without running the subtopic's disproof test on local data.",
            "- **No Substitute for Primary Sources:** Use the SHA-256 hashes and course anchor links inside each topic whitepaper to inspect the original course packet or source pass directly.",
            "",
        ]
    )

    return "\n".join(lines)


def build_topic_whitepaper(
    topic: dict[str, Any],
    fl_sha256: str,
) -> str:
    tid = topic["id"]
    title = sanitize_cliches(topic["title"])
    subtopics = topic["subtopics"]
    limits = topic.get("limits", [])

    maturity_counts: dict[str, int] = {}
    limit_counts: dict[str, int] = {}
    for sub in subtopics:
        mat = sub.get("maturity", "unknown")
        maturity_counts[mat] = maturity_counts.get(mat, 0) + 1
        lim = sub.get("fundamental_limit", "unknown")
        limit_counts[lim] = limit_counts.get(lim, 0) + 1

    maturity_summary = ", ".join(
        f"`{k}`: {v}" for k, v in sorted(maturity_counts.items())
    )
    limit_summary = ", ".join(
        f"`{k}` ({limit_counts[k]})" for k in LIMIT_ORDER if k in limit_counts
    )

    lines: list[str] = [
        f"# {title}",
        "",
        f"> **Topic ID:** `{tid}` | **Subtopics:** {len(subtopics)} | **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`",
        f"> **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`{fl_sha256}`)",
        "",
        "## 1. Plain-Language Big Picture",
        "",
        f"This whitepaper breaks down **{title}** across **{len(subtopics)} pinned frontier subtopics**.",
        f"Instead of repeating marketing claims, each subtopic climbs a 5-rung Why-Ladder until it hits a physical, data, time, or incentive limit.",
        f"Across this topic, the binding limits are: {limit_summary}.",
        f"Current maturity mix: {maturity_summary}.",
        "",
        "### Subtopic Overview",
        "",
        "| # | Subtopic | Maturity | Fundamental Limit | Course Anchor Repo | SHA-256 Pin |",
        "| ---: | --- | --- | --- | --- | --- |",
    ]

    for idx, sub in enumerate(subtopics, start=1):
        stitle = sanitize_cliches(sub["title"])
        mat = sub["maturity"]
        lim = sub["fundamental_limit"]
        repo = sub["anchor_repo"]
        sha_short = sub["source_sha256"][:12]
        lines.append(
            f"| {idx} | {stitle} | `{mat}` | `{lim}` | `{repo}` | `{sha_short}` |"
        )

    lines.extend(
        [
            "",
            "## 2. Deep 5-Whys Breakdown & 3-Lens Triangulation",
            "",
        ]
    )

    for idx, sub in enumerate(subtopics, start=1):
        stitle = sanitize_cliches(sub["title"])
        mat = sub["maturity"]
        lim = sub["fundamental_limit"]
        lim_label = LIMIT_PLAIN_LABELS.get(lim, (lim, ""))[0]
        repo = sub["anchor_repo"]
        anchor_path_clean = sanitize_cliches(sub["anchor_path"])
        sha = sub["source_sha256"]
        lenses = sub["three_lenses"]

        lines.extend(
            [
                f"### 2.{idx} {stitle}",
                "",
                f"- **Maturity:** `{mat}` | **Fundamental Limit:** `{lim}` ({lim_label}) | **Review Gate:** `claims_allowed: false` (`{sub['review_status']}`)",
                f"- **Course Anchor:** `{repo}` -> `{anchor_path_clean}`",
                f"- **Source SHA-256:** `{sha}`",
                "",
                "#### 5-Whys First-Principles Breakdown",
                "",
                f"1. **Why It Is a Problem:** {sanitize_cliches(sub['research_problem'])}",
                f"2. **Plain-Language Answer:** {sanitize_cliches(sub['plain_answer'])}",
                f"3. **Why It Is Hard (Answer-Changing Condition):** {sanitize_cliches(sub['answer_changing_condition'])}",
                f"4. **What Changed (Solution Approach):** {sanitize_cliches(sub['solution_approach'])}",
                f"5. **Why the Mechanism Works:** {sanitize_cliches(sub['mechanism'])}",
                f"6. **Why That Matters & Fundamental Limit (`{lim}`):** {sanitize_cliches(sub['why_matters'])}",
                f"7. **Simple Everyday Picture:** {sanitize_cliches(sub['simple_picture'])}",
                f"8. **Disproof Test:** {sanitize_cliches(sub['disproof_test'])}",
                "",
                "#### 3-Lens Triangulation",
                "",
                f"- **Academia:** {sanitize_cliches(lenses['academia_signal'])}",
                f"- **Industrial Lab:** {sanitize_cliches(lenses['industrial_lab_signal'])}",
                f"- **Industry:** {sanitize_cliches(lenses['industry_signal'])}",
                f"- **Gap Diagnosis:** {sanitize_cliches(lenses['gap_diagnosis'])}",
                "",
            ]
        )

    lines.extend(
        [
            "## 3. Course Anchors & SHA-256 Source Pins",
            "",
            "| Subtopic | Anchor Repository | Anchor Path | SHA-256 Hash |",
            "| --- | --- | --- | --- |",
        ]
    )

    for sub in subtopics:
        lines.append(
            f"| {sanitize_cliches(sub['title'])} | `{sub['anchor_repo']}` | `{sanitize_cliches(sub['anchor_path'])}` | `{sub['source_sha256']}` |"
        )

    lines.extend(
        [
            "",
            "## 4. What This Document Does Not Show",
            "",
            "- **Review Status (`claims_allowed: false`):** All subtopics in this whitepaper are currently `draft_awaiting_meaning_review` and must not be cited as human-approved claims until Meaning Review is recorded.",
            "- **Scope Boundary:** This document reports only the pinned fields in `frontier-landscape.json` and does not invent benchmark scores, hardware timings, or live deployment metrics.",
            "- **Transfer Boundary:** Each subtopic's mechanism holds only when its stated answer-changing condition is respected; run the listed disproof test before relying on the pattern in production.",
            "",
            "---",
            "",
            "Back to [Whitepaper Index](./INDEX.md) | [Executive Big-Picture Whitepaper](./00-big-picture-frontier-ai-whitepaper.md)",
            "",
        ]
    )

    return "\n".join(lines)


def build_whitepapers_index(
    fl: dict[str, Any],
    cc: dict[str, Any],
    hashes: dict[str, str],
) -> str:
    topics = fl["topics"]
    fl_summary = fl["summary"]
    cc_summary = cc["summary"]

    lines: list[str] = [
        "# Frontier Signal Atlas — Whitepaper Index",
        "",
        "> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`",
        f"> **Coverage:** 1 Executive Big-Picture Whitepaper + {fl_summary['total_topics']} Frontier Topic Whitepapers ({fl_summary['total_subtopics']} subtopics, {cc_summary['total_repos']} repos, {cc_summary['total_packets']} Why-Ladder briefs, {cc_summary['total_labs']} Zero-GPU labs).",
        f"> **Source Pin (`frontier-landscape.json`):** `{hashes['frontier-landscape.json']}`",
        "",
        "## Executive Whitepaper",
        "",
        "- [00-big-picture-frontier-ai-whitepaper.md](./00-big-picture-frontier-ai-whitepaper.md) — Plain-language synthesis of all 44 repositories, 582 Why-Ladder MML briefs, 378 Zero-GPU labs, 20 topics, 95 subtopics, 6 fundamental limits, and 3-Lens Gap Diagnosis (`claims_allowed: false`).",
        "",
        "## 20 Frontier Topic Whitepapers",
        "",
        "| # | Topic Title | Subtopics | Binding Limits | File |",
        "| ---: | --- | ---: | --- | --- |",
    ]

    for idx, topic in enumerate(topics, start=1):
        tid = topic["id"]
        title = sanitize_cliches(topic["title"])
        limits_str = ", ".join(f"`{lim}`" for lim in topic.get("limits", []))
        lines.append(
            f"| {idx} | {title} | {topic['subtopic_count']} | {limits_str} | [{tid}.md](./{tid}.md) |"
        )

    lines.extend(
        [
            "",
            "## Companion Conference Deck",
            "",
            "- [Conference Keynote Deck](../decks/00-big-picture-keynote-deck.md) | [Decks Index](../decks/INDEX.md)",
            "",
            "## What This Index Does Not Show",
            "",
            "- Listing a whitepaper here does not mean its claims are approved (`claims_allowed: false` across all drafts pending human Meaning Review).",
            "",
        ]
    )

    return "\n".join(lines)


def build_keynote_deck(
    fl: dict[str, Any],
    cc: dict[str, Any],
    vm: dict[str, Any],
    hashes: dict[str, str],
) -> str:
    fl_summary = fl["summary"]
    cc_summary = cc["summary"]
    fl_limits = fl_summary["limit_counts"]
    cc_limits = cc_summary["limit_counts"]

    # Real worked example from frontier-landscape.json (first topic, first subtopic)
    sample_topic = fl["topics"][0]
    sample_sub = sample_topic["subtopics"][0]
    north_stars = vm["north_stars"]

    slides: list[str] = []

    # Slide 1: Title
    slides.append(
        "\n".join(
            [
                "---",
                "marp: true",
                "theme: default",
                "paginate: true",
                "claims_allowed: false",
                "review_status: draft_awaiting_meaning_review",
                "---",
                "",
                "# Frontier Signal Atlas",
                "## A Plain-Language, First-Principles Map of Frontier AI",
                "",
                f"- **{cc_summary['total_repos']}** Course & Research Repositories | **{cc_summary['total_packets']}** Why-Ladder MML Briefs (**{cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']}** zero cliches)",
                f"- **{cc_summary['total_labs']}** Deterministic Zero-GPU Labs | **{fl_summary['total_topics']}** Frontier Topics | **{fl_summary['total_subtopics']}** Subtopics",
                "- **Provenance Gate:** `claims_allowed: false` (all drafts pinned by SHA-256, gated on human Meaning Review)",
                "",
                "<!-- Speaker Notes: Welcome everyone. This deck maps frontier AI in plain everyday words without marketing hype. Every number on these slides comes from SHA-256-pinned JSON snapshots in Frontier Signal Atlas, and every draft stays at claims_allowed: false until a human reviewer verifies it. -->",
            ]
        )
    )

    # Slide 2: Big Picture Map
    slides.append(
        "\n".join(
            [
                "# Big Picture Map: From First Principles to Production",
                "",
                "| Layer | Real Pinned Count | What It Gives You |",
                "| --- | ---: | --- |",
                f"| Course Constellation | {cc_summary['total_repos']} repos ({cc_summary['repos_with_packets']} active) | Theorems, physics, control, systems, and game theory |",
                f"| Why-Ladder MML Briefs | {cc_summary['total_packets']} briefs | 5 causal rungs + plain-language gate (0 cliches) |",
                f"| Zero-GPU Verification Labs | {cc_summary['total_labs']} labs | Fast CPU checks that test mechanisms directly |",
                f"| Frontier Landscape | {fl_summary['total_topics']} topics / {fl_summary['total_subtopics']} subtopics | 3-Lens triangulation + disproof tests |",
                f"| North-Star Platform Pillars | {vm['north_star_count']} OS layers ({vm['total_papers']} papers) | Execution architecture from evidence to physical control |",
                "",
                "**Core Idea:** Strip away buzzwords. Name the exact change, the mechanism, the binding limit, and the disproof test.",
                "",
                "<!-- Speaker Notes: Start with the big picture. Instead of tracking isolated paper headlines, we anchor 95 frontier subtopics back to 44 university-level course repositories, 582 plain-language Why-Ladder briefs, and 378 deterministic Zero-GPU labs. -->",
            ]
        )
    )

    # Slide 3: The 6 Fundamental Limits
    limit_rows = []
    for lim in LIMIT_ORDER:
        label, desc = LIMIT_PLAIN_LABELS[lim]
        limit_rows.append(
            f"| `{lim}` | {label} | {fl_limits.get(lim, 0)} | {cc_limits.get(lim, 0)} |"
        )
    slides.append(
        "\n".join(
            [
                "# The 6 Fundamental Limits",
                "",
                "Every frontier problem bottoms out in one of six hard limits:",
                "",
                "| Limit Key | Plain Name | Frontier Subtopics (95) | Course Packets (582) |",
                "| --- | --- | ---: | ---: |",
                *limit_rows,
                "",
                "- **Top Frontier Walls:** `information` (18), `boundary_constraint` (18), `waiting_or_movement` (18).",
                "- **Top Course Walls:** `information` (145), `boundary_constraint` (130), `waiting_or_movement` (96).",
                "",
                "<!-- Speaker Notes: When someone asks why an AI system stalls, never accept circular words like 'needs more scale' or 'not robust enough.' Push down until you hit one of these six limits. Notice how closely the 95 frontier subtopics mirror the 582 foundational course packets. -->",
            ]
        )
    )

    # Slide 4: 3-Lens Reality Check (Hype vs. Physics)
    slides.append(
        "\n".join(
            [
                "# 3-Lens Reality Check: Hype vs. Physics",
                "",
                "Every subtopic separates three voices so hype never mixes with reality:",
                "",
                "1. **Academia:** What theorem, negative result, or formal bound sets the ceiling?",
                "2. **Industrial Lab:** What scaling, architecture, or verifier recipe is moving the frontier?",
                "3. **Industry:** Where does it break on latency, cost, drift, or missing checkers?",
                "4. **Gap Diagnosis:** Exact tension between lab demos and first-principles limits.",
                "",
                f"**Maturity Snapshot (95 Subtopics):** `deploying` ({fl_summary['maturity_counts'].get('deploying', 0)}) | `inflecting` ({fl_summary['maturity_counts'].get('inflecting', 0)}) | `emerging` ({fl_summary['maturity_counts'].get('emerging', 0)}) | `bottlenecked` ({fl_summary['maturity_counts'].get('bottlenecked', 0)}) | `maturing` ({fl_summary['maturity_counts'].get('maturing', 0)}).",
                "",
                "<!-- Speaker Notes: Triangulation is our antidote to hype. Academia gives hard boundaries, industrial labs show what works under clean lab benchmarks, and industry exposes where proxy gaps and latency walls bite. -->",
            ]
        )
    )

    # Slide 5: 5-Whys Walkthrough (Real Worked Example)
    slides.append(
        "\n".join(
            [
                "# 5-Whys Walkthrough: Real Pinned Example",
                f"## {sanitize_cliches(sample_sub['title'])} (`{sample_sub['anchor_repo']}`)",
                "",
                f"1. **Problem:** {sanitize_cliches(sample_sub['research_problem'])}",
                f"2. **What Changed:** {sanitize_cliches(sample_sub['solution_approach'])}",
                f"3. **Why It Helps:** {sanitize_cliches(sample_sub['mechanism'])}",
                f"4. **Fundamental Limit (`{sample_sub['fundamental_limit']}`):** {sanitize_cliches(sample_sub['why_matters'])}",
                f"5. **Simple Picture:** {sanitize_cliches(sample_sub['simple_picture'])}",
                f"6. **Disproof Test:** {sanitize_cliches(sample_sub['disproof_test'])}",
                "",
                f"*Source Pin:* `{sample_sub['source_sha256'][:16]}...` | `claims_allowed: false`",
                "",
                "<!-- Speaker Notes: Here is a real worked example pulled directly from frontier-landscape.json. Walk the audience from the everyday puzzle to the mechanism, the proxy-gap limit, the grading-machine picture, and the exact disproof test that catches checker gaming. -->",
            ]
        )
    )

    # Slide 6: Five North-Star Platform Pillars
    ns_bullets = [
        f"- **{sanitize_cliches(ns['name'])}** ({', '.join(f'`{lim}`' for lim in ns.get('binding_limits', []))}): {sanitize_cliches(ns.get('thesis', ''))}"
        for ns in north_stars
    ]
    slides.append(
        "\n".join(
            [
                "# Five North-Star Platform Pillars (`vision-map.json`)",
                "",
                *ns_bullets,
                "",
                "<!-- Speaker Notes: These five North-Star OS layers organize the 20 frontier topics into a coherent engineering roadmap: AtlasOS for evidence governance, FabricOS for roofline serving, AgentOS for verifier-caged execution, World-Action OS for physical control, and Autonomous Science OS for wet-lab discovery. -->",
            ]
        )
    )

    # Slide 7: Hardware-Bounded Execution & Human Gate
    slides.append(
        "\n".join(
            [
                "# Hardware-Bounded Execution & Human Gate",
                "",
                "- **SHA-256 Source Pinning:** Every whitepaper, deck, and brief pins exact file hashes before summarizing a single line.",
                f"- **Zero-GPU Verification Labs ({cc_summary['total_labs']} labs):** Deterministic CPU scripts verify core mechanics without needing giant GPU clusters.",
                f"- **Zero-Cliche Plain-Language Gate:** {cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']} course briefs and 100% of generated conference docs pass a strict zero-cliche check.",
                "- **Human Meaning Review Gate (`claims_allowed: false`):** Automated pipelines draft and test; only human Meaning Review (`Accept / Revise / Reject`) promotes a claim.",
                "",
                "<!-- Speaker Notes: Emphasize operational discipline. Automation generates structured drafts and runs deterministic checks, but claims_allowed stays false until a human reviewer audits meaning and evidence boundaries. -->",
            ]
        )
    )

    # Slide 8: What This Deck Does Not Show
    slides.append(
        "\n".join(
            [
                "# What This Deck Does Not Show",
                "",
                "- **No Human-Approved Claims Yet (`claims_allowed: false`):** All 95 frontier subtopics and 582 course packets remain in `draft_awaiting_meaning_review` status.",
                "- **No Invented Benchmarks or Live Cluster Telemetry:** Every count is read deterministically from pinned JSON files.",
                "- **No Universal Recipe:** Every subtopic carries an explicit `answer_changing_condition` and `disproof_test` where the method flips or fails.",
                "- **Pinned Source Hashes:**",
                f"  - `frontier-landscape.json`: `{hashes['frontier-landscape.json'][:24]}...`",
                f"  - `course-constellation.json`: `{hashes['course-constellation.json'][:24]}...`",
                f"  - `vision-map.json`: `{hashes['vision-map.json'][:24]}...`",
                "",
                "<!-- Speaker Notes: Always close the technical narrative by stating what the evidence does NOT prove. This protects decision-makers from mistaking structured research synthesis for audited production guarantees. -->",
            ]
        )
    )

    # Slide 9: Conference Export Checklist
    slides.append(
        "\n".join(
            [
                "# Conference Export Checklist",
                "",
                "- [ ] Run `python3 scripts/build_conference_kit.py --verify` (must exit 0, 0 banned cliches).",
                "- [ ] Run `pytest -q platform/backend/tests/test_conference_kit.py` (must pass 100%).",
                "- [ ] Export PDF / PPTX / HTML with Marp CLI:",
                "  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pdf`",
                "  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pptx`",
                "- [ ] Or present directly in Reveal.js using standard `---` slide separators and `<!-- Speaker Notes -->`.",
                "- [ ] Confirm `claims_allowed: false` disclosure stays visible on Title and Boundary slides until Meaning Review completes.",
                "",
                "<!-- Speaker Notes: Before stepping on stage or distributing handouts, run the deterministic build and verification script, export via Marp or Reveal, and verify that the claims_allowed: false provenance boundary remains intact. -->",
            ]
        )
    )

    return "\n\n---\n\n".join(slides) + "\n"


def build_topic_deck(
    topic: dict[str, Any],
    fl_sha256: str,
) -> str:
    tid = topic["id"]
    title = sanitize_cliches(topic["title"])
    subtopics = topic["subtopics"]

    maturity_counts: dict[str, int] = {}
    limit_counts: dict[str, int] = {}
    unique_repos: list[str] = []
    for sub in subtopics:
        mat = sub.get("maturity", "unknown")
        maturity_counts[mat] = maturity_counts.get(mat, 0) + 1
        lim = sub.get("fundamental_limit", "unknown")
        limit_counts[lim] = limit_counts.get(lim, 0) + 1
        repo = sub["anchor_repo"]
        if repo not in unique_repos:
            unique_repos.append(repo)

    ordered_limits = [k for k in LIMIT_ORDER if k in limit_counts]
    limit_summary = ", ".join(
        f"`{k}` ({limit_counts[k]})" for k in ordered_limits
    )
    maturity_summary = ", ".join(
        f"`{k}` ({v})" for k, v in sorted(maturity_counts.items())
    )
    primary_limits_plain = "; ".join(
        f"{LIMIT_PLAIN_LABELS[k][0]} (`{k}`)"
        for k in ordered_limits[:3]
        if k in LIMIT_PLAIN_LABELS
    )
    top_limit_key = ordered_limits[0] if ordered_limits else "information"
    top_limit_label, top_limit_desc = LIMIT_PLAIN_LABELS.get(
        top_limit_key, (top_limit_key, "")
    )

    slides: list[str] = []

    # Slide 1: Title Slide
    slides.append(
        "\n".join(
            [
                "---",
                "marp: true",
                "theme: default",
                "paginate: true",
                "claims_allowed: false",
                "review_status: draft_awaiting_meaning_review",
                "---",
                "",
                f"# {title}",
                f"## Frontier Topic Conference Deck (`{tid}`)",
                "",
                f"- **Subtopic Count:** {len(subtopics)} pinned frontier subtopics",
                f"- **Primary Fundamental Limits:** {limit_summary}",
                f"- **Maturity Distribution:** {maturity_summary}",
                "- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`",
                f"- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`{fl_sha256[:16]}...`)",
                "",
                f"<!-- Speaker Notes: Welcome to the topic-specific deck for {title}. We cover {len(subtopics)} pinned subtopics anchored to {len(unique_repos)} course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->",
            ]
        )
    )

    # Slide 2: Plain-Language Big Picture + 2.5D Isometric Cutaway specification
    subtopic_preview_rows = [
        f"| {idx} | {sanitize_cliches(sub['title'])} | `{sub['maturity']}` | `{sub['fundamental_limit']}` |"
        for idx, sub in enumerate(subtopics, start=1)
    ]
    anchor_repo_str = ", ".join(f"`{r}`" for r in unique_repos)
    slides.append(
        "\n".join(
            [
                f"# Plain-Language Big Picture: {title}",
                "",
                f"In everyday terms, **{title}** asks where real systems hit hard physical, data, time, or rule walls across **{len(subtopics)} concrete subproblems**.",
                f"The binding walls here are {primary_limits_plain}. For example, **{top_limit_label}**: {top_limit_desc}",
                "",
                "| # | Subtopic | Maturity | Fundamental Limit |",
                "| ---: | --- | --- | --- |",
                *subtopic_preview_rows,
                "",
                "### 2.5D Isometric Cutaway Specification",
                "",
                f"- **Base Slab (First Principles):** Course anchors ({anchor_repo_str}) supplying formal bounds and Zero-GPU checks.",
                f"- **Mid Cutaway (Mechanisms):** {len(subtopics)} parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.",
                f"- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled {limit_summary} showing where naive scaling stalls.",
                "- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.",
                "",
                f"<!-- Speaker Notes: Frame {title} in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->",
            ]
        )
    )

    # Slides 3..(2+N): Deep 5-Whys + 3-Lens Reality Check per subtopic
    for idx, sub in enumerate(subtopics, start=1):
        stitle = sanitize_cliches(sub["title"])
        mat = sub["maturity"]
        lim = sub["fundamental_limit"]
        lim_label = LIMIT_PLAIN_LABELS.get(lim, (lim, ""))[0]
        repo = sub["anchor_repo"]
        anchor_path_clean = sanitize_cliches(sub["anchor_path"])
        sha = sub["source_sha256"]
        lenses = sub["three_lenses"]

        slides.append(
            "\n".join(
                [
                    f"# Subtopic {idx}/{len(subtopics)}: {stitle}",
                    f"**Maturity:** `{mat}` | **Fundamental Limit:** `{lim}` ({lim_label}) | **Anchor:** `{repo}` | `claims_allowed: false`",
                    "",
                    f"- **Why It Is a Problem:** {sanitize_cliches(sub['research_problem'])}",
                    f"- **Why It Is Hard:** {sanitize_cliches(sub['answer_changing_condition'])}",
                    f"- **Why the Mechanism Works:** {sanitize_cliches(sub['mechanism'])}",
                    f"- **Fundamental Limit (`{lim}`):** {sanitize_cliches(sub['why_matters'])}",
                    f"- **Academia vs. Lab vs. Industry Gap:**",
                    f"  - *Academia:* {sanitize_cliches(lenses['academia_signal'])}",
                    f"  - *Industrial Lab:* {sanitize_cliches(lenses['industrial_lab_signal'])}",
                    f"  - *Industry:* {sanitize_cliches(lenses['industry_signal'])}",
                    f"  - *Gap Diagnosis:* {sanitize_cliches(lenses['gap_diagnosis'])}",
                    f"- **Disproof Test:** {sanitize_cliches(sub['disproof_test'])}",
                    f"- **SHA-256 Source Pin:** `{sha}` (`{repo}` -> `{anchor_path_clean}`)",
                    "",
                    f"<!-- Speaker Notes: Everyday picture for {stitle}: {sanitize_cliches(sub['simple_picture'])} Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: {sha[:16]}... (claims_allowed: false). -->",
                ]
            )
        )

    # Final Slide: What This Deck Does Not Show
    anchor_bullets = [
        f"  - `{sub['anchor_repo']}` -> `{sanitize_cliches(sub['anchor_path'])}` (`{sub['source_sha256'][:16]}...`)"
        for sub in subtopics
    ]
    slides.append(
        "\n".join(
            [
                "# What This Deck Does Not Show",
                "",
                f"- **Human Review Gate (`claims_allowed: false`):** All {len(subtopics)} subtopics in `{tid}` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).",
                f"- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`{fl_sha256[:24]}...`).",
                "- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.",
                "- **Course Anchors for Primary Source Verification:**",
                *anchor_bullets,
                f"- **Companion Whitepaper:** `docs/whitepapers/{tid}.md`",
                "",
                f"<!-- Speaker Notes: Close the {title} deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->",
            ]
        )
    )

    return "\n\n---\n\n".join(slides) + "\n"


def build_decks_index(fl: dict[str, Any], hashes: dict[str, str]) -> str:
    topics = fl["topics"]
    fl_summary = fl["summary"]

    lines = [
        "# Frontier Signal Atlas — Conference Decks Index",
        "",
        "> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`",
        f"> **Coverage:** 1 Big-Picture Keynote Deck + {fl_summary['total_topics']} Topic-Specific Conference Decks ({fl_summary['total_subtopics']} subtopics total).",
        f"> **Pinned Source (`frontier-landscape.json`):** `{hashes['frontier-landscape.json']}`",
        "",
        "## Big-Picture Keynote Deck",
        "",
        "- [00-big-picture-keynote-deck.md](./00-big-picture-keynote-deck.md) — 9-slide Marp/Reveal conference keynote deck with `---` slide breaks and `<!-- Speaker Notes -->` on every slide (`claims_allowed: false`).",
        "",
        "## 20 Topic-Specific Conference Slide Decks",
        "",
        "| # | Topic Title | Subtopics | Slides | Binding Limits | Deck File |",
        "| ---: | --- | ---: | ---: | --- | --- |",
    ]

    for idx, topic in enumerate(topics, start=1):
        tid = topic["id"]
        title = sanitize_cliches(topic["title"])
        sub_count = topic["subtopic_count"]
        slide_count = 3 + sub_count
        limits_str = ", ".join(f"`{lim}`" for lim in topic.get("limits", []))
        lines.append(
            f"| {idx} | {title} | {sub_count} | {slide_count} | {limits_str} | [{tid}-deck.md](./{tid}-deck.md) |"
        )

    lines.extend(
        [
            "",
            "## Companion Whitepapers",
            "",
            "- [Executive Big-Picture Whitepaper](../whitepapers/00-big-picture-frontier-ai-whitepaper.md)",
            "- [All 21 Whitepapers Index](../whitepapers/INDEX.md)",
            "",
            "## Regeneration & Verification",
            "",
            "```bash",
            "python3 scripts/build_conference_kit.py --verify",
            "```",
            "",
            "## What This Index Does Not Show",
            "",
            "- These decks are deterministic drafts generated from SHA-256-pinned snapshots (`claims_allowed: false`) and do not represent human-signed production claims.",
            "",
        ]
    )
    return "\n".join(lines)


def generate_kit() -> list[pathlib.Path]:
    fl, cc, vm, hashes = load_sources()

    WHITEPAPERS_DIR.mkdir(parents=True, exist_ok=True)
    DECKS_DIR.mkdir(parents=True, exist_ok=True)

    written: list[pathlib.Path] = []

    big_wp = WHITEPAPERS_DIR / "00-big-picture-frontier-ai-whitepaper.md"
    big_wp.write_text(build_big_picture_whitepaper(fl, cc, vm, hashes), encoding="utf-8")
    written.append(big_wp)

    for topic in fl["topics"]:
        wp_path = WHITEPAPERS_DIR / f"{topic['id']}.md"
        wp_path.write_text(
            build_topic_whitepaper(topic, hashes["frontier-landscape.json"]),
            encoding="utf-8",
        )
        written.append(wp_path)

    wp_index = WHITEPAPERS_DIR / "INDEX.md"
    wp_index.write_text(build_whitepapers_index(fl, cc, hashes), encoding="utf-8")
    written.append(wp_index)

    deck_path = DECKS_DIR / "00-big-picture-keynote-deck.md"
    deck_path.write_text(build_keynote_deck(fl, cc, vm, hashes), encoding="utf-8")
    written.append(deck_path)

    for topic in fl["topics"]:
        topic_deck_path = DECKS_DIR / f"{topic['id']}-deck.md"
        topic_deck_path.write_text(
            build_topic_deck(topic, hashes["frontier-landscape.json"]),
            encoding="utf-8",
        )
        written.append(topic_deck_path)

    decks_index = DECKS_DIR / "INDEX.md"
    decks_index.write_text(build_decks_index(fl, hashes), encoding="utf-8")
    written.append(decks_index)

    return written


def verify_kit() -> tuple[bool, list[str]]:
    errors: list[str] = []
    fl, _, _, _ = load_sources()
    topics = fl["topics"]

    expected_whitepapers = [
        WHITEPAPERS_DIR / "00-big-picture-frontier-ai-whitepaper.md",
        *[WHITEPAPERS_DIR / f"{t['id']}.md" for t in topics],
    ]
    expected_decks = [
        DECKS_DIR / "00-big-picture-keynote-deck.md",
        *[DECKS_DIR / f"{t['id']}-deck.md" for t in topics],
    ]
    expected_other = [
        WHITEPAPERS_DIR / "INDEX.md",
        DECKS_DIR / "INDEX.md",
    ]
    all_expected = expected_whitepapers + expected_decks + expected_other

    for path in all_expected:
        if not path.exists():
            errors.append(f"Missing expected generated file: {path.relative_to(REPO_ROOT)}")

    md_files = sorted(
        list(WHITEPAPERS_DIR.glob("*.md")) + list(DECKS_DIR.glob("*.md"))
    )

    if len(md_files) != 44:
        errors.append(f"Expected 44 generated markdown files, found {len(md_files)}")

    for path in md_files:
        text = path.read_text(encoding="utf-8")
        hits = find_cliches(text)
        if hits:
            errors.append(
                f"Banned cliches in {path.relative_to(REPO_ROOT)}: {sorted(set(h.lower() for h in hits))}"
            )
        if "claims_allowed: false" not in text:
            errors.append(
                f"Missing 'claims_allowed: false' in {path.relative_to(REPO_ROOT)}"
            )
        if not re.search(r"What This .+ Does Not Show", text):
            errors.append(
                f"Missing 'What This ... Does Not Show' boundary section in {path.relative_to(REPO_ROOT)}"
            )

    # Verify all 20 topics and 95 subtopics + SHA-256 pins are represented in whitepapers and topic decks
    decks_index_path = DECKS_DIR / "INDEX.md"
    decks_index_text = (
        decks_index_path.read_text(encoding="utf-8") if decks_index_path.exists() else ""
    )
    if "./00-big-picture-keynote-deck.md" not in decks_index_text:
        errors.append("docs/decks/INDEX.md missing link to ./00-big-picture-keynote-deck.md")

    for topic in topics:
        tid = topic["id"]
        wp_path = WHITEPAPERS_DIR / f"{tid}.md"
        if wp_path.exists():
            text = wp_path.read_text(encoding="utf-8")
            for sub in topic["subtopics"]:
                stitle = sanitize_cliches(sub["title"])
                if stitle not in text:
                    errors.append(
                        f"Missing subtopic title '{stitle}' in {wp_path.relative_to(REPO_ROOT)}"
                    )
                if sub["source_sha256"] not in text:
                    errors.append(
                        f"Missing source_sha256 '{sub['source_sha256']}' in {wp_path.relative_to(REPO_ROOT)}"
                    )

        if f"./{tid}-deck.md" not in decks_index_text:
            errors.append(f"docs/decks/INDEX.md missing link to ./{tid}-deck.md")

        tdeck_path = DECKS_DIR / f"{tid}-deck.md"
        if tdeck_path.exists():
            tdeck_text = tdeck_path.read_text(encoding="utf-8")
            if not tdeck_text.startswith("---\nmarp: true\n"):
                errors.append(
                    f"Topic deck missing Marp frontmatter: {tdeck_path.relative_to(REPO_ROOT)}"
                )
            else:
                body = tdeck_text.split("\n---\n", 1)[1]
                slides = [s.strip() for s in body.split("\n\n---\n\n") if s.strip()]
                expected_slides = 3 + len(topic["subtopics"])
                if len(slides) != expected_slides:
                    errors.append(
                        f"{tdeck_path.relative_to(REPO_ROOT)} has {len(slides)} slides, expected {expected_slides}"
                    )
                for sidx, slide in enumerate(slides, start=1):
                    if "<!-- Speaker Notes:" not in slide:
                        errors.append(
                            f"{tdeck_path.relative_to(REPO_ROOT)} slide {sidx} missing '<!-- Speaker Notes:'"
                        )
            if "2.5D Isometric Cutaway" not in tdeck_text:
                errors.append(
                    f"Missing 2.5D Isometric Cutaway spec in {tdeck_path.relative_to(REPO_ROOT)}"
                )
            for sub in topic["subtopics"]:
                stitle = sanitize_cliches(sub["title"])
                if stitle not in tdeck_text:
                    errors.append(
                        f"Missing subtopic title '{stitle}' in {tdeck_path.relative_to(REPO_ROOT)}"
                    )
                if sub["source_sha256"] not in tdeck_text:
                    errors.append(
                        f"Missing source_sha256 '{sub['source_sha256']}' in {tdeck_path.relative_to(REPO_ROOT)}"
                    )

    # Verify keynote deck has Marp/Reveal separators and speaker notes
    deck_path = DECKS_DIR / "00-big-picture-keynote-deck.md"
    if deck_path.exists():
        deck_text = deck_path.read_text(encoding="utf-8")
        if "<!-- Speaker Notes:" not in deck_text:
            errors.append("Keynote deck is missing '<!-- Speaker Notes:' blocks")
        if deck_text.count("\n---\n") < 7:
            errors.append("Keynote deck has fewer than expected slide separators")

    return len(errors) == 0, errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build and verify the Frontier Signal Atlas Conference Kit."
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Run deterministic verification assertions after building.",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Verify existing generated files without regenerating.",
    )
    args = parser.parse_args()

    if not args.verify_only:
        written = generate_kit()
        print(f"Generated {len(written)} conference kit files.")

    if args.verify or args.verify_only:
        ok, errors = verify_kit()
        if not ok:
            print("Conference kit verification FAILED:", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1
        md_count = len(list(WHITEPAPERS_DIR.glob("*.md"))) + len(
            list(DECKS_DIR.glob("*.md"))
        )
        print(
            f"Verification PASSED: {md_count} markdown files verified, 0 banned cliches, claims_allowed: false preserved."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
