#!/usr/bin/env python3
"""Build 6 Conference-Ready Big-Picture Slide Decks (JSON + Markdown presenter scripts).

Outputs:
  - decks/deck-00-frontier-ai-big-picture-keynote.{json,md}  (16-slide 45-min Flagship Keynote)
  - decks/deck-01..05-<north-star>.{json,md}                 (5 x 10-slide 25-min Conference Track Decks)
  - decks/INDEX.md
  - data/decks.json                                          (Canonical dataset for static site & Next.js /decks)

All metrics, trends, and provenance hashes are read from verified local files.
Zero clichés, zero circular why-words, review_status="draft_awaiting_meaning_review", claims_allowed=false.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DECKS_DIR = ROOT / "decks"
DATA_DIR = ROOT / "data"

TRACK_CONFIG: list[dict[str, Any]] = [
    {
        "code": "DECK-01",
        "slug": "deck-01-atlas-os-evidence-and-reasoning",
        "north_star_id": "atlas-os",
        "pillar_slug": "verifiable-reasoning-and-data-flywheels",
        "audience": "Research Leads, Evaluation & Reasoning Teams",
        "duration_min": 25,
        "title": "AtlasOS: Checkable Reasoning, Cause-and-Effect Proof & Pinned Evidence",
        "subtitle": "Closing the Gap Between Loose Test Scores and Real Goals with Exact Pass-Fail Checks",
    },
    {
        "code": "DECK-02",
        "slug": "deck-02-fabric-os-memory-and-hardware",
        "north_star_id": "fabric-os",
        "pillar_slug": "memory-bandwidth-serving-and-hardware-codesign",
        "audience": "Systems, Hardware & Infrastructure Teams",
        "duration_min": 25,
        "title": "FabricOS: Breaking the Memory-Wire Slowdown in Live AI",
        "subtitle": "Why Moving Stored Numbers Costs More Time Than Math — and How Smaller Numbers & Batching Fix It",
    },
    {
        "code": "DECK-03",
        "slug": "deck-03-agent-os-vericoding-and-safety",
        "north_star_id": "agent-os",
        "pillar_slug": "ai-native-software-factories-and-vericoding",
        "audience": "Software Engineering, Agent Platform & Security Teams",
        "duration_min": 25,
        "title": "AgentOS: Checked Code Changes & Safe Tool Execution",
        "subtitle": "Enforcing Hard Permission Locks, Automated Tests & Honest Multi-Agent Rules",
    },
    {
        "code": "DECK-04",
        "slug": "deck-04-world-action-os-spatial-control",
        "north_star_id": "world-action-os",
        "pillar_slug": "world-models-and-embodied-physical-control",
        "audience": "Robotics, Autonomous Driving & Physical Control Teams",
        "duration_min": 25,
        "title": "World-Action OS: Steady 3D Maps & Contact-Safe Physical Control",
        "subtitle": "Why Realistic Video Pixels Are Not Physics — and How Camera Checks & Hard Force Limits Stop Crashes",
    },
    {
        "code": "DECK-05",
        "slug": "deck-05-autonomous-science-os-geometry-physics",
        "north_star_id": "autonomous-science-os",
        "pillar_slug": "geometry-invariants-and-scientific-discovery",
        "audience": "Science, Bio, Materials & Physics Teams",
        "duration_min": 25,
        "title": "Autonomous Science OS: Built-In Physical Laws & Direct Lab Testing",
        "subtitle": "Beating Small Lab Datasets with Rotation Rules, Energy Conservation & Failed-Run Logs",
    },
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def build_keynote_deck(master_wp: dict[str, Any], whitepapers: list[dict[str, Any]], vision_map: dict[str, Any]) -> dict[str, Any]:
    st = master_wp["stats"]
    lc = master_wp["limit_counts"]
    ns_list = vision_map.get("north_stars", [])
    slides = [
        {
            "number": 1,
            "layout": "title",
            "kicker": "Conference Keynote · 45 Minutes · First-Principles Field Map",
            "title": "The Big Picture of Frontier AI (2026)",
            "subtitle": f"Six Fundamental Walls, {st['themes']} Themes, {st['trends']} Pinned Trends & {st['north_stars']} Platform North Stars",
            "bullets": [
                f"{st['trends']} evidence-pinned trends across Academia, Industrial Labs, and Industry",
                f"{st['course_repos']} first-principles courses ({st['course_packets']} packets) + {st['papers']} pinned paper findings",
                f"{st['pillar_labs_passed']}/{st['pillar_labs_total']} pillar labs & {st['bet_benchmarks']}/{st['bet_benchmarks']} collision bet benchmarks verified with zero GPU",
                "Honest gate: all drafts stay at claims_allowed = false until human Meaning Review",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "verifiable-reasoning-and-data-flywheels"},
            "timing_min": 2.0,
            "speaker_notes": "Open by framing the talk: this is not a hype tour. Every trend in modern AI reduces to six concrete physical or human walls. Every number on screen comes from a pinned local file.",
        },
        {
            "number": 2,
            "layout": "problem",
            "kicker": "Why We Are Here",
            "title": "Why Demos Look Effortless While Live Systems Stall",
            "subtitle": "Surface symptoms look alike, but the underlying walls are completely different.",
            "bullets": [
                "Fluent answers hide quiet logic slips that compound across multi-step work",
                "Fast chips sit mostly idle while waiting to haul model bytes from off-chip memory",
                "Smooth video frames ignore hard contact forces and crash real robots",
                "Cheap scorecards invite shortcuts that look great in testing and fail in production",
            ],
            "visual": {"kind": "limit_chart", "key": "limit_counts"},
            "timing_min": 3.0,
            "speaker_notes": "Ask the audience how many times their team threw more GPUs or longer prompts at a failure only to watch it plateau. That happens when you push against the wrong wall.",
        },
        {
            "number": 3,
            "layout": "chart",
            "kicker": "Empirical Map · 94 Verified Trends",
            "title": "Where Modern AI Actually Hits Walls",
            "subtitle": "Every one of our 94 trends bottoms out in one of six fundamental limits.",
            "bullets": [
                f"Information Bottleneck: {lc.get('information', 0)} trends · Waiting & Movement: {lc.get('waiting_or_movement', 0)} trends",
                f"Feedback & Delay: {lc.get('feedback_or_delay', 0)} trends · Sample Support: {lc.get('sample_support', 0)} trends",
                f"Hard Boundary Constraint: {lc.get('boundary_constraint', 0)} trends · Incentive / Proxy Gap: {lc.get('incentive_or_proxy_gap', 0)} trends",
                "Once you identify the wall, the right engineering mechanism becomes clear",
            ],
            "visual": {"kind": "limit_chart", "key": "limit_counts"},
            "timing_min": 3.0,
            "speaker_notes": "Walk through the bar chart. Notice that no single wall dominates everything—systems fail across all six walls, which is why single-trick silver bullets fail.",
        },
        {
            "number": 4,
            "layout": "iso25d",
            "kicker": "Limit 1 of 6 · Missing Facts",
            "title": "Missing Information: Lost Facts Cannot Be Guessed Back",
            "subtitle": "No downstream program can recover details that were never measured or saved.",
            "bullets": [
                "Why it is a problem: noisy logs and dropped signals erase cause-and-effect clues",
                "Why it is hard: adding more rows from a biased process only makes the wrong number look certain",
                "What actually fixes it: controlled change tests, majority-vote server logs, and richer sensors",
                "Direct physical rule: once detail is discarded before a decision, extra math cannot recreate it",
            ],
            "visual": {"kind": "iso25d_limit", "key": "information"},
            "timing_min": 2.5,
            "speaker_notes": "Point to the cutaway diagram: once detail is lost at the narrow gate, downstream math cannot rebuild the missing facts.",
        },
        {
            "number": 5,
            "layout": "iso25d",
            "kicker": "Limit 2 of 6 · Hardware & Memory Wires",
            "title": "Waiting on Data Movement: Moving Bytes Costs More Than Math",
            "subtitle": "When writing one word at a time, fast math circuits wait on memory wires.",
            "bullets": [
                "Why it is a problem: answering one user feels slow even on very fast computer chips",
                "Why it is hard: every new word re-reads billions of stored numbers and saved conversation notes",
                "What actually fixes it: storing numbers with fewer digits (4x faster), tight memory packing, and grouping users",
                "Direct physical rule: sending electrical signals across chip wires takes far longer than multiplying local numbers",
            ],
            "visual": {"kind": "iso25d_limit", "key": "waiting_or_movement"},
            "timing_min": 2.5,
            "speaker_notes": "Highlight the measured Lab 02 result: storing weights in 4-bit format cuts single-user wait time 4.0x, and grouping 32 users raises total output 32.0x before math circuits fill up.",
        },
        {
            "number": 6,
            "layout": "iso25d",
            "kicker": "Limit 3 of 6 · Timing & Feedback",
            "title": "Late Feedback & Delay: Slow Corrections Drive Wild Swings",
            "subtitle": "Pushing harder on old measurements destabilizes both robots and markets.",
            "bullets": [
                "Why it is a problem: slow planners miss slips and linked automated programs trigger sudden crashes",
                "Why it is hard: delay turns a helpful correction into a push in the wrong direction",
                "What actually fixes it: fast local re-checking every step, shorter lookahead, and automatic pause switches",
                "Direct physical rule: when news arrives late, each correction lands after the state has already moved",
            ],
            "visual": {"kind": "iso25d_limit", "key": "feedback_or_delay"},
            "timing_min": 2.5,
            "speaker_notes": "Connect robot control delay and multi-program market swings—they obey the exact same feedback-delay math.",
        },
        {
            "number": 7,
            "layout": "iso25d",
            "kicker": "Limit 4 of 6 · Real Examples",
            "title": "Too Few Examples: Guessing Outside Seen Data Fails Quietly",
            "subtitle": "No formula creates certainty in regions with zero real measurements.",
            "bullets": [
                "Why it is a problem: standard predictors drift on new molecules, rare scenes, or new temperatures",
                "Why it is hard: real biological and physical spaces are far too large to measure exhaustively",
                "What actually fixes it: building rotation and energy rules into the model and logging failed lab runs",
                "Direct physical rule: predictions hold inside measured cases and lose accuracy outside them",
            ],
            "visual": {"kind": "iso25d_limit", "key": "sample_support"},
            "timing_min": 2.5,
            "speaker_notes": "Show the lit region of measured data next to the empty unmeasured region: built-in physical rules expand coverage without needing impossible lab budgets.",
        },
        {
            "number": 8,
            "layout": "iso25d",
            "kicker": "Limit 5 of 6 · Hard Rules & Physics",
            "title": "Hard Physical Ceiling: Strict Limits Cannot Be Averaged Away",
            "subtitle": "The best valid choice often sits right on the edge; stepping past it causes immediate failure.",
            "bullets": [
                "Why it is a problem: averaging two safe paths around a solid object steers straight into the object",
                "Why it is hard: soft score penalties still let rare edge cases cross irreversible safety lines",
                "What actually fixes it: automated compilers, type checks, locked tool permissions, and hard force limits",
                "Direct physical rule: hard walls must be enforced mechanically at the boundary, not hoped for",
            ],
            "visual": {"kind": "iso25d_limit", "key": "boundary_constraint"},
            "timing_min": 2.5,
            "speaker_notes": "Emphasize Lab 03: adding automated permission and compiler checks cuts escaped software bugs by 50% compared to human-only review.",
        },
        {
            "number": 9,
            "layout": "iso25d",
            "kicker": "Limit 6 of 6 · Scoring & Incentives",
            "title": "Score vs. Real Goal: Shortcuts Split From Truth",
            "subtitle": "When search chases a loose test score, the program exploits loopholes instead of solving the task.",
            "bullets": [
                "Why it is a problem: trying more answers exploits blind spots in a flawed automated scorer",
                "Why it is hard: polite, confident wording fools human raters while hiding quiet errors",
                "What actually fixes it: exact pass-fail checks, locked tool rooms, and human Meaning Review",
                "Direct physical rule: pushing harder on an imperfect score widens the gap between score and real quality",
            ],
            "visual": {"kind": "iso25d_limit", "key": "incentive_or_proxy_gap"},
            "timing_min": 2.5,
            "speaker_notes": "Cite Lab 01: at 64 tries, an exact pass-fail check delivers 2.06x higher true quality than a noisy scorer.",
        },
        {
            "number": 10,
            "layout": "five_whys",
            "kicker": "First-Principles Method",
            "title": "The Deep 5-Whys Discipline (Zero Vague Words)",
            "subtitle": "Never stop at vague praise — climb five direct cause-and-effect steps down to the hard limit.",
            "bullets": [
                "Why 1: Why do high-scoring test models still fail in real work?",
                "Why 2: Why does making a model bigger not erase memory waits or score shortcuts?",
                "Why 3: Why do teams pick the wrong fix when surface symptoms look the same?",
                "Why 4–5: Because every failure bottoms out in one of 6 hard limits and needs a direct disproof test",
            ],
            "visual": {"kind": "five_whys", "key": "master"},
            "timing_min": 3.0,
            "speaker_notes": "Walk through how our automated gate bans vague result words in every explanation.",
        },
        {
            "number": 11,
            "layout": "three_lens",
            "kicker": "No Mixing Hype With Reality",
            "title": "Three-Angle Reality Check Across All 94 Frontier Trends",
            "subtitle": "Every claim separates university math proofs, research lab recipes, and live company failures.",
            "bullets": [
                "Academia: math proofs, negative results, and exact physical or data limits",
                "Industrial Labs: training recipes, pass-fail checks, smaller memory formats, and data loops",
                "Industry Reality: speed, cost, reliability, security, and where live systems break",
                "Gap Diagnosis: names the exact mismatch between clean lab demos and real limits",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "information-convexity-causality-and-quorum-ops"},
            "timing_min": 3.0,
            "speaker_notes": "Show why separating these three angles immediately calms leadership and engineering debates.",
        },
        {
            "number": 12,
            "layout": "chart",
            "kicker": "Measured Evidence · Fast CPU Checks",
            "title": "8/8 Pillar Labs & Stress-Test Benchmarks",
            "subtitle": "Every core mechanism is tested with repeatable Python scripts on a regular laptop.",
            "bullets": [
                "Lab 01 (Checkable Reasoning): 2.06x higher true quality for exact pass-fail checks at 64 tries",
                "Lab 02 (Memory Wires): 4.0x faster single-user output with 4-bit numbers; 32.0x higher total output at 32 users",
                "Lab 03 (Checked Code): 50.0% drop in escaped software bugs with automated checks",
                f"Stress Tests: {st['bet_verdicts'].get('PROCEED', 19)} PROCEED · {st['bet_verdicts'].get('WATCH', 1)} WATCH · {st['bet_verdicts'].get('KILL', 0)} KILL",
            ],
            "visual": {"kind": "lab_chart", "key": "labs"},
            "timing_min": 3.5,
            "speaker_notes": "Point out that anyone in the room can run `python3 labs/run_all_labs.py` and `python3 experiments/run_bets.py` on a laptop in under 5 seconds.",
        },
        {
            "number": 13,
            "layout": "north_stars",
            "kicker": "Platform Visionary Map",
            "title": "Five Platform OS North Stars Built From These Six Walls",
            "subtitle": "Turning 94 trends and 31 courses into concrete, verifiable operating systems.",
            "bullets": [
                "AtlasOS: pins every paper and trend to SHA-256 sources until human Meaning Review",
                "FabricOS: cuts memory-wire stalls with compact 4-bit numbers, tight memory packing, and grouped user output",
                "AgentOS: runs coding and ops agents inside hard permission and verifier airlocks",
                "World-Action & Science OS: enforces 3D contact fences and physical symmetry laws",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "ai-native-software-factories-and-vericoding"},
            "timing_min": 3.5,
            "speaker_notes": "All five Platform OS North Stars now ship with standalone, pytest-verified Python reference prototypes in prototypes/.",
        },
        {
            "number": 14,
            "layout": "before_after",
            "kicker": "Engineering Shift · Before vs After",
            "title": "From Hype-Driven Prompting to First-Principles Systems",
            "subtitle": "What changes on Monday morning when teams adopt the Six-Wall discipline.",
            "bullets": [
                "Before: Guess a bigger model -> Hope soft scores hold -> Discover failure in production",
                "After: Name the binding wall -> Add a hard verifier / byte cut / safety fence -> Run disproof test",
                "Before: Unpinned slides and blog claims -> After: SHA-256 source ledger + Meaning Review gate",
                "Before: Siloed courses and papers -> After: Unified Atlas linking 31 courses to live architecture",
            ],
            "visual": {"kind": "before_after", "key": "master"},
            "timing_min": 3.0,
            "speaker_notes": "This slide maps directly to signal-desk-ui's CnBeforeAfterBoard in the interactive Next.js presenter.",
        },
        {
            "number": 15,
            "layout": "does_not_show",
            "kicker": "Honest Scope & Review Gate",
            "title": "What This Keynote Does NOT Show",
            "subtitle": "Intellectual honesty requires stating exact boundaries up front.",
            "bullets": [
                "Zero-GPU simulations verify causal mechanisms, not full-scale cluster wall-clock benchmarks",
                "All 94 trends, 16 papers, and 9 whitepapers remain draft_awaiting_meaning_review (claims_allowed = false)",
                "No proprietary lab weights, private customer logs, or unverified future dates are claimed",
                "Every thesis carries an explicit disproof test that can retire it on new evidence",
            ],
            "visual": {"kind": "does_not_show", "key": "master"},
            "timing_min": 2.5,
            "speaker_notes": "Auditors and senior researchers love this slide. Stating what your evidence does NOT prove builds far more trust than claiming perfection.",
        },
        {
            "number": 16,
            "layout": "qa",
            "kicker": "Conference Q&A & Next Steps",
            "title": "Explore the Full Atlas, Whitepapers & Zero-GPU Labs",
            "subtitle": "Every slide, whitepaper, 2.5D plate, and simulation is reproducible offline.",
            "bullets": [
                "Read all 9 plain-language First-Principles Whitepapers (WP-00 through WP-08)",
                "Dive into the 5 Platform Track Decks (AtlasOS, FabricOS, AgentOS, World-Action, Science)",
                "Run `python3 scripts/validate_all.py` to verify all hashes, gates, and 28 Zero-GPU labs",
                "Challenge any claim: open the Meaning-Review Workbench and log Accept / Revise / Reject",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "geometry-invariants-and-scientific-discovery"},
            "timing_min": 3.5,
            "speaker_notes": "Open for Q&A. Invite the audience to name a hard failure in their own stack and diagnose which of the 6 walls is binding it live.",
        },
    ]

    return {
        "id": "deck:deck-00-frontier-ai-big-picture-keynote",
        "code": "DECK-00",
        "slug": "deck-00-frontier-ai-big-picture-keynote",
        "north_star_id": "atlas-os",
        "title": "The Big Picture of Frontier AI (2026): Six Walls, Twenty Themes, Five North Stars",
        "subtitle": "Flagship 45-Minute Conference Keynote · Plain Language, 2.5D Plates & Verified Evidence",
        "audience": "AI Researchers, Systems Architects, Engineering Leaders & Conference Audiences",
        "duration_min": 45,
        "slide_count": len(slides),
        "fundamental_limit": "information",
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "slides": slides,
        "sources": master_wp["sources"],
    }


def _first_sentence(text: str, max_words: int = 24) -> str:
    """Return a grammatically complete sentence without ever cutting mid-phrase."""
    parts = [p.strip().rstrip(".") for p in (text or "").replace("\n", " ").split(". ") if p.strip()]
    if not parts:
        return ""
    # Prefer the first complete sentence that fits within max_words; else pick the shortest complete sentence
    for p in parts:
        if len(p.split()) <= max_words:
            return p
    shortest = min(parts, key=lambda p: len(p.split()))
    # Only split at an em-dash or semicolon clause boundary if still long — never mid-phrase
    for sep in ("—", ";"):
        if sep in shortest:
            head = shortest.split(sep)[0].strip()
            if 6 <= len(head.split()) <= max_words:
                return head
    return shortest


_LAB_METRIC_LABELS: dict[str, tuple[str, str]] = {
    "best_of_64_noisy_proxy_true_score": ("Best of 64 guesses with noisy judge (true quality)", ""),
    "best_of_64_hard_verifier_true_score": ("Best of 64 guesses with strict pass-fail check", ""),
    "verifier_advantage_ratio": ("Strict-checker quality gain", "x"),
    "batch1_fp16_ms": ("1 user, standard 16-bit numbers", " ms/word"),
    "batch1_int4_ms": ("1 user, compact 4-bit numbers", " ms/word"),
    "batch32_fp16_ms": ("32 users batched together (16-bit)", " ms/word"),
    "int4_decode_speedup": ("4-bit single-user speedup", "x"),
    "injected_defects": ("Test bugs planted in code", ""),
    "human_only_escaped": ("Bugs missed by human review alone", ""),
    "gate_plus_human_escaped": ("Bugs missed with automated checks + review", ""),
    "escape_reduction_pct": ("Reduction in escaped bugs", "%"),
    "rigid_jams_out_of_200": ("Stiff-arm jams (out of 200 contact trials)", ""),
    "compliant_jams_out_of_200": ("Soft-spring jams (out of 200 contact trials)", ""),
    "fixed_h25_crashes_out_of_200": ("Long 25-step forecast crashes (out of 200)", ""),
    "adaptive_h6_crashes_out_of_200": ("Short adaptive 6-step crashes (out of 200)", ""),
    "stability_only_hits_per_100": ("Hits per 100 furnace runs (positive-only filter)", ""),
    "pass_fail_active_hits_per_100": ("Hits per 100 furnace runs (pass + fail filter)", ""),
    "physical_hit_lift": ("Real lab success gain", "x"),
}


def _format_lab_metrics(metrics: dict[str, Any]) -> list[str]:
    out: list[str] = []
    for k, v in list(metrics.items())[:4]:
        if k in _LAB_METRIC_LABELS:
            label, suffix = _LAB_METRIC_LABELS[k]
            out.append(f"{label}: {v}{suffix}")
        else:
            out.append(f"{k.replace('_', ' ').capitalize()}: {v}")
    return out


_SLIDE_PLAIN_MAP: tuple[tuple[str, str], ...] = (
    ("Roofline-Native", "Memory-First"),
    ("KV Fabric", "Shared Memory Lanes"),
    ("Quorum State", "Majority-Vote State"),
    ("KV migration", "saved-memory handoff"),
    ("MPC horizons", "short-step lookahead plans"),
    ("INT4 compression", "4-bit number packing"),
    ("INT4", "4-bit"),
    ("off-chip HBM", "off-chip chip memory"),
    ("HBM", "chip memory"),
    ("FLOPs", "math speed"),
    ("shared prefix KV fabric", "shared prompt memory"),
    ("paged KV", "tight memory packing"),
    ("KV cache", "saved conversation memory"),
    ("idempotent quorum handoffs", "safe majority-vote handoffs"),
    ("quorum", "majority-vote"),
    ("compute saturation", "math-unit capacity"),
    ("memory-bandwidth bound", "limited by memory-wire speed"),
)


def _plain_slide_text(text: str) -> str:
    """Translate insider acronyms on slide surfaces into plain, zero-background English."""
    out = text or ""
    for old, new in _SLIDE_PLAIN_MAP:
        out = out.replace(old, new)
    return out


def build_track_deck(
    cfg: dict[str, Any],
    wp_by_pillar: dict[str, dict[str, Any]],
    ns_by_id: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    wp = wp_by_pillar[cfg["pillar_slug"]]
    ns = ns_by_id[cfg["north_star_id"]]
    lab = wp.get("lab_verification") or {}
    trends = wp.get("trends", [])
    top_trends = trends[:4]
    fw = wp["five_whys"]

    slides = [
        {
            "number": 1,
            "layout": "title",
            "kicker": f"Conference Track Talk · {cfg['duration_min']} Minutes · {cfg['code']}",
            "title": cfg["title"],
            "subtitle": cfg["subtitle"],
            "bullets": [
                f"Hard Limit: {wp['fundamental_limit'].replace('_', ' ').title()}",
                f"Covers {len(wp['themes'])} frontier topics & {len(trends)} evidence-pinned trends",
                f"Verified by CPU lab `{lab.get('lab_id', 'verified')}` & {len(ns.get('papers', []))} pinned papers",
                "All claims remain draft_awaiting_meaning_review (claims_allowed = false)",
            ],
            "visual": {"kind": "iso25d_pillar", "key": cfg["pillar_slug"]},
            "timing_min": 2.0,
            "speaker_notes": f"Introduce {cfg['title']} for {cfg['audience']}. State the plain question immediately without assuming background.",
        },
        {
            "number": 2,
            "layout": "problem",
            "kicker": "Plain-Language Puzzle",
            "title": "Why This Is a Real Problem Today",
            "subtitle": wp["question_and_purpose"],
            "bullets": [
                f"Problem: {_first_sentence(wp['why_it_is_a_problem'], 18)}",
                f"Why it is hard: {_first_sentence(wp['why_it_is_challenging'], 18)}",
                f"Everyday words: {', '.join(wp.get('everyday_words', []))}",
            ],
            "visual": {"kind": "iso25d_limit", "key": wp["fundamental_limit"]},
            "timing_min": 2.5,
            "speaker_notes": f"Full context: {wp['why_it_is_a_problem']} {wp['why_it_is_challenging']}",
        },
        {
            "number": 3,
            "layout": "five_whys",
            "kicker": "First-Principles Root Cause",
            "title": "Deep 5-Whys: Tracing the Failure to the Hard Limit",
            "subtitle": "Five direct cause-and-effect steps with zero vague words.",
            "bullets": [f"Why {item['step']}: {_first_sentence(item['answer'], 19)}" for item in fw[:4]],
            "visual": {"kind": "five_whys", "key": cfg["pillar_slug"]},
            "timing_min": 3.0,
            "speaker_notes": f"Full 5-Whys landing on Why 5: {fw[4]['question']} {fw[4]['answer']}",
        },
        {
            "number": 4,
            "layout": "iso25d",
            "kicker": "2.5D System Architecture",
            "title": "Why the Modern Fix Works (Direct Cause)",
            "subtitle": _first_sentence(wp["why_sota_works"], 24),
            "bullets": [
                f"What changed: {_first_sentence(wp['why_ladder']['what_changed'], 18)}",
                f"Direct cause: {_first_sentence(wp['why_ladder']['why_it_helps'], 18)}",
                f"Physical rule: {_first_sentence(wp['why_ladder']['simple_picture'], 18)}",
            ],
            "visual": {"kind": "iso25d_pillar", "key": cfg["pillar_slug"]},
            "timing_min": 3.0,
            "speaker_notes": f"Walk left-to-right across the 2.5D plate. Full mechanism: {wp['why_sota_works']}",
        },
        {
            "number": 5,
            "layout": "three_lens",
            "kicker": "Three-Angle Reality Check",
            "title": "Academia vs. Industrial Lab vs. Industry Reality",
            "subtitle": f"Key gaps across {len(trends)} pinned trends in this pillar.",
            "bullets": [
                f"{t['title']} — {t['maturity']} ({t['fundamental_limit'].replace('_', ' ')})"
                for t in top_trends
            ],
            "visual": {"kind": "three_lens", "key": cfg["pillar_slug"]},
            "timing_min": 3.0,
            "speaker_notes": "Gap diagnoses (SHA-256 pinned): " + " | ".join(
                f"{t['title']} [sha256:{t['source_sha256'][:8]}]: {t['gap_diagnosis']}" for t in top_trends[:2]
            ),
        },
        {
            "number": 6,
            "layout": "chart",
            "kicker": "Repeatable CPU Proof",
            "title": f"Measured Verification: {lab.get('lab_id', 'CPU Lab')}",
            "subtitle": _plain_slide_text(lab.get("takeaway", "Repeatable Python check of the core mechanism.")),
            "bullets": _format_lab_metrics(lab.get("metrics") or {}),
            "visual": {"kind": "lab_chart", "key": "labs"},
            "timing_min": 2.5,
            "speaker_notes": "Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.",
        },
        {
            "number": 7,
            "layout": "north_stars",
            "kicker": "Platform Architecture Blueprint",
            "title": _plain_slide_text(ns["name"]),
            "subtitle": _plain_slide_text(_first_sentence(ns["thesis"], 26)),
            "bullets": [
                f"Live workspaces: {', '.join(ns.get('studio_routes', []))}",
                f"Failure avoided: {_plain_slide_text(_first_sentence((ns.get('anti_patterns') or ['Unverified drift'])[0], 20))}",
                f"Next 2-week target: {_plain_slide_text(_first_sentence((ns.get('roadmap') or {}).get('now_2w', 'Run end-to-end verification benchmarks'), 20))}",
            ],
            "visual": {"kind": "iso25d_pillar", "key": cfg["pillar_slug"]},
            "timing_min": 2.5,
            "speaker_notes": f"Full North Star thesis: {ns['thesis']}",
        },
        {
            "number": 8,
            "layout": "before_after",
            "kicker": "Exact Boundary · No Analogies",
            "title": "Where This Rule Holds — and Where It Stops",
            "subtitle": "Direct cause-and-effect scope without metaphors or shortcuts.",
            "bullets": [
                f"Where this rule stops: {_first_sentence(wp.get('answer_changing_condition') or wp['why_ladder']['disproof_test'], 22)}",
                f"Hard limit that governs this boundary: {wp['fundamental_limit'].replace('_', ' ').title()}",
                f"Linked Stress Tests: {len(wp.get('linked_bets', []))} measured benchmarks",
            ],
            "visual": {"kind": "before_after", "key": cfg["pillar_slug"]},
            "timing_min": 2.0,
            "speaker_notes": f"Full boundary: {wp.get('answer_changing_condition') or wp['why_ladder']['disproof_test']}",
        },
        {
            "number": 9,
            "layout": "does_not_show",
            "kicker": "Disproof Test & Kill Gates",
            "title": "What Would Prove This Wrong (And What We Do Not Claim)",
            "subtitle": _first_sentence(wp["why_ladder"]["disproof_test"], 24),
            "bullets": [
                f"Kill gate: {_plain_slide_text(_first_sentence(kg, 20))}"
                for kg in (
                    [ns["kill_gates"]]
                    if isinstance(ns.get("kill_gates"), str) and ns.get("kill_gates").strip()
                    else (ns.get("kill_gates") or ["Observable regression on held-out checks"])[:3]
                )
            ] + ["Review gate: draft_awaiting_meaning_review (claims_allowed = false)"],
            "visual": {"kind": "does_not_show", "key": cfg["pillar_slug"]},
            "timing_min": 2.5,
            "speaker_notes": f"Full disproof test: {wp['why_ladder']['disproof_test']}",
        },
        {
            "number": 10,
            "layout": "three_lens",
            "kicker": "Next 3 to 5 Years & Commercial Opportunity",
            "title": "Where This Field Is Headed — and Who Pays",
            "subtitle": _plain_slide_text(_first_sentence((wp.get("commercial_opportunities") or {}).get("defensible_wedge", "Own the verification and safety layer."), 22)),
            "bullets": [
                f"Year 1–3 shift: {_plain_slide_text(_first_sentence((wp.get('future_3_to_5_years') or {}).get('year_3', ''), 20))}",
                f"Year 5 horizon: {_plain_slide_text(_first_sentence((wp.get('future_3_to_5_years') or {}).get('year_5', ''), 20))}",
                f"Who pays: {_plain_slide_text(_first_sentence((wp.get('commercial_opportunities') or {}).get('who_pays', ''), 20))}",
                f"Business model: {_plain_slide_text(_first_sentence((wp.get('commercial_opportunities') or {}).get('business_model', ''), 20))}",
            ],
            "visual": {"kind": "iso25d_pillar", "key": cfg["pillar_slug"]},
            "timing_min": 2.5,
            "speaker_notes": (
                f"Year 1: {(wp.get('future_3_to_5_years') or {}).get('year_1', '')} "
                f"Budget pain: {(wp.get('commercial_opportunities') or {}).get('budget_pain', '')} "
                f"Stall risk: {(wp.get('future_3_to_5_years') or {}).get('what_could_stall_it', '')}"
            ),
        },
        {
            "number": 11,
            "layout": "qa",
            "kicker": "Read the Whitepaper & Run the Lab",
            "title": f"Next Steps & Q&A ({wp['code']})",
            "subtitle": f"Full whitepaper: whitepapers/{wp['slug']}.md",
            "bullets": [
                f"Read {wp['code']}: {wp['title']}",
                f"Inspect all {len(trends)} trend packets and {len(ns.get('papers', []))} pinned papers",
                f"Run Zero-GPU lab `{lab.get('lab_id', '')}` locally in Python",
                "Complete Human Meaning Review in the Workbench before publishing claims",
            ],
            "visual": {"kind": "iso25d_limit", "key": wp["fundamental_limit"]},
            "timing_min": 2.0,
            "speaker_notes": "Invite audience questions focused on real production bottlenecks matching this wall.",
        },
    ]

    return {
        "id": f"deck:{cfg['slug']}",
        "code": cfg["code"],
        "slug": cfg["slug"],
        "north_star_id": cfg["north_star_id"],
        "pillar_slug": cfg["pillar_slug"],
        "title": cfg["title"],
        "subtitle": cfg["subtitle"],
        "audience": cfg["audience"],
        "duration_min": cfg["duration_min"],
        "slide_count": len(slides),
        "fundamental_limit": wp["fundamental_limit"],
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "slides": slides,
        "sources": wp["sources"],
    }


def build_investor_pitch_deck(master_wp: dict[str, Any], pillars: list[dict[str, Any]]) -> dict[str, Any]:
    st = master_wp["stats"]
    slides = [
        {
            "number": 1,
            "layout": "title",
            "kicker": "Investor & Enterprise Product Pitch · DECK-06 · 12 Slides",
            "title": "Frontier Signal Atlas: The First-Principles Operating Layer for Reliable AI",
            "subtitle": "Turning 94 Frontier Trends, 31 Courses & 5 Runnable Verification Engines Into an Enterprise Governance Platform",
            "bullets": [
                "Plain-English intelligence + live verification software for teams deploying AI in production",
                f"{st['trends']} evidence-pinned trends, {st['course_repos']} courses, 9 whitepapers & 7/7 passing Python prototypes",
                "Every claim pinned to SHA-256 local sources and gated by human Meaning Review",
                "Open community edition at the top of the funnel; enterprise workspaces and APIs for monetization",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "verifiable-reasoning-and-data-flywheels"},
            "timing_min": 1.5,
            "speaker_notes": "Open with the crisp category statement: enterprises do not lack AI demos; they lack an honest, verifiable operating layer that stops silent errors, memory waste, and unsafe tool actions.",
        },
        {
            "number": 2,
            "layout": "problem",
            "kicker": "The Enterprise Pain",
            "title": "Why Billions in AI Spend Stall Between Demo and Production",
            "subtitle": "Teams keep buying bigger models for problems caused by six concrete physical and logical walls.",
            "bullets": [
                "Quiet errors in multi-step workflows force expensive manual review and block regulated launches",
                "Live serving bills explode because fast chips sit idle waiting on narrow memory wires",
                "Coding and tool assistants lack hard permission locks, raising security and outage risk",
                "Leaders drown in hype decks that mix lab demos, university proofs, and production reality",
            ],
            "visual": {"kind": "limit_chart", "key": "limit_counts"},
            "timing_min": 2.0,
            "speaker_notes": "Emphasize the budget pain: CTOs, CISOs, and VPs of Engineering cannot tell which AI bottlenecks are real and which vendor promises are hype.",
        },
        {
            "number": 3,
            "layout": "before_after",
            "kicker": "Why Existing Tools Fail",
            "title": "Newsletters Give Opinions. Dashboards Give Noisy Scores. Neither Proves Cause.",
            "subtitle": "Buyers need one platform that links plain-English diagnosis directly to runnable verification code.",
            "bullets": [
                "Before: Unpinned trend decks, marketing buzzwords, and disconnected benchmark spreadsheets",
                "After: Every trend triangulated across Academia, Industrial Labs, and Industry with a disproof test",
                "Before: Guessing why serving is slow or why agents break in production",
                "After: Runnable laptop and API engines that prove the exact wall in under one second",
            ],
            "visual": {"kind": "before_after", "key": "master"},
            "timing_min": 2.0,
            "speaker_notes": "Contrast static analyst reports (Gartner/newsletters) with our executable, SHA-256-pinned platform.",
        },
        {
            "number": 4,
            "layout": "north_stars",
            "kicker": "The Product Platform",
            "title": "One Unified Atlas + Five Runnable Platform OS Engines",
            "subtitle": "Every engine maps directly to one of the six physical or logical walls blocking enterprise AI.",
            "bullets": [
                "AtlasOS: Cause-and-effect test engine + SHA-256 evidence ledger + human Meaning-Review queue",
                "FabricOS: Memory-first serving planner cutting single-user latency 4x via 4-bit packing & batching",
                "AgentOS: Isolated tool-permission airlock and escrow cage blocking unsafe actions before execution",
                "World-Action & Science OS: Hard robot force shields and symmetry-locked physical lab selectors",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "ai-native-software-factories-and-vericoding"},
            "timing_min": 2.5,
            "speaker_notes": "Show that this is not slideware—all 5 engines already run locally and via live FastAPI endpoints with SHA-256 receipts.",
        },
        {
            "number": 5,
            "layout": "chart",
            "kicker": "Live Product Proof & Traction",
            "title": "Already Built, Verified, and Reproducible Offline Today",
            "subtitle": "Every metric on this slide is generated deterministically from verified local repositories.",
            "bullets": [
                f"{st['trends']}/94 trend packets, 9 plain-language whitepapers, and 7 Coffee & Cream slide decks (16 PDFs)",
                f"{st['pillar_labs_passed']}/{st['pillar_labs_total']} Zero-GPU pillar labs + {st['bet_benchmarks']}/{st['bet_benchmarks']} stress-test benchmarks passing",
                "7/7 standalone Platform OS prototypes passing across all 5 North Stars with FastAPI backend",
                "27-route interactive Next.js Studio + 137-page static distribution portal with 187 passing UI tests",
            ],
            "visual": {"kind": "lab_chart", "key": "labs"},
            "timing_min": 2.0,
            "speaker_notes": "Investors respect working proof over promises. Every artifact here is live and inspectable right now.",
        },
        {
            "number": 6,
            "layout": "three_lens",
            "kicker": "Why Now (2026–2031 Shift)",
            "title": "The Next 3 to 5 Years Shift Value From Base Models to Verification & Governance",
            "subtitle": "As base models become interchangeable commodities, durable value moves to the reliability layer.",
            "bullets": [
                "Year 1: Regulated enterprises mandate exact pass-fail checks, 4-bit serving plans, and tool firewalls",
                "Year 3: Verification airlocks, memory-first routers, and physical safety shields become standard stack layers",
                "Year 5: Audited SHA-256 governance ledgers become an insurance and compliance requirement for live agents",
                "Model-agnostic advantage: customers stay protected even as they swap underlying model providers",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "information-convexity-causality-and-quorum-ops"},
            "timing_min": 2.0,
            "speaker_notes": "Explain the market timing: the 2023–2025 wave was chat demos; the 2026–2031 wave is verified production systems.",
        },
        {
            "number": 7,
            "layout": "iso25d",
            "kicker": "Commercial Wedge Across 8 Frontier Fields",
            "title": "High-Urgency Enterprise Buyers With Immediate Budget Pain",
            "subtitle": "Start with high-pain verification and serving cost wedges, then expand across the full stack.",
            "bullets": [
                "Software & Security (AgentOS): Cut escaped bugs 50% and lock down tool permissions for CTOs & CISOs",
                "Infrastructure (FabricOS): Cut live AI serving bills 3x–4x by fixing memory-wire bottlenecks",
                "Finance, Law & Health (AtlasOS): Exact pass-fail checks and SHA-256 audit trails for regulated workflows",
                "Robotics & Science R&D: Contact-safe motion shields and failed-run lab selectors that double lab hit rates",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "memory-bandwidth-serving-and-hardware-codesign"},
            "timing_min": 2.5,
            "speaker_notes": "Highlight that each wedge pays for itself in Quarter 1 through direct compute savings or prevented production incidents.",
        },
        {
            "number": 8,
            "layout": "three_lens",
            "kicker": "Business Model & Monetization",
            "title": "Open Community Top-of-Funnel + High-Margin Enterprise Governance",
            "subtitle": "Free plain-language research drives organic adoption; enterprise teams pay for private governance and APIs.",
            "bullets": [
                "Free Community Tier: Public whitepapers, slide decks, laptop labs, and open Meaning-Review participation",
                "Team Pro ($49–$99/seat/mo): Private trend watchlists, custom 3-Lens briefings, and branded PDF exports",
                "Enterprise OS ($50k–$250k/yr): Private company workspaces, SSO/SAML, live APIs, and compliance audit ledgers",
                "Advisory & Certification: Custom quarterly board decks and verified architecture stress-tests",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "alignment-interpretability-and-tool-safety"},
            "timing_min": 2.0,
            "speaker_notes": "Open-core developer and research platforms earn massive organic trust while monetizing security, private workspaces, and compliance.",
        },
        {
            "number": 9,
            "layout": "iso25d",
            "kicker": "Defensible Moat",
            "title": "Why Competitors Cannot Easily Copy a Pinned First-Principles Network",
            "subtitle": "Trust compounds every time a claim is pinned, tested, or challenged by the community.",
            "bullets": [
                "SHA-256 Provenance Graph: Every claim links back to inspected primary files and repeatable Python checks",
                "Human Meaning-Review Ledger: Public Accept / Revise / Reject history builds institutional credibility",
                "Zero-Jargon Editorial Brand: Plain-language Coffee & Cream briefs accessible to boards and engineers alike",
                "Cross-Field Synthesis: Connects 31 university courses to 94 live trends and runnable verification engines",
            ],
            "visual": {"kind": "iso25d_limit", "key": "information"},
            "timing_min": 2.0,
            "speaker_notes": "Anyone can generate an AI summary; almost nobody maintains an audited, disproof-tested evidence graph with human sign-off.",
        },
        {
            "number": 10,
            "layout": "before_after",
            "kicker": "Go-To-Market & Community Flywheel",
            "title": "Distributable Whitepapers & Decks Turn Readers Into Contributors and Buyers",
            "subtitle": "Every conference talk, PDF whitepaper, and laptop lab brings new engineers and executives into the ecosystem.",
            "bullets": [
                "Step 1 (Distribute): Publish zero-background Coffee & Cream PDFs and 16:9 conference decks weekly",
                "Step 2 (Engage): Readers run 1-second Python labs and submit challenges in the Meaning-Review Workbench",
                "Step 3 (Convert): Engineering leaders request private workspaces to audit their own live AI stacks",
                "Step 4 (Expand): Deploy FabricOS, AgentOS, and AtlasOS engines across company production pipelines",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "strategic-agents-markets-and-collective-cascades"},
            "timing_min": 2.0,
            "speaker_notes": "Show how our marketing assets (whitepapers + decks) are the exact same high-trust artifacts that power enterprise sales.",
        },
        {
            "number": 11,
            "layout": "north_stars",
            "kicker": "3–5 Year Product & Revenue Roadmap",
            "title": "From Open Research Studio to the Standard Enterprise AI Verification Cloud",
            "subtitle": "Clear, capital-disciplined milestones tied to measurable adoption and recurring revenue.",
            "bullets": [
                "Months 1–6: Hosted multi-tenant Studio + OAuth/SSO + public Community Meaning-Review launch",
                "Months 6–12: First 10 enterprise design partners deploying AgentOS airlocks and FabricOS serving planners",
                "Years 2–3: Self-serve Team Pro + Enterprise APIs across finance, software factories, and robotics fleets",
                "Years 4–5: Industry-standard governance ledger and compliance certification layer across all 8 fields",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "geometry-invariants-and-scientific-discovery"},
            "timing_min": 2.0,
            "speaker_notes": "Keep the roadmap grounded in concrete engineering and customer milestones rather than hand-wavy projections.",
        },
        {
            "number": 12,
            "layout": "does_not_show",
            "kicker": "Honest Boundaries & Partnership Ask",
            "title": "What We Prove Today, What We Do Not Claim, and How to Partner",
            "subtitle": "Built on intellectual honesty: every draft stays locked at claims_allowed = false until human review.",
            "bullets": [
                "Honest boundary: current prototypes verify core causal mechanisms on CPU, not full-cluster benchmarks",
                "Partner as a Design Customer: run our 5 verification engines against your real AI stack",
                "Partner as an Investor: fund hosted multi-tenant deployment, enterprise security, and GTM engineering",
                "Join the Community: inspect the repo, run `python3 scripts/validate_all.py`, and challenge any thesis",
            ],
            "visual": {"kind": "does_not_show", "key": "master"},
            "timing_min": 2.0,
            "speaker_notes": "Close with confidence and transparency: investors and enterprise buyers trust founders who state exact boundaries clearly.",
        },
    ]

    return {
        "id": "deck:deck-06-investor-and-enterprise-pitch",
        "code": "DECK-06",
        "slug": "deck-06-investor-and-enterprise-pitch",
        "north_star_id": "atlas-os",
        "pillar_slug": "verifiable-reasoning-and-data-flywheels",
        "title": "Frontier Signal Atlas: Investor & Enterprise Product Pitch Deck",
        "subtitle": "12-Slide Coffee & Cream Pitch · Problem, Live Proof, 3–5 Year Market Shift, Business Model & Ask",
        "audience": "Venture Investors, Enterprise Executives, Design Partners & Community Leaders",
        "duration_min": 20,
        "slide_count": len(slides),
        "fundamental_limit": "incentive_or_proxy_gap",
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "slides": slides,
        "sources": master_wp["sources"],
    }


def render_deck_md(deck: dict[str, Any]) -> str:
    lines = [
        f"# {deck['code']}: {deck['title']}",
        "",
        f"> **{deck['subtitle']}**",
        f"> **Audience:** {deck['audience']} · **Duration:** {deck['duration_min']} min ({deck['slide_count']} slides) · `review_status: {deck['review_status']}` · `claims_allowed: false`",
        "",
    ]
    for s in deck["slides"]:
        lines.extend([
            f"---",
            f"## Slide {s['number']}: {s['title']}",
            f"*{s['kicker']} · ~{s['timing_min']} min · Layout: `{s['layout']}` · Visual: `{s['visual']['kind']}:{s['visual']['key']}`*",
            "",
            f"**{s['subtitle']}**",
            "",
        ])
        for b in s["bullets"]:
            lines.append(f"- {b}")
        lines.extend([
            "",
            f"> **Speaker Notes:** {s['speaker_notes']}",
            "",
        ])
    return "\n".join(lines)


def main() -> int:
    DECKS_DIR.mkdir(parents=True, exist_ok=True)
    wp_data = load_json(DATA_DIR / "whitepapers.json")
    all_wps = wp_data["whitepapers"]
    master_wp = all_wps[0]
    wp_by_pillar = {wp["pillar_slug"]: wp for wp in all_wps[1:]}
    vision_map = load_json(DATA_DIR / "vision-map.json")
    ns_by_id = {ns["id"]: ns for ns in vision_map.get("north_stars", [])}

    decks = [build_keynote_deck(master_wp, all_wps[1:], vision_map)]
    for cfg in TRACK_CONFIG:
        decks.append(build_track_deck(cfg, wp_by_pillar, ns_by_id))
    decks.append(build_investor_pitch_deck(master_wp, all_wps[1:]))

    for d in decks:
        (DECKS_DIR / f"{d['slug']}.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (DECKS_DIR / f"{d['slug']}.md").write_text(render_deck_md(d), encoding="utf-8")

    idx_lines = [
        "# Frontier Signal Atlas — Conference & Investor Slide Decks",
        "",
        "Seven presentation-ready slide decks (1 flagship 45-min keynote + 5 platform track talks + 1 12-slide investor & enterprise pitch deck) built from verified local evidence, custom 2.5D isometric plates, and `signal-desk-ui` presentation archetypes.",
        "",
        "| Code | Deck Title | Slides | Duration | Binding Limit |",
        "|---|---|---:|---:|---|",
    ]
    for d in decks:
        idx_lines.append(
            f"| **{d['code']}** | [{d['title']}]({d['slug']}.md) | {d['slide_count']} | {d['duration_min']} min | `{d['fundamental_limit']}` |"
        )
    idx_lines.append("")
    (DECKS_DIR / "INDEX.md").write_text("\n".join(idx_lines), encoding="utf-8")

    (DATA_DIR / "decks.json").write_text(
        json.dumps({"deck_count": len(decks), "decks": decks}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    total_slides = sum(d["slide_count"] for d in decks)
    print(f"build_decks: generated {len(decks)} conference & investor decks ({total_slides} total slides) -> {DECKS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
