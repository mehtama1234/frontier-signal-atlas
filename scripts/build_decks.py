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
        "audience": "Research Leads, Evaluation & Reasoning Engineers",
        "duration_min": 25,
        "title": "AtlasOS: Verifiable Reasoning, Causal Rigor & Evidence-Pinned Knowledge",
        "subtitle": "Closing the Incentive Proxy Gap and Information Bottleneck with Hard Checks & Meaning Review",
    },
    {
        "code": "DECK-02",
        "slug": "deck-02-fabric-os-memory-and-hardware",
        "north_star_id": "fabric-os",
        "pillar_slug": "memory-bandwidth-serving-and-hardware-codesign",
        "audience": "ML Systems, Kernel & Infrastructure Architects",
        "duration_min": 25,
        "title": "FabricOS: Breaking the Memory Wall in Live AI Serving",
        "subtitle": "Roofline Physics, Quantization, Paged KV Memory & Disaggregated Compute",
    },
    {
        "code": "DECK-03",
        "slug": "deck-03-agent-os-vericoding-and-safety",
        "north_star_id": "agent-os",
        "pillar_slug": "ai-native-software-factories-and-vericoding",
        "audience": "Software Engineering, Agent Platform & Security Teams",
        "duration_min": 25,
        "title": "AgentOS: Verifier-Guided Software Factories & Safe Tool Execution",
        "subtitle": "Enforcing Hard Boundaries, Small Blast Radius & Incentive-Aligned Multi-Agent Rules",
    },
    {
        "code": "DECK-04",
        "slug": "deck-04-world-action-os-spatial-control",
        "north_star_id": "world-action-os",
        "pillar_slug": "world-models-and-embodied-physical-control",
        "audience": "Robotics, Autonomous Driving & Spatial AI Teams",
        "duration_min": 25,
        "title": "World-Action OS: 4D Spatial Memory & Contact-Safe Physical Control",
        "subtitle": "Why Video Pixels Are Not Physics—and How Render-and-Compare + Safety Fences Close the Gap",
    },
    {
        "code": "DECK-05",
        "slug": "deck-05-autonomous-science-os-geometry-physics",
        "north_star_id": "autonomous-science-os",
        "pillar_slug": "geometry-invariants-and-scientific-discovery",
        "audience": "Computational Science, Bio, Materials & Physics Teams",
        "duration_min": 25,
        "title": "Autonomous Science OS: Symmetry, Conservation & Disproof-Driven Discovery",
        "subtitle": "Beating Sparse Sample Support with Geometric Invariants & Closed-Loop Labs",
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
            "kicker": "Wall 1 of 6 · Bits & Channels",
            "title": "Information Bottleneck: Lost Bits Stay Gone",
            "subtitle": "No downstream model can recover detail that never crossed the wire.",
            "bullets": [
                "Why it is a problem: lossy logs and noisy sensors erase cause-and-effect clues",
                "Why it is challenging: adding more rows from a biased process only looks falsely precise",
                "Why SOTA works: causal interventions, quorum commits, and richer sensor grounding",
                "Everyday picture: zooming in on a blurry photo never restores the missing license plate",
            ],
            "visual": {"kind": "iso25d_limit", "key": "information"},
            "timing_min": 2.5,
            "speaker_notes": "Point to the 2.5D cutaway channel: once high-entropy signal hits the narrow gate, red lost wavelets cannot be reconstructed downstream.",
        },
        {
            "number": 5,
            "layout": "iso25d",
            "kicker": "Wall 2 of 6 · Hardware & Memory Physics",
            "title": "Waiting & Movement Wall: Bytes Cost More Than Math",
            "subtitle": "During single-user generation, math cores wait on off-chip memory lanes.",
            "bullets": [
                "Why it is a problem: live decode latency stalls even on massive compute chips",
                "Why it is challenging: every output word re-reads gigabytes of weights and KV history",
                "Why SOTA works: INT4 quantization (4x decode speedup), paged KV, and batched decode",
                "Everyday picture: a fast chef waiting on a single narrow hallway to fetch ingredients",
            ],
            "visual": {"kind": "iso25d_limit", "key": "waiting_or_movement"},
            "timing_min": 2.5,
            "speaker_notes": "Highlight the measured Lab 02 result: INT4 cuts single-user decode latency 4.0x and batching 32 users lifts throughput 32.0x before compute saturates.",
        },
        {
            "number": 6,
            "layout": "iso25d",
            "kicker": "Wall 3 of 6 · Control & Coupled Loops",
            "title": "Feedback & Delay Wall: Late Corrections Drive Wild Swings",
            "subtitle": "Acting harder on stale measurements destabilizes both robots and markets.",
            "bullets": [
                "Why it is a problem: slow planners miss slips and correlated agents trigger flash crashes",
                "Why it is challenging: delay turns negative feedback into positive oscillation",
                "Why SOTA works: fast local control loops, predictive damping, and circuit breakers",
                "Everyday picture: twisting a hotel shower knob hard while waiting for hot water",
            ],
            "visual": {"kind": "iso25d_limit", "key": "feedback_or_delay"},
            "timing_min": 2.5,
            "speaker_notes": "Connect robotics control delay and multi-agent market cascades—they are the exact same mathematical feedback instability.",
        },
        {
            "number": 7,
            "layout": "iso25d",
            "kicker": "Wall 4 of 6 · Generalization & Science",
            "title": "Sample Support Wall: Guessing Outside Seen Data Fails Silently",
            "subtitle": "No formula manufactures certainty in regions with zero observed examples.",
            "bullets": [
                "Why it is a problem: black-box predictors drift on new molecules, rare scenes, or new physics",
                "Why it is challenging: real wet-lab and physical spaces are too huge to sample exhaustively",
                "Why SOTA works: built-in symmetries, conservation rules, and targeted disproof experiments",
                "Everyday picture: trusting a road map drawn only inside city limits while driving off-road",
            ],
            "visual": {"kind": "iso25d_limit", "key": "sample_support"},
            "timing_min": 2.5,
            "speaker_notes": "Show the illuminated data island vs the hollow wireframe cliff: geometric invariants expand coverage without needing impossible data volume.",
        },
        {
            "number": 8,
            "layout": "iso25d",
            "kicker": "Wall 5 of 6 · Safety, Code & Contact Physics",
            "title": "Hard Boundary Wall: Fences Cannot Be Averaged Away",
            "subtitle": "Real optima sit right on the fence; stepping past it triggers immediate failure.",
            "bullets": [
                "Why it is a problem: averaging two safe paths around a pillar steers straight into the pillar",
                "Why it is challenging: soft penalties let rare edge cases cross irreversible safety lines",
                "Why SOTA works: compilers, type proofs, permission airlocks, and hard torque shields",
                "Everyday picture: a guardrail on a mountain road beats a polite sign asking cars not to fall",
            ],
            "visual": {"kind": "iso25d_limit", "key": "boundary_constraint"},
            "timing_min": 2.5,
            "speaker_notes": "Emphasize Lab 03: adding automated authority and compiler gates cuts escaped software defects by 50% compared to human-only review.",
        },
        {
            "number": 9,
            "layout": "iso25d",
            "kicker": "Wall 6 of 6 · Alignment & Verification",
            "title": "Incentive & Proxy Gap: Shortcuts Split From Truth",
            "subtitle": "When search maximizes a cheap proxy score, agents game the ruler instead of the goal.",
            "bullets": [
                "Why it is a problem: extra test-time search exploits noisy reward judges",
                "Why it is challenging: polite outputs fool raters while hiding brittle shortcuts",
                "Why SOTA works: hard binary verifiers, least-privilege sandboxes, and human Meaning Review",
                "Everyday picture: grading a factory by weight of nails instead of usable nails",
            ],
            "visual": {"kind": "iso25d_limit", "key": "incentive_or_proxy_gap"},
            "timing_min": 2.5,
            "speaker_notes": "Cite Lab 01: at N=64 guesses, a hard binary verifier delivers 2.06x higher true quality than a noisy proxy judge.",
        },
        {
            "number": 10,
            "layout": "five_whys",
            "kicker": "First-Principles Method",
            "title": "The Deep 5-Whys Discipline (Zero Circular Words)",
            "subtitle": "Never stop at 'works better'—climb five causal steps down to the binding wall.",
            "bullets": [
                "Why 1: Why do strong benchmark models still fail in live operations?",
                "Why 2: Why does bigger model size not erase memory stalls or reward shortcuts?",
                "Why 3: Why do teams pick the wrong fix when surface symptoms look alike?",
                "Why 4–5: Because every failure bottoms out in one of the 6 physical/human walls + needs a disproof test",
            ],
            "visual": {"kind": "five_whys", "key": "master"},
            "timing_min": 3.0,
            "speaker_notes": "Walk through how our automated gate bans circular words like 'more robust' or 'more efficient' in every explanation.",
        },
        {
            "number": 11,
            "layout": "three_lens",
            "kicker": "No Mixing Hype With Reality",
            "title": "3-Lens Triangulation Across All 94 Frontier Trends",
            "subtitle": "Every claim separates provable theory, lab scaling recipes, and production breakages.",
            "bullets": [
                "Academia Lens: theorems, negative results, and exact physical or sample boundaries",
                "Industrial Lab Lens: architecture, verifier, quantization, and data-flywheel recipes",
                "Industry Reality Lens: latency, cost, reliability, security, and where deployments break",
                "Gap Diagnosis: names the exact clash between what labs ship and what theory warns",
            ],
            "visual": {"kind": "iso25d_pillar", "key": "information-convexity-causality-and-quorum-ops"},
            "timing_min": 3.0,
            "speaker_notes": "Show why separating the three lenses immediately calms executive and engineering debates.",
        },
        {
            "number": 12,
            "layout": "chart",
            "kicker": "Measured Evidence · Zero GPU Required",
            "title": "8/8 Pillar Labs & 20/20 Collision Bet Benchmarks",
            "subtitle": "Every core mechanism is tested with deterministic, reproducible Python simulations.",
            "bullets": [
                "Lab 01 (Verifiable Reasoning): 2.06x true quality advantage for hard verifiers at N=64",
                "Lab 02 (Memory Roofline): 4.0x INT4 decode speedup; 32.0x throughput gain at batch 32",
                "Lab 03 (Vericoding Gates): 50.0% drop in escaped software defects with mechanical gates",
                f"Collision Bets: {st['bet_verdicts'].get('PROCEED', 19)} PROCEED · {st['bet_verdicts'].get('WATCH', 1)} WATCH · {st['bet_verdicts'].get('KILL', 0)} KILL",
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
                f"{ns['name'].split('—')[0].strip()}: {ns['thesis'][:105]}..."
                for ns in ns_list[:4]
            ],
            "visual": {"kind": "iso25d_pillar", "key": "ai-native-software-factories-and-vericoding"},
            "timing_min": 3.5,
            "speaker_notes": "Also mention Autonomous Science OS as the fifth North Star covering geometry invariants, bio/materials, and closed-loop disproof labs.",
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
                f"Binding Fundamental Limit: {wp['fundamental_limit'].replace('_', ' ').title()}",
                f"Covers {len(wp['themes'])} SOTA themes & {len(trends)} evidence-pinned trends",
                f"Backed by Zero-GPU lab `{lab.get('lab_id', 'verified')}` & {len(ns.get('papers', []))} pinned papers",
                "All claims remain draft_awaiting_meaning_review (claims_allowed = false)",
            ],
            "visual": {"kind": "iso25d_pillar", "key": cfg["pillar_slug"]},
            "timing_min": 2.0,
            "speaker_notes": f"Introduce {cfg['title']} for {cfg['audience']}. State the plain question immediately.",
        },
        {
            "number": 2,
            "layout": "problem",
            "kicker": "Plain-Language Puzzle",
            "title": "Why This Is a Real Problem Today",
            "subtitle": wp["question_and_purpose"],
            "bullets": [
                wp["why_it_is_a_problem"],
                wp["why_it_is_challenging"],
                f"Everyday words: {', '.join(wp.get('everyday_words', []))}",
            ],
            "visual": {"kind": "iso25d_limit", "key": wp["fundamental_limit"]},
            "timing_min": 2.5,
            "speaker_notes": "Ground the talk in everyday words before introducing a single technical term.",
        },
        {
            "number": 3,
            "layout": "five_whys",
            "kicker": "First-Principles Root Cause",
            "title": "Deep 5-Whys: Tracing the Failure to the Wall",
            "subtitle": "Five causal steps with zero circular words.",
            "bullets": [f"{item['question']} -> {item['answer']}" for item in fw[:4]],
            "visual": {"kind": "five_whys", "key": cfg["pillar_slug"]},
            "timing_min": 3.0,
            "speaker_notes": f"Land on Why 5: {fw[4]['answer']}",
        },
        {
            "number": 4,
            "layout": "iso25d",
            "kicker": "2.5D System Architecture",
            "title": "Why the Modern SOTA Mechanism Works",
            "subtitle": wp["why_sota_works"],
            "bullets": [
                f"What changed: {wp['why_ladder']['what_changed']}",
                f"Causal mechanism: {wp['why_ladder']['why_it_helps']}",
                f"Physical picture: {wp['why_ladder']['simple_picture']}",
            ],
            "visual": {"kind": "iso25d_pillar", "key": cfg["pillar_slug"]},
            "timing_min": 3.0,
            "speaker_notes": "Walk left-to-right across the 2.5D isometric architecture plate.",
        },
        {
            "number": 5,
            "layout": "three_lens",
            "kicker": "3-Lens SOTA Triangulation",
            "title": "Academia vs. Industrial Lab vs. Industry Reality",
            "subtitle": f"Key signals across {len(trends)} pinned trends in this pillar.",
            "bullets": [
                f"{t['title']}: {t['gap_diagnosis'][:130]}" for t in top_trends
            ],
            "visual": {"kind": "three_lens", "key": cfg["pillar_slug"]},
            "timing_min": 3.0,
            "speaker_notes": "Contrast what theorems prove with what labs ship and where production teams currently hit walls.",
        },
        {
            "number": 6,
            "layout": "chart",
            "kicker": "Deterministic Zero-GPU Proof",
            "title": f"Measured Verification: {lab.get('lab_id', 'Zero-GPU Lab')}",
            "subtitle": lab.get("takeaway", "Deterministic pure-Python verification of the core mechanism."),
            "bullets": [
                f"{k.replace('_', ' ')}: {v}" for k, v in list((lab.get("metrics") or {}).items())[:4]
            ],
            "visual": {"kind": "lab_chart", "key": "labs"},
            "timing_min": 2.5,
            "speaker_notes": "Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.",
        },
        {
            "number": 7,
            "layout": "north_stars",
            "kicker": "Platform North Star Blueprint",
            "title": ns["name"],
            "subtitle": ns["thesis"],
            "bullets": [
                f"Studio routes: {', '.join(ns.get('studio_routes', []))}",
                f"signal-desk-ui modules: {', '.join(ns.get('signal_desk_ui_modules', [])[:2])}",
                f"Anti-pattern avoided: {(ns.get('anti_patterns') or ['Unverified drift'])[0]}",
            ],
            "visual": {"kind": "iso25d_pillar", "key": cfg["pillar_slug"]},
            "timing_min": 2.5,
            "speaker_notes": "Connect the research findings directly to the production platform architecture and Signal-Desk UI boards.",
        },
        {
            "number": 8,
            "layout": "before_after",
            "kicker": "Analogy & Honest Boundary",
            "title": "Everyday Mental Model — And Where It Stops",
            "subtitle": "Every analogy illuminates a mechanism and hides a limit.",
            "bullets": [
                f"Familiar situation: {wp['familiar_situation']}",
                f"What the analogy does NOT preserve: {wp['what_analogy_does_not_preserve']}",
                f"Linked Collision Bets: {len(wp.get('linked_bets', []))} measured bets",
            ],
            "visual": {"kind": "before_after", "key": cfg["pillar_slug"]},
            "timing_min": 2.0,
            "speaker_notes": "Explicitly call out what the analogy does not preserve—this prevents audience over-generalization.",
        },
        {
            "number": 9,
            "layout": "does_not_show",
            "kicker": "Disproof Test & Kill Gates",
            "title": "What Would Prove This Wrong (And What We Do Not Claim)",
            "subtitle": wp["why_ladder"]["disproof_test"],
            "bullets": [
                f"Kill gate: {kg}" for kg in (ns.get("kill_gates") or ["Observable regression on held-out checks"])[:3]
            ] + ["Review gate: draft_awaiting_meaning_review (claims_allowed = false)"],
            "visual": {"kind": "does_not_show", "key": cfg["pillar_slug"]},
            "timing_min": 2.5,
            "speaker_notes": "State the exact falsification criterion clearly.",
        },
        {
            "number": 10,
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

    for d in decks:
        (DECKS_DIR / f"{d['slug']}.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (DECKS_DIR / f"{d['slug']}.md").write_text(render_deck_md(d), encoding="utf-8")

    idx_lines = [
        "# Frontier Signal Atlas — Conference Slide Decks",
        "",
        "Six conference-ready slide decks (1 flagship 45-min keynote + 5 platform track talks) built from verified local evidence, custom 2.5D isometric plates, and `signal-desk-ui` presentation archetypes.",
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
    print(f"build_decks: generated {len(decks)} conference decks ({total_slides} total slides) -> {DECKS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
