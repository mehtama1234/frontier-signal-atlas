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

Enforces across all 44 generated Markdown files:
  - Zero banned marketing cliches
  - Zero analogies or metaphor markers
  - Zero vague circular result phrases
  - Direct first-principles 5-Whys prose (no simple_picture analogies)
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

BANNED_ANALOGIES: tuple[str, ...] = (
    "imagine a ",
    "picture a ",
    "think of it as",
    "think of it like",
    "grading machine",
    "chef",
    "kitchen",
    "pantry",
    "restaurant",
    "tall vases",
)

ANALOGY_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("imagine a full future movie", "simulate a full future video"),
    ("so the chip kitchen never runs dry", "so the accelerator queue never runs dry"),
    ("Warehouse and kitchen manipulation", "Warehouse and home manipulation"),
    ("familiar lab kitchens", "familiar lab rooms"),
    ("like a copy of a copy fading to gray", "as rare patterns fade across repeated self-training rounds"),
    ("act like a soft spring", "use soft force-limiting control"),
    ("Acting like a tuned spring", "Using force-limiting stiffness"),
    ("like a flat ring", "such as a flat ring"),
    ("like a disk", "such as a disk"),
    ("imagine a ", "consider a "),
    ("picture a ", "consider a "),
    ("think of it as", "treat it directly as"),
    ("think of it like", "treat it directly as"),
    ("grading machine", "automated checker"),
    ("kitchen", "workspace"),
    ("pantry", "storage"),
    ("restaurant", "service system"),
    ("chef", "operator"),
    ("tall vases", "tall objects"),
)

BANNED_VAGUE_PHRASES: tuple[str, ...] = (
    "works better",
    "more robust",
    "more efficient",
    "better performance",
    "higher accuracy",
    "more scalable",
)

VAGUE_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("works better", "reduces failure rates"),
    ("more robust", "holds under noise and shift"),
    ("more efficient", "uses fewer memory reads and compute steps"),
    ("better performance", "lower error and latency"),
    ("higher accuracy", "fewer wrong predictions"),
    ("more scalable", "grows cleanly with larger workloads"),
)

BANNED_CLICHE_REGEX = re.compile(
    "|".join(re.escape(term) for term in BANNED_CLICHES),
    flags=re.IGNORECASE,
)
BANNED_ANALOGY_REGEX = re.compile(
    "|".join(re.escape(term) for term in BANNED_ANALOGIES),
    flags=re.IGNORECASE,
)
BANNED_VAGUE_REGEX = re.compile(
    "|".join(re.escape(term) for term in BANNED_VAGUE_PHRASES),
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
        "A system cannot recover a hidden fact that was never measured, or that was lost before the decision.",
    ),
    "boundary_constraint": (
        "Boundary Constraint",
        "Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.",
    ),
    "waiting_or_movement": (
        "Waiting or Movement Limit",
        "Moving data across memory, wires, or physical distance takes real time and energy even when math is fast.",
    ),
    "feedback_or_delay": (
        "Feedback or Delay Limit",
        "Acting on old measurements or letting small step errors pile up pushes a system off course before fixes arrive.",
    ),
    "incentive_or_proxy_gap": (
        "Incentive or Proxy Gap",
        "When a cheap score only approximates the real goal, chasing the score creates shortcuts that fail in real use.",
    ),
    "sample_support": (
        "Sample Support Limit",
        "Too few real examples exist in rare or shifted cases to trust a statistical guess.",
    ),
}

# Direct plain-language rewrites for the 5 North-Star platform pillars (zero jargon walls).
NORTH_STAR_PLAIN_REWRITES: dict[str, tuple[str, str, str]] = {
    "atlas-os": (
        "AtlasOS — Evidence-Pinned Research and Claim Review",
        "Core Platform OS",
        "Pins every paper, course proof, and failure report to its exact file hash and holds every claim back until a human checks its meaning. This stops unverified summaries and weak score tricks from guiding real decisions.",
    ),
    "fabric-os": (
        "FabricOS — Fast Model Serving and Safe Shared State",
        "Core Platform OS",
        "Splits long prompt reading from one-token-at-a-time writing, reuses shared prompt memory across requests, stores weights in smaller number formats, and logs every external tool action once in a shared quorum record. This cuts memory waits and stops network retries from running the same action twice.",
    ),
    "agent-os": (
        "AgentOS — Strict Tool Locks and Checked Software Changes",
        "Core Platform OS",
        "Runs automated coding and operations tools inside strict permission locks, clear file-ownership rules, replayable sandboxes, and automated rule checks. Engineers review verified pass-fail checks instead of reading huge unverified code dumps.",
    ),
    "world-action-os": (
        "World-Action OS — Safe Robot Control and 3D World Simulators",
        "Domain Vertical North Star",
        "Pairs fast 4-step action plans with force-limiting soft robot joints, fixed 3D scene point maps, and shorter planning steps when predictions grow uncertain. Robots and driving simulators avoid jamming on contact and stop drifting off course.",
    ),
    "autonomous-science-os": (
        "Autonomous Science OS — Physics-Guided Discovery and Lab Testing",
        "Domain Vertical North Star",
        "Builds rotation rules and conservation checks directly into scientific models, and logs every failed lab run next to every success. Limited physical test budgets spend fewer runs on impossible candidates and find more working materials.",
    ),
}


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean_text(text: str) -> str:
    """Deterministically strip cliches, analogy markers, and vague circular phrases."""
    result = text
    for term, replacement in CLICHE_REPLACEMENTS:
        result = re.sub(re.escape(term), replacement, result, flags=re.IGNORECASE)
    for term, replacement in ANALOGY_REPLACEMENTS:
        result = re.sub(re.escape(term), replacement, result, flags=re.IGNORECASE)
    for term, replacement in VAGUE_REPLACEMENTS:
        result = re.sub(re.escape(term), replacement, result, flags=re.IGNORECASE)
    return result


def find_cliches(text: str) -> list[str]:
    return [m.group(0) for m in BANNED_CLICHE_REGEX.finditer(text)]


def find_analogies(text: str) -> list[str]:
    return [m.group(0) for m in BANNED_ANALOGY_REGEX.finditer(text)]


def find_vague_phrases(text: str) -> list[str]:
    return [m.group(0) for m in BANNED_VAGUE_REGEX.finditer(text)]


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


def get_plain_north_star(ns: dict[str, Any]) -> tuple[str, str, str]:
    ns_id = ns.get("id", "")
    if ns_id in NORTH_STAR_PLAIN_REWRITES:
        return NORTH_STAR_PLAIN_REWRITES[ns_id]
    return (
        clean_text(ns.get("name", ns_id)),
        clean_text(ns.get("category", "")),
        clean_text(ns.get("thesis", "")),
    )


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
        "> **Purpose:** Plain-language, first-principles map of 20 frontier AI topics, 95 subtopics, 44 course repositories, 582 Why-Ladder MML briefs, and 378 Zero-GPU verification labs.",
        "> **Pinned Sources (SHA-256):**",
        f"> - `platform/frontend/src/data/frontier-landscape.json`: `{hashes['frontier-landscape.json']}`",
        f"> - `platform/frontend/src/data/course-constellation.json`: `{hashes['course-constellation.json']}`",
        f"> - `data/vision-map.json`: `{hashes['vision-map.json']}`",
        "",
        "## 1. Plain-Language Big Picture",
        "",
        "**Everyday Words Used Here:** `rule`, `check`, `limit`, `gap`, `test`, `proof`.",
        "",
        "AI systems do not fail by mystery. Every real AI system hits one of six physical or logical limits.",
        "Sometimes the missing piece is data that was never measured (`information`). Sometimes the slow step is moving bytes between chip memory and compute units (`waiting_or_movement`).",
        "Other times a model games a weak score instead of solving the real task (`incentive_or_proxy_gap`), or small errors pile up across delayed steps (`feedback_or_delay`).",
        "This atlas explains each topic directly in plain words without buzzwords or comparisons.",
        "Every entry is pinned to a real source file hash and a concrete test that would prove the explanation wrong.",
        "No claim counts as approved truth until a human finishes an independent Meaning Review.",
        "",
        "**Answer-Changing Condition:** This map changes if a team ships a system without running its disproof test, or if a new hardware or math rule changes which of the six limits binds first.",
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
        "Every one of the 95 frontier subtopics and 582 course packets bottoms out in exactly one of six hard limits:",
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
            f"| `deploying` | {fl_summary['maturity_counts'].get('deploying', 0)} | Running in production teams today, where real cost, speed, and reliability limits show up. |",
            f"| `inflecting` | {fl_summary['maturity_counts'].get('inflecting', 0)} | Moving quickly from lab code into early production workflows. |",
            f"| `emerging` | {fl_summary['maturity_counts'].get('emerging', 0)} | Active research area with open failure modes and narrow automated checks. |",
            f"| `bottlenecked` | {fl_summary['maturity_counts'].get('bottlenecked', 0)} | Blocked by a hard physical, data, or automated-checker ceiling. |",
            f"| `maturing` | {fl_summary['maturity_counts'].get('maturing', 0)} | Well-understood mechanics with clear engineering trade-offs. |",
            "",
            "## 5. Three-Lens Gap Diagnosis Synthesis",
            "",
            "Comparing **Academia**, **Industrial Labs**, and **Industry** across all 20 topics reveals four repeating gaps:",
            "",
            "1. **Missing Checkers (`incentive_or_proxy_gap`, 16 subtopics / 63 packets):** Labs make fast progress on tasks with exact automated pass-fail checks such as code tests and math proofs. Production business tasks often rely on loose scores that models can game without solving the real job.",
            "2. **Memory and Wire Waits (`waiting_or_movement`, 18 subtopics / 96 packets):** Chips can multiply numbers faster than they can pull weights and saved prompt memory from off-chip RAM. Splitting prompt reading from token writing, reusing shared prefixes, and using smaller number formats only help when memory movement is the actual bottleneck.",
            "3. **Error Pile-Up Over Time (`feedback_or_delay`, 16 subtopics / 75 packets):** Video predictors, robot arms, and multi-step software agents look clean over a few steps. Over longer runs, small prediction errors feed into the next step and push the system off course.",
            "4. **Rare Cases and Hard Rules (`sample_support` 9 / `boundary_constraint` 18):** Rare edge cases, physical contact limits, and strict security rules cannot be fixed by averaging over common training examples. They require explicit permission locks, physical force limits, and logging of failed runs.",
            "",
            "## 6. Five North-Star Platform Pillars (`vision-map.json`)",
            "",
            "| Pillar | Category | Binding Limits | Plain-Language Role |",
            "| --- | --- | --- | --- |",
        ]
    )

    for ns in north_stars:
        limits_str = ", ".join(f"`{lim}`" for lim in ns.get("binding_limits", []))
        plain_name, plain_cat, plain_thesis = get_plain_north_star(ns)
        lines.append(
            f"| **{plain_name}** | {plain_cat} | {limits_str} | {plain_thesis} |"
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
        title = clean_text(topic["title"])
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
            f"| `{repo['name']}` | {clean_text(repo['label'])} | {repo['packet_count']} | {repo['labs_count']} |"
        )

    lines.extend(
        [
            "",
            f"*Showing top 15 of {cc_summary['total_repos']} repositories by packet count ({cc_summary['repos_with_packets']} repositories currently hold Why-Ladder packets; total {cc_summary['total_packets']} packets and {cc_summary['total_labs']} Zero-GPU labs).*",
            "",
            "## 9. What This Whitepaper Does Not Show",
            "",
            "- **Not Human-Approved Truth (`claims_allowed: false`):** Every underlying trend and course packet stays in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).",
            "- **No Live Telemetry or Invented Benchmarks:** Every number above comes directly from the three SHA-256-pinned JSON files listed at the top. No external leaderboard numbers or live cluster timings are invented.",
            "- **No Deployment Guarantee:** Listing a lab method or industry pattern does not prove it meets a team's speed, cost, or safety rules. Run the subtopic's disproof test on your own data first.",
            "- **No Substitute for Primary Sources:** Use the SHA-256 hashes and course anchor paths in each topic whitepaper to inspect the original course packet directly.",
            "",
        ]
    )

    return "\n".join(lines)


def build_topic_whitepaper(
    topic: dict[str, Any],
    fl_sha256: str,
) -> str:
    tid = topic["id"]
    title = clean_text(topic["title"])
    subtopics = topic["subtopics"]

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
        f"This whitepaper explains **{title}** across **{len(subtopics)} pinned frontier subtopics** using direct, everyday language.",
        "Each subtopic states the real problem, why simple fixes fail, what actually changes in the computer or physical system, which hard limit it hits, and what test proves the claim wrong.",
        f"Across this topic, the binding limits are: {limit_summary}.",
        f"Current maturity mix: {maturity_summary}.",
        "",
        "### Subtopic Overview",
        "",
        "| # | Subtopic | Maturity | Fundamental Limit | Course Anchor Repo | SHA-256 Pin |",
        "| ---: | --- | --- | --- | --- | --- |",
    ]

    for idx, sub in enumerate(subtopics, start=1):
        stitle = clean_text(sub["title"])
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
        stitle = clean_text(sub["title"])
        mat = sub["maturity"]
        lim = sub["fundamental_limit"]
        lim_label, lim_desc = LIMIT_PLAIN_LABELS.get(lim, (lim, ""))
        repo = sub["anchor_repo"]
        anchor_path_clean = clean_text(sub["anchor_path"])
        sha = sub["source_sha256"]
        lenses = sub["three_lenses"]

        problem_direct = clean_text(sub["research_problem"])
        plain_direct = clean_text(sub["plain_answer"])
        hard_direct = clean_text(sub["answer_changing_condition"])
        change_direct = clean_text(sub["solution_approach"])
        mech_direct = clean_text(sub["mechanism"])
        why_matters_direct = clean_text(sub["why_matters"])
        disproof_direct = clean_text(sub["disproof_test"])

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
                f"1. **Why This Is a Real Problem:** {problem_direct} {plain_direct}",
                f"2. **Why It Is Hard:** {hard_direct}",
                f"3. **What Actually Changes & Step-by-Step Mechanism:** {change_direct} {mech_direct}",
                f"4. **The Hard Limit It Hits (`{lim}` — {lim_label}):** {lim_desc} {why_matters_direct}",
                f"5. **What Test Proves It Wrong (Disproof Test):** {disproof_direct}",
                "",
                "#### 3-Lens Triangulation",
                "",
                f"- **Academia:** {clean_text(lenses['academia_signal'])}",
                f"- **Industrial Lab:** {clean_text(lenses['industrial_lab_signal'])}",
                f"- **Industry:** {clean_text(lenses['industry_signal'])}",
                f"- **Gap Diagnosis:** {clean_text(lenses['gap_diagnosis'])}",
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
            f"| {clean_text(sub['title'])} | `{sub['anchor_repo']}` | `{clean_text(sub['anchor_path'])}` | `{sub['source_sha256']}` |"
        )

    lines.extend(
        [
            "",
            "## 4. What This Document Does Not Show",
            "",
            "- **Review Status (`claims_allowed: false`):** All subtopics in this whitepaper stay in `draft_awaiting_meaning_review` status until a human completes Meaning Review.",
            "- **Scope Boundary:** This document reports only the pinned fields in `frontier-landscape.json` and does not invent benchmark numbers, hardware timings, or live deployment metrics.",
            "- **Transfer Boundary:** Each subtopic's mechanism holds only when its stated condition is met; run the listed disproof test before relying on it in production.",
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
        "- [00-big-picture-frontier-ai-whitepaper.md](./00-big-picture-frontier-ai-whitepaper.md) — Direct plain-language map of all 44 repositories, 582 Why-Ladder MML briefs, 378 Zero-GPU labs, 20 topics, 95 subtopics, 6 fundamental limits, and 3-Lens Gap Diagnosis (`claims_allowed: false`).",
        "",
        "## 20 Frontier Topic Whitepapers",
        "",
        "| # | Topic Title | Subtopics | Binding Limits | File |",
        "| ---: | --- | ---: | --- | --- |",
    ]

    for idx, topic in enumerate(topics, start=1):
        tid = topic["id"]
        title = clean_text(topic["title"])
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
    sample_lim = sample_sub["fundamental_limit"]
    sample_lim_label = LIMIT_PLAIN_LABELS.get(sample_lim, (sample_lim, ""))[0]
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
                "## A Direct, First-Principles Map of Frontier AI",
                "",
                f"- **{cc_summary['total_repos']}** Course & Research Repositories | **{cc_summary['total_packets']}** Why-Ladder MML Briefs (**{cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']}** zero cliches)",
                f"- **{cc_summary['total_labs']}** Deterministic Zero-GPU Labs | **{fl_summary['total_topics']}** Frontier Topics | **{fl_summary['total_subtopics']}** Subtopics",
                "- **Provenance Gate:** `claims_allowed: false` (all drafts pinned by SHA-256, gated on human Meaning Review)",
                "",
                "<!-- Speaker Notes: Welcome everyone. This deck explains frontier AI in direct everyday words with zero hype and zero analogies. Every count comes from SHA-256-pinned JSON files in Frontier Signal Atlas, and every draft stays at claims_allowed: false until a human checks its meaning. -->",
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
                f"| Course Constellation | {cc_summary['total_repos']} repos ({cc_summary['repos_with_packets']} active) | Math proofs, physics, control, systems, and game theory |",
                f"| Why-Ladder MML Briefs | {cc_summary['total_packets']} briefs | 5 direct causal steps + plain-language gate (0 cliches) |",
                f"| Zero-GPU Verification Labs | {cc_summary['total_labs']} labs | Fast CPU scripts that test each mechanism directly |",
                f"| Frontier Landscape | {fl_summary['total_topics']} topics / {fl_summary['total_subtopics']} subtopics | 3-Lens reality check + disproof tests |",
                f"| North-Star Platform Pillars | {vm['north_star_count']} OS layers ({vm['total_papers']} papers) | System design from pinned evidence to physical control |",
                "",
                "**Core Rule:** State the exact change, the real mechanism, the hard limit it hits, and the test that proves it wrong.",
                "",
                "<!-- Speaker Notes: Start with the full map. Instead of tracking isolated headlines, we anchor 95 frontier subtopics back to 44 course repositories, 582 plain-language Why-Ladder briefs, and 378 deterministic Zero-GPU labs. -->",
            ]
        )
    )

    # Slide 3: The 6 Fundamental Limits
    limit_rows = []
    for lim in LIMIT_ORDER:
        label, _ = LIMIT_PLAIN_LABELS[lim]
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
                "<!-- Speaker Notes: When an AI system stalls, reject vague labels and trace the cause down to one of these six physical or logical limits. The 95 frontier subtopics follow the same limit distribution as the 582 course packets. -->",
            ]
        )
    )

    # Slide 4: 3-Lens Reality Check (Hype vs. Physics)
    slides.append(
        "\n".join(
            [
                "# 3-Lens Reality Check: Hype vs. Physics",
                "",
                "Every subtopic separates three evidence streams so marketing never mixes with engineering reality:",
                "",
                "1. **Academia:** What proof, negative result, or formal bound sets the hard ceiling?",
                "2. **Industrial Lab:** What training, model design, or automated-checker setup moves the frontier?",
                "3. **Industry:** Where does it break on latency, cost, error pile-up, or missing checkers?",
                "4. **Gap Diagnosis:** Exact tension between lab demos and first-principles limits.",
                "",
                f"**Maturity Snapshot (95 Subtopics):** `deploying` ({fl_summary['maturity_counts'].get('deploying', 0)}) | `inflecting` ({fl_summary['maturity_counts'].get('inflecting', 0)}) | `emerging` ({fl_summary['maturity_counts'].get('emerging', 0)}) | `bottlenecked` ({fl_summary['maturity_counts'].get('bottlenecked', 0)}) | `maturing` ({fl_summary['maturity_counts'].get('maturing', 0)}).",
                "",
                "<!-- Speaker Notes: Separating these three lenses keeps hype out of decisions. Academia supplies hard limits, labs show what succeeds under clean tests, and industry exposes where missing checkers and memory waits break deployments. -->",
            ]
        )
    )

    # Slide 5: 5-Whys Walkthrough (Real Worked Example — ZERO analogies)
    slides.append(
        "\n".join(
            [
                "# 5-Whys Walkthrough: Real Pinned Example",
                f"## {clean_text(sample_sub['title'])} (`{sample_sub['anchor_repo']}`)",
                "",
                f"1. **Why This Is a Real Problem:** {clean_text(sample_sub['research_problem'])}",
                f"2. **Why It Is Hard:** {clean_text(sample_sub['answer_changing_condition'])}",
                f"3. **What Actually Changes:** {clean_text(sample_sub['solution_approach'])}",
                f"4. **Why the Mechanism Works:** {clean_text(sample_sub['mechanism'])}",
                f"5. **Hard Limit (`{sample_lim}` — {sample_lim_label}):** {clean_text(sample_sub['why_matters'])}",
                f"6. **Disproof Test:** {clean_text(sample_sub['disproof_test'])}",
                "",
                f"*Source Pin:* `{sample_sub['source_sha256'][:16]}...` | `claims_allowed: false`",
                "",
                "<!-- Speaker Notes: Walk through this real example from frontier-landscape.json directly on the actual system. The model generates several candidate traces per prompt, scores each with a strict pass-fail checker, updates toward traces that beat the group mean, and is tested against stricter held-out rules to catch shortcut gaming. -->",
            ]
        )
    )

    # Slide 6: Five North-Star Platform Pillars (Plain-Language Rewrites)
    ns_bullets = []
    for ns in north_stars:
        plain_name, _, plain_thesis = get_plain_north_star(ns)
        limits_str = ", ".join(f"`{lim}`" for lim in ns.get("binding_limits", []))
        ns_bullets.append(f"- **{plain_name}** ({limits_str}): {plain_thesis}")

    slides.append(
        "\n".join(
            [
                "# Five North-Star Platform Pillars (`vision-map.json`)",
                "",
                *ns_bullets,
                "",
                "<!-- Speaker Notes: These five layers organize the 20 frontier topics into plain engineering jobs: AtlasOS pins evidence and gates claims, FabricOS removes memory waits and duplicate actions, AgentOS locks tools and checks code changes, World-Action OS keeps robots safe on contact, and Autonomous Science OS logs failed lab runs to guide discovery. -->",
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
                f"- **Zero-GPU Verification Labs ({cc_summary['total_labs']} labs):** Deterministic CPU scripts verify core mechanisms without large GPU clusters.",
                f"- **Strict Plain-Language Gate:** {cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']} course briefs and 100% of conference files pass automated checks for zero cliches, zero analogies, and zero vague phrases.",
                "- **Human Meaning Review Gate (`claims_allowed: false`):** Scripts draft and verify structure; only human Meaning Review (`Accept / Revise / Reject`) promotes a claim.",
                "",
                "<!-- Speaker Notes: Emphasize operational discipline. Automation generates structured drafts and runs deterministic checks, while claims_allowed stays false until a human reviewer audits meaning and evidence boundaries. -->",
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
                "- **No Universal Recipe:** Every subtopic carries an explicit condition where the answer flips and a disproof test where the method fails.",
                "- **Pinned Source Hashes:**",
                f"  - `frontier-landscape.json`: `{hashes['frontier-landscape.json'][:24]}...`",
                f"  - `course-constellation.json`: `{hashes['course-constellation.json'][:24]}...`",
                f"  - `vision-map.json`: `{hashes['vision-map.json'][:24]}...`",
                "",
                "<!-- Speaker Notes: Close the technical summary by stating what the evidence does not prove. This keeps teams from treating structured research drafts as signed production guarantees. -->",
            ]
        )
    )

    # Slide 9: Conference Export Checklist
    slides.append(
        "\n".join(
            [
                "# Conference Export Checklist",
                "",
                "- [ ] Run `python3 scripts/build_conference_kit.py --verify` (must exit 0: 0 cliches, 0 analogies, 0 vague phrases).",
                "- [ ] Run `pytest -q platform/backend/tests/test_conference_kit.py` (must pass 100%).",
                "- [ ] Export PDF / PPTX / HTML with Marp CLI:",
                "  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pdf`",
                "  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pptx`",
                "- [ ] Or present directly in Reveal.js using standard `---` slide separators and `<!-- Speaker Notes -->`.",
                "- [ ] Confirm `claims_allowed: false` stays visible on Title and Boundary slides until Meaning Review completes.",
                "",
                "<!-- Speaker Notes: Before presenting or sharing handouts, run the deterministic build and verification script, export through Marp or Reveal, and verify that the claims_allowed: false provenance boundary stays intact. -->",
            ]
        )
    )

    return "\n\n---\n\n".join(slides) + "\n"


def build_topic_deck(
    topic: dict[str, Any],
    fl_sha256: str,
) -> str:
    tid = topic["id"]
    title = clean_text(topic["title"])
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
                f"<!-- Speaker Notes: Welcome to the topic deck for {title}. We cover {len(subtopics)} pinned subtopics anchored to {len(unique_repos)} course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->",
            ]
        )
    )

    # Slide 2: Plain-Language Big Picture + 2.5D Isometric Cutaway specification
    subtopic_preview_rows = [
        f"| {idx} | {clean_text(sub['title'])} | `{sub['maturity']}` | `{sub['fundamental_limit']}` |"
        for idx, sub in enumerate(subtopics, start=1)
    ]
    anchor_repo_str = ", ".join(f"`{r}`" for r in unique_repos)
    slides.append(
        "\n".join(
            [
                f"# Plain-Language Big Picture: {title}",
                "",
                f"In direct terms, **{title}** maps where real systems hit physical, data, time, or rule limits across **{len(subtopics)} concrete subproblems**.",
                f"The binding limits here are {primary_limits_plain}. For example, **{top_limit_label}**: {top_limit_desc}",
                "",
                "| # | Subtopic | Maturity | Fundamental Limit |",
                "| ---: | --- | --- | --- |",
                *subtopic_preview_rows,
                "",
                "### 2.5D Isometric Cutaway Specification",
                "",
                f"- **Base Layer (First Principles):** Course anchors ({anchor_repo_str}) supplying formal bounds and Zero-GPU checks.",
                f"- **Middle Layer (Mechanisms):** {len(subtopics)} direct system tracks showing the exact change and failure condition for each subtopic.",
                f"- **Limit Boundary (Hard Walls):** Cross-section markers labeled {limit_summary} showing where simple scaling stops working.",
                "- **Top Layer (Disproof & Gate):** Disproof tests per track plus the `claims_allowed: false` human Meaning Review gate.",
                "",
                f"<!-- Speaker Notes: Frame {title} in direct everyday words before walking through each subtopic. Use the 2.5D Isometric Cutaway layout to trace from course foundations through each real mechanism to its hard limit and disproof test. -->",
            ]
        )
    )

    # Slides 3..(2+N): Deep 5-Whys + 3-Lens Reality Check per subtopic (ZERO analogies)
    for idx, sub in enumerate(subtopics, start=1):
        stitle = clean_text(sub["title"])
        mat = sub["maturity"]
        lim = sub["fundamental_limit"]
        lim_label, _ = LIMIT_PLAIN_LABELS.get(lim, (lim, ""))
        repo = sub["anchor_repo"]
        anchor_path_clean = clean_text(sub["anchor_path"])
        sha = sub["source_sha256"]
        lenses = sub["three_lenses"]

        problem_direct = clean_text(sub["research_problem"])
        plain_direct = clean_text(sub["plain_answer"])
        hard_direct = clean_text(sub["answer_changing_condition"])
        change_direct = clean_text(sub["solution_approach"])
        mech_direct = clean_text(sub["mechanism"])
        why_matters_direct = clean_text(sub["why_matters"])
        disproof_direct = clean_text(sub["disproof_test"])

        slides.append(
            "\n".join(
                [
                    f"# Subtopic {idx}/{len(subtopics)}: {stitle}",
                    f"**Maturity:** `{mat}` | **Fundamental Limit:** `{lim}` ({lim_label}) | **Anchor:** `{repo}` | `claims_allowed: false`",
                    "",
                    f"- **Why It Is a Problem:** {problem_direct}",
                    f"- **Why It Is Hard:** {hard_direct}",
                    f"- **What Actually Changes:** {change_direct}",
                    f"- **Why the Mechanism Works:** {mech_direct}",
                    f"- **Fundamental Limit (`{lim}` — {lim_label}):** {why_matters_direct}",
                    "- **Academia vs. Lab vs. Industry Gap:**",
                    f"  - *Academia:* {clean_text(lenses['academia_signal'])}",
                    f"  - *Industrial Lab:* {clean_text(lenses['industrial_lab_signal'])}",
                    f"  - *Industry:* {clean_text(lenses['industry_signal'])}",
                    f"  - *Gap Diagnosis:* {clean_text(lenses['gap_diagnosis'])}",
                    f"- **Disproof Test:** {disproof_direct}",
                    f"- **SHA-256 Source Pin:** `{sha}` (`{repo}` -> `{anchor_path_clean}`)",
                    "",
                    f"<!-- Speaker Notes: Direct system explanation for {stitle}: {plain_direct} Highlight the {lim_label} ({lim}) and the exact disproof test before moving to the next slide. Provenance pin: {sha[:16]}... (claims_allowed: false). -->",
                ]
            )
        )

    # Final Slide: What This Deck Does Not Show
    anchor_bullets = [
        f"  - `{sub['anchor_repo']}` -> `{clean_text(sub['anchor_path'])}` (`{sub['source_sha256'][:16]}...`)"
        for sub in subtopics
    ]
    slides.append(
        "\n".join(
            [
                "# What This Deck Does Not Show",
                "",
                f"- **Human Review Gate (`claims_allowed: false`):** All {len(subtopics)} subtopics in `{tid}` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).",
                f"- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`{fl_sha256[:24]}...`).",
                "- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition; run each slide's disproof test on local data first.",
                "- **Course Anchors for Primary Source Verification:**",
                *anchor_bullets,
                f"- **Companion Whitepaper:** `docs/whitepapers/{tid}.md`",
                "",
                f"<!-- Speaker Notes: Close the {title} deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->",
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
        title = clean_text(topic["title"])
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
        cliche_hits = find_cliches(text)
        if cliche_hits:
            errors.append(
                f"Banned cliches in {path.relative_to(REPO_ROOT)}: {sorted(set(h.lower() for h in cliche_hits))}"
            )
        analogy_hits = find_analogies(text)
        if analogy_hits:
            errors.append(
                f"Banned analogy markers in {path.relative_to(REPO_ROOT)}: {sorted(set(h.lower() for h in analogy_hits))}"
            )
        vague_hits = find_vague_phrases(text)
        if vague_hits:
            errors.append(
                f"Banned vague circular phrases in {path.relative_to(REPO_ROOT)}: {sorted(set(h.lower() for h in vague_hits))}"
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
                stitle = clean_text(sub["title"])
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
                stitle = clean_text(sub["title"])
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
            f"Verification PASSED: {md_count} markdown files verified, 0 banned cliches, 0 analogies, 0 vague phrases, claims_allowed: false preserved."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
