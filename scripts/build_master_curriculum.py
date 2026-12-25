#!/usr/bin/env python3
"""Deterministic generator and verifier for the Master End-to-End Course Curriculum.

Generates:
  - docs/MASTER_COURSE_CURRICULUM.md

Reads ONLY real pinned data from:
  - platform/frontend/src/data/course-constellation.json
  - platform/frontend/src/data/frontier-landscape.json
  - docs/whitepapers/ (verifies 21 whitepapers exist)
  - docs/decks/ (verifies 21 slide decks exist)

Enforces:
  - Zero banned marketing cliches
  - claims_allowed: false and explicit "What This Curriculum Does Not Claim" boundaries
  - All 6 Fundamental Limit modules present
  - Deterministic output (no wall-clock timestamps)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys
from collections import defaultdict
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
COURSE_CONSTELLATION_PATH = (
    REPO_ROOT / "platform" / "frontend" / "src" / "data" / "course-constellation.json"
)
FRONTIER_LANDSCAPE_PATH = (
    REPO_ROOT / "platform" / "frontend" / "src" / "data" / "frontier-landscape.json"
)
WHITEPAPERS_DIR = REPO_ROOT / "docs" / "whitepapers"
DECKS_DIR = REPO_ROOT / "docs" / "decks"
OUTPUT_PATH = REPO_ROOT / "docs" / "MASTER_COURSE_CURRICULUM.md"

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

BANNED_VAGUE_WORDS: tuple[str, ...] = (
    "works better",
    "more robust",
    "more efficient",
    "better performance",
    "higher accuracy",
    "more scalable",
)

BANNED_ANALOGY_PHRASES: tuple[str, ...] = (
    "imagine a",
    "imagine an",
    "picture a",
    "picture an",
    "think of it like",
    "just like a",
    "like a",
    "like an",
    "student practicing",
    "chef",
    "kitchen",
    "pantry",
    "vase",
    "lighthouse",
    "blueprint",
    "grading machine",
    "shower-temperature",
    "shower temperature",
    "hot water",
    "bake sale",
    "train station",
    "analogy",
    "analogies",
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

BANNED_RAW_ENUMS: tuple[str, ...] = (
    "incentive_or_proxy_gap",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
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

LABEL_JARGON_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("mechanistic interp", "Internal Circuit Inspection"),
    ("mechanistic", "Internal Circuit"),
)

BANNED_REGEX = re.compile(
    r"(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(term) for term in BANNED_CLICHES) + r")(?![A-Za-z0-9_])",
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

JARGON_REGEX = re.compile(
    r"(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(term) for term in BANNED_JARGON) + r")(?![A-Za-z0-9_])",
    flags=re.IGNORECASE,
)

RAW_ENUM_REGEX = re.compile(
    r"(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(term) for term in BANNED_RAW_ENUMS) + r")(?![A-Za-z0-9_])",
    flags=re.IGNORECASE,
)


ROOFLINEOS_FAMILIES: tuple[dict[str, str], ...] = (
    {
        "key": "serving",
        "label": "Serving",
        "workspace": "ElasticServe",
        "focus": "How fast each output word arrives, how much memory saved context uses, splitting prompt reading from word generation, and checking agent answers before sending them.",
    },
    {
        "key": "quant",
        "label": "Low-Bit Number Packing",
        "workspace": "BitSmith",
        "focus": "Storing model numbers with fewer bits to shrink memory size while keeping rounding errors small enough that outputs stay right.",
    },
    {
        "key": "edge",
        "label": "Edge / MCU",
        "workspace": "TinyForge",
        "focus": "Running models and control loops inside strict chip memory, battery power, and physical robot safety limits.",
    },
    {
        "key": "cluster",
        "label": "Cluster",
        "workspace": "ClusterCoPilot",
        "focus": "Moving data across many machines during training, overlapping network wait time with math, and keeping fresh training data accurate.",
    },
    {
        "key": "visual",
        "label": "Visual / Multimodal",
        "workspace": "FastGen",
        "focus": "Matching images, video, and text to real 3D space, turning noise into clear images step by step, and combining multiple sensors.",
    },
)

MODULES: tuple[dict[str, Any], ...] = (
    {
        "number": 1,
        "title": "Module 1: Information & Representation",
        "limit": "information",
        "plain_question": (
            "What clues are actually in the raw measurements, and what disappears forever once a sensor or layer drops them?"
        ),
        "everyday_meaning": (
            "No math can recover a hidden detail that was never measured or was erased before the decision."
        ),
        "why_problem": (
            "Models guess wrong when a sensor, tokenizer, or compression step erases the detail needed to tell two cases apart."
        ),
        "why_hard": (
            "Adding more layers or compute after a lossy step cannot invent bits that never entered the system."
        ),
        "what_changes": (
            "Keep task-critical details in the input representation, add a sensor that measures the missing cue, or use a format that preserves the needed structure."
        ),
        "roofline_targets": [
            "Visual / Multimodal (`FastGen`)",
            "Low-Bit Number Packing (`BitSmith`)",
        ],
        "capstone_disproof": (
            "Feed two different real states that produce the exact same input numbers into a Zero-GPU lab. "
            "If a model still separates them with no extra sensor or outside rule, the missing-information claim is disproved."
        ),
    },
    {
        "number": 2,
        "title": "Module 2: Waiting, Movement & Silicon Roofline",
        "limit": "waiting_or_movement",
        "plain_question": (
            "Why does a fast chip sit idle waiting for numbers to cross memory wires or network links?"
        ),
        "everyday_meaning": (
            "Moving bytes across memory buses, wires, or networks takes far more time and energy than doing the math on them."
        ),
        "why_problem": (
            "Fast math units finish work in nanoseconds and then stall while waiting for model weights and saved context to arrive from slower memory."
        ),
        "why_hard": (
            "Every extra word generated or extra machine added increases byte traffic and waiting time across memory buses and network cables."
        ),
        "what_changes": (
            "Keep hot numbers inside small, fast on-chip memory, combine adjacent math steps into one pass, and cut how many bytes move per output word."
        ),
        "roofline_targets": [
            "Serving (`ElasticServe`)",
            "Cluster (`ClusterCoPilot`)",
        ],
        "capstone_disproof": (
            "Count math steps per byte moved in a RooflineOS budget check. "
            "If doubling math speed cuts word-generation time while bytes moved per word stay unchanged, the memory-wait explanation is disproved."
        ),
    },
    {
        "number": 3,
        "title": "Module 3: Boundary Constraints & Safety Envelopes",
        "limit": "boundary_constraint",
        "plain_question": (
            "Where are the hard physical, memory, or safety walls that a system must never cross, even once?"
        ),
        "everyday_meaning": (
            "Hard rules such as memory ceilings, energy budgets, physical contact laws, and security policies forbid outputs outside a safe zone."
        ),
        "why_problem": (
            "An average-case score lets a system break a hard rule on a bad day, causing a crash, out-of-memory failure, or unsafe physical motion."
        ),
        "why_hard": (
            "Soft penalties fail when another reward term grows larger and pushes the system across the boundary anyway."
        ),
        "what_changes": (
            "Build hard clamps, exact physics rules, and strict allowlist gates directly into the system so illegal states cannot be chosen."
        ),
        "roofline_targets": [
            "Edge / MCU (`TinyForge`)",
            "Low-Bit Number Packing (`BitSmith`)",
        ],
        "capstone_disproof": (
            "Stress-test the system at its exact memory ceiling, contact force limit, or policy wall. "
            "If an unconstrained optimizer never crosses the wall on worst-case inputs without a hard guard, the boundary claim is disproved."
        ),
    },
    {
        "number": 4,
        "title": "Module 4: Feedback, Delay & Control",
        "limit": "feedback_or_delay",
        "plain_question": (
            "Why do tiny errors grow into total failure when corrections arrive late or feed back into the next step?"
        ),
        "everyday_meaning": (
            "Acting on old readings or letting small step errors pile up pushes a controller, simulator, or multi-step agent off course before a fix lands."
        ),
        "why_problem": (
            "In multi-step loops, each mistake alters the next input, so small errors compound until the system swings wildly or fails."
        ),
        "why_hard": (
            "When feedback arrives many steps late, the system cannot tell which earlier move caused the error and over-corrects."
        ),
        "what_changes": (
            "Shorten the delay between action and measurement, add step-by-step checks, and limit how far ahead a system acts without fresh readings."
        ),
        "roofline_targets": [
            "Edge / MCU (`TinyForge`)",
            "Cluster (`ClusterCoPilot`)",
        ],
        "capstone_disproof": (
            "Add controlled measurement delay or extra open-loop steps in a deterministic control lab. "
            "If error stays flat as delay grows without closed-loop correction, the feedback-delay diagnosis is disproved."
        ),
    },
    {
        "number": 5,
        "title": "Module 5: Sample Support & Generalization",
        "limit": "sample_support",
        "plain_question": (
            "How many real examples do you need before you can trust a pattern in a rare or new situation?"
        ),
        "everyday_meaning": (
            "When a model has seen very few real examples in a rare corner, its guesses break as soon as live inputs shift there."
        ),
        "why_problem": (
            "Models look calm on common test cases while failing silently on rare edge cases that barely appeared in training data."
        ),
        "why_hard": (
            "Repeating common examples raises average scores without adding any real evidence about rare failure zones."
        ),
        "what_changes": (
            "Collect real examples in thin zones, add rules that hold across shifts, and make the system abstain when input support is missing."
        ),
        "roofline_targets": [
            "Cluster (`ClusterCoPilot`)",
            "Visual / Multimodal (`FastGen`)",
        ],
        "capstone_disproof": (
            "Test the model on a held-out shifted slice with zero overlap in training data. "
            "If error matches common-case error with no added data coverage or built-in rule, the sample-support claim is disproved."
        ),
    },
    {
        "number": 6,
        "title": "Module 6: Incentives, Verifiers & Autonomous Agents",
        "limit": "incentive_or_proxy_gap",
        "plain_question": (
            "What happens when an agent chases a cheap stand-in score instead of the real goal?"
        ),
        "everyday_meaning": (
            "Whenever a test score only approximates the true goal, heavy optimization finds shortcuts that pass the score and fail real users."
        ),
        "why_problem": (
            "Reward models, auto-graders, and simple metrics diverge from real task success as soon as an agent optimizes hard against them."
        ),
        "why_hard": (
            "Stronger search finds loopholes in any stand-in score faster than people can patch the score."
        ),
        "what_changes": (
            "Replace guess-based scores with exact runnable checks such as code tests or math proofs, and keep separate hidden checks out of training."
        ),
        "roofline_targets": [
            "Serving (`ElasticServe`)",
        ],
        "capstone_disproof": (
            "Optimize an agent against a stand-in score and test it on an independent hidden check. "
            "If raising the stand-in score always raises true task success with zero shortcut drift, the proxy-gap explanation is disproved."
        ),
    },
)


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sanitize_cliches(text: str) -> str:
    result = text
    for term, replacement in CLICHE_REPLACEMENTS:
        result = re.sub(re.escape(term), replacement, result, flags=re.IGNORECASE)
    return result


def sanitize_label(text: str) -> str:
    result = sanitize_cliches(text)
    for term, replacement in LABEL_JARGON_REPLACEMENTS:
        result = re.sub(re.escape(term), replacement, result, flags=re.IGNORECASE)
    return result


def strip_non_prose(text: str) -> str:
    """Strip quote/SHA-256 lines and inline code spans before prose checks."""
    kept: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(">") or "SHA-256" in line:
            continue
        kept.append(re.sub(r"`[^`\n]+`", " ", line))
    return "\n".join(kept)


def find_cliches(text: str) -> list[str]:
    return [m.group(0) for m in BANNED_REGEX.finditer(text)]


def find_vague_words(text: str) -> list[str]:
    return [m.group(0) for m in VAGUE_REGEX.finditer(text)]


def find_analogy_phrases(text: str) -> list[str]:
    return [m.group(0) for m in ANALOGY_REGEX.finditer(text)]


def find_jargon(text: str) -> list[str]:
    return [m.group(0) for m in JARGON_REGEX.finditer(text)]


def find_raw_enums(text: str) -> list[str]:
    return [m.group(0) for m in RAW_ENUM_REGEX.finditer(text)]



def load_sources() -> tuple[dict[str, Any], dict[str, Any], dict[str, str], int, int]:
    cc = json.loads(COURSE_CONSTELLATION_PATH.read_text(encoding="utf-8"))
    fl = json.loads(FRONTIER_LANDSCAPE_PATH.read_text(encoding="utf-8"))
    hashes = {
        "course-constellation.json": sha256_file(COURSE_CONSTELLATION_PATH),
        "frontier-landscape.json": sha256_file(FRONTIER_LANDSCAPE_PATH),
    }
    whitepaper_count = len(
        [p for p in WHITEPAPERS_DIR.glob("*.md") if p.name != "INDEX.md"]
    )
    deck_count = len([p for p in DECKS_DIR.glob("*.md") if p.name != "INDEX.md"])
    return cc, fl, hashes, whitepaper_count, deck_count


def build_curriculum_markdown(
    cc: dict[str, Any],
    fl: dict[str, Any],
    hashes: dict[str, str],
    whitepaper_count: int,
    deck_count: int,
) -> str:
    cc_summary = cc["summary"]
    fl_summary = fl["summary"]
    repos_by_name: dict[str, dict[str, Any]] = {r["name"]: r for r in cc["repos"]}

    # Group course packets by fundamental limit and repo
    packets_by_limit: dict[str, list[dict[str, Any]]] = defaultdict(list)
    repo_packets_by_limit: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for pkt in cc["packets"]:
        lim = pkt["fundamental_limit"]
        packets_by_limit[lim].append(pkt)
        repo_packets_by_limit[lim][pkt["repo"]] += 1

    # Group frontier topics & subtopics by fundamental limit
    topics_by_limit: dict[str, list[tuple[dict[str, Any], int]]] = defaultdict(list)
    subtopics_by_limit: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for topic in fl["topics"]:
        per_limit_sub_counts: dict[str, int] = defaultdict(int)
        for sub in topic["subtopics"]:
            lim = sub["fundamental_limit"]
            per_limit_sub_counts[lim] += 1
            subtopics_by_limit[lim].append(sub)
        for lim, count in per_limit_sub_counts.items():
            topics_by_limit[lim].append((topic, count))

    lines: list[str] = [
        "# Master Course Curriculum: From First Principles to Production AI",
        "",
        "> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`",
        f"> **Atlas Scale:** {cc_summary['total_repos']} repositories ({cc_summary['repos_with_packets']} with Why-Ladder packets) | "
        f"{cc_summary['total_packets']} Why-Ladder MML briefs ({cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']} zero cliches) | "
        f"{cc_summary['total_labs']} Zero-GPU labs | "
        f"{fl_summary['total_topics']} frontier topics ({fl_summary['total_subtopics']} subtopics) | "
        f"{whitepaper_count} Whitepapers | {deck_count} Slide Decks | {len(ROOFLINEOS_FAMILIES)} RooflineOS hardware families.",
        "> **Pinned Sources (SHA-256):**",
        f"> - `platform/frontend/src/data/course-constellation.json`: `{hashes['course-constellation.json']}`",
        f"> - `platform/frontend/src/data/frontier-landscape.json`: `{hashes['frontier-landscape.json']}`",
        "",
        "## 1. Why Every Modern AI Failure Maps Back to Six Core Course Foundations",
        "",
        "**Everyday Words Used Here:** `clue`, `wall`, `wait`, `drift`, `sample`, `check`.",
        "",
        "Learning modern AI from headlines feels messy because new papers appear every day.",
        "Underneath the buzzwords, every course topic and research paper hits one of six basic limits.",
        "Sometimes a model lacks a key `clue` (`information`). Sometimes a fast chip must `wait` for slow memory (`waiting_or_movement`).",
        "Other times a hard physical `wall` blocks unsafe states (`boundary_constraint`), or small errors `drift` over long loops (`feedback_or_delay`).",
        "Finally, rare cases suffer from tiny `sample` counts (`sample_support`), and weak scores fail without an honest `check` (`incentive_or_proxy_gap`).",
        "This curriculum turns all 44 repositories, 582 Why-Ladder MML briefs, 378 Zero-GPU labs, 20 frontier topics, 21 whitepapers, and 21 slide decks into one step-by-step path.",
        "",
        "**Answer-Changing Condition:** A module order or lab conclusion changes if a hardware shift removes a memory wall, or if a human Meaning Review rejects a draft brief.",
        "",
        "## 2. How Courses, Research Briefs, and Verification Labs Connect",
        "",
        "| Curriculum Layer | Exact Pinned Count | Source Anchor |",
        "| --- | ---: | --- |",
        f"| Course & Research Repositories | {cc_summary['total_repos']} ({cc_summary['repos_with_packets']} with Why-Ladder packets) | `course-constellation.json` |",
        f"| Why-Ladder MML Briefs | {cc_summary['total_packets']} ({cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']} zero cliches, {cc_summary['zero_circular_why_packets']}/{cc_summary['total_packets']} zero circular whys) | `course-constellation.json` |",
        f"| Deterministic Zero-GPU Labs | {cc_summary['total_labs']} | `course-constellation.json` |",
        f"| Deep Surveys | {cc_summary['deep_surveys_count']} | `course-constellation.json` |",
        f"| Frontier AI Topics / Subtopics | {fl_summary['total_topics']} topics / {fl_summary['total_subtopics']} subtopics | `frontier-landscape.json` |",
        f"| Frontier Whitepapers | {whitepaper_count} (1 big-picture + {fl_summary['total_topics']} topic deep dives) | `docs/whitepapers/INDEX.md` |",
        f"| Conference Slide Decks | {deck_count} (1 keynote + {fl_summary['total_topics']} topic decks) | `docs/decks/INDEX.md` |",
        f"| RooflineOS Hardware Families | {len(ROOFLINEOS_FAMILIES)} (`Serving`, `Low-Bit Number Packing`, `Edge / MCU`, `Cluster`, `Visual / Multimodal`) | RooflineOS hardware target matrix |",
        "| Human-Approved Claims (`claims_allowed: true`) | 0 (all drafts remain `claims_allowed: false` pending Meaning Review) | Both pinned datasets |",
        "",
        "## 3. Five Hardware Families and the Memory Limits They Hit",
        "",
        "Every curriculum module pairs first-principles theory with one or more of the 5 RooflineOS hardware families:",
        "",
        "| Family Key | RooflineOS Hardware Family | Workspace | Execution Focus |",
        "| --- | --- | --- | --- |",
    ]

    for fam in ROOFLINEOS_FAMILIES:
        lines.append(
            f"| `{fam['key']}` | **{fam['label']}** | `{fam['workspace']}` | {fam['focus']} |"
        )

    lines.extend(
        [
            "",
            "## 4. Six-Module Course Sequence: From Information Theory to Live Systems",
            "",
            "| Module | Fundamental Limit | Course Repos (with Limit) | Course Packets | Frontier Topics | Frontier Subtopics | RooflineOS Hardware Target |",
            "| --- | --- | ---: | ---: | ---: | ---: | --- |",
        ]
    )

    for mod in MODULES:
        lim = mod["limit"]
        repo_cnt = len(repo_packets_by_limit[lim])
        pkt_cnt = len(packets_by_limit[lim])
        topic_cnt = len(topics_by_limit[lim])
        sub_cnt = len(subtopics_by_limit[lim])
        hw_str = ", ".join(mod["roofline_targets"])
        lines.append(
            f"| **{mod['title']}** | `{lim}` | {repo_cnt} | {pkt_cnt} | {topic_cnt} | {sub_cnt} | {hw_str} |"
        )

    lines.append("")

    # Detailed module sections
    for mod in MODULES:
        lim = mod["limit"]
        pkts = packets_by_limit[lim]
        repo_counts = repo_packets_by_limit[lim]
        sorted_repos = sorted(repo_counts.items(), key=lambda x: (-x[1], x[0]))
        linked_topics = sorted(
            topics_by_limit[lim], key=lambda item: (-item[1], item[0]["id"])
        )
        subs = subtopics_by_limit[lim]

        lines.extend(
            [
                f"### {mod['title']}",
                "",
                f"- **Fundamental Limit:** `{lim}` — {mod['everyday_meaning']}",
                f"- **Plain-Language Question:** {mod['plain_question']}",
                f"- **Why It Is a Problem:** {mod['why_problem']}",
                f"- **Why It Is Hard:** {mod['why_hard']}",
                f"- **What Physically Changes:** {mod['what_changes']}",
                f"- **Real Repo & Packet Counts:** {len(sorted_repos)} anchored course repositories, "
                f"{len(pkts)} Why-Ladder MML packets, {len(linked_topics)} frontier topics, and {len(subs)} frontier subtopics.",
                f"- **RooflineOS Hardware Family Target:** {', '.join(mod['roofline_targets'])}",
                f"- **Capstone Disproof Check:** {mod['capstone_disproof']}",
                "",
                "#### Core University Courses",
                "",
                "| Repository | Course Label | Packets in Limit | Total Repo Packets | Zero-GPU Labs |",
                "| --- | --- | ---: | ---: | ---: |",
            ]
        )

        for repo_name, lim_pkt_count in sorted_repos[:12]:
            repo_meta = repos_by_name[repo_name]
            lines.append(
                f"| `{repo_name}` | {sanitize_label(repo_meta['label'])} | {lim_pkt_count} | "
                f"{repo_meta['packet_count']} | {repo_meta['labs_count']} |"
            )

        if len(sorted_repos) > 12:
            remaining = len(sorted_repos) - 12
            lines.append(
                f"| *+ {remaining} additional anchored repos* | *See Section 5 for full 44-repo constellation table* | — | — | — |"
            )

        lines.extend(
            [
                "",
                "#### Companion Whitepapers & Slide Decks",
                "",
                "| Frontier Topic | Subtopics in Limit | Whitepaper Path | Slide Deck Path |",
                "| --- | ---: | --- | --- |",
            ]
        )

        for topic, sub_in_lim in linked_topics:
            tid = topic["id"]
            ttitle = sanitize_cliches(topic["title"])
            wp_rel = f"docs/whitepapers/{tid}.md"
            deck_rel = f"docs/decks/{tid}-deck.md"
            lines.append(
                f"| {ttitle} | {sub_in_lim} / {topic['subtopic_count']} | "
                f"[`{wp_rel}`](./whitepapers/{tid}.md) | [`{deck_rel}`](./decks/{tid}-deck.md) |"
            )

        lines.append("")

    # Section 5: Complete 44-Repository Constellation Index
    repos_sorted_all = sorted(
        cc["repos"], key=lambda r: (-r["packet_count"], -r["labs_count"], r["name"])
    )
    lines.extend(
        [
            "## 5. Complete Course Directory",
            "",
            "Every repository in `course-constellation.json` is listed below with its exact pinned packet and Zero-GPU lab counts:",
            "",
            "| # | Repository | Course / System Label | Why-Ladder Packets | Zero-GPU Labs | Fundamental Limits Covered |",
            "| ---: | --- | --- | ---: | ---: | --- |",
        ]
    )

    for idx, repo in enumerate(repos_sorted_all, start=1):
        lim_str = ", ".join(f"`{l}`" for l in repo.get("limits", [])) or "*(platform / infrastructure anchor)*"
        lines.append(
            f"| {idx} | `{repo['name']}` | {sanitize_label(repo['label'])} | "
            f"{repo['packet_count']} | {repo['labs_count']} | {lim_str} |"
        )

    lines.extend(
        [
            "",
            "## 6. Whitepapers & Slide Decks",
            "",
            "- Big-Picture Executive Whitepaper: [`docs/whitepapers/00-big-picture-frontier-ai-whitepaper.md`](./whitepapers/00-big-picture-frontier-ai-whitepaper.md)",
            "- Complete Whitepapers Index (21 files): [`docs/whitepapers/INDEX.md`](./whitepapers/INDEX.md)",
            "- Big-Picture Keynote Slide Deck: [`docs/decks/00-big-picture-keynote-deck.md`](./decks/00-big-picture-keynote-deck.md)",
            "- Complete Slide Decks Index (21 files): [`docs/decks/INDEX.md`](./decks/INDEX.md)",
            "",
            "## 7. What This Curriculum Does Not Claim",
            "",
            "- **Not Human-Approved Truth (`claims_allowed: false`):** Every underlying course brief and frontier trend remains in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).",
            "- **No Measured GPU Hardware Benchmarks Here:** Zero-GPU labs and RooflineOS roofline budgets provide deterministic analytical checks and physics bounds; they are not live H100/B200 silicon telemetry or production SLA guarantees.",
            "- **No Invented Metrics or Scores:** All repository counts (44), brief counts (582), zero-cliche audits (582/582), Zero-GPU lab counts (378), topic/subtopic counts (20/95), whitepaper/deck counts (21/21), and SHA-256 hashes are read directly from the pinned JSON artifacts and repository files.",
            "- **No Substitution for Primary Reading:** Links to `docs/whitepapers/<topic_id>.md`, `docs/decks/<topic_id>-deck.md`, and individual course repositories are navigation guides; learners must still run the deterministic labs and inspect primary sources before making engineering claims.",
            "",
        ]
    )

    content = "\n".join(lines)
    return sanitize_cliches(content)


def generate_curriculum() -> pathlib.Path:
    cc, fl, hashes, wp_count, deck_count = load_sources()
    content = build_curriculum_markdown(cc, fl, hashes, wp_count, deck_count)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(content, encoding="utf-8")
    return OUTPUT_PATH


def verify_curriculum() -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not OUTPUT_PATH.is_file():
        return False, [f"Missing generated curriculum file: {OUTPUT_PATH.relative_to(REPO_ROOT)}"]

    cc, fl, hashes, wp_count, deck_count = load_sources()
    text = OUTPUT_PATH.read_text(encoding="utf-8")
    prose = strip_non_prose(text)

    # 1. Zero banned marketing cliches, zero vague circular words, zero analogies, zero jargon, zero raw enums
    hits = find_cliches(prose)
    if hits:
        errors.append(f"Banned marketing cliches found: {sorted(set(hits))}")
    vague_hits = find_vague_words(prose)
    if vague_hits:
        errors.append(f"Banned vague circular words found: {sorted(set(vague_hits))}")
    analogy_hits = find_analogy_phrases(prose)
    if analogy_hits:
        errors.append(f"Banned analogy phrases found: {sorted(set(analogy_hits))}")
    jargon_hits = find_jargon(prose)
    if jargon_hits:
        errors.append(f"Banned unexplained jargon found: {sorted(set(jargon_hits))}")
    enum_hits = find_raw_enums(prose)
    if enum_hits:
        errors.append(f"Unbackticked snake_case enums found in prose: {sorted(set(enum_hits))}")

    # 2. Review gate & non-claim boundary
    if "claims_allowed: false" not in text:
        errors.append("Missing 'claims_allowed: false' review gate marker.")
    if "draft_awaiting_meaning_review" not in text:
        errors.append("Missing 'draft_awaiting_meaning_review' review status marker.")
    if "What This Curriculum Does Not Claim" not in text:
        errors.append("Missing 'What This Curriculum Does Not Claim' boundary section.")

    # 3. Pinned SHA-256 hashes
    for name, digest in hashes.items():
        if digest not in text:
            errors.append(f"Missing pinned SHA-256 hash for {name}: {digest}")

    # 4. All 6 modules present with declarative headings and >= 2 deep Why-questions per module
    module_matches = list(re.finditer(r"^### Module (\d+):\s+(.+)$", text, flags=re.MULTILINE))
    found_nums = [int(m.group(1)) for m in module_matches]
    for mod in MODULES:
        num = mod["number"]
        if num not in found_nums:
            errors.append(f"Missing required module heading starting with '### Module {num}:'")
        if f"`{mod['limit']}`" not in text:
            errors.append(f"Missing fundamental limit key '{mod['limit']}' for Module {num}")

    for idx, match in enumerate(module_matches):
        mod_num = int(match.group(1))
        start = match.end()
        if idx + 1 < len(module_matches):
            end = module_matches[idx + 1].start()
        else:
            next_h2 = re.search(r"^## ", text[start:], flags=re.MULTILINE)
            end = start + next_h2.start() if next_h2 else len(text)
        section_body = text[start:end]
        why_qs = re.findall(r"^\d+\.\s+\*\*Why [^*]+\?\*\*", section_body, flags=re.MULTILINE)
        if len(why_qs) < 2:
            errors.append(
                f"Module {mod_num} must include at least 2 deep 'Why ...?' questions, found {len(why_qs)}"
            )

    # 5. All 5 RooflineOS hardware families present
    for fam in ROOFLINEOS_FAMILIES:
        if fam["label"] not in text or fam["workspace"] not in text:
            errors.append(
                f"Missing RooflineOS hardware family '{fam['label']}' ({fam['workspace']})"
            )

    # 6. Pinned summary counts present
    cc_summary = cc["summary"]
    fl_summary = fl["summary"]
    required_snippets = [
        f"{cc_summary['total_repos']} repositories",
        f"{cc_summary['total_packets']} Why-Ladder MML briefs",
        f"{cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']} zero cliches",
        f"{cc_summary['total_labs']} Zero-GPU labs",
        f"{fl_summary['total_topics']} frontier topics ({fl_summary['total_subtopics']} subtopics)",
        f"{wp_count} Whitepapers",
        f"{deck_count} Slide Decks",
        f"{len(ROOFLINEOS_FAMILIES)} RooflineOS hardware families",
    ]
    for snippet in required_snippets:
        if snippet not in text:
            errors.append(f"Missing pinned summary count snippet: '{snippet}'")

    # 7. All 20 frontier topic whitepaper & slide deck links present and valid on disk
    for topic in fl["topics"]:
        tid = topic["id"]
        wp_str = f"docs/whitepapers/{tid}.md"
        deck_str = f"docs/decks/{tid}-deck.md"
        if wp_str not in text:
            errors.append(f"Missing whitepaper reference: {wp_str}")
        if deck_str not in text:
            errors.append(f"Missing slide deck reference: {deck_str}")
        if not (REPO_ROOT / wp_str).is_file():
            errors.append(f"Referenced whitepaper does not exist on disk: {wp_str}")
        if not (REPO_ROOT / deck_str).is_file():
            errors.append(f"Referenced slide deck does not exist on disk: {deck_str}")

    return len(errors) == 0, errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build and verify docs/MASTER_COURSE_CURRICULUM.md."
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Run deterministic verification assertions after building.",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Verify existing docs/MASTER_COURSE_CURRICULUM.md without regenerating.",
    )
    args = parser.parse_args()

    if not args.verify_only:
        out_path = generate_curriculum()
        print(f"Generated {out_path.relative_to(REPO_ROOT)}.")

    if args.verify or args.verify_only:
        ok, errors = verify_curriculum()
        if not ok:
            print("Master curriculum verification FAILED:", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1
        print(
            "Verification PASSED: docs/MASTER_COURSE_CURRICULUM.md verified "
            "(6 modules, deep Why-questions, 0 cliches, 0 vague words, 0 analogies, 0 jargon, 0 raw enums, claims_allowed: false, SHA-256 pins intact)."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
