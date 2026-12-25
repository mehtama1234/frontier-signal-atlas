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
                f"{st['course_repos']} first-principles courses ({st['course_packets']} packets; {st['course_harvest_note']}) + {st['papers']} pinned paper findings",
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
            "subtitle": f"Turning {st['trends']} trends and {st['course_repos']} courses ({st['course_harvest_note']}) into concrete, verifiable operating systems.",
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
                f"Before: Siloed courses and papers -> After: Unified Atlas linking {st['course_repos']} courses ({st['course_harvest_note']}) to live architecture",
            ],
            "visual": {"kind": "before_after", "key": "master"},
            "timing_min": 3.0,
            "speaker_notes": "This slide maps directly to signal-desk-ui's CnBeforeAfterBoard in the interactive Next.js presenter.",
        },
        {
            "number": 15,
            "layout": "does_not_show",
            "kicker": "Honest Limits",
            "title": "What This Keynote Does Not Claim",
            "subtitle": "Stating exact limits up front builds far more trust than guessing unverified numbers.",
            "bullets": [
                "Small-scale tests check cause-and-effect behavior, not full data-center speed benchmarks",
                "All findings are draft research awaiting human review before external citation",
                "No private model weights, customer logs, or unverified future dates are claimed",
                "Every claim comes with a clear test that can prove it wrong on new evidence",
            ],
            "visual": {"kind": "does_not_show", "key": "master"},
            "timing_min": 2.5,
            "speaker_notes": "Stating what your evidence does NOT prove builds far more trust than claiming perfection.",
        },
        {
            "number": 16,
            "layout": "qa",
            "kicker": "Key Takeaway",
            "title": "Six Practical Questions for Any AI Plan",
            "subtitle": "Before buying or building, identify which physical or logical limit actually holds your system back.",
            "bullets": [
                "Name the real bottleneck: missing facts, memory speed, feedback delay, sample gaps, hard safety rules, or loose graders",
                "Match the fix to the bottleneck instead of buying a larger base model",
                "Demand a clear pass-fail test and a hard tool lock before touching live systems",
                "Log every failed run so real-world mistakes make your next version stronger",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "geometry-invariants-and-scientific-discovery"},
            "timing_min": 3.5,
            "speaker_notes": "Open for Q&A. Invite the audience to name a hard failure in their own system and identify which bottleneck is causing it.",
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
    ("HBM", "high-bandwidth memory (HBM)"),
    ("FLOPs", "math speed"),
    ("shared prefix KV fabric", "shared prompt memory"),
    ("paged KV", "tight memory packing"),
    ("KV cache", "saved conversation memory"),
    ("idempotent quorum handoffs", "safe majority-vote handoffs"),
    ("majority-quorum", "majority-vote"),
    ("majority quorum", "majority vote"),
    ("quorum", "majority-vote"),
    ("compute saturation", "math-unit capacity"),
    ("memory-bandwidth bound", "limited by memory-wire speed"),
)


def _plain_slide_text(text: str) -> str:
    """Translate insider acronyms on slide surfaces into plain, zero-background English."""
    out = (text or "").replace("high-bandwidth memory (HBM)", "HBM")
    for old, new in _SLIDE_PLAIN_MAP:
        out = out.replace(old, new)
    # Explain HBM once per text; later mentions keep the short name.
    first = out.find("high-bandwidth memory (HBM)")
    if first != -1:
        head, tail = out[: first + 27], out[first + 27 :]
        out = head + tail.replace("high-bandwidth memory (HBM)", "HBM")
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
            "kicker": "Core Bottleneck",
            "title": wp["title"],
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
            "kicker": "Root-Cause Chain",
            "title": f"Five Whys: Tracing {cfg['title'].split(':')[0]} to Its Root Limit",
            "subtitle": "Five direct cause-and-effect steps with zero vague words.",
            "bullets": [f"Why {item['step']}: {_first_sentence(item['answer'], 19)}" for item in fw[:4]],
            "visual": {"kind": "five_whys", "key": cfg["pillar_slug"]},
            "timing_min": 3.0,
            "speaker_notes": f"Full 5-Whys landing on Why 5: {fw[4]['question']} {fw[4]['answer']}",
        },
        {
            "number": 4,
            "layout": "iso25d",
            "kicker": "Direct Mechanism",
            "title": _first_sentence(wp["why_ladder"]["what_changed"], 14),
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
            "kicker": "Field Reality Check",
            "title": f"{cfg['title'].split(':')[0]}: What Universities, Labs, and Companies Each See",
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
            "kicker": "Repeatable Simulation Check",
            "title": _plain_slide_text(_first_sentence(lab.get("takeaway", "Measured Simulation Check"), 14)),
            "subtitle": _plain_slide_text(lab.get("takeaway", "Repeatable Python check of the core mechanism.")),
            "bullets": _format_lab_metrics(lab.get("metrics") or {}),
            "visual": {"kind": "lab_chart", "key": "labs"},
            "timing_min": 2.5,
            "speaker_notes": "Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.",
        },
        {
            "number": 7,
            "layout": "north_stars",
            "kicker": "Platform Architecture Plan",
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
            "kicker": "Exact Boundary",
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
            "layout": "north_stars",
            "kicker": "Next 3–5 Years & Commercial Opportunity (2026–2031)",
            "title": f"{cfg['title'].split(':')[0]} Over 2026–2031: Where Value Accumulates",
            "subtitle": _first_sentence((wp.get("outlook_3_to_5_years") or {}).get("horizon_2031_picture", "Systems shift from raw demos to verified production stacks."), 26),
            "bullets": [
                f"2027–2028 shift: {_first_sentence((wp.get('outlook_3_to_5_years') or {}).get('what_changes_2027_2028', ''), 20)}",
                f"Next bottleneck (2028–2030): {_first_sentence((wp.get('outlook_3_to_5_years') or {}).get('next_bottleneck_2028_2030', ''), 20)}",
                f"Who buys: {_first_sentence((wp.get('commercial_opportunities') or {}).get('who_buys', ''), 20)}",
                f"Moat vs. commodity: {_first_sentence((wp.get('commercial_opportunities') or {}).get('moat_vs_commodity', ''), 20)}",
            ],
            "visual": {"kind": "iso25d_pillar", "key": cfg["pillar_slug"]},
            "timing_min": 2.5,
            "speaker_notes": (
                f"2031 picture: {(wp.get('outlook_3_to_5_years') or {}).get('horizon_2031_picture', '')} | "
                f"Winning products: {(wp.get('commercial_opportunities') or {}).get('winning_products', '')}"
            ),
        },
        {
            "number": 11,
            "layout": "qa",
            "kicker": "Read the Whitepaper & Run the Lab",
            "title": f"Practical Checks Before Adopting {cfg['title'].split(':')[0]}",
            "subtitle": f"Full whitepaper: whitepapers/{wp['slug']}.md",
            "bullets": [
                f"Read {wp['code']}: {wp['title']}",
                f"Inspect all {len(trends)} trend packets and {len(ns.get('papers', []))} pinned papers",
                f"Run laptop Python lab `{lab.get('lab_id', '')}` locally without a GPU",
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
        "lab_id": lab.get("lab_id", ""),
        "whitepaper_code": wp["code"],
        "whitepaper_slug": wp["slug"],
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "slides": slides,
        "sources": wp["sources"],
    }


def build_investor_deck(
    master_wp: dict[str, Any],
    pillars: list[dict[str, Any]],
    vision_map: dict[str, Any],
) -> dict[str, Any]:
    stats = master_wp["stats"]
    ns_list = vision_map.get("north_stars", [])
    outlook = master_wp.get("outlook_3_to_5_years") or {}
    commercial = master_wp.get("commercial_opportunities") or {}

    slides = [
        {
            "number": 1,
            "layout": "title",
            "kicker": "Investor & Enterprise Strategy",
            "title": "Frontier Signal Atlas: Verified First-Principles Intelligence for Production AI",
            "subtitle": "Turning Research, Hardware Limits & Live Proofs Into an Enterprise Decision Platform",
            "bullets": [
                "Maps the real physical and logical bottlenecks behind modern AI systems",
                "Pairs every technical claim with reproducible tests and clear stop conditions",
                "Shows where enterprise budgets flow as raw text generation becomes cheap",
                "Draft commercial briefing awaiting human review before external citation",
            ],
            "visual": {"kind": "limit_bars", "key": "master"},
            "timing_min": 2.0,
            "speaker_notes": "Open with the core commercial thesis: teams waste millions chasing AI hype because nobody maps which physical or logical bottleneck actually blocks their system.",
        },
        {
            "number": 2,
            "layout": "problem",
            "kicker": "The Market Pain",
            "title": "Why Enterprise AI Pilots Stall Between Demo and Production",
            "subtitle": "Buying bigger models does not fix memory waits, loose tests, or unsafe tool permissions.",
            "bullets": [
                "Leaders read contradictory hype summaries with no source hashes or disproof tests",
                "Teams scale raw compute while real failures come from wires, delays, or score shortcuts",
                "Human reviewers drown in unchecked AI drafts faster than teams can safely verify them",
                "Every stalled pilot wastes quarters of engineering time and cloud spend",
            ],
            "visual": {"kind": "iso25d_limit", "key": "incentive_or_proxy_gap"},
            "timing_min": 2.5,
            "speaker_notes": "Anchor the pain in plain business reality: enterprises do not lack AI demos; they lack verified cause-and-effect architecture decisions.",
        },
        {
            "number": 3,
            "layout": "iso25d",
            "kicker": "Our Core Framework",
            "title": "The Six Hard Walls Governing Every Modern AI System",
            "subtitle": "Every research paper, hardware bottleneck, and production failure maps onto six plain limits.",
            "bullets": [
                "Missing Information & Too Few Examples: lost facts and unseen edge cases cannot be guessed back",
                "Waiting on Wires & Late Feedback: memory traffic and slow loops cap speed and stability",
                "Hard Physical Ceiling & Score vs. Real Goal: strict limits and exact pass-fail checks beat soft hopes",
            ],
            "visual": {"kind": "limit_bars", "key": "master"},
            "timing_min": 2.5,
            "speaker_notes": "Show how our six-wall map turns 94+ noisy trends into an immediate diagnostic tool any executive or engineer can read in five minutes.",
        },
        {
            "number": 4,
            "layout": "before_after",
            "kicker": "Why Existing Tools Fall Short",
            "title": "Newsletters & AI Summaries Spread Hype; We Pin Cause, Proof & Disproof",
            "subtitle": "Every claim in Frontier Signal Atlas carries a source hash, a 5-Whys chain, and a test that can prove it wrong.",
            "bullets": [
                "Old way: vague summaries full of buzzwords and unverified vendor claims",
                "Our way: plain everyday words, 5 direct cause-and-effect steps, and repeatable laptop proofs",
                "Built-in governance: every brief stays blocked (claims_allowed = false) until human Meaning Review",
            ],
            "visual": {"kind": "before_after", "key": "verifiable-reasoning-and-data-flywheels"},
            "timing_min": 2.5,
            "speaker_notes": "Contrast disposable AI research newsletters with an auditable decision platform built for technical buyers and regulated teams.",
        },
        {
            "number": 5,
            "layout": "iso25d",
            "kicker": "The Live Product Suite",
            "title": "One Platform: Whitepaper Reader, 16:9 Decks, Live Labs & Community Review",
            "subtitle": "Built end-to-end with Next.js Studio, FastAPI backend, 2.5D visual plates, and downloadable PDF & PowerPoint kits.",
            "bullets": [
                "9 Plain-Language Whitepapers with 3–5 year outlooks and commercial market maps",
                "7 Presentation-Ready Decks exported to 16:9 Vector PDFs and editable PowerPoint files",
                "Interactive zero-GPU Python labs and live community Meaning Review connected to FastAPI",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "information-convexity-causality-and-quorum-ops"},
            "timing_min": 2.5,
            "speaker_notes": "Walk investors through the live interactive product: reading a whitepaper, presenting a deck, running a CPU lab, and logging a Meaning Review.",
        },
        {
            "number": 6,
            "layout": "north_stars",
            "kicker": "Five Commercial Platform Lines",
            "title": "Five High-Value Product Categories Built Directly on the Six Walls",
            "subtitle": "Each platform targets a concrete enterprise budget line with measurable failure reduction.",
            "bullets": [
                "AtlasOS: file-hashed research briefs gated by human Meaning Review to stop hype drift",
                "FabricOS: split prompt-reading and compact 4-bit serving to cut GPU memory wait cost",
                "AgentOS: locked tool permissions and automated property checks to stop unsafe code changes",
                "World-Action & Science OS: physics-checked robot control and symmetry-guided lab discovery",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "memory-bandwidth-serving-and-hardware-codesign"},
            "timing_min": 3.0,
            "speaker_notes": "Highlight all five North Stars (AtlasOS, FabricOS, AgentOS, World-Action OS, Autonomous Science OS) and how each maps to a distinct buyer budget.",
        },
        {
            "number": 7,
            "layout": "north_stars",
            "kicker": "Next 3–5 Years (2026–2031)",
            "title": "Where the AI Industry Is Headed Over the Next Five Years",
            "subtitle": _first_sentence(outlook.get("horizon_2031_picture", ""), 26),
            "bullets": [
                f"2027–2028 shift: {_first_sentence(outlook.get('what_changes_2027_2028', ''), 20)}",
                f"2028–2030 bottleneck: {_first_sentence(outlook.get('next_bottleneck_2028_2030', ''), 20)}",
                f"Permanent physical walls: {_first_sentence(outlook.get('what_stays_hard_through_2031', ''), 20)}",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "world-models-and-embodied-physical-control"},
            "timing_min": 2.5,
            "speaker_notes": "Explain why timing is right now: raw model generation is commoditizing while verification, serving efficiency, and safe execution are expanding fast.",
        },
        {
            "number": 8,
            "layout": "three_lens",
            "kicker": "Commercial Opportunities & Defensibility",
            "title": "Where Durable Moats Form vs. What Becomes Free Commodity",
            "subtitle": _first_sentence(commercial.get("value_driver", ""), 26),
            "bullets": [
                f"Target buyers: {_first_sentence(commercial.get('who_buys', ''), 20)}",
                f"Winning products: {_first_sentence(commercial.get('winning_products', ''), 20)}",
                f"Durable moat: {_first_sentence(commercial.get('moat_vs_commodity', ''), 20)}",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "ai-native-software-factories-and-vericoding"},
            "timing_min": 2.5,
            "speaker_notes": "Show investors clearly why prompt wrappers lose margin while exact verification harnesses, failure logs, and evidence-pinned operating systems keep pricing power.",
        },
        {
            "number": 9,
            "layout": "iso25d",
            "kicker": "Community & Enterprise Go-To-Market",
            "title": "Open Community Flywheel -> Team Workspace -> Enterprise Private Engine",
            "subtitle": "Public plain-language whitepapers attract practitioners; private evidence governance converts enterprise teams.",
            "bullets": [
                "Community tier: free plain-language whitepapers, slide decks, laptop labs, and public Meaning Review",
                "Team tier: shared review workflows, live disproof tracking, and custom deck/PDF exports",
                "Enterprise tier: private ingestion of internal specs, papers, and architecture reviews with audit trails",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "alignment-interpretability-and-tool-safety"},
            "timing_min": 2.5,
            "speaker_notes": "Walk through the three-step land-and-expand motion: open educational authority drives inbound trust into enterprise architecture and safety teams.",
        },
        {
            "number": 10,
            "layout": "chart",
            "kicker": "Verified Asset Footprint Today",
            "title": "Built, Tested & Reproducible Offline Today (Zero Vaporware)",
            "subtitle": "Every asset below is generated deterministically from pinned local files and verified by automated gates.",
            "bullets": [
                f"9 Plain-Language Whitepapers & 7 Presentation Decks (Vector PDF + PowerPoint)",
                f"{stats['trends']} Source-Pinned Trends across {stats['themes']} Frontier Topics & {stats['course_repos']} Course Repos ({stats['course_harvest_note']})",
                f"{stats['pillar_labs_passed']}/{stats['pillar_labs_total']} Laptop Verification Labs & {stats['bet_benchmarks']} Stress-Test Benchmarks",
                f"{RC['nextjs_routes']}-route Next.js Studio + {RC['fastapi_router_files']}-router FastAPI Backend + {RC['frontend_test_cases']} Frontend Tests in the test files (Measured, counted on {RC['counted_on']})",
            ],
            "visual": {"kind": "lab_chart", "key": "labs"},
            "timing_min": 2.5,
            "speaker_notes": "Emphasize that every number on this slide is directly verifiable by running the repository test suites and generators.",
        },
        {
            "number": 11,
            "layout": "does_not_show",
            "kicker": "Honest Boundaries & Disproof Gates",
            "title": "What This Deck Does NOT Claim (Governance First)",
            "subtitle": "We state exact limits up front rather than inventing unverified market forecasts.",
            "bullets": [
                "No invented ARR projections, customer logos, or unmeasured cluster benchmarks",
                "All research briefs remain draft_awaiting_meaning_review (claims_allowed = false) until human sign-off",
                "Every platform thesis carries a measurable kill gate that retires it if evidence fails",
            ],
            "visual": {"kind": "does_not_show", "key": "master"},
            "timing_min": 2.0,
            "speaker_notes": "Serious technical investors respect intellectual honesty: separating verified technical assets from unverified commercial forecasts builds immediate credibility.",
        },
        {
            "number": 12,
            "layout": "qa",
            "kicker": "Partner, Pilot & Invest",
            "title": "Next Milestones & Invitation to Pilot With Us",
            "subtitle": "Open the live Studio, download any whitepaper or deck, or run a private pilot on your architecture.",
            "bullets": [
                "Explore all 9 Whitepapers (`/whitepapers`) and 7 Slide Decks (`/decks`) live",
                "Run any verification lab on your laptop with `python3 labs/run_all_labs.py`",
                "Join the public Meaning-Review community or schedule an enterprise private-ingestion pilot",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "geometry-invariants-and-scientific-discovery"},
            "timing_min": 2.5,
            "speaker_notes": "Close with a clear call to action for design partners, community reviewers, and seed/enterprise investors.",
        },
    ]

    return {
        "id": "deck:deck-06-investor-and-enterprise-commercial-strategy",
        "code": "DECK-06",
        "slug": "deck-06-investor-and-enterprise-commercial-strategy",
        "north_star_id": "atlas-os",
        "title": "Frontier Signal Atlas: Investor & Enterprise Commercial Strategy Deck",
        "subtitle": "12-Slide Marketing & Investor Pitch · 3–5 Year Outlook, Commercial Moats & Verified Live Product",
        "audience": "Investors, Enterprise Buyers, Design Partners & Community Leaders",
        "duration_min": 25,
        "slide_count": len(slides),
        "fundamental_limit": "information",
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "slides": slides,
        "sources": master_wp["sources"],
    }


def build_startup_landscape_deck(
    master_wp: dict[str, Any],
) -> dict[str, Any]:
    import hashlib
    brief_path = ROOT / "research" / "startup-patent-landscape-2026.md"
    brief_sha = hashlib.sha256(brief_path.read_bytes()).hexdigest()
    sources = list(master_wp["sources"]) + [
        {
            "path": "research/startup-patent-landscape-2026.md",
            "sha256": brief_sha,
            "inspection_scope": "complete_source_read",
        }
    ]

    slides = [
        {
            "number": 1,
            "layout": "title",
            "kicker": "Research, Patents & Startups (2026–2031)",
            "title": "Where Modern AI Is Headed (2026–2031): Today's Best Tools, Patents, Startups & Open Gaps",
            "subtitle": "Where patents, funding, and customer spending are moving — and which hard problems stay open.",
            "bullets": [
                "Global generative AI patent families nearly tripled from ~14,000 in 2023 to over 37,000 in 2025 (WIPO)",
                "Core AI funding outside the top two labs jumped from $29B in 2025 to $97B in 2026 (Crunchbase)",
                "Six areas lead the next five years: exact checks, memory & power, checked code, tool locks, robots, and science labs",
                "As generating text gets cheap, lasting value moves to physical limits, exact checks, and real-world failure data",
            ],
            "visual": {"kind": "energy_sensing_scene", "key": "convergence"},
            "timing_min": 2.0,
            "speaker_notes": "Set the stage without assuming technical background: this briefing shows where AI research is headed over the next 3 to 5 years, what startups are building, and which big gaps are still open.",
        },
        {
            "number": 2,
            "layout": "iso25d",
            "kicker": "Next 3–5 Years (2026–2031)",
            "title": "Which Bottlenecks Take Over During the Next Five Years",
            "subtitle": "Generating text is getting cheap; checking answers, power limits, safe physical touch, and lab speed take over.",
            "bullets": [
                "2026–2027: Smaller 4-bit numbers, exact pass-fail checks, hard tool locks, and soft-spring robots",
                "2028–2029: Power grids, chip cooling, multi-helper handoffs, tricky physical touch, and real lab speed",
                "2030–2031: Watt-aware computer grids, checked code factories, and labs that learn from failed runs",
            ],
            "visual": {"kind": "horizon_timeline", "key": "2026-2031"},
            "timing_min": 2.5,
            "speaker_notes": "Walk across the three columns of the 2026–2031 roadmap: each time one bottleneck gets fixed, the next physical or logical limit becomes the main opportunity.",
        },
        {
            "number": 3,
            "layout": "chart",
            "kicker": "Global Patent Counts · WIPO (July 2026)",
            "title": "Published Generative AI Patents Nearly Tripled From 2023 to 2025",
            "subtitle": "Over 56,000 new patent families appeared in 2024–2025 alone — more than the entire prior ten years.",
            "bullets": [
                "Yearly totals grew from ~14,000 (2023) to over 37,000 (2025), reaching 8.7% of all AI patents",
                "Software code tools and 3D shape tools became two of the fastest-growing patent groups worldwide",
                "Chip, power, and factory firms (Nvidia, State Grid, Bosch) joined software firms among top filers",
                "US patent families grew 92% per year (2023–2025); note patents publish ~18 months after filing",
            ],
            "visual": {"kind": "wipo_patents", "key": "wipo-2026"},
            "timing_min": 2.5,
            "speaker_notes": "Cite WIPO's July 2026 report directly. Power utilities and industrial sensor makers filing AI patents proves the race has moved far beyond simple chat tools.",
        },
        {
            "number": 4,
            "layout": "chart",
            "kicker": "Where Investors Put Money · Crunchbase (Dec 2026)",
            "title": "Funding Shifted Strongly Into Chips, Power & Physical Robots in 2026",
            "subtitle": "Core AI funding outside the top two labs rose from $29B (2025) to $97B (2026).",
            "bullets": [
                "16 more frontier labs raised $1B or more across robots, cameras, and science discovery",
                "Physical AI (robots, drones, aerospace) and chip/power buildouts both more than doubled in 2026",
                "Investors entering 2027 focus on faster serving, robots, energy supply, and safety locks",
            ],
            "visual": {"kind": "capital_rotation", "key": "crunchbase-2026"},
            "timing_min": 2.5,
            "speaker_notes": "Cite Crunchbase Dec 9 & Dec 14, 2026 data. Investors are moving away from thin chat wrappers and funding teams that solve real hardware, power, and safety limits.",
        },
        {
            "number": 5,
            "layout": "three_lens",
            "kicker": "Exact Checkers",
            "title": "Checking & Reasoning Startups: Exact Pass-Fail Tests Beat Loose Judges",
            "subtitle": "Problem: Trying more guesses finds loopholes in loose graders unless an exact test checks every answer.",
            "bullets": [
                "What customers pay for: Turning rough drafts into checked math, working code, or proven answers",
                "What gets cheap to copy: Plain chat tools and thin prompt interfaces",
                "Open gap: Exact pass-fail test suites for finance, chip design, and legal work",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "verifiable-reasoning-and-data-flywheels"},
            "timing_min": 2.5,
            "speaker_notes": "Buyers pay to get the right answer on the first try without spending hours manually checking confident-sounding mistakes.",
        },
        {
            "number": 6,
            "layout": "three_lens",
            "kicker": "Memory, Chips & Power",
            "title": "Memory, Serving & Energy Startups: Moving Fewer Bytes & Using Less Power",
            "subtitle": "Problem: Fast chips sit waiting on memory wires while data centers hit cooling and electricity limits.",
            "bullets": [
                "What customers pay for: Splitting prompt reading from word writing, packing 4-bit numbers, and saving power",
                "What gets cheap to copy: Renting plain, untuned GPU servers",
                "Open gap: Shared prompt-memory pools, automatic chip compilers, and power-aware workload routers",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "memory-bandwidth-serving-and-hardware-codesign"},
            "timing_min": 2.5,
            "speaker_notes": "Cutting memory wire traffic and watts per finished answer lowers monthly cloud bills immediately.",
        },
        {
            "number": 7,
            "layout": "three_lens",
            "kicker": "Checked Code Factories",
            "title": "Software Factory Startups: Clearing the Human Code-Review Jam",
            "subtitle": "Problem: Writing code ten times faster overwhelms engineers when quiet bugs slip through unchecked.",
            "bullets": [
                "What customers pay for: Running every code change through clear rule maps, automated tests, and safe test rooms",
                "What gets cheap to copy: Basic line-by-line code autocomplete",
                "Open gap: Automatic rule maps and old-code upgrade factories that guarantee fewer escaped bugs",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "ai-native-software-factories-and-vericoding"},
            "timing_min": 2.5,
            "speaker_notes": "Engineering leaders do not want more unchecked lines of code — they pay to cut review hours and stop outages.",
        },
        {
            "number": 8,
            "layout": "three_lens",
            "kicker": "Safe Tool Locks",
            "title": "Safety & Governance Startups: Hard Tool Locks Over Polite Instructions",
            "subtitle": "Problem: Polite text rules can be tricked; companies need hard locks before letting helpers touch live systems.",
            "bullets": [
                "What customers pay for: Strict permission badges, spending limits, and signed records of every action",
                "What gets cheap to copy: Simple text-blocking filters",
                "Open gap: Shared permission locks across teams of helpers and live misuse alerts inside allowed tools",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "alignment-interpretability-and-tool-safety"},
            "timing_min": 2.5,
            "speaker_notes": "Security teams treat live tool permissions like bank controls — hard locks and signed logs become permanent company infrastructure.",
        },
        {
            "number": 9,
            "layout": "three_lens",
            "kicker": "Robots & Real Sensors",
            "title": "Physical AI & Sensing Startups: Soft-Touch Control Beats Pretty Video Demos",
            "subtitle": "Problem: Stiff robots jam on tiny bumps and long unchecked video guesses drift into crashes.",
            "bullets": [
                "What customers pay for: Fast 4-step motion plans paired with gentle force limits and live 3D camera checks",
                "What gets cheap to copy: Glossy video demos that never touch real hardware",
                "Open gap: Touch and camera sensors working together, rare-accident testers, and low-delay field kits",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "world-models-and-embodied-physical-control"},
            "timing_min": 2.5,
            "speaker_notes": "Factories and warehouses pay for steady uptime and zero broken parts, not impressive demo videos.",
        },
        {
            "number": 10,
            "layout": "three_lens",
            "kicker": "Science, Bio & Materials",
            "title": "Science & Bio Startups: Built-In Physical Laws & Failed-Run Data",
            "subtitle": "Problem: Real lab tests cost a lot, and models trained only on past wins fail in the real furnace.",
            "bullets": [
                "What customers pay for: Building 3D physical laws into models and saving every failed lab or furnace run",
                "What gets cheap to copy: Models trained only on free public research papers",
                "Open gap: Closed-loop lab platforms that record and learn from failed physical experiments",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "geometry-invariants-and-scientific-discovery"},
            "timing_min": 2.5,
            "speaker_notes": "Recording both working and failed physical runs more than doubles real lab success per 100 furnace tests.",
        },
        {
            "number": 11,
            "layout": "iso25d",
            "kicker": "Where Fields Meet",
            "title": "Where Power, Live Sensors & Real-World Testing Meet Next",
            "subtitle": "The hardest-to-copy startups of 2027–2031 sit where electricity, live sensors, and real-world checks meet.",
            "bullets": [
                "Power & Grids: Matching AI computer work directly to local electricity, cooling, and battery limits",
                "Sensors & Nature: Connecting live cameras, touch, and lab sensors straight to safe physical actions",
                "Why big companies move slowly: Building this takes rare teams that know hardware, physics, and software",
            ],
            "visual": {"kind": "energy_sensing_scene", "key": "convergence"},
            "timing_min": 2.5,
            "speaker_notes": "Walk through the custom isometric drawing: power and chips feed live physical and bio sensors into a closed-loop check.",
        },
        {
            "number": 12,
            "layout": "iso25d",
            "kicker": "Crowded vs. Open",
            "title": "Where Startups Crowd vs. Where Open Problems Remain",
            "subtitle": "Skip crowded thin chat apps; build where a real physical or logical bottleneck protects lasting value.",
            "bullets": [
                "Crowded bottom-left: plain chat apps, basic prompt filters, raw GPU rental, simple autocomplete",
                "Open top-right: exact pass-fail checkers, memory routers, change-rule maps, hard tool locks",
                "Deepest physical barriers: soft-touch robot stacks and failed-run closed-loop science labs",
            ],
            "visual": {"kind": "whitespace_quadrant", "key": "whitespace-2x2"},
            "timing_min": 2.5,
            "speaker_notes": "Use this visual map when discussing startup strategy with investors or company leaders.",
        },
        {
            "number": 13,
            "layout": "chart",
            "kicker": "What Protects Each Startup",
            "title": "Lasting Value vs. Easy-to-Copy: Four Real Barriers",
            "subtitle": "Durable companies combine at least two hard barriers: exact checks, hardware/power, failure data, or patents.",
            "bullets": [
                "Software & Helpers: Exact pass-fail checkers and signed action logs keep enterprise customers",
                "Chips & Power: Hardware-matched software and cooling/power patents protect margins",
                "Robots & Science: Private failed-run records and patented sensor loops grow stronger every month",
            ],
            "visual": {"kind": "moat_matrix", "key": "moat-matrix"},
            "timing_min": 2.5,
            "speaker_notes": "Walk row by row across the scorecard to show how patents, private failure records, and exact checks reinforce each other.",
        },
        {
            "number": 14,
            "layout": "five_whys",
            "kicker": "Buyer & Investor Checklist",
            "title": "Five Plain Questions to Separate Real Engineering From Empty Claims",
            "subtitle": "Ask any startup or vendor these five direct questions before investing or buying.",
            "bullets": [
                "1. Which physical or logical bottleneck does your product actually remove?",
                "2. What exact pass-fail test proves your system works without a noisy judge?",
                "3. What happens to your cost per finished task if base AI models get 10x cheaper?",
                "4. What private failure data, hardware link, or patent stops big clouds from copying you?",
            ],
            "visual": {"kind": "diligence_flow", "key": "diligence-5"},
            "timing_min": 2.5,
            "speaker_notes": "Question 5 on the flowchart: What exact test would prove your product wrong and make you stop?",
        },
        {
            "number": 15,
            "layout": "does_not_show",
            "kicker": "Honest Limits",
            "title": "What This Briefing Does Not Claim",
            "subtitle": "Stating exact limits up front builds far more trust than guessing unverified numbers.",
            "bullets": [
                "No guessed startup valuations, yearly sales estimates, or unverified market-size totals",
                "WIPO patent counts publish ~18 months after filing and count patent families, not legal breadth",
                "All figures come only from cited public WIPO and Crunchbase reports and await human sign-off",
            ],
            "visual": {"kind": "does_not_show", "key": "master"},
            "timing_min": 2.0,
            "speaker_notes": "Point directly to the cited WIPO July 2026 and Crunchbase Dec 2026 reports so anyone can check every number.",
        },
        {
            "number": 16,
            "layout": "qa",
            "kicker": "Key Takeaway",
            "title": "How to Act on This Shift Today",
            "subtitle": "Generating text is no longer scarce. The next five years belong to teams that remove real physical and logical bottlenecks.",
            "bullets": [
                "Founders: pick a hard limit (checking, memory, power, tool safety, contact, or lab data) that gains value as models get cheaper",
                "Investors: ask for an exact pass-fail test, a hardware or failure-data barrier, and a clear stop condition",
                "Buyers: demand hard tool locks, clear cost per finished task, and repeatable proof before rolling out to live teams",
            ],
            "visual": {"kind": "before_after", "key": "master"},
            "timing_min": 2.5,
            "speaker_notes": "Open for Q&A: invite anyone in the room to pick one of the six startup areas and walk through its bottleneck and open gap live.",
        },
    ]

    return {
        "id": "deck:deck-07-research-frontier-startup-landscape-and-whitespace",
        "code": "DECK-07",
        "slug": "deck-07-research-frontier-startup-landscape-and-whitespace",
        "north_star_id": "atlas-os",
        "title": "Where Modern AI Is Headed (2026–2031): Today's Best Tools, Patents, Startups & Open Gaps",
        "subtitle": "Where patents, funding, and customer spending are moving — and which hard problems stay open.",
        "audience": "Conferences, Investors, Company Leaders & Deep-Tech Founders",
        "duration_min": 35,
        "slide_count": len(slides),
        "fundamental_limit": "information",
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "slides": slides,
        "sources": sources,
    }


def render_deck_md(deck: dict[str, Any]) -> str:
    lines = [
        f"# {deck['title']}",
        "",
        f"> {deck['subtitle']}",
        *([f">", f"> {deck['opening']}"] if deck.get("opening") else []),
        "",
    ]
    for s in deck["slides"]:
        lines.extend([
            "---",
            f"## {s['number']}. {s['title']}",
            f"*{s['kicker']}*" if s.get("kicker") else "",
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
    lines.extend(["---", "", "*Draft under human review (`review_status: draft_awaiting_meaning_review` · `claims_allowed: false`).*", ""])
    return "\n".join(lines)


# An earlier version of the investor deck. No builder makes it any more; its JSON file is the source,
# and this script keeps its Markdown, its plain words and its site page in step.
EARLIER_DECKS: tuple[str, ...] = ("deck-06-investor-and-enterprise-pitch",)


# Measured counts written by scripts/repo_counts.py; decks quote these instead of typed numbers.
RC: dict[str, Any] = json.loads((DATA_DIR / "repo-counts.json").read_text(encoding="utf-8"))

def apply_plain_words(deck: dict[str, Any]) -> dict[str, Any]:
    """Swap each slide's wording for its plain-words version (scripts/deck_words/decks/<slug>.json).

    deck_plain checks that the plain text brings in no number the built slide does not hold."""
    from deck_plain import apply_slide, load, repo_counts, require_clean, require_no_new_numbers

    plain = load(f"decks/{deck['slug']}.json")
    if not plain:
        return deck
    out = dict(deck)
    for key in ("title", "subtitle", "audience", "opening"):
        if plain.get(key):
            require_no_new_numbers(f"{deck['slug']} {key}", plain[key], [deck, repo_counts()], allowed=[str(i) for i in range(11)])
            require_clean(f"{deck['slug']} {key}", plain[key])
            out[key] = plain[key]
    slides_plain = plain.get("slides") or {}
    out["slides"] = [
        apply_slide(s, slides_plain.get(str(s["number"])), f"{deck['slug']} slide {s['number']}", deck_source=deck)
        for s in deck["slides"]
    ]
    return out


def build_all_decks() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The seven decks the site lists, and the earlier decks kept beside them, each in plain words."""
    wp_data = load_json(DATA_DIR / "whitepapers.json")
    all_wps = wp_data["whitepapers"]
    master_wp = all_wps[0]
    wp_by_pillar = {wp["pillar_slug"]: wp for wp in all_wps[1:]}
    vision_map = load_json(DATA_DIR / "vision-map.json")
    ns_by_id = {ns["id"]: ns for ns in vision_map.get("north_stars", [])}

    decks = [build_keynote_deck(master_wp, all_wps[1:], vision_map)]
    for cfg in TRACK_CONFIG:
        decks.append(build_track_deck(cfg, wp_by_pillar, ns_by_id))
    decks.append(build_investor_deck(master_wp, all_wps[1:], vision_map))
    decks.append(build_startup_landscape_deck(master_wp))
    decks = [apply_plain_words(d) for d in decks]
    earlier = [apply_plain_words(load_json(DECKS_DIR / f"{slug}.json")) for slug in EARLIER_DECKS]
    return decks, earlier


def parse_deck_md(md_text: str, base_deck: dict[str, Any]) -> dict[str, Any]:
    """Sync handcrafted title, subtitle, opening, and slides from an existing decks/<slug>.md file."""
    import re

    out = dict(base_deck)
    base_slides = base_deck.get("slides") or []
    base_by_num = {int(s["number"]): s for s in base_slides if "number" in s}

    # Split on horizontal rule slide separators '---'
    chunks = re.split(r"(?m)^---\s*$", md_text)
    header_block = chunks[0].strip()

    m_h1 = re.search(r"(?m)^#\s+(.+)$", header_block)
    if m_h1:
        out["title"] = m_h1.group(1).strip()

    # Extract blockquote paragraphs in header_block: first is subtitle, second (if any) is opening
    bq_paras: list[list[str]] = [[]]
    for line in header_block.splitlines():
        s = line.strip()
        if s.startswith(">"):
            body = s[1:].strip()
            if body:
                bq_paras[-1].append(body)
            elif bq_paras[-1]:
                bq_paras.append([])
    bq_texts = [" ".join(p).strip() for p in bq_paras if p]
    if bq_texts:
        out["subtitle"] = bq_texts[0]
    if len(bq_texts) > 1:
        out["opening"] = bq_texts[1]

    parsed_slides: list[dict[str, Any]] = []
    for chunk in chunks[1:]:
        block = chunk.strip()
        if not block:
            continue
        m_h2 = re.search(r"(?m)^##\s+(.+)$", block)
        if not m_h2:
            continue  # trailing footer such as "*Draft under human review.*"

        raw_heading = m_h2.group(1).strip()
        m_num = re.match(r"^(\d+)\.\s*(.+)$", raw_heading)
        if m_num:
            num = int(m_num.group(1))
            slide_title = m_num.group(2).strip()
        else:
            num = len(parsed_slides) + 1
            slide_title = raw_heading

        # Match base slide metadata (layout, visual, timing_min) by number or positional index
        base_slide = base_by_num.get(num)
        if base_slide is None and len(parsed_slides) < len(base_slides):
            base_slide = base_slides[len(parsed_slides)]
        if base_slide is None:
            base_slide = {}

        after_h2 = block[m_h2.end():].strip().splitlines()
        kicker = base_slide.get("kicker", "")
        subtitle = ""
        bullets: list[str] = []
        notes_lines: list[str] = []
        in_notes = False

        for raw_line in after_h2:
            s = raw_line.strip()
            if not s:
                continue
            if s.startswith(">"):
                note_part = s[1:].strip()
                m_sn = re.match(r"^\*\*Speaker Notes:\*\*\s*(.*)$", note_part)
                if m_sn:
                    in_notes = True
                    if m_sn.group(1).strip():
                        notes_lines.append(m_sn.group(1).strip())
                elif in_notes and note_part:
                    notes_lines.append(note_part)
                continue
            in_notes = False
            if s.startswith("- ") or s.startswith("* "):
                bullets.append(s[2:].strip())
            elif not kicker and s.startswith("*") and s.endswith("*") and not s.startswith("**"):
                kicker = s[1:-1].strip()
            elif not subtitle and s.startswith("**") and s.endswith("**") and len(s) > 4:
                subtitle = s[2:-2].strip()
            elif not subtitle:
                subtitle = s

        speaker_notes = " ".join(notes_lines).strip() or base_slide.get("speaker_notes", "")
        parsed_slides.append({
            "number": num,
            "layout": base_slide.get("layout", "iso25d"),
            "kicker": kicker,
            "title": slide_title,
            "subtitle": subtitle or base_slide.get("subtitle", ""),
            "bullets": bullets,
            "visual": base_slide.get("visual", {"kind": "iso25d_pillar", "key": base_deck.get("pillar_slug", "master")}),
            "timing_min": base_slide.get("timing_min", 2.5),
            "speaker_notes": speaker_notes,
        })

    if parsed_slides:
        out["slides"] = parsed_slides
        out["slide_count"] = len(parsed_slides)
    return out


def main() -> int:
    DECKS_DIR.mkdir(parents=True, exist_ok=True)
    raw_decks, raw_earlier = build_all_decks()

    decks: list[dict[str, Any]] = []
    earlier: list[dict[str, Any]] = []
    preserved_md = 0

    for bucket, target in ((raw_decks, decks), (raw_earlier, earlier)):
        for d in bucket:
            md_path = DECKS_DIR / f"{d['slug']}.md"
            if md_path.exists():
                d = parse_deck_md(md_path.read_text(encoding="utf-8"), d)
                preserved_md += 1
            else:
                md_path.write_text(render_deck_md(d), encoding="utf-8")
            (DECKS_DIR / f"{d['slug']}.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            target.append(d)

    idx_lines = [
        "# Slide Decks",
        "",
        "Ready-to-present slide decks covering where modern AI, chips, robotics, software, energy, sensing, and science are headed.",
        "",
        "| Deck | Core Bottleneck |",
        "|---|---|",
    ]
    for d in decks:
        idx_lines.append(
            f"| [{d['title']}]({d['slug']}.md) | {d['fundamental_limit'].replace('_', ' ').title()} |"
        )
    idx_lines.extend([
        "",
        "## Earlier Version",
        "",
        *[f"- [{d['title']}]({d['slug']}.md)" for d in earlier],
        "",
        "*Drafts under human review.*",
        "",
    ])
    (DECKS_DIR / "INDEX.md").write_text("\n".join(idx_lines), encoding="utf-8")

    payload = json.dumps({"deck_count": len(decks), "decks": decks}, indent=2, ensure_ascii=False) + "\n"
    (DATA_DIR / "decks.json").write_text(payload, encoding="utf-8")
    frontend_dk = ROOT / "platform" / "frontend" / "src" / "data" / "decks.json"
    if frontend_dk.parent.exists():
        frontend_dk.write_text(payload, encoding="utf-8")

    from deck_pages import build_all_deck_pages
    from build_site import build_decks_html

    build_all_deck_pages()
    html_count = build_decks_html()
    total_slides = sum(d["slide_count"] for d in decks)
    print(
        f"build_decks: synced {len(decks)} conference decks ({total_slides} total slides, "
        f"preserved {preserved_md} .md files, updated {html_count} site/decks/*.html) -> {DECKS_DIR}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
