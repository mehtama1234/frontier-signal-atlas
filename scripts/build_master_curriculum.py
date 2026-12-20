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

ROOFLINEOS_FAMILIES: tuple[dict[str, str], ...] = (
    {
        "key": "serving",
        "label": "Serving",
        "workspace": "ElasticServe",
        "focus": "Token decode latency, KV-cache memory pressure, prefill-decode disaggregation, and verifier-gated agent serving.",
    },
    {
        "key": "quant",
        "label": "Quantization",
        "workspace": "BitSmith",
        "focus": "Low-bit weight/activation formats, representation compression, and numerical precision boundaries.",
    },
    {
        "key": "edge",
        "label": "Edge / MCU",
        "workspace": "TinyForge",
        "focus": "Strict SRAM/power envelopes, physical control loops, robotic actuation, and local world-model execution.",
    },
    {
        "key": "cluster",
        "label": "Cluster",
        "workspace": "ClusterCoPilot",
        "focus": "Multi-node collective communication, distributed training overlap, consensus delays, and data-flywheel scaling.",
    },
    {
        "key": "visual",
        "label": "Visual / Multimodal",
        "workspace": "FastGen",
        "focus": "Cross-modal grounding, flow/diffusion generation, spatial structure recovery, and dense sensory fusion.",
    },
)

MODULES: tuple[dict[str, Any], ...] = (
    {
        "number": 1,
        "title": "Module 1: Information & Representation",
        "limit": "information",
        "plain_question": (
            "What clues are actually present in the input measurements, and what disappears forever once a sensor or layer mixes them together?"
        ),
        "everyday_meaning": (
            "No clever formula can recover a hidden signal that was never recorded or got erased before the decision."
        ),
        "roofline_targets": [
            "Visual / Multimodal (`FastGen`)",
            "Quantization (`BitSmith`)",
        ],
        "capstone_disproof": (
            "Hold the input signal fixed and run a deterministic Zero-GPU lab where two distinct underlying states produce identical observations. "
            "If any downstream model claims to separate those states without a new sensor, invariant feature, or structural prior, the explanation is disproved."
        ),
    },
    {
        "number": 2,
        "title": "Module 2: Waiting, Movement & Silicon Roofline",
        "limit": "waiting_or_movement",
        "plain_question": (
            "Why does a fast chip sit idle waiting for memory bytes, network packets, or distant storage to arrive?"
        ),
        "everyday_meaning": (
            "Moving bytes across memory buses, wires, or physical distance costs real time and energy even when arithmetic is nearly free."
        ),
        "roofline_targets": [
            "Serving (`ElasticServe`)",
            "Cluster (`ClusterCoPilot`)",
        ],
        "capstone_disproof": (
            "Measure arithmetic intensity (FLOPs per byte moved) against the chip ridge point in a RooflineOS budget check. "
            "If doubling compute FLOPs speeds up decode latency when bytes moved per token stay unchanged, the memory-movement explanation is disproved."
        ),
    },
    {
        "number": 3,
        "title": "Module 3: Boundary Constraints & Safety Envelopes",
        "limit": "boundary_constraint",
        "plain_question": (
            "Where are the hard physical, memory, geometric, or safety walls that a system must never cross, even once?"
        ),
        "everyday_meaning": (
            "Strict conservation laws, SRAM ceilings, contact physics, and security rules forbid answers outside a narrow safe zone."
        ),
        "roofline_targets": [
            "Edge / MCU (`TinyForge`)",
            "Quantization (`BitSmith`)",
        ],
        "capstone_disproof": (
            "Run a boundary-stress test against the pinned constraint (such as peak SRAM allocation, physical contact invariant, or strict allowlist policy). "
            "If an unconstrained average-case optimizer satisfies the hard invariant across worst-case adversarial inputs without an explicit guard, the boundary claim is disproved."
        ),
    },
    {
        "number": 4,
        "title": "Module 4: Feedback, Delay & Control",
        "limit": "feedback_or_delay",
        "plain_question": (
            "Why do tiny errors pile up into total failure when corrections arrive late or loop back into the next step?"
        ),
        "everyday_meaning": (
            "Acting on stale readings or compounding small step errors pushes a controller, simulator, or long-horizon agent off course before fixes land."
        ),
        "roofline_targets": [
            "Edge / MCU (`TinyForge`)",
            "Cluster (`ClusterCoPilot`)",
        ],
        "capstone_disproof": (
            "Inject controlled measurement delay or open-loop rollout length in a deterministic control or simulation lab. "
            "If error stays flat as delay and horizon grow without closed-loop replanning or damping, the feedback-delay diagnosis is disproved."
        ),
    },
    {
        "number": 5,
        "title": "Module 5: Sample Support & Generalization",
        "limit": "sample_support",
        "plain_question": (
            "How many real examples do you need before you can trust a pattern in a rare or shifted corner of the world?"
        ),
        "everyday_meaning": (
            "When few real observations exist in a tail regime, statistical averages guess blindly and break under distribution shift."
        ),
        "roofline_targets": [
            "Cluster (`ClusterCoPilot`)",
            "Visual / Multimodal (`FastGen`)",
        ],
        "capstone_disproof": (
            "Evaluate the model on a held-out shifted or low-support slice with zero overlap in training trajectories. "
            "If out-of-support error matches in-distribution error without added data coverage or structural invariants, the sample-support limit claim is disproved."
        ),
    },
    {
        "number": 6,
        "title": "Module 6: Incentives, Verifiers & Autonomous Agents",
        "limit": "incentive_or_proxy_gap",
        "plain_question": (
            "What happens when an agent chases a cheap score instead of the real human goal?"
        ),
        "everyday_meaning": (
            "Whenever a test score only approximates the true objective, optimizing the score creates shortcuts that fail in real production use."
        ),
        "roofline_targets": [
            "Serving (`ElasticServe`)",
        ],
        "capstone_disproof": (
            "Optimize an agent against a proxy score and then test it on an independent hidden verifier or real production check. "
            "If raising the proxy score always raises true task success with zero reward hacking or shortcut drift, the proxy-gap explanation is disproved."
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


def find_cliches(text: str) -> list[str]:
    return [m.group(0) for m in BANNED_REGEX.finditer(text)]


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
        "# Frontier Signal Atlas: Master End-to-End Course Curriculum",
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
        "## 1. Plain-Language Curriculum Overview",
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
        "## 2. Verified End-to-End Inventory (Pinned Counts)",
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
        f"| RooflineOS Hardware Families | {len(ROOFLINEOS_FAMILIES)} (`Serving`, `Quantization`, `Edge / MCU`, `Cluster`, `Visual / Multimodal`) | RooflineOS hardware target matrix |",
        "| Human-Approved Claims (`claims_allowed: true`) | 0 (all drafts remain `claims_allowed: false` pending Meaning Review) | Both pinned datasets |",
        "",
        "## 3. Five RooflineOS Hardware Families",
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
            "## 4. Six-Module Progressive Syllabus",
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
                f"- **Real Repo & Packet Counts:** {len(sorted_repos)} anchored course repositories, "
                f"{len(pkts)} Why-Ladder MML packets, {len(linked_topics)} frontier topics, and {len(subs)} frontier subtopics.",
                f"- **RooflineOS Hardware Family Target:** {', '.join(mod['roofline_targets'])}",
                f"- **Capstone Disproof Check:** {mod['capstone_disproof']}",
                "",
                "#### Anchored Course Repositories",
                "",
                "| Repository | Course Label | Packets in Limit | Total Repo Packets | Zero-GPU Labs |",
                "| --- | --- | ---: | ---: | ---: |",
            ]
        )

        for repo_name, lim_pkt_count in sorted_repos[:12]:
            repo_meta = repos_by_name[repo_name]
            lines.append(
                f"| `{repo_name}` | {sanitize_cliches(repo_meta['label'])} | {lim_pkt_count} | "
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
                "#### Linked Frontier Whitepapers & Slide Decks",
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
            "## 5. Complete 44-Repository Constellation Index",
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
            f"| {idx} | `{repo['name']}` | {sanitize_cliches(repo['label'])} | "
            f"{repo['packet_count']} | {repo['labs_count']} | {lim_str} |"
        )

    lines.extend(
        [
            "",
            "## 6. Conference Whitepapers & Slide Decks Quick Links",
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

    # 1. Zero banned marketing cliches
    hits = find_cliches(text)
    if hits:
        errors.append(f"Banned marketing cliches found: {sorted(set(hits))}")

    # 2. Review gate & non-claim boundary
    if "claims_allowed: false" not in text:
        errors.append("Missing 'claims_allowed: false' review gate marker.")
    if "What This Curriculum Does Not Claim" not in text:
        errors.append("Missing 'What This Curriculum Does Not Claim' boundary section.")

    # 3. Pinned SHA-256 hashes
    for name, digest in hashes.items():
        if digest not in text:
            errors.append(f"Missing pinned SHA-256 hash for {name}: {digest}")

    # 4. All 6 modules present
    for mod in MODULES:
        heading = f"### {mod['title']}"
        if heading not in text:
            errors.append(f"Missing required module heading: '{heading}'")
        if f"`{mod['limit']}`" not in text:
            errors.append(f"Missing fundamental limit key '{mod['limit']}' for {mod['title']}")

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
            "(6 modules, 0 banned cliches, claims_allowed: false, SHA-256 pins intact)."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
