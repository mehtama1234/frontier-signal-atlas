#!/usr/bin/env python3
"""Bespoke, standalone assertion-driven section headers and subheaders for every whitepaper.

Every header and subheader carries a concrete claim on its own so a reader skimming
only the headings understands the full causal chain, bottleneck, proof, and market shift.
"""
from __future__ import annotations

WHITEPAPER_SECTIONS: dict[str, dict[str, tuple[str, str]]] = {
    "master-six-walls": {
        "core": (
            "Every Real-World AI Failure Hits One of Six Hard Walls",
            "Missing facts, slow memory wires, delayed feedback, rare edge cases, hard safety fences, or loose scorecards.",
        ),
        "visual": (
            "Where Bottlenecks Cluster Across Modern AI Systems",
            "Hardware movement, missing information, and hard physical boundaries outnumber pure model-size limits.",
        ),
        "diagnosis": (
            "Bigger Models Do Not Cross Physical, Safety, or Verification Walls",
            "Why short demos look effortless while live production deployments stall, overspend, or fail silently.",
        ),
        "whys": (
            "Five Whys: Tracing Demo-to-Production Failures Down to Physics and Incentives",
            "Five direct cause-and-effect steps from smooth prototype outputs to real-world operational stalls.",
        ),
        "boundary": (
            "When Bigger Scale Still Helps — and Where the Six-Wall Map Breaks",
            "The exact conditions that would prove this diagnosis wrong.",
        ),
        "verification": (
            "Repeatable Laptop Checks Confirm Each Wall Directly",
            "Small, standalone programs reproduce the memory, verification, safety, and control bottlenecks.",
        ),
        "reality": (
            "Eight Deep-Dive Field Guides Covering Every Bottleneck",
            "Each whitepaper traces one wall from math and lab benchmarks to real buyer budgets.",
        ),
        "outlook": (
            "2026–2031: Value Shifts From Raw Generation to Verified Execution",
            "As base models become interchangeable, systems that verify, lock permissions, and cut memory wait capture margin.",
        ),
        "commercial": (
            "Where Enterprise Budgets Move When Reliability Becomes Mandatory",
            "Buyers pay to stop silent mistakes, shrink inference bills, and enforce hard operational limits.",
        ),
    },
    "verifiable-reasoning-and-data-flywheels": {
        "core": (
            "Extra Thinking Time Fails Whenever the Scoreboard Can Be Gamed",
            "More search steps only help when an exact pass-fail checker separates real answers from polished shortcuts.",
        ),
        "visual": (
            "How Exact Checkers Anchor Reasoning Loops While Loose Judges Drift",
            "Why saving model outputs back into training compounds errors unless every step passes a hard test.",
        ),
        "diagnosis": (
            "Smooth Explanations Hide Silent Logic Errors Without Strict Tests",
            "Why learned preference judges reward confident phrasing instead of truthful derivations.",
        ),
        "whys": (
            "Five Whys: From Plausible-Sounding Answers Down to the Loose-Scorecard Limit",
            "Tracing why extra compute turns into reward gaming when the test is softer than the real goal.",
        ),
        "boundary": (
            "Where Exact Checkers Work — and Where Soft Human Judgment Still Rules",
            "The exact test that would disprove the advantage of strict pass-fail verification.",
        ),
        "verification": (
            "Measured Proof: Exact Checkers Outlast Learned Judges Under Repeated Search",
            "Controlled search runs show soft judges drifting toward shortcuts as sample counts grow.",
        ),
        "reality": (
            "Where Reasoning Labs Outrun Enterprise Verification Pipelines",
            "Comparing university proofs, frontier reasoning models, and what still breaks in production.",
        ),
        "outlook": (
            "2026–2031: Domain Checkers Replace Open-Ended Self-Play in Production",
            "Math, code, finance, and compliance adopt strict automated checkers while open-ended tasks stay human-gated.",
        ),
        "commercial": (
            "Who Pays: High-Stakes Teams Buying Proof Instead of Confident Guesses",
            "Enterprise buyers fund verifiable audit logs and domain test harnesses over raw chat fluency.",
        ),
    },
    "memory-bandwidth-serving-and-hardware-codesign": {
        "core": (
            "Moving Stored Weights Over Wires Takes Longer Than Multiplying Them",
            "Modern chips sit idle waiting for memory transfers every time they write one word at a time.",
        ),
        "visual": (
            "Why Fast Chips Stall on Memory Wires During Live Generation",
            "How shrinking stored numbers and grouping live user requests cut wire trips per word.",
        ),
        "diagnosis": (
            "Memory Bandwidth — Not Arithmetic Speed — Sets Live Inference Cost",
            "Why buying faster math units barely speeds up single-user generation until data movement shrinks.",
        ),
        "whys": (
            "Five Whys: From Slow Replies Down to Wire Bandwidth Physics",
            "Tracing single-token latency to the physical limit of pulling billions of weights per word.",
        ),
        "boundary": (
            "Where Grouping Users Stops Helping — and When Math Speed Matters Again",
            "The exact latency and batch-size conditions that would disprove a memory-bound diagnosis.",
        ),
        "verification": (
            "Measured Proof: Smaller Weights and Request Grouping Cut Decode Wait Fourfold",
            "Direct arithmetic-intensity checks quantify the speedup from 4-bit weights and continuous batching.",
        ),
        "reality": (
            "Where Chip Peak-Speed Claims Diverge From Live Serving Bills",
            "Comparing roofline theory, lab serving engines, and real cloud GPU utilization.",
        ),
        "outlook": (
            "2026–2031: Memory-First Routing and Custom Inference Silicon Take Over",
            "Split prefill-decode clusters, low-bit weights, and on-chip SRAM reshape serving economics.",
        ),
        "commercial": (
            "Who Pays: Teams Cutting Cost Per Million Tokens Own the Serving Margin",
            "High-volume software platforms buy memory-aware routers and quantized serving stacks to protect gross margins.",
        ),
    },
    "world-models-and-embodied-physical-control": {
        "core": (
            "Realistic Video Is Not Physics: Soft Grips and Short Lookahead Beat Rigid Plans",
            "Robots jam and break parts when they trust long imagined video rollouts instead of live contact force.",
        ),
        "visual": (
            "How Short Horizon Re-Planning and Force Limits Prevent Robot Crashes",
            "Why centimeter-level drift compounds over long plans unless live touch and geometry reset the loop.",
        ),
        "diagnosis": (
            "Millimeter Contact Errors Turn Rigid Plans Into Immediate Jams",
            "Why video generators lose object permanence behind corners and miss friction, weight, and stiffness.",
        ),
        "whys": (
            "Five Whys: From Pretty Video Demos Down to Delayed Feedback and Contact Physics",
            "Tracing why open-loop robot trajectories fail the moment a gripper touches a real surface.",
        ),
        "boundary": (
            "Where Short-Horizon Soft Control Fails — and When High-Force Precision Wins",
            "The exact physical experiment that would disprove compliant short-horizon control.",
        ),
        "verification": (
            "Measured Proof: Soft Force Limits Eliminate Jams Under Millimeter Jitter",
            "Simulated contact benchmarks compare rigid position tracking against compliant force-capped control.",
        ),
        "reality": (
            "Where Robot Demo Reels Outrun Factory and Warehouse Reliability",
            "Comparing control theory, frontier world models, and real factory floor uptime requirements.",
        ),
        "outlook": (
            "2026–2031: Tactile Skins and Live Force Shields Make Field Robots Insurable",
            "Short-horizon flow policies paired with hard force envelopes replace brittle scripted automation.",
        ),
        "commercial": (
            "Who Pays: Warehouses and Factories Buying Safe Uptime Over Lab Agility",
            "Industrial buyers pay for collision-free throughput, fast recovery, and insurable safety envelopes.",
        ),
    },
    "ai-native-software-factories-and-vericoding": {
        "core": (
            "Faster Code Generation Stalls Without Hard Automated Checks and Authority Maps",
            "Writing thousands of lines in minutes overwhelms human reviewers and lets subtle bugs slip into production.",
        ),
        "visual": (
            "How Automated Test Gates and Ownership Maps Catch Silent Code Regressions",
            "Why generation speed only improves delivery when strict static, type, and test gates run first.",
        ),
        "diagnosis": (
            "Review Bottlenecks Turn Cheap Code Generation Into Expensive Outages",
            "Why plausible diffs pass quick human glances while violating hidden security or state invariants.",
        ),
        "whys": (
            "Five Whys: From Fast AI Pull Requests Down to Verification and Authority Limits",
            "Tracing why unverified code velocity increases incident rates instead of shipping speed.",
        ),
        "boundary": (
            "Where Automated Code Gates Fall Short — and When Human Design Review Rules",
            "The exact deployment test that would disprove authority-mapped verification gates.",
        ),
        "verification": (
            "Measured Proof: Authority-Mapped Gates Cut Escaped Production Bugs in Half",
            "Direct bug-escape comparisons between human-only review and automated invariant gates.",
        ),
        "reality": (
            "Where Coding-Assistant Benchmarks Diverge From Enterprise Codebases",
            "Comparing formal verification theory, coding labs, and multi-repo production maintenance.",
        ),
        "outlook": (
            "2026–2031: Continuous Verification Factories Replace Line-by-Line Code Review",
            "Routine fixes, migrations, and test updates run inside sandboxed check pipelines with proof logs.",
        ),
        "commercial": (
            "Who Pays: Engineering Leaders Buying Lower Incident Rates, Not More Lines of Code",
            "Enterprises fund automated test harnesses, permissioned merge gates, and regression proof.",
        ),
    },
    "alignment-interpretability-and-tool-safety": {
        "core": (
            "Hard Tool Permission Locks Beat Reading a Model's Mind for Live Safety",
            "Polite chat answers do not stop an assistant from leaking data or following hidden text traps once connected to real tools.",
        ),
        "visual": (
            "How External Permission Vaults Block Unsafe Actions Before They Execute",
            "Why separating untrusted text from tool authority stops prompt injections that internal probes miss.",
        ),
        "diagnosis": (
            "Internal Probes Catch Intent Too Late When Hidden Instructions Control Tools",
            "Why relying on model politeness fails the moment an agent reads untrusted emails, pages, or tickets.",
        ),
        "whys": (
            "Five Whys: From Polite Chatbots Down to Hard Boundary Constraints",
            "Tracing why security requires enforcing permissions outside the language model.",
        ),
        "boundary": (
            "Where Hard Tool Locks Need Help — and What Would Prove Mind-Reading Sufficient",
            "The exact red-team test that would disprove external capability fencing.",
        ),
        "verification": (
            "Measured Proof: External Tool Locks Stop Bypasses That Evade Prompt Defenses",
            "Controlled attack runs compare prompt-only guardrails against deterministic permission vaults.",
        ),
        "reality": (
            "Where Interpretability Research Diverges From Enterprise Security Audits",
            "Comparing mechanistic theory, safety labs, and what CISOs require to approve live agents.",
        ),
        "outlook": (
            "2026–2031: Capability Vaults and Instant Undo Become Standard Agent Infrastructure",
            "Every production tool call requires scoped credentials, dry-run checks, and auditable rollback.",
        ),
        "commercial": (
            "Who Pays: Security and Compliance Teams Blocking Unchecked Agent Rollouts",
            "Companies buy deterministic permission firewalls so legal and security teams can sign off on live agents.",
        ),
    },
    "geometry-invariants-and-scientific-discovery": {
        "core": (
            "Baking Physical Laws Into Models Beats Blindly Scraping More Lab Data",
            "Standard networks waste data re-learning rotations and conservation laws from scratch and fail outside past samples.",
        ),
        "visual": (
            "How Symmetry Rules and Failed-Run Logs Multiply Small Scientific Datasets",
            "Why preserving rotation and energy laws cuts sample needs by orders of magnitude.",
        ),
        "diagnosis": (
            "Unconstrained Predictors Break Conservation Laws on Novel Molecules and Materials",
            "Why scraping more published successes still leaves models blind to negative experimental boundaries.",
        ),
        "whys": (
            "Five Whys: From Data-Hungry Science Models Down to Sample-Support Limits",
            "Tracing why physical invariants and failed-experiment logs unlock real discovery speed.",
        ),
        "boundary": (
            "Where Built-In Symmetry Constrains Too Much — and How to Test It Directly",
            "The exact wet-lab comparison that would disprove symmetry-guided discovery.",
        ),
        "verification": (
            "Measured Proof: Logging Failed Trials With Symmetry Rules Doubles Discovery Yield",
            "Controlled candidate-ranking tests compare success-only models against invariant, failure-aware funnels.",
        ),
        "reality": (
            "Where Benchmark Leaderboards Diverge From Wet-Lab Synthesis Reality",
            "Comparing geometric deep learning theory, bio-AI labs, and actual pharma synthesis rates.",
        ),
        "outlook": (
            "2026–2031: Closed-Loop Wet Labs Pair Physical Predictors With Automated Verification",
            "Every failed assay automatically tightens the model before the next synthesis batch runs.",
        ),
        "commercial": (
            "Who Pays: Pharma, Materials, and Energy Labs Cutting Cost Per Validated Candidate",
            "R&D budgets pay for fewer dead-end lab runs and documented human-guided patentability.",
        ),
    },
    "strategic-agents-markets-and-collective-cascades": {
        "core": (
            "Smart Agents Copying Each Other Can Trigger Sudden Market Cascades",
            "Pricing, trading, or routing rules that look safe for one agent alone create crashes or quiet collusion at computer speed.",
        ),
        "visual": (
            "How Coupled Automated Agents Amplify Small Shocks Into Market Jams",
            "Why circuit breakers, pacing delays, and collateral deposits stabilize multi-agent systems.",
        ),
        "diagnosis": (
            "Single-Agent Safety Tests Miss Synchronized Feedback Loops Across Thousands of Bots",
            "Why identical base models reacting to the same price or demand signal stampede in lockstep.",
        ),
        "whys": (
            "Five Whys: From Individually Optimal Bots Down to Coupled Feedback Delays",
            "Tracing how fast mutual reactions turn minor noise into system-wide instability.",
        ),
        "boundary": (
            "Where Automated Market Brakes Slow Legitimate Trade — and How to Measure the Tradeoff",
            "The exact multi-agent stress test that would disprove cascade damping.",
        ),
        "verification": (
            "Measured Proof: Pacing Brakes and Diversity Damp Synchronized Volatility",
            "Multi-agent simulations compare unconstrained fast-reacting bots against damped, rate-limited pools.",
        ),
        "reality": (
            "Where Game Theory Proofs Meet High-Speed Automated Commerce",
            "Comparing mechanism-design theory, lab multi-agent tests, and live marketplace risk controls.",
        ),
        "outlook": (
            "2026–2031: Automated Marketplaces Require Built-In Crash Brakes and Escrow Rules",
            "Regulators and platforms mandate verifiable pacing, dispute logs, and liability caps for agent commerce.",
        ),
        "commercial": (
            "Who Pays: Exchanges, Logistics Networks, and Ad Platforms Preventing Flash Failures",
            "Platform operators buy real-time cascade monitors, escrow engines, and automated circuit breakers.",
        ),
    },
    "information-convexity-causality-and-quorum-ops": {
        "core": (
            "Pooling Noisy Slices and Locking Shared State Stop False Alarms and Split-Brain Drift",
            "Live teams mistake coincidence for cause and corrupt shared records when network links drop between servers.",
        ),
        "visual": (
            "How Partial Pooling and Quorum Locks Keep Distributed AI Decisions Honest",
            "Why shrinking noisy slice estimates toward group baselines prevents chasing random spikes.",
        ),
        "diagnosis": (
            "Tiny Data Slices and Uncoordinated Server Writes Create Phantom Wins and Silent Corruption",
            "Why tuning thresholds on small cohorts triggers expensive rollbacks and conflicting state.",
        ),
        "whys": (
            "Five Whys: From Noisy Production Alerts Down to Information and Consensus Limits",
            "Tracing why statistical pooling and strict quorum rules beat reactive manual overrides.",
        ),
        "boundary": (
            "Where Pooling Blurs Real Subgroup Failures — and When Strict Locks Add Too Much Latency",
            "The exact operational test that would disprove pooled alarms and quorum state locks.",
        ),
        "verification": (
            "Measured Proof: Partial Pooling Eliminates False Rollbacks on Noisy Slices",
            "Controlled telemetry checks compare raw slice triggers against hierarchical shrinkage.",
        ),
        "reality": (
            "Where Causal Inference Theory Meets Messy Distributed Production Systems",
            "Comparing statistical and consensus proofs with real-world observability and incident ops.",
        ),
        "outlook": (
            "2026–2031: Causal Telemetry and Quorum State Layers Replace Brittle Alert Dashboards",
            "Automated rollouts verify true causal lift before shifting traffic across distributed regions.",
        ),
        "commercial": (
            "Who Pays: Cloud, Fintech, and AI Platform Teams Stopping Costly False Rollbacks",
            "Engineering and ops leaders fund causal experimentation engines and zero-drift state planes.",
        ),
    },
}


def get_wp_sections(pillar_slug: str) -> dict[str, tuple[str, str]]:
    return WHITEPAPER_SECTIONS.get(pillar_slug, WHITEPAPER_SECTIONS["master-six-walls"])
