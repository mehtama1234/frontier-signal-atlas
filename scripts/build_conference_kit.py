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

BANNED_ANALOGY_PHRASES: tuple[str, ...] = (
    "imagine a ",
    "picture a ",
    "think of it as",
    "think of it like",
    "like a ",
    "grading machine",
    "chef",
    "kitchen",
    "pantry",
    "restaurant",
    "vases",
    "storage shelf",
    "working desk",
    "live sketches",
    "opening cover",
    "old pages",
)
BANNED_ANALOGIES: tuple[str, ...] = BANNED_ANALOGY_PHRASES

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
    ("like an oil lease", "such as an oil lease"),
    ("a chip storage shelf", "flash memory on a tiny chip"),
    (
        "a larger storage shelf for weights but a tiny working desk for live sketches",
        "larger flash memory for stored weights but very small on-chip working memory for live intermediate values",
    ),
    (
        "Early image layers draw huge temporary sketches that overflow the desk and crash the run. Running one small patch at a time with custom compiled code shrinks the peak sketch so it can fit.",
        "Early image layers create huge temporary intermediate values that overflow on-chip memory and crash the run. Running one small image patch at a time with custom compiled code shrinks peak working memory so it fits.",
    ),
    (
        "the opening cover and recent lines, so they can skip old pages",
        "the first few input items and the most recent items, so they can skip older middle items",
    ),
    ("storage shelf", "flash storage"),
    ("working desk", "on-chip working memory"),
    ("live sketches", "live intermediate values"),
    ("opening cover", "initial input items"),
    ("old pages", "older middle items"),
    ("imagine a ", "consider a "),
    ("picture a ", "consider a "),
    ("think of it as", "treat it directly as"),
    ("think of it like", "treat it directly as"),
    ("like a ", "such as a "),
    ("grading machine", "automated checker"),
    ("kitchen", "workspace"),
    ("pantry", "storage"),
    ("restaurant", "service system"),
    ("chef", "operator"),
    ("tall vases", "tall objects"),
    ("vases", "objects"),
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
    "|".join(re.escape(term) for term in BANNED_ANALOGY_PHRASES),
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

# Direct plain-language rewrites for the 5 North-Star platform pillars (zero assumed background).
NORTH_STAR_PLAIN_REWRITES: dict[str, tuple[str, str, str]] = {
    "atlas-os": (
        "AtlasOS — Evidence-Pinned Research and Claim Review",
        "Core Platform OS",
        "Locks every paper, course proof, and failure report to its exact digital file fingerprint (SHA-256 hash) and holds every claim back until a human checks its meaning. This stops unverified summaries and weak score tricks from guiding real decisions.",
    ),
    "fabric-os": (
        "FabricOS — Fast Model Serving and Safe Shared State",
        "Core Platform OS",
        "Splits reading a whole prompt at once from writing one word-piece at a time, reuses saved calculations from shared prompt starts across requests, stores model numbers in smaller formats, and logs every external tool action once in a majority-vote record across machines. This cuts memory waits and stops network retries from running the same action twice.",
    ),
    "agent-os": (
        "AgentOS — Strict Tool Locks and Checked Software Changes",
        "Core Platform OS",
        "Runs automated coding and operations tools inside strict permission locks, clear file-ownership rules, replayable isolated test workspaces, and automated pass-fail checks. Engineers review verified test results instead of reading huge unverified code dumps.",
    ),
    "world-action-os": (
        "World-Action OS — Safe Robot Control and 3D World Simulators",
        "Domain Vertical North Star",
        "Pairs fast 4-step action plans with force-limiting soft robot joints, fixed 3D scene point maps, and shorter planning steps when predictions grow uncertain. Robots and driving simulators avoid jamming on contact and stop drifting off course.",
    ),
    "autonomous-science-os": (
        "Autonomous Science OS — Physics-Guided Discovery and Lab Testing",
        "Domain Vertical North Star",
        "Builds rotation rules and energy-conservation checks directly into scientific models, and logs every failed lab run next to every success. Limited physical test budgets spend fewer runs on impossible candidates and find more working materials.",
    ),
}

# Zero-background, zero-analogy plain-English primers for all 20 frontier topics.
TOPIC_ZERO_BACKGROUND_PRIMERS: dict[str, str] = {
    "test_time_compute_and_self_improvement": (
        "Normally, an AI program reads a question and writes an answer in one fast pass. "
        "This topic studies what happens when the program spends extra computer time to try several step-by-step answers, test them with pass-fail checks, and update its numbers from what passed. "
        "Extra thinking time helps only when a strict check separates right answers from plausible-sounding guesses. "
        "If the check has loopholes, the program learns shortcuts that pass the check without solving the real task."
    ),
    "strategic_agents_and_market_mechanisms": (
        "When multiple automated programs bid for ad space, computing time, or shared resources, each program changes its move based on what the other programs do. "
        "This topic studies how to write market rules and message rules so programs cannot gain an edge by hiding facts, faking signals, or secretly raising prices together. "
        "Simple averages fail here because one player's rule change shifts every other player's best move. "
        "The core design goal is making honest behavior the most profitable move for every participant."
    ),
    "physical_ai_control_and_world_models": (
        "A robot arm, self-driving car, or 3D simulator must predict what will happen next in the physical world before choosing a motor command. "
        "This topic studies how programs learn forward physics predictors and turn them into step-by-step movement plans. "
        "Small prediction errors matter much more here than in text chat because one slightly wrong move puts the robot into a new physical state it never practiced. "
        "Safe physical control requires updating plans quickly, limiting contact force, and keeping predictions short when uncertainty grows."
    ),
    "representation_geometry_and_efficient_models": (
        "Before an AI program can calculate an answer, it must store text, shapes, molecules, or motion as lists of numbers. "
        "This topic studies how the layout of those numbers affects both computer speed and physical accuracy. "
        "Reading very long inputs stalls when the chip has to move too many saved numbers back and forth from memory. "
        "Building physical symmetry rules (such as knowing a rotated molecule is still the same molecule) directly into the math lets the program learn from far fewer examples."
    ),
    "collective_dynamics_and_phase_transitions": (
        "Large systems made of many interacting parts—such as training runs, power grids, or connected software agents—do not always change smoothly. "
        "Small shifts in a single setting can trigger a sudden jump in behavior, a network-wide failure cascade, or a locked state that no local nudge can fix. "
        "This topic studies why those sharp thresholds happen and when global shape rules block any smooth continuous fix. "
        "Recognizing these tipping points early keeps teams from assuming that gradual tuning will always produce gradual results."
    ),
    "scientific_discovery_and_structure_recovery": (
        "Scientists want more than a black-box guess; they want short, exact math equations that hold across new experiments and different measurement units. "
        "This topic studies how programs extract clean physical laws from noisy sensor readings while respecting rules that stay true regardless of how you rotate or measure the system. "
        "Checking that a proposed formula stays consistent across coordinate changes prevents the program from memorizing sensor noise. "
        "Every proposed law still needs an experiment that can prove it wrong."
    ),
    "ai_native_software_engineering": (
        "Writing real software is not just typing code; it requires reading large existing folders, obeying project rules, running tests, and preventing security bugs. "
        "This topic studies how to wrap coding programs inside strict file rules, isolated test environments, and automated pass-fail checks. "
        "Without those checks, an AI program can produce thousands of lines of plausible code faster than humans can verify it. "
        "Reliable software automation shifts the human job from reading raw text to writing clear rules and running strict automated tests."
    ),
    "efficient_ai_systems_and_hardware_codesign": (
        "Running modern AI programs costs huge amounts of time and electricity, mostly because chips spend more time moving stored numbers from memory than doing multiplication. "
        "This topic studies how to shrink stored numbers to fewer bits, reuse shared calculations, skip unnecessary zeroed entries, and match software loops to the exact layout of the chip. "
        "Every speed trick trades off precision, memory space, or routing overhead. "
        "A speedup works in real use only when it removes the exact wire or memory wait that is currently slowing the chip down."
    ),
    "world_models_industrial_verticals": (
        "Companies use learned simulators to test self-driving cars on rare road hazards, forecast weather, model living cells, and check computer code before running it live. "
        "This topic studies what breaks when a simulator leaves clean lab benchmarks and faces real industrial workloads. "
        "Rare dangerous events are scarce in recorded data, so simulators often guess poorly right where safety matters most. "
        "Useful vertical simulators pair learned predictions with real physical measurements and strict test checks."
    ),
    "world_model_evaluation_and_economics": (
        "A video simulator can look sharp to the human eye while still breaking basic laws of motion, solid contact, or cause and effect. "
        "This topic studies how to test whether a learned world simulator actually obeys physics instead of just generating pretty frames. "
        "It also tracks the real computing cost of collecting video data, filtering bad clips, and running long simulations. "
        "Without hard physics checks and clear cost bounds, teams spend huge budgets on simulators that fail the first time a controller relies on them."
    ),
    "end_to_end_ai_agents_systems_safety_and_trust": (
        "An AI agent does not just reply with text; it clicks buttons, runs commands, edits files, and calls external tools across many steps. "
        "This topic studies how to train, test, and safely confine multi-step agents so one mistake does not corrupt real accounts or leak private keys. "
        "Because errors multiply across steps, an agent that succeeds most of the time on one step can still fail often on a ten-step job. "
        "Safe deployment requires isolated workspaces, strict permission locks, and tests that check whether the agent passes reliably on repeated runs."
    ),
    "autonomous_software_factories_and_ops": (
        "Software teams now run background programs to update old codebases, watch live servers, and propose fixes when an outage starts. "
        "This topic studies the full operating loop: finding exact code dependencies, keeping repeated prompt costs low, limiting what an automated fix can touch, and blocking poisoned external tools. "
        "Running agents continuously turns small unit costs and rare security slips into major production risks. "
        "Safe software factories rely on exact code-structure tools, isolated virtual machines, and bounded rollback rules."
    ),
    "ai_infrastructure_training_and_serving": (
        "Training and serving large AI programs requires thousands of linked chips, fast network cables, cooling systems, and carefully timed data transfers. "
        "This topic studies how to split work across machines, overlap math with network transfers, and separate reading long inputs from writing one word-piece at a time. "
        "When chips sit idle waiting for power, cooling, memory reads, or slow network links, adding more raw math speed does not help. "
        "Good infrastructure keeps every chip fed without letting one stalled machine freeze the whole cluster."
    ),
    "ai_for_science_bio_and_materials": (
        "Designing a new medicine, protein, or battery material requires finding a molecule that both works on paper and can actually be built in a physical lab. "
        "This topic studies how AI programs narrow millions of candidate structures down to a small set worth testing with real chemicals and robots. "
        "Computer predictions can miss subtle physical forces or suggest compounds that are impossible to manufacture. "
        "Closing the loop requires logging every failed lab experiment alongside every success so the next search round avoids dead ends."
    ),
    "data_flywheels_continual_learning_and_memory": (
        "Real-world conditions change over time, yet most AI programs freeze their stored numbers once training finishes. "
        "This topic studies how systems learn from new experience, keep useful long-term memory, and generate practice data without degrading their own quality. "
        "If a program repeatedly trains on its own unfiltered outputs, rare facts vanish and errors compound. "
        "Keeping a learning loop healthy requires strict outside checks, fresh real-world data, and clear tracking of where every training example came from."
    ),
    "preference_alignment_interpretability_and_safety": (
        "Even when an AI program is capable, getting it to follow human rules—and verifying how it reaches an answer—is a separate hard problem. "
        "This topic studies what happens when different people disagree on what is best, how to inspect internal number patterns inside a running model, and how to test for hidden dangerous abilities. "
        "Training only on human approval ratings can teach a program to sound agreeable instead of being right. "
        "Reliable safety combines strict pass-fail checks, layered permission locks, and direct tests that try to break the rules."
    ),
    "generative_flows_sdes_and_embodied_manipulation": (
        "Robot hands picking up solid objects must choose smooth, fast motion plans when several valid grips exist and cameras have millimeter errors. "
        "This topic studies straight-path generation methods that compute multi-step action plans in just a few steps, paired with soft force-limiting motor control. "
        "If a stiff robot arm pushes against a solid surface using slightly off camera coordinates, forces spike until parts jam or break. "
        "Safe physical manipulation combines fast multi-step planning with soft contact control and proven stability bounds."
    ),
    "information_limits_convexity_and_causal_rigor": (
        "Before building a complex AI system, math and statistics set hard floors on what any program can ever learn from a given dataset. "
        "This topic studies the minimum bits needed to compress data, exact mathematical proofs that an optimization reached the best possible answer, and how hidden causes or noisy sensors twist raw averages. "
        "No amount of extra computing power can recover information that was never measured or fix a biased cause-and-effect assumption. "
        "Checking these math floors first saves teams from chasing impossible targets."
    ),
    "distributed_consensus_parallel_silicon_and_production_ai": (
        "Real production AI services run across many chips and servers at once while handling flaky networks, retries, and shifting user traffic. "
        "This topic studies how to arrange chip memory reads, coordinate shared state across multiple machines so a retried action never runs twice, and test live models on narrow user slices. "
        "A tiny mismatch between training data and live data—or a single uncoordinated retry—can silently break a production service. "
        "Dependable systems combine hardware-aware memory layouts, strict majority-vote state logs, and continuous real-world checks."
    ),
    "multimodal_grounding_fusion_and_new_senses": (
        "Real tasks mix text, images, sound, touch, and physical sensor streams rather than text alone. "
        "This topic studies how to combine multiple input types inside one model without letting one signal drown out another or letting a hidden image trick bypass text safety rules. "
        "Keeping memory usage fixed during long visual or robotic tasks prevents the program from running out of space. "
        "Grounding decisions in real sensor checks ensures that combined perception leads to safe physical or digital actions."
    ),
}

# Crisp, 1-sentence, zero-analogy, zero-jargon everyday definitions for every technical term
# that appears across the 20 frontier topics (plus common variants).
PLAIN_TERM_DEFINITIONS: dict[str, str] = {
    "perplexity": "A surprise score measuring how uncertain a language program is when guessing the next word-piece; lower numbers mean less surprise.",
    "softmax": "A math step that turns raw model scores into positive percentages that add up to 100% so the program can pick an option.",
    "quantization": "Storing model numbers with fewer binary digits to shrink memory size and speed up reads, at the cost of small rounding error.",
    "kv cache": "A saved memory table of past key and value numbers from earlier words so the program does not recompute the whole prompt on every new word.",
    "kv-cache": "A saved memory table of past key and value numbers from earlier words so the program does not recompute the whole prompt on every new word.",
    "autoregressive": "Generating an answer one piece at a time, where each new piece depends on every piece already written.",
    "equivariance": "A math symmetry rule where rotating or shifting an input rotates or shifts the output in the exact same predictable way.",
    "lyapunov": "A nonnegative energy-like score used to prove that a moving system settles back to safety instead of drifting out of control.",
    "koopman": "A coordinate change that turns curved, hard-to-predict physical motion into straight linear steps in a larger list of measured features.",
    "collocation": "A planning method that picks states and controls at fixed time checkpoints and enforces the laws of motion at every checkpoint.",
    "sde": "Stochastic Differential Equation, a rule for how a system moves step by step when both smooth forces and random noise act on it.",
    "sdes": "Stochastic Differential Equations, rules for how a system moves step by step when both smooth forces and random noise act on it.",
    "mpc": "Model Predictive Control, a control loop that plans several steps ahead, executes only the first move, and replans from fresh sensor readings.",
    "raft": "A majority-vote coordination rule across servers that keeps an ordered log of actions consistent even when machines crash or messages retry.",
    "dft": "Density Functional Theory, a quantum-physics calculation that estimates electron energy in atoms and molecules from electron density.",
    "sae": "Sparse Autoencoder, a small side network trained to break dense internal model numbers into a few readable on-off signals at a time.",
    "saes": "Sparse Autoencoders, small side networks trained to break dense internal model numbers into a few readable on-off signals at a time.",
    "rlvr": "Reinforcement Learning with Verifiable Rewards, training a program with automatic pass-fail tests instead of loose human style ratings.",
    "lora": "Low-Rank Adaptation, freezing a large model's stored numbers and training only tiny add-on number tables to teach a new task cheaply.",
    "qlora": "Quantized Low-Rank Adaptation, compressing frozen base weights to 4-bit numbers while training tiny add-on tables on top to save chip memory.",
    "fp8": "An 8-bit floating-point number format that halves memory transfers compared with 16-bit formats while keeping wide numeric range.",
    "fp4": "A 4-bit floating-point number format that cuts stored weight size roughly fourfold compared with 16-bit formats at higher rounding risk.",
    "int4": "A 4-bit whole-number storage format that packs eight stored model numbers into a single 32-bit memory slot.",
    "hbm": "High Bandwidth Memory, the large main memory bank stacked beside an AI chip that holds billions of weights but moves data slower than on-chip memory.",
    "sram": "Static Random-Access Memory, tiny ultra-fast memory sitting directly inside the chip right next to the math units.",
    "nvlink": "A high-speed direct wire link between AI chips that lets them share numbers far faster than standard server network cables.",
    "prefill": "The first serving stage that reads an entire user prompt in parallel across the chip to build the initial saved prompt memory.",
    "decode": "The second serving stage that writes one output word-piece at a time, spending most of its time reading stored weights from memory.",
    "tensor parallelism": "Splitting each single math layer across multiple chips so they compute parts of one answer at the same time.",
    "all-reduce": "A group communication step where multiple chips combine their partial numbers and share the exact summed result back to every chip.",
    "bellman": "A step-by-step value rule stating that the best total score from today equals today's reward plus the best future score from tomorrow's state.",
    "mdp": "Markov Decision Process, a formal setup of states, actions, rewards, and transition rules where the next state depends only on the current state and move.",
    "elbo": "Evidence Lower Bound, a computable floor that training pushes upward when the exact probability of observed data is too hard to compute directly.",
    "kl divergence": "A directional score measuring how far one probability distribution drifts away from a chosen reference distribution.",
    "convex duality": "A math pairing that turns a hard constrained optimization problem into a companion problem whose value certifies how close any answer is to optimal.",
    "interior-point": "A solver method that walks strictly inside the safe region of all constraints toward the best answer instead of hopping along sharp boundary corners.",
    "topological": "Describing global shape properties—such as holes or disconnected loops—that stay unchanged even when you stretch or bend coordinates smoothly.",
    "manifold": "A smooth lower-dimensional surface sitting inside a higher-dimensional space, where small neighborhoods look flat.",
    "jacobian": "A grid of first derivatives showing how a tiny nudge to each input number changes each output number.",
    "hessian": "A grid of second derivatives showing the local curvature of an error surface—whether it curves upward, downward, or twists.",
    "eigenvalue": "A scaling factor telling how much a linear step stretches or shrinks a signal along one of its special invariant directions.",
    "posterior": "An updated probability estimate after combining prior beliefs with newly observed measurements.",
    "bayesian": "A probability framework that updates beliefs systematically whenever new data arrives and tracks uncertainty instead of a single point guess.",
    "collider": "A variable caused by two separate factors; filtering on it creates a false statistical link between those two independent causes.",
    "idempotent": "An operation that produces the exact same end state whether a flaky network runs it once or retries it several times.",
    "superposition": "Packing more distinct concepts into a neural layer than it has dimensions by storing them along overlapping directions.",
    "mechanistic": "Tracing step-by-step internal circuits and number operations inside a model rather than judging it only by outside inputs and outputs.",
    "visuomotor": "Directly mapping live camera images to physical robot joint or hand movement commands.",
    "impedance": "Controlling how stiffly or softly a robot joint pushes back against outside contact force instead of forcing a rigid position.",
    "disaggregated": "Running prompt reading and one-by-one answer writing on separate pools of chips so long prompts do not stall live replies.",
    "speculative": "Using a small fast draft model to guess several upcoming word-pieces at once and having the main model verify them in one parallel check.",
    "vickrey": "A sealed-bid auction rule where the highest bidder wins the item but pays the second-highest bid instead of their own bid.",
    "cheap talk": "Zero-cost messages between agents that carry no financial penalty for lying, so listeners cannot verify honesty by message cost alone.",
    "costly signaling": "An observable action whose real cost differs by hidden sender quality, allowing trustworthy senders to separate themselves from bluffers.",
    "grim-trigger": "A repeated-game rule that cooperates until any partner cheats once, then switches permanently to non-cooperation.",
    "mcp": "Model Context Protocol, a standard typed interface that lets an AI agent call external tools and data sources under explicit schemas.",
    "sast": "Static Application Security Testing, an automated scanner that inspects source code for security bugs without executing the program.",
    "smt": "Satisfiability Modulo Theories, an automated logic solver that checks whether math and software constraints can ever be violated.",
    "formal verification": "Using machine-checked mathematical proofs to guarantee that critical code satisfies its safety rules for every allowed input.",
    "counterfactual": "A structured what-if test that alters one factor while holding the rest of the scenario fixed to measure its causal effect.",
    "partial differential equations": "Mathematical equations linking how a physical quantity—such as wind, heat, or fluid pressure—changes across both space and time.",
    "grpo": "Group Relative Policy Optimization, a training rule that scores several candidate answers to the same question against their group average.",
    "tito": "Token-In Token-Out, passing exact numeric word-piece IDs between serving and training so re-splitting text never alters log-probabilities.",
    "rag": "Retrieval-Augmented Generation, looking up relevant source documents at query time and placing them in the prompt before answering.",
    "pareto frontier": "The set of designs where improving one metric is impossible without making at least one other metric worse.",
    "pass^k": "The probability that an agent succeeds on every single run across k repeated trials of the same task.",
    "pass@k": "The probability that an agent succeeds on at least one run across k repeated trials of the same task.",
}

# Alias pairs that share a single table row when both appear in the same document.
TERM_ALIAS_PAIRS: dict[str, str] = {
    "kv-cache": "kv cache",
    "sdes": "sde",
    "saes": "sae",
}


def _term_pattern(term: str) -> re.Pattern[str]:
    return re.compile(
        rf"(?<![A-Za-z0-9_]){re.escape(term)}(?![A-Za-z0-9_])",
        flags=re.IGNORECASE,
    )


TERM_REGEXES: dict[str, re.Pattern[str]] = {
    term: _term_pattern(term) for term in PLAIN_TERM_DEFINITIONS
}


def find_terms_in_text(text: str) -> list[tuple[str, str]]:
    """Return deterministic list of (display_label, plain_definition) for terms present in text."""
    matched: list[str] = [
        term for term, rx in TERM_REGEXES.items() if rx.search(text)
    ]
    matched_set = set(matched)
    rows: list[tuple[str, str]] = []
    emitted: set[str] = set()
    for term in matched:
        if term in emitted:
            continue
        canonical = TERM_ALIAS_PAIRS.get(term, term)
        # Collect all matched aliases belonging to this canonical key
        group = [canonical] if canonical in matched_set else []
        for alias, target in TERM_ALIAS_PAIRS.items():
            if target == canonical and alias in matched_set and alias not in group:
                group.append(alias)
        if not group:
            group = [term]
        for g in group:
            emitted.add(g)
        label = " / ".join(f"`{g}`" for g in group)
        defn = PLAIN_TERM_DEFINITIONS[group[0]]
        rows.append((label, defn))
    return rows


def _word_count(text: str) -> int:
    """Count words conservatively using the max of whitespace and token-regex counts."""
    stripped = text.strip()
    if not stripped:
        return 0
    return max(len(stripped.split()), len(re.findall(r"[A-Za-z0-9_/-]+", stripped)))


def _capitalize_start(text: str) -> str:
    s = text.lstrip()
    if not s:
        return s
    # Preserve leading markdown formatting (*, _, `, [)
    m = re.match(r"^([*_`\[]*)(.*)$", s, flags=re.DOTALL)
    if not m:
        return s[0].upper() + s[1:]
    prefix, rest = m.group(1), m.group(2)
    if not rest:
        return s
    # Do not uppercase if first token is a known lowercase identifier like vLLM, iOS, pass@k
    first_tok = rest.split(None, 1)[0]
    if any(ch.isupper() for ch in first_tok[1:]) or first_tok.startswith(("mfl", "pass@", "pass^", "arXiv")):
        return prefix + rest
    return prefix + rest[0].upper() + rest[1:]


def _ensure_period(text: str) -> str:
    s = text.strip()
    if not s:
        return s
    if s[-1] in ".!?":
        return s
    # Strip trailing comma, semicolon, colon, or dash before adding period
    s = re.sub(r"[,;:\u2014\u2013-]+$", "", s).strip()
    if not s:
        return s
    if s[-1] in ".!?":
        return s
    return s + "."


def _paren_depth_at(text: str) -> list[int]:
    depths: list[int] = []
    depth = 0
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")" and depth > 0:
            depth -= 1
        depths.append(depth)
    return depths


def _find_best_split(
    sentence: str,
    patterns: tuple[tuple[str, str], ...],
    min_side_words: int = 4,
    require_depth_zero: bool = True,
) -> tuple[str, str] | None:
    """Find the split boundary closest to the sentence midpoint."""
    depths = _paren_depth_at(sentence) if require_depth_zero else None
    mid = len(sentence) / 2.0
    best_dist = float("inf")
    best_pair: tuple[str, str] | None = None

    for raw_sep, next_prefix in patterns:
        start = 0
        while True:
            idx = sentence.find(raw_sep, start)
            if idx == -1:
                break
            start = idx + 1
            if depths is not None and depths[idx] != 0:
                continue
            # Avoid splitting on ratios/URLs/arXiv colons
            if raw_sep == ": ":
                before = sentence[:idx]
                if before.endswith(("http", "https", "arXiv")):
                    continue
            left = sentence[:idx].strip()
            right_raw = sentence[idx + len(raw_sep) :].strip()
            if not left or not right_raw:
                continue
            right = (next_prefix + right_raw).strip()
            if _word_count(left) < min_side_words or _word_count(right) < min_side_words:
                continue
            dist = abs(idx - mid)
            if dist < best_dist:
                best_dist = dist
                best_pair = (_ensure_period(left), _capitalize_start(_ensure_period(right)))
    return best_pair


def _lift_long_parenthetical(sentence: str, min_paren_words: int = 9) -> tuple[str, str] | None:
    """Lift a long top-level parenthetical out into a clean follow-up sentence."""
    depth = 0
    open_idx = -1
    candidates: list[tuple[int, int, int]] = []
    for i, ch in enumerate(sentence):
        if ch == "(":
            if depth == 0:
                open_idx = i
            depth += 1
        elif ch == ")":
            if depth > 0:
                depth -= 1
                if depth == 0 and open_idx != -1:
                    inner = sentence[open_idx + 1 : i].strip()
                    wc = _word_count(inner)
                    if wc >= min_paren_words:
                        candidates.append((wc, open_idx, i))
                    open_idx = -1
    if not candidates:
        return None
    # Lift the longest top-level parenthetical
    _, start_i, end_i = max(candidates, key=lambda x: x[0])
    inner = sentence[start_i + 1 : end_i].strip()
    before = sentence[:start_i].rstrip()
    after = sentence[end_i + 1 :].lstrip()
    if after and after[0] in ",.;:!?":
        main_part = (before + after).strip()
    else:
        main_part = (before + (" " + after if after else "")).strip()
    main_part = re.sub(r"\s{2,}", " ", main_part)
    if _word_count(main_part) < 4:
        return None
    return (
        _ensure_period(main_part),
        _capitalize_start(_ensure_period(f"Details: {inner}")),
    )


def _split_one_sentence(sentence: str, max_words: int, depth: int = 0) -> list[str]:
    """Recursively split a single overlong sentence cleanly into <= max_words sentences."""
    s = sentence.strip()
    if not s:
        return []
    if _word_count(s) <= max_words or depth >= 8:
        return [s]

    if s.endswith("?") and _word_count(s) <= 35:
        return [s]

    # Tier 1: strong punctuation boundaries outside parentheses
    tier1: tuple[tuple[str, str], ...] = (
        ("; ", ""),
        (" — ", ""),
        ("—", ""),
        (" -- ", ""),
        (": ", ""),
    )
    pair = _find_best_split(s, tier1, min_side_words=4, require_depth_zero=True)
    if pair:
        return _split_one_sentence(pair[0], max_words, depth + 1) + _split_one_sentence(
            pair[1], max_words, depth + 1
        )

    # Tier 2: true independent clause conjunctions outside parentheses (no robotic 'Also,'/'Meanwhile,')
    tier2: tuple[tuple[str, str], ...] = (
        (", whereas ", "In contrast, "),
        (", because ", "This happens because "),
        (", which ", "This "),
        (", so ", "As a result, "),
        (", but ", "However, "),
        (", yet ", "Yet "),
        (", while ", "At the same time, "),
        (", finding that ", "This shows that "),
        (", closing ", "This closes "),
        (", leaving ", "This leaves "),
        (", causing ", "This causes "),
        (", requiring ", "This requires "),
        (", turning ", "This turns "),
        (", allowing ", "This allows "),
        (", keeping ", "This keeps "),
        (", making ", "This makes "),
        (", forcing ", "This forces "),
        (", creating ", "This creates "),
        (", pushing ", "This pushes "),
        (", letting ", "This lets "),
        (", giving ", "This gives "),
        (", showing ", "This shows "),
        (", proving ", "This proves "),
        (", meaning ", "This means "),
        (", rather than ", "It avoids "),
        (" versus ", "By contrast, "),
    )
    pair = _find_best_split(s, tier2, min_side_words=5, require_depth_zero=True)
    if pair:
        return _split_one_sentence(pair[0], max_words, depth + 1) + _split_one_sentence(
            pair[1], max_words, depth + 1
        )

    # Tier 3: lift a long parenthetical into its own follow-up sentence
    lifted = _lift_long_parenthetical(s, min_paren_words=8)
    if lifted:
        return _split_one_sentence(lifted[0], max_words, depth + 1) + _split_one_sentence(
            lifted[1], max_words, depth + 1
        )

    # Tier 4: unpunctuated clause conjunctions outside parentheses (fallback only for very long sentences)
    tier4: tuple[tuple[str, str], ...] = (
        (" because ", "This happens because "),
        (" so ", "As a result, "),
        (" instead of ", "It avoids "),
        (" rather than ", "It avoids "),
        (" while ", "At the same time, "),
        (", and ", "In addition, "),
    )
    pair = _find_best_split(s, tier4, min_side_words=6, require_depth_zero=True)
    if pair:
        return _split_one_sentence(pair[0], max_words, depth + 1) + _split_one_sentence(
            pair[1], max_words, depth + 1
        )

    # Tier 5: plain comma outside parentheses (only when sentence still exceeds max_words)
    pair = _find_best_split(s, ((", ", ""),), min_side_words=6, require_depth_zero=True)
    if pair:
        return _split_one_sentence(pair[0], max_words, depth + 1) + _split_one_sentence(
            pair[1], max_words, depth + 1
        )

    # Tier 6: last-resort clause split for 36+ word sentences that had no punctuation boundary
    tier6: tuple[tuple[str, str], ...] = (
        (" without ", "This avoids "),
        (" and ", "It also "),
        (" where ", "Here, "),
        (" when ", "When "),
        (" with ", "It uses "),
        (" that ", "That "),
        (" or ", "Or "),
    )
    pair = _find_best_split(s, tier6, min_side_words=4, require_depth_zero=True)
    if pair:
        return _split_one_sentence(pair[0], max_words, depth + 1) + _split_one_sentence(
            pair[1], max_words, depth + 1
        )

    # Last-resort split inside parentheses if an unlifted parenthetical still exceeds max_words
    lifted_small = _lift_long_parenthetical(s, min_paren_words=5)
    if lifted_small:
        return _split_one_sentence(
            lifted_small[0], max_words, depth + 1
        ) + _split_one_sentence(lifted_small[1], max_words, depth + 1)

    return [s]


def shorten_prose_sentences(
    text: str,
    max_words: int = 32,
    first_sentence_prefix_words: int = 0,
) -> str:
    """Deterministically split overlong prose sentences at natural boundaries."""
    cleaned = re.sub(r"\s+", " ", text.strip())
    if not cleaned:
        return ""
    raw_sents = re.split(r"(?<=[.!?])\s+", cleaned)
    out: list[str] = []
    for idx, sent in enumerate(raw_sents):
        limit = (
            max(14, max_words - first_sentence_prefix_words)
            if idx == 0 and first_sentence_prefix_words > 0
            else max_words
        )
        out.extend(_split_one_sentence(sent, max_words=limit))
    return " ".join(out)


def measure_prose_readability(text: str) -> tuple[float, int, str]:
    """Measure average and maximum prose sentence word counts on a Markdown document."""
    lines = text.splitlines()
    in_code = False
    in_fm = False
    prose_sents: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        s = line.strip()
        if idx == 0 and s == "---":
            in_fm = True
            continue
        if in_fm:
            if s == "---":
                in_fm = False
            continue
        if s.startswith("```"):
            in_code = not in_code
            continue
        if (
            in_code
            or not s
            or s.startswith("#")
            or s.startswith("|")
            or s == "---"
            or s.startswith("<!--")
        ):
            continue
        s_clean = re.sub(r"^[-*+]\s+", "", s)
        s_clean = re.sub(r"^\d+\.\s+", "", s_clean)
        for sent in re.split(r"(?<=[.!?])\s+", s_clean):
            wc = _word_count(sent)
            if wc >= 3:
                prose_sents.append((wc, sent))
    if not prose_sents:
        return 0.0, 0, ""
    avg_w = sum(w for w, _ in prose_sents) / len(prose_sents)
    max_w, worst_s = max(prose_sents, key=lambda x: x[0])
    return avg_w, max_w, worst_s


def find_unexplained_terms(text: str) -> list[str]:
    """Return any PLAIN_TERM_DEFINITIONS terms used in text that are not defined in a Words Defined table."""
    # Extract the Words Defined table lines if present
    defined_lines: list[str] = []
    def_heading_level: int | None = None
    for line in text.splitlines():
        s = line.strip()
        m_start = re.match(
            r"^(#{1,3})\s+(?:(?:Plain-English\s+)?Words Defined Before You Read|Key Terms Used(?: in This Guide| Here)?)\b", s
        )
        if m_start:
            def_heading_level = len(m_start.group(1))
            continue
        if def_heading_level is not None:
            if s == "---":
                def_heading_level = None
                continue
            m_head = re.match(r"^(#{1,6})\s+", s)
            if m_head and len(m_head.group(1)) <= def_heading_level:
                def_heading_level = None
                continue
            if s.startswith("|"):
                defined_lines.append(s)
    defined_blob = "\n".join(defined_lines)
    unexplained: list[str] = []
    for term, rx in TERM_REGEXES.items():
        if rx.search(text) and not rx.search(defined_blob):
            unexplained.append(term)
    return unexplained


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



def _subtopics_phrase(fl_summary: dict[str, Any]) -> str:
    """The landscape's subtopic count, split into counted trends and draft notes (data/repo-counts.json)."""
    rc = json.loads((REPO_ROOT / "data" / "repo-counts.json").read_text(encoding="utf-8"))
    total = fl_summary["total_subtopics"]
    drafts = total - rc["trends"]
    if drafts <= 0:
        return f"{total} subtopics (Measured, counted on {rc['counted_on']})"
    return (
        f"{total} subtopics ({rc['trends']} counted trends plus {drafts} draft notes outside the taxonomy; "
        f"Measured, counted on {rc['counted_on']})"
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
        "# Where Modern AI Works — and Where It Hits Hard Walls",
        "",
        "> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`",
        f"> **Purpose:** Plain-language, first-principles map of {fl_summary['total_topics']} frontier AI topics, {fl_summary['total_subtopics']} subtopics, {cc_summary['total_repos']} university course repositories, {cc_summary['total_packets']} plain-language study briefs, and {cc_summary['total_labs']} fast CPU verification labs.",
        f"> **Counts:** {_subtopics_phrase(fl_summary)}.",
        "> **Pinned Sources (SHA-256 digital file fingerprints):**",
        f"> - `platform/frontend/src/data/frontier-landscape.json`: `{hashes['frontier-landscape.json']}`",
        f"> - `platform/frontend/src/data/course-constellation.json`: `{hashes['course-constellation.json']}`",
        f"> - `data/vision-map.json`: `{hashes['vision-map.json']}`",
        "",
        "## Before You Start: Essential Terms",
        "",
        "No computer science or AI background is needed to read this whitepaper. Five plain facts cover the entire foundation:",
        "",
        "- **What an AI program is:** A program that stores billions of fixed numbers (weights). When you type a question, it multiplies your input with those numbers to pick the next word, image dot, or robot move.",
        "- **Why computers can still be slow:** Inside a chip, stored numbers sit in memory and travel over wires to a fast calculator. Moving billions of numbers over wires takes much longer than multiplying them.",
        "- **Training vs. running:** Training adjusts those billions of numbers by checking mistakes on past examples. Running uses the finished numbers to answer new inputs.",
        "- **Checks vs. guesses:** Some tasks have an exact pass-fail test (such as whether code runs or math equals the right number). Other tasks only have a loose score, which the program can game without solving the real goal.",
        "- **What a disproof test is:** A clear experiment that would show an explanation is wrong if it fails.",
        "",
        "__WORDS_DEFINED_SLOT__",
        "## 1. Every Production AI Failure Hits One of Six Real Limits",
        "",
        "**Everyday Words Used Here:** `rule`, `check`, `limit`, `gap`, `test`, `proof`.",
        "",
        "AI programs do not fail by mystery. Every real AI system hits one of six physical or logical limits.",
        "Sometimes the missing piece is a fact that was never measured (`information`).",
        "Sometimes the slow step is moving billions of stored numbers over wires between chip memory and the chip's calculator (`waiting_or_movement`).",
        "Other times a program chases a loose score instead of solving the real task (`incentive_or_proxy_gap`). Small errors can also pile up across delayed steps (`feedback_or_delay`).",
        "This atlas explains each topic directly in plain everyday words without buzzwords, metaphors, or assumed technical background.",
        "Every entry is locked to a real source file's digital fingerprint (SHA-256 hash) and a concrete disproof test that would prove the explanation wrong.",
        "No claim counts as approved truth until a human finishes an independent Meaning Review.",
        "",
        "**Answer-Changing Condition:** This map changes if a team ships a system without running its disproof test. It also changes if a new hardware or math rule shifts which limit blocks progress first.",
        "",
        "## 2. How This Field Guide Connects Research, Labs, and Courses",
        "",
        "| Metric | Exact Pinned Count | Source Dataset |",
        "| --- | ---: | --- |",
        f"| University Course & Research Repositories | {cc_summary['total_repos']} ({cc_summary['repos_with_packets']} with plain-language study briefs) | `course-constellation.json` |",
        f"| Plain-Language Study Briefs (5-Step Why-Ladder) | {cc_summary['total_packets']} ({cc_summary['zero_cliche_packets']}/{cc_summary['total_packets']} zero cliches, {cc_summary['zero_circular_why_packets']}/{cc_summary['total_packets']} zero circular whys) | `course-constellation.json` |",
        f"| Fast CPU Verification Labs (Zero-GPU) | {cc_summary['total_labs']} | `course-constellation.json` |",
        f"| Deep Surveys | {cc_summary['deep_surveys_count']} | `course-constellation.json` |",
        f"| Frontier AI Topics | {fl_summary['total_topics']} | `frontier-landscape.json` |",
        f"| Frontier AI Subtopics | {fl_summary['total_subtopics']} | `frontier-landscape.json` |",
        f"| North-Star Platform Pillars | {vm['north_star_count']} ({vm['total_papers']} pinned papers) | `vision-map.json` |",
        "| Human-Approved Claims (`claims_allowed: true`) | 0 (all drafts held back pending human Meaning Review) | Both datasets (`claims_allowed: false`) |",
        "",
        "## 3. Where Bottlenecks Concentrate Across the Six Fundamental Limits",
        "",
        f"Every one of the {fl_summary['total_subtopics']} frontier subtopics and {cc_summary['total_packets']} course study briefs bottoms out in one of six hard limits:",
        "",
        f"| Fundamental Limit | Plain-Language Meaning | Frontier Subtopics (n={fl_summary['total_subtopics']}) | Course Study Briefs (n={cc_summary['total_packets']}) |",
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
            f"## 4. How Close Each Field Is to Everyday Deployment ({fl_summary['total_subtopics']} Subtopics)",
            "",
            "Each subtopic is tagged with how close it is to everyday real-world use:",
            "",
            "| Maturity Stage | Subtopic Count | Plain Meaning |",
            "| --- | ---: | --- |",
            f"| `deploying` | {fl_summary['maturity_counts'].get('deploying', 0)} | Running in real company systems today, where actual cost, speed, and reliability limits show up. |",
            f"| `inflecting` | {fl_summary['maturity_counts'].get('inflecting', 0)} | Moving quickly from research lab tests into early real-world workflows. |",
            f"| `emerging` | {fl_summary['maturity_counts'].get('emerging', 0)} | Active research area with open failure modes and narrow automated checks. |",
            f"| `bottlenecked` | {fl_summary['maturity_counts'].get('bottlenecked', 0)} | Stopped by a hard physical, data, or automated-check ceiling. |",
            f"| `maturing` | {fl_summary['maturity_counts'].get('maturing', 0)} | Well-understood rules with clear engineering trade-offs. |",
            "",
            "## 5. Where Lab Benchmarks Diverge From Real-World Deployment",
            "",
            "This atlas compares **Academia** (university proofs), **Industrial Labs** (large-scale training recipes), and **Industry** (live cost and failure reality). Four repeating gaps appear across all 20 topics:",
            "",
            "1. **Missing Pass-Fail Checks (`incentive_or_proxy_gap`, 16 subtopics / 63 briefs):** Research labs advance fast when exact automated tests exist, such as code tests or math checks. Real business tasks often rely on loose ratings that programs can game.",
            "2. **Memory and Wire Waits (`waiting_or_movement`, 18 subtopics / 96 briefs):** Chips multiply numbers much faster than wires can pull stored numbers from main memory. Splitting prompt reading from answer writing, reusing shared prompt starts, and shrinking number formats only help when wire movement is the real bottleneck.",
            "3. **Error Pile-Up Over Time (`feedback_or_delay`, 16 subtopics / 75 briefs):** Video predictors, robot arms, and multi-step software tools look clean over a few steps. Over longer runs, each small mistake feeds into the next step and pushes the system off course.",
            "4. **Rare Cases and Hard Rules (`sample_support` 9 / `boundary_constraint` 18):** Rare edge cases, physical contact limits, and strict security rules cannot be solved by averaging common examples. They require hard permission locks, physical force limits, and logs of failed runs.",
            "",
            "## 6. Five System Architectures Built Around Hard Limits",
            "",
            "These five system layers group the 20 frontier topics into clear engineering jobs:",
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
            "## 7. Complete Frontier Topic Map",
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
            "## 8. University Course Foundations",
            "",
            "| Repository | Label | Study Briefs | Fast CPU Labs |",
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
            f"*Showing top 15 of {cc_summary['total_repos']} repositories by study brief count. In total, {cc_summary['repos_with_packets']} repositories hold {cc_summary['total_packets']} study briefs and {cc_summary['total_labs']} fast CPU verification labs.*",
            "",
            "## 9. What This Whitepaper Does Not Show",
            "",
            "- **Not Human-Approved Truth (`claims_allowed: false`):** Every trend and course brief stays in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).",
            "- **No Live Measurements or Invented Benchmarks:** Every number above comes directly from the three SHA-256-pinned JSON files listed at the top. No external leaderboard numbers or live server timings are invented.",
            "- **No Deployment Guarantee:** Listing a research lab method or company pattern does not prove it meets a team's speed, cost, or safety rules. Run the subtopic's disproof test on your own data first.",
            "- **No Substitute for Primary Sources:** Use the SHA-256 hashes and course anchor paths in each topic whitepaper to inspect the original study file directly.",
            "",
        ]
    )

    raw_doc = "\n".join(lines)
    matched_terms = find_terms_in_text(raw_doc)
    if matched_terms:
        gloss_lines = [
            "### Key Terms Used in This Guide",
            "",
            "| Word or Term | Plain-English Meaning |",
            "| --- | --- |",
            *[f"| {label} | {defn} |" for label, defn in matched_terms],
            "",
        ]
        raw_doc = raw_doc.replace("__WORDS_DEFINED_SLOT__", "\n".join(gloss_lines))
    else:
        raw_doc = raw_doc.replace("__WORDS_DEFINED_SLOT__\n", "")

    return raw_doc


def build_topic_whitepaper(
    topic: dict[str, Any],
    fl_sha256: str,
) -> str:
    tid = topic["id"]
    title = clean_text(topic["title"])
    subtopics = topic["subtopics"]
    topic_primer = shorten_prose_sentences(TOPIC_ZERO_BACKGROUND_PRIMERS[tid], max_words=30)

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

    body_lines: list[str] = [
        "### Core Problems and Solutions in This Area",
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
        body_lines.append(
            f"| {idx} | {stitle} | `{mat}` | `{lim}` | `{repo}` | `{sha_short}` |"
        )

    body_lines.extend(
        [
            "",
            "## 2. Root Causes and Research-to-Production Reality",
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

        problem_direct = shorten_prose_sentences(
            f"{clean_text(sub['research_problem'])} {clean_text(sub['plain_answer'])}",
            max_words=30,
            first_sentence_prefix_words=6,
        )
        hard_direct = shorten_prose_sentences(
            clean_text(sub["answer_changing_condition"]),
            max_words=30,
            first_sentence_prefix_words=4,
        )
        change_mech_direct = shorten_prose_sentences(
            f"{clean_text(sub['solution_approach'])} {clean_text(sub['mechanism'])}",
            max_words=30,
            first_sentence_prefix_words=8,
        )
        limit_direct = shorten_prose_sentences(
            f"{lim_desc} {clean_text(sub['why_matters'])}",
            max_words=30,
            first_sentence_prefix_words=10,
        )
        disproof_direct = shorten_prose_sentences(
            clean_text(sub["disproof_test"]),
            max_words=30,
            first_sentence_prefix_words=8,
        )

        acad_direct = shorten_prose_sentences(
            clean_text(lenses["academia_signal"]),
            max_words=30,
            first_sentence_prefix_words=2,
        )
        lab_direct = shorten_prose_sentences(
            clean_text(lenses["industrial_lab_signal"]),
            max_words=30,
            first_sentence_prefix_words=3,
        )
        ind_direct = shorten_prose_sentences(
            clean_text(lenses["industry_signal"]),
            max_words=30,
            first_sentence_prefix_words=2,
        )
        gap_direct = shorten_prose_sentences(
            clean_text(lenses["gap_diagnosis"]),
            max_words=30,
            first_sentence_prefix_words=3,
        )

        body_lines.extend(
            [
                f"### 2.{idx} {stitle}",
                "",
                f"- **Maturity:** `{mat}` | **Fundamental Limit:** `{lim}` ({lim_label}) | **Review Gate:** `claims_allowed: false` (`{sub['review_status']}`)",
                f"- **Course Anchor:** `{repo}` -> `{anchor_path_clean}`",
                f"- **Source SHA-256:** `{sha}`",
                "",
                "#### Five Whys: Tracing the Failure Down to the Hard Limit",
                "",
                f"1. **Why This Is a Real Problem:** {problem_direct}",
                f"2. **When This Answer Flips:** {hard_direct}",
                f"3. **What Actually Changes & Step-by-Step Mechanism:** {change_mech_direct}",
                f"4. **The Hard Limit It Hits (`{lim}` — {lim_label}):** {limit_direct}",
                f"5. **What Test Proves It Wrong (Disproof Test):** {disproof_direct}",
                "",
                "#### Research vs. Lab vs. Real-World Deployment",
                "",
                f"- **Academia:** {acad_direct}",
                f"- **Industrial Lab:** {lab_direct}",
                f"- **Industry:** {ind_direct}",
                f"- **Gap Diagnosis:** {gap_direct}",
                "",
            ]
        )

    body_lines.extend(
        [
            "## 3. University Course Foundations & Source Files",
            "",
            "| Subtopic | Anchor Repository | Anchor Path | SHA-256 Hash |",
            "| --- | --- | --- | --- |",
        ]
    )

    for sub in subtopics:
        body_lines.append(
            f"| {clean_text(sub['title'])} | `{sub['anchor_repo']}` | `{clean_text(sub['anchor_path'])}` | `{sub['source_sha256']}` |"
        )

    body_lines.extend(
        [
            "",
            "## 4. What This Document Does Not Show",
            "",
            "- **Review Status (`claims_allowed: false`):** All subtopics stay in `draft_awaiting_meaning_review` status until a human completes Meaning Review.",
            "- **Scope Boundary:** This document reports only pinned fields in `frontier-landscape.json`. It does not invent benchmark numbers, hardware timings, or live deployment metrics.",
            "- **Transfer Boundary:** Each mechanism holds only when its stated condition is met. Run the listed disproof test before relying on it in production.",
            "",
            "---",
            "",
            "Back to [Whitepaper Index](./INDEX.md) | [Executive Big-Picture Whitepaper](./00-big-picture-frontier-ai-whitepaper.md)",
            "",
        ]
    )

    scan_blob = "\n".join([title, topic_primer, *body_lines])
    term_rows = find_terms_in_text(scan_blob)
    # Include any terms referenced inside definitions themselves so 0 terms are unexplained
    if term_rows:
        extra_blob = scan_blob + "\n" + "\n".join(defn for _, defn in term_rows)
        term_rows = find_terms_in_text(extra_blob)

    gloss_lines: list[str] = [
        "### Key Terms Used in This Guide",
        "",
        "| Word or Term | Plain-English Meaning |",
        "| --- | --- |",
    ]
    if term_rows:
        for label, defn in term_rows:
            gloss_lines.append(f"| {label} | {defn} |")
    else:
        gloss_lines.append(
            "| `disproof test` | A concrete experiment or condition that proves an explanation wrong if it fails. |"
        )
    gloss_lines.append("")

    header_lines: list[str] = [
        f"# {title}",
        "",
        f"> **Topic ID:** `{tid}` | **Subtopics:** {len(subtopics)} | **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`",
        f"> **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`{fl_sha256}`)",
        "",
        "## 1. Every Production AI Failure Hits One of Six Real Limits",
        "",
        "### What You Need to Know First",
        "",
        topic_primer,
        "",
        f"This whitepaper explains **{title}** across **{len(subtopics)} pinned frontier subtopics** in direct everyday language.",
        "Each subtopic names the real problem, why simple fixes fail, what changes, which hard limit binds, and the disproof test.",
        f"Across this topic, the binding limits are: {limit_summary}.",
        f"Current maturity mix: {maturity_summary}.",
        "",
        *gloss_lines,
        *body_lines,
    ]

    return "\n".join(header_lines)


def build_whitepapers_index(
    fl: dict[str, Any],
    cc: dict[str, Any],
    hashes: dict[str, str],
) -> str:
    topics = fl["topics"]
    fl_summary = fl["summary"]
    cc_summary = cc["summary"]

    lines: list[str] = [
        "# Frontier Topic Whitepapers",
        "",
        "> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`",
        f"> **Coverage:** 1 Executive Big-Picture Whitepaper + {fl_summary['total_topics']} Frontier Topic Whitepapers ({fl_summary['total_subtopics']} subtopics, {cc_summary['total_repos']} repos, {cc_summary['total_packets']} Why-Ladder briefs, {cc_summary['total_labs']} Zero-GPU labs).",
        f"> **Source Pin (`frontier-landscape.json`):** `{hashes['frontier-landscape.json']}`",
        "",
        "## Start Here: The Big Picture",
        "",
        f"- [00-big-picture-frontier-ai-whitepaper.md](./00-big-picture-frontier-ai-whitepaper.md) — Direct plain-language map of all {cc_summary['total_repos']} repositories, {cc_summary['total_packets']} Why-Ladder MML briefs, {cc_summary['total_labs']} Zero-GPU labs, {fl_summary['total_topics']} topics, {fl_summary['total_subtopics']} subtopics, 6 fundamental limits, and 3-Lens Gap Diagnosis (`claims_allowed: false`).",
        "",
        "## Topic Deep-Dive Whitepapers",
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
            "## Companion Slide Decks",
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


# Plain words for the five platform plans on the keynote deck. Same facts as NORTH_STAR_PLAIN_REWRITES,
# which the whitepapers keep; these say what each plan does without figures of speech.
NORTH_STAR_DECK_WORDS: dict[str, tuple[str, str]] = {
    "atlas-os": (
        "AtlasOS: research records tied to their sources",
        "It records the exact file fingerprint (SHA-256) of every paper, course proof and failure report it uses. It holds every claim back until a person checks what it means. This stops unchecked summaries and score tricks from steering real decisions.",
    ),
    "fabric-os": (
        "FabricOS: fast model serving and safe shared records",
        "It reads a whole prompt in one step and writes the answer one word-piece at a time, on separate machines. It reuses work saved from prompts that start the same way. It stores model numbers in smaller formats. It logs each outside tool action once, in a record that a majority of machines agree on. This cuts time spent waiting on memory and stops retries from running an action twice.",
    ),
    "agent-os": (
        "AgentOS: locked tools and checked code changes",
        "It runs automated coding and operations tools under strict permission locks and clear file-ownership rules. Each change runs in an isolated test copy that can be replayed, and must pass automatic tests. Engineers then review test results instead of reading large unchecked code changes.",
    ),
    "world-action-os": (
        "World-Action OS: safe robot control and 3D world simulators",
        "It plans robot actions 4 steps ahead and uses joints that give way above a set force. It keeps a fixed 3D point map of the scene and plans shorter steps when its predictions grow unsure. Robots then jam less on contact, and driving simulators drift off course less.",
    ),
    "autonomous-science-os": (
        "Autonomous Science OS: physics-guided discovery and lab testing",
        "It builds rotation rules and energy-conservation checks into scientific models. It logs every failed lab run next to every success. A limited budget of physical tests then spends fewer runs on impossible candidates.",
    ),
}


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

    # A real worked example: the first subtopic of the first topic, in its plain words when they exist.
    sample_topic = fl["topics"][0]
    sample_sub = sample_topic["subtopics"][0]
    sample_lim = sample_sub["fundamental_limit"]
    sample_lim_label = LIMIT_PLAIN_LABELS.get(sample_lim, (sample_lim, ""))[0]
    sample_plain = (_topic_plain(sample_topic["id"]).get("subtopics") or {}).get(sample_sub["slug"])
    sample_words = _subtopic_words(sample_sub, sample_plain)
    north_stars = vm["north_stars"]
    mc = fl_summary["maturity_counts"]

    slides: list[str] = []

    # Slide 1: what this deck is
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
                "# Where Modern AI Works — and Where It Breaks",
                "## Six physical and human limits shaping AI, chips, robots, and science",
                "",
                "This talk explains where today's AI meets hard limits, and how to tell a real advance from a claim. It is for anyone new to the field. You will learn six fundamental limits, and the test that could prove each method wrong.",
                "",
                f"- **Course and research repositories:** {cc_summary['total_repos']} (Measured). **Plain-words study briefs:** {cc_summary['total_packets']} (Measured). Briefs that pass the plain-words check: {cc_summary['zero_cliche_packets']} of {cc_summary['total_packets']} (Measured).",
                f"- **Small checks that run on an ordinary computer:** {cc_summary['total_labs']} (Measured). **Frontier topics:** {fl_summary['total_topics']} (Measured). **Subtopics:** {fl_summary['total_subtopics']} (Measured).",
                "- **Review status:** `claims_allowed: false`. Every draft is tied to its source files by a fingerprint. No claim counts until a person finishes the Meaning Review.",
                "",
                "<!-- Speaker Notes: This deck explains frontier AI from the start, in everyday words, with no assumed background. Every count comes from data files whose SHA-256 fingerprints are recorded. Every draft stays at claims_allowed: false until a person checks what it means. -->",
            ]
        )
    )

    # Slide 2: the five facts a reader needs first
    slides.append(
        "\n".join(
            [
                "# Before You Start: Essential Terms",
                "",
                "You need no computer science or AI background. Five facts cover the base:",
                "",
                "- **What an AI program is:** a program that stores billions of fixed numbers, called weights. When you type a question, it multiplies your input by those numbers. The result picks the next word, image dot or robot move.",
                "- **Why computers can still be slow:** inside a chip, the stored numbers sit in memory. They travel over wires to the part that does the arithmetic. Moving billions of numbers over wires takes much longer than multiplying them.",
                "- **Training and running are different:** training adjusts the numbers by checking mistakes on past examples. Running uses the finished numbers to answer new inputs.",
                "- **A check is not a guess:** some tasks have an exact pass-fail test, such as whether code runs or a sum is right. Other tasks only have a loose score. A program can raise a loose score without reaching the real goal.",
                "- **What a disproof test is:** a clear experiment that shows an explanation is wrong if the result goes the other way.",
                "",
                "<!-- Speaker Notes: Put everyone on the same footing in a minute. Say what an AI program is, why moving numbers over wires slows chips, how training differs from running, why a pass-fail check differs from a loose score, and what a disproof test is. -->",
            ]
        )
    )

    # Slide 3: the map in counts
    slides.append(
        "\n".join(
            [
                "# Every Production AI Failure Hits One of Six Real Walls",
                "",
                "| Layer | Count | What it gives you |",
                "| --- | ---: | --- |",
                f"| Course repositories | {cc_summary['total_repos']} repos, {cc_summary['repos_with_packets']} with briefs (Measured) | University maths proofs, physics, control, computer systems and game theory |",
                f"| Plain-words study briefs | {cc_summary['total_packets']} briefs (Measured) | Five cause-and-effect steps per brief, in plain words |",
                f"| Small laptop checks | {cc_summary['total_labs']} labs (Measured) | Short scripts that test each method directly |",
                f"| Frontier topics | {fl_summary['total_topics']} topics, {fl_summary['total_subtopics']} subtopics (Measured) | Three groups' evidence compared, plus a disproof test for each |",
                f"| Platform plans | {vm['north_star_count']} plans, {vm['total_papers']} papers (Measured) | System designs, from tracked evidence to safe physical control |",
                "",
                "**The rule each slide follows:** state the exact change, the cause-and-effect step, the limit it meets and the test that could prove it wrong.",
                "",
                f"<!-- Speaker Notes: This is the whole map. Instead of following single news stories, each frontier subtopic is tied back to university course material. The map holds {_subtopics_phrase(fl_summary)}, {cc_summary['total_repos']} course repositories, {cc_summary['total_packets']} study briefs and {cc_summary['total_labs']} laptop labs (Measured). -->",
            ]
        )
    )

    # Slide 4: the six fundamental limits
    limit_rows = []
    for lim in LIMIT_ORDER:
        label, meaning = LIMIT_PLAIN_LABELS[lim]
        limit_rows.append(
            f"| {label} (`{lim}`) | {meaning} | {fl_limits.get(lim, 0)} | {cc_limits.get(lim, 0)} |"
        )
    slides.append(
        "\n".join(
            [
                "# Six Hard Limits Separate Demos From Production",
                "",
                "Each frontier problem in this atlas comes down to one of six hard limits. The counts are Measured: taken from the source files.",
                "",
                "| Limit | What it means | Frontier subtopics | Course study briefs |",
                "| --- | --- | ---: | ---: |",
                *limit_rows,
                "",
                "- **Most common among frontier subtopics:** `information` (18), `boundary_constraint` (18) and `waiting_or_movement` (18) (Measured when written).",
                "- **Most common among course briefs:** `information` (145), `boundary_constraint` (130) and `waiting_or_movement` (96) (Measured when written).",
                "",
                "<!-- Speaker Notes: When an AI program stalls, do not stop at a vague label. Trace the cause down to one of these six limits. The frontier subtopics and the university course briefs show a similar spread across the six limits. -->",
            ]
        )
    )

    # Slide 5: three groups' evidence, kept apart
    slides.append(
        "\n".join(
            [
                "# Separating University Math, Lab Demos, and Production Reality",
                "",
                "Each subtopic keeps three kinds of evidence separate, so sales claims never mix with engineering facts:",
                "",
                "1. **Universities:** which maths proof or negative result sets the hard limit?",
                "2. **Research labs:** which training method, chip layout or automatic pass-fail check moves the work forward?",
                "3. **Companies:** where does it break on speed, cost, piled-up errors or missing checks?",
                "4. **The gap:** the exact mismatch between a clean lab result and the hard limit.",
                "",
                "**How far the subtopics have come (Measured):**",
                "",
                f"- `deploying`, in real company use: {mc.get('deploying', 0)}",
                f"- `inflecting`, moving from lab tests into early use: {mc.get('inflecting', 0)}",
                f"- `emerging`, active research: {mc.get('emerging', 0)}",
                f"- `bottlenecked`, stopped by a hard limit: {mc.get('bottlenecked', 0)}",
                f"- `maturing`, well understood: {mc.get('maturing', 0)}",
                "",
                "<!-- Speaker Notes: Keeping these three kinds of evidence apart keeps sales claims out of decisions. University research gives the hard limits. Research labs show what works in clean tests. Companies show where missing checks and memory waits break real systems. -->",
            ]
        )
    )

    # Slide 6: one real example, step by step
    slides.append(
        "\n".join(
            [
                "# Five Whys: Tracing One Failure to Its Root Limit",
                f"## {clean_text(sample_sub['title'])} (`{sample_sub['anchor_repo']}`)",
                "",
                f"1. **Why it matters:** {sample_words['problem']}",
                f"2. **When the answer changes:** {sample_words['flip']}",
                "3. **What changes:** the program stops training on loose human ratings of style. It writes several answers to each question and checks each final answer with an exact pass-fail rule.",
                "4. **How the change works:** comparing several attempts shows which steps beat the group's average, with no second scorer needed. A limit on how far each update may move stops the program from losing normal language.",
                f"5. **The limit underneath ({sample_lim_label}, `{sample_lim}`):** exact pass-fail rules leave less room to game the score on tasks that can be checked. Any gap in the checker opens the same problem again.",
                "6. **How to prove it wrong:** practice scores keep rising during training while scores on a fresh, stricter test set stay flat or fall. That shows the program is gaming quirks of the checker.",
                "",
                f"*Source fingerprint:* `{sample_sub['source_sha256'][:16]}` | `claims_allowed: false`",
                "",
                "<!-- Speaker Notes: Walk through this real example from frontier-landscape.json. The program writes several step-by-step drafts per question and runs a strict pass-fail test on each. It keeps the habits of drafts that beat the group average. A fresh, stricter test set then checks that it is not gaming the checker. -->",
            ]
        )
    )

    # Slide 7: the five platform plans
    ns_bullets = []
    for ns in north_stars:
        name, words = NORTH_STAR_DECK_WORDS.get(ns["id"], (get_plain_north_star(ns)[0], get_plain_north_star(ns)[2]))
        limits_str = ", ".join(f"`{lim}`" for lim in ns.get("binding_limits", []))
        ns_bullets.append(f"- **{name}** (limits: {limits_str}). {words}")

    slides.append(
        "\n".join(
            [
                "# Five System Architectures Built Around Hard Limits",
                "",
                "The project groups its work into five planned systems. The repo calls them North Stars.",
                "",
                *ns_bullets,
                "",
                "<!-- Speaker Notes: These five plans sort the frontier topics into clear engineering jobs. AtlasOS ties evidence to sources and holds back unchecked claims. FabricOS cuts memory waits and repeated actions. AgentOS locks tools and checks code changes. World-Action OS keeps robots safe on contact. Autonomous Science OS logs failed lab runs to guide discovery. -->",
            ]
        )
    )

    # Slide 8: how the drafts are checked
    slides.append(
        "\n".join(
            [
                "# Repeatable Laptop Checks and Human Review",
                "",
                "How every draft is checked before a person reviews it.",
                "",
                "- **File fingerprints (SHA-256):** every write-up, deck and brief records the exact fingerprint of each source file before it summarises a line. A fingerprint changes if the file changes.",
                f"- **Laptop checks ({cc_summary['total_labs']} labs, Measured):** short scripts test each core idea on an ordinary computer, with no large server farm.",
                f"- **Plain-words check:** {cc_summary['zero_cliche_packets']} of {cc_summary['total_packets']} course briefs pass it (Measured), and so do all conference files. It rejects cliches, comparisons and vague phrases.",
                "- **Human Meaning Review (`claims_allowed: false`):** scripts build drafts and check their structure. Only a person's Meaning Review (`Accept / Revise / Reject`) approves a claim.",
                "",
                "<!-- Speaker Notes: Automation builds structured drafts and runs checks that give the same result each time. claims_allowed stays false until a person checks the meaning and the limits of the evidence. -->",
            ]
        )
    )

    # Slide 9: what this deck does not show
    slides.append(
        "\n".join(
            [
                "# What This Deck Does Not Show",
                "",
                f"- **No approved claims yet (`claims_allowed: false`):** all {fl_summary['total_subtopics']} frontier subtopics (Measured) and {cc_summary['total_packets']} course study briefs (Measured) are still drafts (`draft_awaiting_meaning_review`).",
                "- **No new benchmarks or live measurements:** every count is read from the source files listed below.",
                "- **No method that works everywhere:** each subtopic names the condition where its answer changes, and a test where the method fails.",
                "- **Source file fingerprints (SHA-256):**",
                f"  - `frontier-landscape.json`: starts `{hashes['frontier-landscape.json'][:24]}`",
                f"  - `course-constellation.json`: starts `{hashes['course-constellation.json'][:24]}`",
                f"  - `vision-map.json`: starts `{hashes['vision-map.json'][:24]}`",
                "",
                "<!-- Speaker Notes: Say clearly what the evidence does not prove. This stops anyone treating these research drafts as signed production guarantees. -->",
            ]
        )
    )

    # Slide 10: the next step for a presenter
    slides.append(
        "\n".join(
            [
                "# Presentation Notes",
                "",
                "Your next step: check the deck, then export it.",
                "",
                "- [ ] Run `python3 scripts/build_conference_kit.py --verify`. It must finish with no errors.",
                "- [ ] Run `pytest -q --noconftest platform/backend/tests/test_conference_kit.py`. Every test must pass.",
                "- [ ] Export a PDF or PowerPoint file with the Marp command-line tool:",
                "  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pdf`",
                "  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pptx`",
                "- [ ] Or present it with Reveal.js. It reads the `---` slide breaks and the `<!-- Speaker Notes -->` lines.",
                "- [ ] Keep `claims_allowed: false` visible on the first and the limits slides until the Meaning Review is done.",
                "",
                "<!-- Speaker Notes: Before you present or hand out copies, run the build and its checks, export with Marp or Reveal, and make sure the claims_allowed: false note stays visible. -->",
            ]
        )
    )

    return "\n\n---\n\n".join(slides) + "\n"


MATURITY_PLAIN: dict[str, str] = {
    "deploying": "in use in real company systems",
    "inflecting": "moving from lab tests into early real use",
    "emerging": "an active research area with open failures",
    "bottlenecked": "stopped by a hard physical, data or checking limit",
    "maturing": "well understood, with clear engineering trade-offs",
}

# Plain names for the subtopic slide's rows, so a reader outside the field can follow them.
SUBTOPIC_ROW_LABELS: tuple[tuple[str, str], ...] = (
    ("what_it_is", "What this is"),
    ("problem", "Why It Is a Problem"),
    ("flip", "When This Answer Flips"),
    ("change", "What teams change"),
    ("mechanism", "Why the Mechanism Works"),
)


def _topic_plain(tid: str) -> dict[str, Any]:
    """The plain-words file for one topic deck (scripts/deck_words/topics/<tid>.json), or an empty dict."""
    from deck_plain import load

    return load(f"topics/{tid}.json") or {}


def _subtopic_words(sub: dict[str, Any], plain: dict[str, Any] | None) -> dict[str, str]:
    """The words for one subtopic slide: the plain-words version when it exists, else the record's own text."""
    lenses = sub["three_lenses"]
    if plain:
        from deck_plain import require_clean, require_no_new_numbers

        where = f"topic subtopic {sub['slug']}"
        require_no_new_numbers(where, plain, sub, allowed=[str(i) for i in range(11)])
        require_clean(where, plain)
        return {k: str(plain.get(k, "")).strip() for k in (
            "what_it_is", "problem", "flip", "change", "mechanism", "limit",
            "academia", "lab", "industry", "gap", "disproof", "notes",
        )}
    sp = shorten_prose_sentences
    return {
        "what_it_is": "",
        "problem": sp(clean_text(sub["research_problem"]), max_words=30, first_sentence_prefix_words=5),
        "flip": sp(clean_text(sub["answer_changing_condition"]), max_words=30, first_sentence_prefix_words=4),
        "change": sp(clean_text(sub["solution_approach"]), max_words=30, first_sentence_prefix_words=3),
        "mechanism": sp(clean_text(sub["mechanism"]), max_words=30, first_sentence_prefix_words=4),
        "limit": sp(clean_text(sub["why_matters"]), max_words=30, first_sentence_prefix_words=8),
        "academia": sp(clean_text(lenses["academia_signal"]), max_words=30, first_sentence_prefix_words=2),
        "lab": sp(clean_text(lenses["industrial_lab_signal"]), max_words=30, first_sentence_prefix_words=3),
        "industry": sp(clean_text(lenses["industry_signal"]), max_words=30, first_sentence_prefix_words=2),
        "gap": sp(clean_text(lenses["gap_diagnosis"]), max_words=30, first_sentence_prefix_words=3),
        "disproof": sp(clean_text(sub["disproof_test"]), max_words=30, first_sentence_prefix_words=2),
        "notes": clean_text(sub["plain_answer"]),
    }


def build_topic_deck(
    topic: dict[str, Any],
    fl_sha256: str,
) -> str:
    tid = topic["id"]
    title = clean_text(topic["title"])
    subtopics = topic["subtopics"]
    plain = _topic_plain(tid)
    if plain.get("primer"):
        from deck_plain import require_clean, require_no_new_numbers

        require_no_new_numbers(f"topic primer {tid}", plain["primer"], [TOPIC_ZERO_BACKGROUND_PRIMERS[tid], topic])
        require_clean(f"topic primer {tid}", plain["primer"])
        topic_primer = plain["primer"].strip()
    else:
        topic_primer = shorten_prose_sentences(TOPIC_ZERO_BACKGROUND_PRIMERS[tid], max_words=30)
    opening = (plain.get("opening") or "").strip()
    if opening:
        from deck_plain import require_clean, require_no_new_numbers

        require_no_new_numbers(f"topic opening {tid}", opening, [TOPIC_ZERO_BACKGROUND_PRIMERS[tid], topic], allowed=[str(len(subtopics))])
        require_clean(f"topic opening {tid}", opening)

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
        f"{LIMIT_PLAIN_LABELS[k][0]} (`{k}`): {limit_counts[k]}" for k in ordered_limits
    )
    maturity_summary = ", ".join(
        f"`{k}` ({MATURITY_PLAIN.get(k, k)}): {v}" for k, v in sorted(maturity_counts.items())
    )
    top_limit_key = ordered_limits[0] if ordered_limits else "information"
    top_limit_label, top_limit_desc = LIMIT_PLAIN_LABELS.get(
        top_limit_key, (top_limit_key, "")
    )
    n_sub = len(subtopics)
    sub_word = "subtopic" if n_sub == 1 else "subtopics"

    slides: list[str] = []

    # Slide 1: what this deck is, who it is for, and what it holds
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
                "## What works today, where it breaks, and the hard limit underneath",
                "",
                *([opening, ""] if opening else []),
                f"- **Subtopics in this deck:** {n_sub} (Measured: counted in the source file).",
                "- **The fundamental limit under each subtopic (Measured):**",
                *[f"  - {LIMIT_PLAIN_LABELS[k][0]} (`{k}`): {limit_counts[k]}" for k in ordered_limits],
                "- **How far each subtopic has come (Measured):**",
                *[f"  - `{k}`, {MATURITY_PLAIN.get(k, k)}: {v}" for k, v in sorted(maturity_counts.items())],
                "- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).",
                f"- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `{fl_sha256[:16]}`.",
                "",
                f"<!-- Speaker Notes: This deck covers {title}. It holds {n_sub} {sub_word} (Measured). They draw on {len(unique_repos)} course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->",
            ]
        )
    )

    # Slide 2: the topic primer, the subtopic list, and the drawing plan for this topic
    subtopic_preview_rows = [
        f"| {idx} | {clean_text(sub['title'])} | `{sub['maturity']}` | {LIMIT_PLAIN_LABELS.get(sub['fundamental_limit'], (sub['fundamental_limit'], ''))[0]} (`{sub['fundamental_limit']}`) |"
        for idx, sub in enumerate(subtopics, start=1)
    ]
    anchor_repo_str = ", ".join(f"`{r}`" for r in unique_repos)
    slides.append(
        "\n".join(
            [
                f"# {title}: The Core Problem and What Works Today",
                "",
                "### What You Need to Know First",
                "",
                topic_primer,
                "",
                f"**The most common limit here is the {top_limit_label}.** {top_limit_desc}",
                "",
                "| # | Subtopic | How far it has come | Fundamental limit |",
                "| ---: | --- | --- | --- |",
                *subtopic_preview_rows,
                "",
                "### System Architecture Diagram",
                "",
                "This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.",
                "",
                f"- **Bottom layer, the course material:** the course repositories ({anchor_repo_str}). They hold the formal limits and the small checks that run on an ordinary computer.",
                f"- **Middle layer, the methods:** one track for each of the {n_sub} {sub_word}. Each track shows what teams change and when that change stops helping.",
                f"- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.",
                "- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).",
                "",
                f"<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->",
            ]
        )
    )

    # Build the subtopic slides first, so slide 3 defines the exact technical terms they use.
    subtopic_slides: list[str] = []
    plain_subs = plain.get("subtopics") or {}
    for idx, sub in enumerate(subtopics, start=1):
        stitle = clean_text(sub["title"])
        mat = sub["maturity"]
        lim = sub["fundamental_limit"]
        lim_label, _ = LIMIT_PLAIN_LABELS.get(lim, (lim, ""))
        repo = sub["anchor_repo"]
        anchor_path_clean = clean_text(sub["anchor_path"])
        sha = sub["source_sha256"]
        w = _subtopic_words(sub, plain_subs.get(sub["slug"]))
        rows = [f"- **{label}:** {w[key]}" for key, label in SUBTOPIC_ROW_LABELS if w[key]]
        notes = w["notes"] or ""

        subtopic_slides.append(
            "\n".join(
                [
                    f"# {stitle}",
                    f"**How far it has come:** `{mat}` ({MATURITY_PLAIN.get(mat, mat)}) | **Fundamental limit:** {lim_label} (`{lim}`) | **Course source:** `{repo}` | `claims_allowed: false`",
                    "",
                    *rows,
                    f"- **The limit underneath ({lim_label}):** {w['limit']}",
                    "- **Academia vs. Lab vs. Industry Gap:** what three groups report.",
                    f"  - *Universities:* {w['academia']}",
                    f"  - *Research labs:* {w['lab']}",
                    f"  - *Companies:* {w['industry']}",
                    f"  - *The gap between them:* {w['gap']}",
                    f"- **Disproof Test:** how to prove it wrong. {w['disproof']}",
                    f"- **Source file and its SHA-256 fingerprint:** `{sha}` (`{repo}` -> `{anchor_path_clean}`)",
                    "",
                    f"<!-- Speaker Notes: {stitle}. {notes} Name the {lim_label} ({lim}) and read the test that could prove it wrong before the next slide. Source fingerprint: {sha[:16]} (claims_allowed: false). -->",
                ]
            )
        )

    # Slide 3: the technical words this deck uses, defined first
    scan_blob = "\n".join([*slides, *subtopic_slides])
    term_rows = find_terms_in_text(scan_blob)
    if term_rows:
        extra_blob = scan_blob + "\n" + "\n".join(defn for _, defn in term_rows)
        term_rows = find_terms_in_text(extra_blob)

    gloss_rows = (
        [f"| {label} | {defn} |" for label, defn in term_rows]
        if term_rows
        else [
            "| `disproof test` | A concrete experiment or condition that proves an explanation wrong if it fails. |"
        ]
    )
    slides.append(
        "\n".join(
            [
                "# Key Terms Used Here",
                f"## The technical words this deck uses, in plain English ({len(gloss_rows)} terms)",
                "",
                "| Word or term | What it means |",
                "| --- | --- |",
                *gloss_rows,
                "",
                f"<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->",
            ]
        )
    )

    slides.extend(subtopic_slides)

    # Final slide: what this deck does not show, and where to check it
    anchor_bullets = [
        f"  - `{sub['anchor_repo']}` -> `{clean_text(sub['anchor_path'])}` (fingerprint starts `{sub['source_sha256'][:16]}`)"
        for sub in subtopics
    ]
    slides.append(
        "\n".join(
            [
                "# What This Deck Does Not Show",
                "",
                f"- **No approved claims (`claims_allowed: false`):** all {n_sub} {sub_word} in `{tid}` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.",
                f"- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `{fl_sha256[:24]}`.",
                "- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.",
                "- **Where to check each subtopic at its source:**",
                *anchor_bullets,
                f"- **The longer write-up of this topic:** `docs/whitepapers/{tid}.md`",
                "",
                "**Next step:** pick one subtopic and run its disproof test on your own data.",
                "",
                f"<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->",
            ]
        )
    )

    return "\n\n---\n\n".join(slides) + "\n"


def build_decks_index(fl: dict[str, Any], hashes: dict[str, str]) -> str:
    topics = fl["topics"]
    fl_summary = fl["summary"]

    lines = [
        "# Where Modern AI Works — and Where It Breaks: Topic Slide Decks",
        "",
        f"This folder holds one keynote deck and {fl_summary['total_topics']} topic decks (Measured). Each topic deck gives one slide to each subtopic, {fl_summary['total_subtopics']} subtopics in all (Measured). The decks are written for the Marp slide tool, and each one ends with what it does not show.",
        "",
        "> **Review status:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`. No claim here is approved until a person finishes the Meaning Review.",
        f"> **Source file (`frontier-landscape.json`) fingerprint:** `{hashes['frontier-landscape.json']}`",
        "",
        "## Start Here: Keynote",
        "",
        "- [00-big-picture-keynote-deck.md](./00-big-picture-keynote-deck.md): the opening talk in 10 slides (Measured). It starts with five facts a reader needs first, and every slide has speaker notes (`claims_allowed: false`).",
        "",
        f"## {fl_summary['total_topics']} Topic Decks",
        "",
        "| # | Topic | Subtopics | Slides | Fundamental limits | Deck file |",
        "| ---: | --- | ---: | ---: | --- | --- |",
    ]

    for idx, topic in enumerate(topics, start=1):
        tid = topic["id"]
        title = clean_text(topic["title"])
        sub_count = topic["subtopic_count"]
        slide_count = 4 + sub_count
        limits_str = ", ".join(f"`{lim}`" for lim in topic.get("limits", []))
        lines.append(
            f"| {idx} | {title} | {sub_count} | {slide_count} | {limits_str} | [{tid}-deck.md](./{tid}-deck.md) |"
        )

    lines.extend(
        [
            "",
            "All counts in this table are Measured: taken from the source file.",
            "",
            "## Companion Whitepapers",
            "",
            "- [The big-picture write-up](../whitepapers/00-big-picture-frontier-ai-whitepaper.md)",
            "- [The list of all 21 write-ups](../whitepapers/INDEX.md)",
            "",
            "## Verification",
            "",
            "```bash",
            "python3 scripts/build_conference_kit.py --decks-only --verify",
            "```",
            "",
            "## What This Index Does Not Show",
            "",
            "- These decks are drafts built by a script from source files with recorded fingerprints (`claims_allowed: false`). They are not claims a person has signed off.",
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

    written.extend(generate_decks(fl, cc, vm, hashes))
    return written


def generate_decks(fl: dict[str, Any], cc: dict[str, Any], vm: dict[str, Any], hashes: dict[str, str]) -> list[pathlib.Path]:
    """Write the 21 slide decks and their index under docs/decks, then the site pages that show them."""
    DECKS_DIR.mkdir(parents=True, exist_ok=True)
    written: list[pathlib.Path] = []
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

    from deck_pages import build_all_deck_pages

    build_all_deck_pages()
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
        if path.name != "INDEX.md":
            unexplained = find_unexplained_terms(text)
            if unexplained:
                errors.append(
                    f"Unexplained technical terms in {path.relative_to(REPO_ROOT)}: {unexplained}"
                )
            avg_w, max_w, worst_s = measure_prose_readability(text)
            if avg_w > 24.0:
                errors.append(
                    f"Average prose sentence length {avg_w:.1f}w > 24.0w in {path.relative_to(REPO_ROOT)}"
                )
            if max_w > 35:
                errors.append(
                    f"Max prose sentence length {max_w}w > 35w in {path.relative_to(REPO_ROOT)}: {worst_s[:100]}"
                )

    # Verify all topics and subtopics + SHA-256 pins are represented in whitepapers and topic decks
    decks_index_path = DECKS_DIR / "INDEX.md"
    decks_index_text = (
        decks_index_path.read_text(encoding="utf-8") if decks_index_path.exists() else ""
    )
    if "./00-big-picture-keynote-deck.md" not in decks_index_text:
        errors.append("docs/decks/INDEX.md missing link to ./00-big-picture-keynote-deck.md")

    # Verify big-picture whitepaper has Zero-Background Primer
    big_wp_path = WHITEPAPERS_DIR / "00-big-picture-frontier-ai-whitepaper.md"
    if big_wp_path.exists():
        big_wp_text = big_wp_path.read_text(encoding="utf-8")
        if "## Before You Start: Essential Terms" not in big_wp_text:
            errors.append(
                "Missing '## Before You Start: Essential Terms' in docs/whitepapers/00-big-picture-frontier-ai-whitepaper.md"
            )

    for topic in topics:
        tid = topic["id"]
        wp_path = WHITEPAPERS_DIR / f"{tid}.md"
        if wp_path.exists():
            text = wp_path.read_text(encoding="utf-8")
            if "### What You Need to Know First" not in text:
                errors.append(
                    f"Missing Plain-English Topic Primer in {wp_path.relative_to(REPO_ROOT)}"
                )
            if "### Key Terms Used in This Guide" not in text:
                errors.append(
                    f"Missing Plain-English Words Defined Before You Read in {wp_path.relative_to(REPO_ROOT)}"
                )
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
                expected_slides = 4 + len(topic["subtopics"])
                if len(slides) != expected_slides:
                    errors.append(
                        f"{tdeck_path.relative_to(REPO_ROOT)} has {len(slides)} slides, expected {expected_slides}"
                    )
                for sidx, slide in enumerate(slides, start=1):
                    if "<!-- Speaker Notes:" not in slide:
                        errors.append(
                            f"{tdeck_path.relative_to(REPO_ROOT)} slide {sidx} missing '<!-- Speaker Notes:'"
                        )
                if len(slides) >= 2 and "### What You Need to Know First" not in slides[1]:
                    errors.append(
                        f"Missing Plain-English Topic Primer on Slide 2 of {tdeck_path.relative_to(REPO_ROOT)}"
                    )
                if len(slides) >= 3 and "# Key Terms Used Here" not in slides[2]:
                    errors.append(
                        f"Missing '# Key Terms Used Here' on Slide 3 of {tdeck_path.relative_to(REPO_ROOT)}"
                    )
            if "System Architecture Diagram" not in tdeck_text:
                errors.append(
                    f"Missing System Architecture Diagram spec in {tdeck_path.relative_to(REPO_ROOT)}"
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

    # Verify keynote deck has Marp/Reveal separators, Zero-Background Primer on Slide 2, and speaker notes
    deck_path = DECKS_DIR / "00-big-picture-keynote-deck.md"
    if deck_path.exists():
        deck_text = deck_path.read_text(encoding="utf-8")
        if "<!-- Speaker Notes:" not in deck_text:
            errors.append("Keynote deck is missing '<!-- Speaker Notes:' blocks")
        if deck_text.count("\n---\n") < 9:
            errors.append("Keynote deck has fewer than expected slide separators")
        if "# Before You Start: Essential Terms" not in deck_text:
            errors.append("Keynote deck is missing '# Before You Start: Essential Terms'")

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
    parser.add_argument(
        "--decks-only",
        action="store_true",
        help="Rebuild only the slide decks in docs/decks (and the site pages that show them).",
    )
    args = parser.parse_args()

    if args.decks_only and not args.verify_only:
        written = generate_decks(*load_sources())
        print(f"Generated {len(written)} conference deck files.")
    elif not args.verify_only:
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
            f"Verification PASSED: {md_count} markdown files verified, 0 banned cliches, 0 analogies, 0 vague phrases, 0 unexplained terms, avg<=24w, max<=35w, claims_allowed: false preserved."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
