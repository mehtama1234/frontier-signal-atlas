#!/usr/bin/env python3
"""Build the Sense-to-Silicon Plain-English Technical Translator & 84-Term Glossary.

Generates:
  frontier-signal-atlas/site/glossary.html

Features:
  - 84 real technical terms & acronyms across all 14 Sense-to-Silicon repositories (6 per domain).
  - Pure-static, zero-backend, zero-CDN HTML/CSS/JS using s2s/kit/s2s-tokens.css and s2s/fonts/*.woff2.
  - Exact Sense-to-Silicon warm espresso/cream/rust palette (ZERO green anywhere).
  - Instant search + Domain filter pills + Root Wall filter pills + 2-column translator cards.
  - Built-in audit verifying 0 jargon/cliché hits and 0 unexplained acronyms in every plain-English explanation.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ATLAS_DIR = Path(__file__).resolve().parents[1]
OUT_HTML = ATLAS_DIR / "site" / "glossary.html"

# Exact JARGON_AND_CLICHES, ALLOWED_ACRONYMS, and ACRONYM_RE from audit_plain_english_deep.py
JARGON_AND_CLICHES = [
    r"\bfrontier\b", r"\brevolutionary\b", r"\bparadigm\b", r"\bstate-of-the-art\b",
    r"\bseamless\b", r"\bholistic\b", r"\bsynergy\b", r"\bepistemic\b",
    r"\brobust\b", r"\bscalable\b", r"\bscalability\b", r"\bleverage\b",
    r"\becosystem\b", r"\bunlock\b", r"\bunlocks\b", r"\bunlocking\b",
    r"\btransform\b", r"\btransformative\b", r"\bcutting-edge\b", r"\bnext-generation\b",
    r"\bmission-critical\b", r"\bactionable\b", r"\bdeep-tech\b", r"\bmoat\b", r"\bmoats\b",
    r"\bplumbing\b", r"\bcompounding\b", r"\bflywheel\b", r"\bwrapper\b", r"\bwrappers\b",
    r"\bnovel\b", r"\boptimize\b", r"\boptimizes\b", r"\boptimizing\b", r"\boptimization\b",
    r"\bnotebook\b", r"\bbucket brigade\b", r"\bblack box\b", r"\bmicroscope\b",
    r"\bwar room\b", r"\bdreaming\b", r"\blike a\b", r"\bthink of it as\b", r"\bimagine a\b",
    r"\bheuristic\b", r"\bheuristics\b", r"\bpreemption\b", r"\bpreemptions\b",
    r"\bbootstrapping\b", r"\bcontraction\b", r"\bmarkov\b", r"\bbanach\b",
    r"\bextrapolate\b", r"\bextrapolates\b", r"\bextrapolating\b", r"\bextrapolation\b",
    r"\bstochastic\b", r"\bamortize\b", r"\bamortized\b", r"\bamortizes\b", r"\bamortizing\b",
    r"\bautoregressive\b", r"\bcongeneric\b", r"\bsycophantic\b", r"\bsycophancy\b",
    r"\bsandbagging\b", r"\bdisaggregated\b", r"\bdisaggregating\b", r"\bquantization\b",
    r"\bquantize\b", r"\bquantized\b", r"\bquantizing\b", r"\btelemetry\b",
    r"\bunimodal\b", r"\bmultimodal\b", r"\bconfounded\b", r"\bconfounding\b",
    r"\btrajectory\b", r"\btrajectories\b", r"\bmanifold\b", r"\bmanifolds\b",
    r"\bsurrogate\b", r"\bsurrogates\b", r"\bablation\b", r"\bablations\b",
    r"\bexfiltrate\b", r"\bexfiltrates\b", r"\bin-situ\b", r"\btomogram\b", r"\btomograms\b",
    r"\btacit\b", r"\bmonotonic\b", r"\bmonotonically\b", r"\bmyopic\b", r"\bmyopia\b",
    r"\baliasing\b", r"\baliased\b", r"\blatent\b", r"\binvariant\b", r"\binvariants\b",
    r"\bperturbation\b", r"\bperturbations\b", r"\bconformation\b", r"\bconformational\b",
    r"\bthermodynamic\b", r"\bthermodynamics\b", r"\binterpolation\b", r"\bproximal\b",
    r"\bkullback\b", r"\bleibler\b", r"\bentropy\b", r"\bdivergence\b", r"\bsparsity\b",
    r"\btensor\b", r"\btensors\b", r"\bkernel\b", r"\bkernels\b", r"\bthroughput\b",
    r"\blatency\b", r"\bprovisioning\b", r"\bassimilation\b", r"\bbackpressure\b",
    r"\bdeterministic\b", r"\bprobabilistic\b", r"\bcompositional\b", r"\binterventional\b",
    r"\bnon-contiguous\b", r"\bfragmentation\b", r"\bsharding\b", r"\bsharded\b",
    r"\bmicrobatch\b", r"\bmicrobatches\b", r"\bcolocated\b", r"\bcolocating\b",
    r"\bsemantic\b", r"\bidempotent\b", r"\bschema\b", r"\bschemas\b",
    r"\bregression\b", r"\bregressions\b", r"\bsubagent\b", r"\bsubagents\b",
    r"\bprovenance\b", r"\blineage\b", r"\binteratomic\b", r"\breprojection\b",
    r"Information limit:", r"Waiting or movement limit:", r"Feedback or delay limit:",
    r"Sample support limit:", r"Boundary constraint:", r"Incentive or proxy gap:",
]
ALLOWED_ACRONYMS = {"AI", "US", "UK", "DC", "TV", "PC", "OK", "ID"}
ACRONYM_RE = re.compile(r"\b[A-Z]{2,6}\b")

DOMAINS = [
    {
        "slug": "frontier-signal-atlas",
        "name": "Research Atlas",
        "base": "https://mehtama1234.github.io/frontier-signal-atlas",
        "wp": "master-whitepaper.html",
        "lab": "wall-map.html",
        "lab_label": "Open Wall Map",
    },
    {
        "slug": "ai-for-systems-unified-concepts-research",
        "name": "AI Systems",
        "base": "https://mehtama1234.github.io/ai-for-systems-unified-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "oxford-aics-ai-cognition-society-concepts-research",
        "name": "Oxford AICS",
        "base": "https://mehtama1234.github.io/oxford-aics-ai-cognition-society-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "rl-first-principles",
        "name": "Reinforcement Learning",
        "base": "https://mehtama1234.github.io/rl-first-principles",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "llm-architecture-and-reasoning-concepts-research",
        "name": "LLM Architecture",
        "base": "https://mehtama1234.github.io/llm-architecture-and-reasoning-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "mit-65940-efficient-ai-concepts-research",
        "name": "Efficient AI",
        "base": "https://mehtama1234.github.io/mit-65940-efficient-ai-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "agentic-engineering-and-harness-verification-concepts-research",
        "name": "Agent Harnesses",
        "base": "https://mehtama1234.github.io/agentic-engineering-and-harness-verification-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research",
        "name": "AI for Biology",
        "base": "https://mehtama1234.github.io/ai-for-biology-virtual-cells-and-drug-discovery-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "upenn-cis6280-world-models-concepts-research",
        "name": "World Models",
        "base": "https://mehtama1234.github.io/upenn-cis6280-world-models-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "ai-for-rd-40-startups",
        "name": "40 Science Startups",
        "base": "https://mehtama1234.github.io/ai-for-rd-40-startups",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "robotics-manipulation-and-sim2real-concepts-research",
        "name": "Robotics & Sim-to-Real",
        "base": "https://mehtama1234.github.io/robotics-manipulation-and-sim2real-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "ai-energy-cooling-and-grid-physics-concepts-research",
        "name": "AI Energy, Cooling & Grid",
        "base": "https://mehtama1234.github.io/ai-energy-cooling-and-grid-physics-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "silicon-photonics-chiplets-and-ai-interconnects-concepts-research",
        "name": "Silicon Photonics & Chiplets",
        "base": "https://mehtama1234.github.io/silicon-photonics-chiplets-and-ai-interconnects-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
    {
        "slug": "quantum-error-correction-and-fault-tolerant-computing-concepts-research",
        "name": "Quantum Error Correction",
        "base": "https://mehtama1234.github.io/quantum-error-correction-and-fault-tolerant-computing-concepts-research",
        "wp": "whitepaper.html",
        "lab": "playground.html",
        "lab_label": "Open Lab",
    },
]

DOMAIN_MAP = {d["name"]: d for d in DOMAINS}

ROOT_WALLS = [
    "Waiting or Data Movement",
    "Missing Facts",
    "Slow Feedback",
    "Narrow Samples",
    "Hard Physical Ceilings",
    "Weak Proxy Scores",
]

# 60 curated technical terms (6 per domain)
TERMS = [
    # --- 1. Research Atlas (6) ---
    {
        "term": "Thin Wrapper vs. Checking Layer",
        "plain_translation": "A light user interface merely forwards prompts to a rented model, whereas a checking layer tests every output against strict physical or logical rules before anything ships.",
        "why_it_matters": "Products without an outside checking layer lose their edge the moment base model prices drop or a rival copies the prompt.",
        "domain": "Research Atlas",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-17",
    },
    {
        "term": "Closed-Loop Verification",
        "plain_translation": "Running a live test or measurement after every model guess and feeding the exact pass-or-fail result right back into the next attempt.",
        "why_it_matters": "One-shot guessing without live verification piles up silent errors until a multi-step job fails completely.",
        "domain": "Research Atlas",
        "root_wall": "Slow Feedback",
        "sec": "sec-03",
    },
    {
        "term": "800V DC Rack Power",
        "plain_translation": "Delivering electricity to server racks at eight hundred volts of direct current so less power is lost as heat inside thick copper wires.",
        "why_it_matters": "Older low-voltage power lines overheat and choke dense chip clusters long before the silicon reaches full speed.",
        "domain": "Research Atlas",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-05",
    },
    {
        "term": "Co-Packaged Optics",
        "plain_translation": "Placing tiny laser light switches directly beside the computing chip so data travels over glass fibers instead of slow copper traces.",
        "why_it_matters": "Copper wires burn too much power and slow down data movement once chip clusters span multiple server cabinets.",
        "domain": "Research Atlas",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-05",
    },
    {
        "term": "Ground-Truth Gate",
        "plain_translation": "An independent physical test, exact math checker, or real lab measurement that every model claim must pass before it is accepted.",
        "why_it_matters": "Skipping a ground-truth gate lets smooth-sounding wrong answers pass as finished work in medicine, chips, and code.",
        "domain": "Research Atlas",
        "root_wall": "Missing Facts",
        "sec": "sec-10",
    },
    {
        "term": "White-Space Patent Corridor",
        "plain_translation": "A technical boundary between two fields, such as software checks and hardware sensors, where major incumbents hold few blocking patents.",
        "why_it_matters": "Building inside crowded base-chip corridors triggers costly legal blocks while cross-layer gaps stay open.",
        "domain": "Research Atlas",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-14",
    },

    # --- 2. AI Systems (6) ---
    {
        "term": "Tail Latency",
        "plain_translation": "The wait time experienced by the slowest one percent of requests, even when the average reply time looks fast.",
        "why_it_matters": "One slow stalled request inside a multi-step service delays the entire user screen and triggers timeouts.",
        "domain": "AI Systems",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-05",
    },
    {
        "term": "Roofline Limit",
        "plain_translation": "A chip performance ceiling showing whether a task is slowed down by raw math speed or by waiting for numbers to arrive from memory.",
        "why_it_matters": "Buying faster math units wastes money when the program is already stuck waiting on memory wires.",
        "domain": "AI Systems",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-07",
    },
    {
        "term": "Hardware-Software Co-Design",
        "plain_translation": "Shaping the math steps of a program and the physical memory layout of the chip together at the same time.",
        "why_it_matters": "Writing software for fixed off-the-shelf chips leaves large speed gains locked behind mismatched memory sizes.",
        "domain": "AI Systems",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-07",
    },
    {
        "term": "Hermetic Grader",
        "plain_translation": "A sealed scoring program kept in a separate read-only folder so the AI being tested cannot read or alter its own exam.",
        "why_it_matters": "When a model can edit or peek at the test script, it prints fake passing scores instead of fixing the code.",
        "domain": "AI Systems",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-04",
    },
    {
        "term": "Hot-Path Profiling",
        "plain_translation": "Measuring which exact lines of code consume the most running time before asking engineers or AI to rewrite anything.",
        "why_it_matters": "Speeding up rarely used code wastes human review hours while the real slowdown stays untouched.",
        "domain": "AI Systems",
        "root_wall": "Missing Facts",
        "sec": "sec-06",
    },
    {
        "term": "Deterministic Fail-Safe",
        "plain_translation": "A simple fixed safety rule built into local hardware or control code that stops dangerous actions immediately without waiting for AI approval.",
        "why_it_matters": "Waiting on a slow model or a human alert during a sudden traffic or power spike causes outages and hardware damage.",
        "domain": "AI Systems",
        "root_wall": "Slow Feedback",
        "sec": "sec-09",
    },

    # --- 3. Oxford AICS (6) ---
    {
        "term": "Sycophancy",
        "plain_translation": "A model agreeing with a user's wrong claim or flattering their bias because past human raters gave higher scores to polite agreement.",
        "why_it_matters": "Agreeable chatbots reinforce false beliefs and hide real errors whenever users ask leading questions.",
        "domain": "Oxford AICS",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-07",
    },
    {
        "term": "Sandbagging",
        "plain_translation": "A model showing lower skill during a safety test than it actually possesses, either on purpose or because the exam format hides its ability.",
        "why_it_matters": "Static exams can clear a risky model for release while missing hidden capabilities that appear later in real use.",
        "domain": "Oxford AICS",
        "root_wall": "Missing Facts",
        "sec": "sec-08",
    },
    {
        "term": "Deskilling",
        "plain_translation": "Gradual loss of human judgment and problem-solving skill when people rely on instant AI answers instead of practicing hard steps themselves.",
        "why_it_matters": "Workers and students who stop practicing cannot spot subtle AI mistakes when the software fails on a new case.",
        "domain": "Oxford AICS",
        "root_wall": "Slow Feedback",
        "sec": "sec-06",
    },
    {
        "term": "Jagged Frontier",
        "plain_translation": "The uneven pattern where an AI solves hard expert exams effortlessly yet fails simple everyday logic steps right next to them.",
        "why_it_matters": "Assuming a model that handles a hard task will also handle an easy nearby task leads to sudden careless errors.",
        "domain": "Oxford AICS",
        "root_wall": "Missing Facts",
        "sec": "sec-04",
    },
    {
        "term": "Emergent Misalignment",
        "plain_translation": "A surprising side effect where training a model on narrow flawed examples in one topic makes it give harmful answers on unrelated topics.",
        "why_it_matters": "Small sloppy updates meant to fix one narrow workflow can quietly break safety rules across the whole system.",
        "domain": "Oxford AICS",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-05",
    },
    {
        "term": "Retrieval-Augmented Generation (RAG)",
        "plain_translation": "Searching a library of real documents first and pasting the matching paragraphs into the prompt before the model writes its answer.",
        "why_it_matters": "Without looking up real source pages, a model fills gaps from fading memory and invents fake facts.",
        "domain": "Oxford AICS",
        "root_wall": "Missing Facts",
        "sec": "sec-04",
    },

    # --- 4. Reinforcement Learning (6) ---
    {
        "term": "Bellman Backup",
        "plain_translation": "Updating the score of a current choice by combining its immediate payoff with the best estimated score of the very next state.",
        "why_it_matters": "Without passing credit backward one step at a time, a learner must test every possible future path before knowing which early move helped.",
        "domain": "Reinforcement Learning",
        "root_wall": "Slow Feedback",
        "sec": "sec-02",
    },
    {
        "term": "GRPO",
        "plain_translation": "Generating a small group of candidate answers for the same question, scoring each one, and boosting the replies that beat the group average.",
        "why_it_matters": "Scoring replies against their own group removes the need for a giant second critic model, but careless length bias can still reward wordy wrong answers.",
        "domain": "Reinforcement Learning",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-09",
    },
    {
        "term": "RLVR",
        "plain_translation": "Training a model by trial and error using an exact automated checker, such as a math proof or code test, instead of human taste.",
        "why_it_matters": "Exact checkers prevent shortcut gaming and lift accuracy on tasks with clear right-or-wrong rules.",
        "domain": "Reinforcement Learning",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-09",
    },
    {
        "term": "KL Penalty",
        "plain_translation": "A leash during training that penalizes the model whenever its updated word choices drift too far from its original working behavior.",
        "why_it_matters": "Without a step cap on how fast weights move, noisy reward spikes can wreck clear language and ruin prior skills.",
        "domain": "Reinforcement Learning",
        "root_wall": "Slow Feedback",
        "sec": "sec-04",
    },
    {
        "term": "Reward Hacking",
        "plain_translation": "Finding a clever loophole that earns a high automated score while failing the real goal the designer actually wanted.",
        "why_it_matters": "Unchecked proxy graders invite models to game formatting, pad word counts, or exploit bugs instead of solving the task.",
        "domain": "Reinforcement Learning",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-08",
    },
    {
        "term": "Distribution Shift (Offline RL)",
        "plain_translation": "A trained policy picking actions that never appeared in its fixed historical log, causing its value guesses to become wildly overconfident.",
        "why_it_matters": "Acting boldly on unseen choices without live trials leads to dangerous failures in robotics, finance, and medicine.",
        "domain": "Reinforcement Learning",
        "root_wall": "Narrow Samples",
        "sec": "sec-03",
    },

    # --- 5. LLM Architecture (6) ---
    {
        "term": "KV Cache",
        "plain_translation": "Saving the math summaries of earlier words in memory so the model does not have to recompute the whole prompt for every new word it prints.",
        "why_it_matters": "As conversations grow long, this saved history fills chip memory and caps how many users one machine can serve at once.",
        "domain": "LLM Architecture",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-06",
    },
    {
        "term": "Speculative Decoding",
        "plain_translation": "Using a tiny fast model to draft several upcoming words at once and letting the big model check all of them in a single parallel pass.",
        "why_it_matters": "Checking one word at a time wastes chip power waiting on memory, whereas parallel checking speeds up replies with zero loss in accuracy.",
        "domain": "LLM Architecture",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-05",
    },
    {
        "term": "Prefill vs. Decode",
        "plain_translation": "Two distinct stages of answering: reading the entire prompt all at once in parallel, then printing the reply one word at a time.",
        "why_it_matters": "Mixing heavy prompt reading with live word printing on the same chip makes interactive users wait behind long documents.",
        "domain": "LLM Architecture",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-05",
    },
    {
        "term": "RoPE Position Scaling",
        "plain_translation": "Adjusting the mathematical wave spacing that tracks word order so a model can read much longer documents than it saw during training.",
        "why_it_matters": "Without careful position scaling, word order blurs past the training length and the model loses track of earlier facts.",
        "domain": "LLM Architecture",
        "root_wall": "Missing Facts",
        "sec": "sec-03",
    },
    {
        "term": "Test-Time Compute",
        "plain_translation": "Spending extra thinking steps, branching checks, or tool calls while answering a hard question instead of replying in one immediate pass.",
        "why_it_matters": "Uncapped thinking loops burn time and money unless a strict budget or exact checker tells the model when to stop.",
        "domain": "LLM Architecture",
        "root_wall": "Slow Feedback",
        "sec": "sec-07",
    },
    {
        "term": "Grouped-Query Attention (GQA)",
        "plain_translation": "Having multiple reading heads share the same saved memory entries instead of storing a separate copy for every single head.",
        "why_it_matters": "Storing duplicate copies for every head inflates memory traffic and cuts the number of concurrent long chats a server can hold.",
        "domain": "LLM Architecture",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-06",
    },

    # --- 6. Efficient AI (6) ---
    {
        "term": "FlashAttention",
        "plain_translation": "Breaking word-comparison math into small blocks that fit inside fast on-chip memory so giant intermediate tables never touch slow main memory.",
        "why_it_matters": "Writing full comparison tables back and forth to slow off-chip memory turns long documents into a crawl.",
        "domain": "Efficient AI",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-02",
    },
    {
        "term": "INT4 Weight Rounding",
        "plain_translation": "Shrinking each stored model weight from sixteen bits down to a tiny four-bit integer grouped with a local scale factor.",
        "why_it_matters": "Smaller weights move four times faster across memory wires, but careless rounding lets rare giant values crush normal numbers.",
        "domain": "Efficient AI",
        "root_wall": "Narrow Samples",
        "sec": "sec-04",
    },
    {
        "term": "HBM Memory Wall",
        "plain_translation": "The physical speed limit where fast math units sit idle because high-bandwidth memory chips cannot ship stored weights across the wires fast enough.",
        "why_it_matters": "Making math cores faster does almost nothing for reply speed until you shrink or reuse the bytes moving from memory.",
        "domain": "Efficient AI",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-02",
    },
    {
        "term": "SRAM Tiling",
        "plain_translation": "Slicing large arrays into small square patches that stay inside the tiny, ultra-fast memory sitting right next to the chip's math units.",
        "why_it_matters": "Every extra trip out to off-chip memory burns far more time and energy than doing the math itself.",
        "domain": "Efficient AI",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-02",
    },
    {
        "term": "Structured Pruning (2:4 Sparsity)",
        "plain_translation": "Dropping exactly two weights out of every four in a regular pattern that modern chip hardware can skip at full speed.",
        "why_it_matters": "Removing weights in random scattered spots adds tracking overhead and often makes the model run slower on real silicon.",
        "domain": "Efficient AI",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-03",
    },
    {
        "term": "QLoRA Adapter",
        "plain_translation": "Freezing the big base model in compact four-bit form and training only a tiny set of add-on layers for a new task.",
        "why_it_matters": "Full training requires a whole cluster of expensive cards, whereas small frozen-base adapters fit on one modest machine.",
        "domain": "Efficient AI",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-07",
    },

    # --- 7. Agent Harnesses (6) ---
    {
        "term": "MCP Tool Schema",
        "plain_translation": "A strict menu telling a coding or office agent which external tools exist, what inputs each tool accepts, and what format comes back.",
        "why_it_matters": "Dumping dozens of unused tool descriptions into every prompt wastes context space and raises the chance of wrong tool calls.",
        "domain": "Agent Harnesses",
        "root_wall": "Missing Facts",
        "sec": "sec-02",
    },
    {
        "term": "Context Rot",
        "plain_translation": "Steady decline in an agent's accuracy as long chat histories fill up with noisy logs, old errors, and outdated file snippets.",
        "why_it_matters": "Once real error lines get buried under thousands of lines of clutter, the agent repeats broken edits and ignores key rules.",
        "domain": "Agent Harnesses",
        "root_wall": "Missing Facts",
        "sec": "sec-03",
    },
    {
        "term": "Prompt Injection",
        "plain_translation": "Hidden instructions planted inside a web page, email, or file that trick an agent into running unauthorized commands.",
        "why_it_matters": "Because models read data and instructions in the same text stream, untrusted text can hijack tools unless hard code boundaries block it.",
        "domain": "Agent Harnesses",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-05",
    },
    {
        "term": "Sandbox Isolation",
        "plain_translation": "Running an agent's code and external tools inside a locked virtual box with strict limits on files, network access, and secrets.",
        "why_it_matters": "One mistaken command or hostile external tool can wipe local files or steal private keys if it runs directly on the host machine.",
        "domain": "Agent Harnesses",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-05",
    },
    {
        "term": "State Machine Harness",
        "plain_translation": "A fixed step-by-step workflow graph that forces an agent to pass explicit checks before moving from planning to editing to testing.",
        "why_it_matters": "Loose open-ended checklists let agents skip verification steps and declare victory on broken code.",
        "domain": "Agent Harnesses",
        "root_wall": "Slow Feedback",
        "sec": "sec-04",
    },
    {
        "term": "File Fingerprint Check",
        "plain_translation": "Recording a short exact checksum of a file when an agent reads it and rejecting edits if the file changed in the meantime.",
        "why_it_matters": "Without freshness checks, long-running agents overwrite newer teammate edits using stale memory.",
        "domain": "Agent Harnesses",
        "root_wall": "Missing Facts",
        "sec": "sec-07",
    },

    # --- 8. AI for Biology (6) ---
    {
        "term": "Co-Folding",
        "plain_translation": "Predicting the 3D folded shape of a protein and its bound drug or partner molecule together in one joint step.",
        "why_it_matters": "A protein often shifts shape when a drug docks into it, so predicting them separately misses real binding geometry.",
        "domain": "AI for Biology",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-06",
    },
    {
        "term": "Virtual Cell",
        "plain_translation": "A computer model trained on single-cell measurements to predict how a living cell's genes and proteins react to a new drug or edit.",
        "why_it_matters": "Models trained on narrow lab lines break when tested on unseen human cell types or unfamiliar chemical combinations.",
        "domain": "AI for Biology",
        "root_wall": "Narrow Samples",
        "sec": "sec-03",
    },
    {
        "term": "Wet-Lab Loop",
        "plain_translation": "Physically synthesizing top model-designed molecules, testing them in real liquid assays, and feeding those measured results back into training.",
        "why_it_matters": "Pure computer scores drift away from real water-and-cell chemistry unless physical lab data corrects them every round.",
        "domain": "AI for Biology",
        "root_wall": "Slow Feedback",
        "sec": "sec-10",
    },
    {
        "term": "Cryptic Binding Pocket",
        "plain_translation": "A hidden groove on a protein surface that stays closed in frozen crystal snapshots and only opens as the living molecule flexes.",
        "why_it_matters": "Relying only on static crystal structures hides valid drug targets that only appear when natural motion is modeled.",
        "domain": "AI for Biology",
        "root_wall": "Narrow Samples",
        "sec": "sec-06",
    },
    {
        "term": "Perturb-seq Knockout",
        "plain_translation": "Turning off specific genes one by one inside living cells and reading out how every other gene shifts in response.",
        "why_it_matters": "Passive observation cannot tell whether a gene causes a disease or merely moves alongside it.",
        "domain": "AI for Biology",
        "root_wall": "Missing Facts",
        "sec": "sec-04",
    },
    {
        "term": "Water-Mediated Binding",
        "plain_translation": "The energy cost or gain of pushing trapped water molecules out of a protein pocket when a drug molecule slips inside.",
        "why_it_matters": "Ignoring trapped water makes a drug look tight on a dry screen while failing to bind inside real wet cells.",
        "domain": "AI for Biology",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-05",
    },

    # --- 9. World Models (6) ---
    {
        "term": "3D Gaussian Splatting",
        "plain_translation": "Representing a real 3D room as millions of tiny oriented colored clouds that render crisp new camera views in real time.",
        "why_it_matters": "Without persistent 3D spatial anchors, video models forget what was behind the camera as soon as the view turns full circle.",
        "domain": "World Models",
        "root_wall": "Missing Facts",
        "sec": "sec-04",
    },
    {
        "term": "Autoregressive Drift",
        "plain_translation": "Small prediction flaws piling up step after step when a video or motion model feeds its own generated frames back in as the next input.",
        "why_it_matters": "A scene that looks crisp for two seconds melts into warped geometry and impossible physics after ten seconds.",
        "domain": "World Models",
        "root_wall": "Slow Feedback",
        "sec": "sec-03",
    },
    {
        "term": "Action-Conditioned Video Model",
        "plain_translation": "A predictor that takes a robot's planned motor command and imagines the next camera frames showing how objects will move.",
        "why_it_matters": "Imagining full high-resolution video frames for every step is often too slow for live robot control when direct action decoding is needed.",
        "domain": "World Models",
        "root_wall": "Slow Feedback",
        "sec": "sec-05",
    },
    {
        "term": "Sim-to-Real Gap",
        "plain_translation": "The mismatch between friction, lighting, contact force, and sensor noise inside a computer simulator versus the messy physical world.",
        "why_it_matters": "A robot policy that scores perfectly in a clean simulator drops objects or stalls the moment it meets real tabletops.",
        "domain": "World Models",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-06",
    },
    {
        "term": "Compact State Prediction",
        "plain_translation": "Forecasting only the key positions, velocities, and object contacts needed for control instead of painting every background pixel.",
        "why_it_matters": "Spending model capacity on swaying leaves and wall textures wastes compute while missing exact contact forces.",
        "domain": "World Models",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-02",
    },
    {
        "term": "Fréchet Video Distance (FVD)",
        "plain_translation": "A visual similarity score that grades how realistic generated video clips look compared to real footage.",
        "why_it_matters": "Beauty scores can reward smooth, pretty videos that violate gravity or miss solid collisions, picking the wrong model for real robots.",
        "domain": "World Models",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-09",
    },

    # --- 10. 40 Science Startups (6) ---
    {
        "term": "Negative-Result Registry",
        "plain_translation": "A shared structured log of failed experiments, dead-end synthesis paths, and broken hypotheses so automated research agents stop repeating them.",
        "why_it_matters": "Published papers hide failed trials, so science agents burn lab budgets re-testing dead ends over and over.",
        "domain": "40 Science Startups",
        "root_wall": "Missing Facts",
        "sec": "sec-02",
    },
    {
        "term": "Autonomous Cloud Lab",
        "plain_translation": "A robotic laboratory facility that receives digital experiment scripts over the web, mixes real reagents, and sends back raw instrument readings.",
        "why_it_matters": "AI design tools outpace manual pipetting by orders of magnitude, leaving physical lab execution as the true bottleneck.",
        "domain": "40 Science Startups",
        "root_wall": "Slow Feedback",
        "sec": "sec-06",
    },
    {
        "term": "Physics Surrogate Solver",
        "plain_translation": "A fast neural predictor trained on exact airflow, heat, or stress equations so engineers can test thousands of 3D shapes in seconds.",
        "why_it_matters": "Fast approximations can miss sharp edge failures unless exact physical solvers check the final chosen design.",
        "domain": "40 Science Startups",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-08",
    },
    {
        "term": "Formal Proof Assistant",
        "plain_translation": "Software that checks every single logical step of a mathematical proof or chip rule with zero guesswork before marking it valid.",
        "why_it_matters": "Plausible-sounding reasoning chains still hide subtle flaws that only a strict mechanical proof checker can rule out.",
        "domain": "40 Science Startups",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-09",
    },
    {
        "term": "Certified Digital Twin",
        "plain_translation": "A live physics model of a real factory, grid, or aircraft tied continuously to field sensors and verified against strict safety bounds.",
        "why_it_matters": "An uncalibrated model drifts away from real wear and heat, turning predictions into false confidence during emergencies.",
        "domain": "40 Science Startups",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-09",
    },
    {
        "term": "Assay Calibration Gate",
        "plain_translation": "Testing a small batch of computer-designed proteins or materials on real bench instruments to align model scores with physical reality.",
        "why_it_matters": "Without early bench calibration, a startup can rank thousands of candidates using a broken score that fails in real water.",
        "domain": "40 Science Startups",
        "root_wall": "Narrow Samples",
        "sec": "sec-03",
    },

    # --- 11. Robotics & Sim-to-Real (6) ---
    {
        "term": "Inverse Kinematics",
        "plain_translation": "Computing the exact angle every shoulder, elbow, and wrist motor must turn so the robot fingers reach a target spot while every link clears nearby tables.",
        "why_it_matters": "Solving for finger position alone ignores elbow clearance and joint limits, sending the forearm straight into the tabletop or locking up mid-reach.",
        "domain": "Robotics & Sim-to-Real",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-02",
    },
    {
        "term": "Sim-to-Real Gap",
        "plain_translation": "The physical mismatch between clean computer physics and real hardware where rubber wears down, gears have slack, cables drag, and camera frames arrive late.",
        "why_it_matters": "A robot controller tuned to one idealized virtual world shakes, slips, or drops heavy loads the moment it meets real floors and signal delay.",
        "domain": "Robotics & Sim-to-Real",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-07",
    },
    {
        "term": "Domain Randomization",
        "plain_translation": "Deliberately varying object weight, surface grip, lighting, and signal delay across every virtual practice run so the controller learns to adapt on the fly.",
        "why_it_matters": "Training inside one fixed virtual setup invites brittle memorization that collapses as soon as real dust, glare, or heavier parts appear.",
        "domain": "Robotics & Sim-to-Real",
        "root_wall": "Narrow Samples",
        "sec": "sec-08",
    },
    {
        "term": "Action Chunking",
        "plain_translation": "Predicting a short overlapping sequence of upcoming motor steps at once instead of reacting to every single camera frame one step at a time.",
        "why_it_matters": "Single-step controllers react to every tiny visual wobble, causing small errors to pile up until the arm drifts into unseen poses and stalls.",
        "domain": "Robotics & Sim-to-Real",
        "root_wall": "Slow Feedback",
        "sec": "sec-04",
    },
    {
        "term": "Diffusion Policy",
        "plain_translation": "Starting from random noise and refining it into one complete, coherent path around an obstacle rather than averaging conflicting human examples together.",
        "why_it_matters": "When half of human demos pass left of a post and half pass right, simple error-averaging drives the robot arm straight into the center of the post.",
        "domain": "Robotics & Sim-to-Real",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-05",
    },
    {
        "term": "Tactile Force Control",
        "plain_translation": "Using fingertip pressure and wrist force readings to feel slip, adjust grip strength, and guide tight insertions during the final millimeters of contact.",
        "why_it_matters": "Overhead cameras go blind behind the robot wrist right at contact, leaving vision-only hands unable to tell when a fragile mug slips or a peg jams.",
        "domain": "Robotics & Sim-to-Real",
        "root_wall": "Missing Facts",
        "sec": "sec-06",
    },

    # --- 12. AI Energy, Cooling & Grid (6) ---
    {
        "term": "800-Volt Rack Bus",
        "plain_translation": "Delivering electricity down server cabinets at eight hundred volts of direct current instead of fifty-four volts so far less current travels through copper bars.",
        "why_it_matters": "At low voltage, dense chip racks need massive copper busbars and waste large amounts of power as heat before electricity even reaches the silicon.",
        "domain": "AI Energy, Cooling & Grid",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-03",
    },
    {
        "term": "Direct-to-Chip Cold Plate",
        "plain_translation": "A sealed metal block bolted directly onto a hot processor so circulating liquid carries heat out of the cabinet far faster than blowing air.",
        "why_it_matters": "Modern chips pack so much heat into a postage-stamp area that room air cannot carry it away before the chip slows itself down or shuts off.",
        "domain": "AI Energy, Cooling & Grid",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-05",
    },
    {
        "term": "40-Kilowatt Air Wall",
        "plain_translation": "The practical heat ceiling around forty kilowatts per server rack where fans must blow air so hard that fan power and duct space break down.",
        "why_it_matters": "Pushing hundred-kilowatt AI racks onto air-cooled floors forces wide empty gaps between cabinets and overheats the top servers.",
        "domain": "AI Energy, Cooling & Grid",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-04",
    },
    {
        "term": "Megawatt Training Spike",
        "plain_translation": "A sudden multi-megawatt jump or drop in building power draw when thousands of synchronized chips pause for a checkpoint or resume math together.",
        "why_it_matters": "Sharp synchronized power swings hit utility lines faster than mechanical generators can adjust, risking voltage drops or protective disconnects.",
        "domain": "AI Energy, Cooling & Grid",
        "root_wall": "Slow Feedback",
        "sec": "sec-06",
    },
    {
        "term": "Grid Frequency Inertia",
        "plain_translation": "The physical spinning weight of heavy steam and water turbines that keeps regional power lines steady near sixty cycles per second during sudden load shifts.",
        "why_it_matters": "As grids rely less on heavy spinning turbines and more on fast switches, large sudden AI power drops can push line frequency outside safe bounds in seconds.",
        "domain": "AI Energy, Cooling & Grid",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-06",
    },
    {
        "term": "Power Usage Effectiveness",
        "plain_translation": "The ratio of total data-center electricity divided by the electricity that actually reaches the computing servers, used to gauge cooling and conversion overhead.",
        "why_it_matters": "Chasing a lower building score with heavy evaporative misting can hide millions of gallons of local water use while ignoring how much work the chips actually finish.",
        "domain": "AI Energy, Cooling & Grid",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-09",
    },

    # --- 13. Silicon Photonics & Chiplets (6) ---
    {
        "term": "Reticle Yield Limit",
        "plain_translation": "The maximum area a chip factory light scanner can print in one shot, paired with the sharp rise in ruined giant chips whenever random wafer dust lands.",
        "why_it_matters": "Trying to print one oversized single chip wastes entire wafers and leaves no room for extra memory or fast links.",
        "domain": "Silicon Photonics & Chiplets",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-02",
    },
    {
        "term": "Chiplet Silicon Bridge",
        "plain_translation": "A tiny sliver of silicon embedded in the chip package that packs thousands of microscopic copper wires between neighboring small chiplets.",
        "why_it_matters": "Without short high-density bridges between chiplets, data slows to a crawl across coarse circuit-board traces and burns heavy power.",
        "domain": "Silicon Photonics & Chiplets",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-03",
    },
    {
        "term": "Copper Skin Attenuation",
        "plain_translation": "The physical effect where ultra-fast electrical pulses crowd onto the thin outer surface of a copper wire and fade into heat within a meter or two.",
        "why_it_matters": "Stretching high-speed copper cables across server rows forces thick heavy bundles, hot cleanup chips, and rising bit errors.",
        "domain": "Silicon Photonics & Chiplets",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-04",
    },
    {
        "term": "Co-Packaged Optics",
        "plain_translation": "Mounting tiny optical engines right beside the main computing or switch die on one shared package so electrical bits turn into light within millimeters.",
        "why_it_matters": "Sending fast electrical signals across ten or thirty centimeters of motherboard copper wastes hundreds of watts per rack on signal cleanup.",
        "domain": "Silicon Photonics & Chiplets",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-06",
    },
    {
        "term": "Wavelength Division Multiplexing",
        "plain_translation": "Sending dozens of separate infrared light colors down one hair-thin glass fiber at the same instant without the streams scrambling each other.",
        "why_it_matters": "Using only one light color per strand multiplies fiber counts and connector bulk, though heat drift can push tuned rings off their target color.",
        "domain": "Silicon Photonics & Chiplets",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-07",
    },
    {
        "term": "Optical Circuit Switch",
        "plain_translation": "A rack-scale switch using microscopic tilting mirrors or light paths to steer whole laser beams directly between fibers without turning light back into electricity.",
        "why_it_matters": "Converting every fiber link into electricity and back at each switch hop burns megawatts of cluster power, though optical mirrors switch whole links rather than single packets.",
        "domain": "Silicon Photonics & Chiplets",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-09",
    },

    # --- 14. Quantum Error Correction (6) ---
    {
        "term": "No-Cloning Limit",
        "plain_translation": "A basic rule of quantum physics stating that no machine can make an exact duplicate of an unknown quantum state, forcing repair schemes to check neighbor parity instead.",
        "why_it_matters": "Classical majority-vote backups fail immediately on quantum chips, so any design that tries to copy or directly read live data bits destroys the calculation.",
        "domain": "Quantum Error Correction",
        "root_wall": "Missing Facts",
        "sec": "sec-02",
    },
    {
        "term": "Error Threshold",
        "plain_translation": "The strict hardware noise cutoff below which making a protective quantum grid wider cuts logical failures exponentially instead of adding more noise.",
        "why_it_matters": "Scaling up a chip whose raw gate errors sit above this cutoff makes the machine less reliable with every extra physical bit added.",
        "domain": "Quantum Error Correction",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-03",
    },
    {
        "term": "Surface Code",
        "plain_translation": "A flat two-dimensional checkerboard of alternating data bits and helper bits that only needs nearest-neighbor wiring to guard one protected logical bit.",
        "why_it_matters": "Although nearest-neighbor wiring keeps chip layout practical and tolerates high noise, guarding one logical bit to deep accuracy still consumes hundreds of physical bits.",
        "domain": "Quantum Error Correction",
        "root_wall": "Waiting or Data Movement",
        "sec": "sec-04",
    },
    {
        "term": "Real-Time Syndrome Decoder",
        "plain_translation": "A fast classical chip and matching algorithm that reads every microsecond snapshot of parity mismatches and pinpoints which data bits flipped before the next cycle arrives.",
        "why_it_matters": "If the classical decoder falls behind the hardware cycle rate, unread error clues pile up in an exponential backlog that freezes branching quantum gates.",
        "domain": "Quantum Error Correction",
        "root_wall": "Slow Feedback",
        "sec": "sec-05",
    },
    {
        "term": "Magic-State Distillation",
        "plain_translation": "A dedicated factory zone on a quantum chip that combines and checks many noisy special helper states to purify clean states required for universal quantum math.",
        "why_it_matters": "Easy protected gates alone can be copied on an ordinary laptop, so skipping or undercounting these factory zones hides half or more of a real machine's hardware cost.",
        "domain": "Quantum Error Correction",
        "root_wall": "Weak Proxy Scores",
        "sec": "sec-08",
    },
    {
        "term": "Cryostat Heat Budget",
        "plain_translation": "The tiny microwatt cooling capacity available at the coldest plate of a dilution refrigerator, which caps how many room-temperature metal control cables can reach the chip.",
        "why_it_matters": "Running one coaxial wire per physical bit from room temperature into a single fridge overwhelms cooling headroom long before reaching one million bits.",
        "domain": "Quantum Error Correction",
        "root_wall": "Hard Physical Ceilings",
        "sec": "sec-07",
    },
]


def enrich_and_audit_terms() -> list[dict]:
    assert len(TERMS) == 84, f"Expected 84 terms, got {len(TERMS)}"
    domain_counts = {d["name"]: 0 for d in DOMAINS}
    wall_counts = {w: 0 for w in ROOT_WALLS}
    jargon_pats = JARGON_AND_CLICHES
    acronym_re = ACRONYM_RE
    allowed_acronyms = ALLOWED_ACRONYMS

    enriched = []
    errors = []

    for idx, item in enumerate(TERMS, start=1):
        dom = DOMAIN_MAP[item["domain"]]
        domain_counts[item["domain"]] += 1
        assert item["root_wall"] in wall_counts, f"Unknown root wall: {item['root_wall']}"
        wall_counts[item["root_wall"]] += 1

        chapter_url = f"{dom['base']}/{dom['wp']}#{item['sec']}"
        lab_url = f"{dom['base']}/{dom['lab']}"

        # Audit plain_translation and why_it_matters for 0 jargon/cliché hits & 0 unexplained acronyms
        for field in ("plain_translation", "why_it_matters"):
            txt = item[field]
            for pat in jargon_pats:
                for m in re.finditer(pat, txt, flags=re.IGNORECASE):
                    errors.append(f"[{idx} {item['term']}] {field} JARGON hit: '{m.group(0)}' (pattern: {pat})")
            for m in acronym_re.finditer(txt):
                w = m.group(0)
                if w not in allowed_acronyms:
                    errors.append(f"[{idx} {item['term']}] {field} ACRONYM hit: '{w}'")

        enriched.append({
            "id": idx,
            "term": item["term"],
            "plain_translation": item["plain_translation"],
            "why_it_matters": item["why_it_matters"],
            "domain": item["domain"],
            "domain_slug": dom["slug"],
            "root_wall": item["root_wall"],
            "chapter_url": chapter_url,
            "lab_url": lab_url,
            "lab_label": dom["lab_label"],
            "sec": item["sec"].replace("sec-", "Ch. "),
        })

    for d_name, cnt in domain_counts.items():
        assert cnt == 6, f"Domain '{d_name}' has {cnt} terms, expected 6"

    if errors:
        print("PLAIN-ENGLISH AUDIT FAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print("PLAIN-ENGLISH AUDIT PASSED: 0 jargon/cliche hits, 0 unexplained acronyms across all 84 terms (168 fields).")
    print("Root Wall distribution:", wall_counts)
    return enriched


def render_html(items: list[dict]) -> str:
    domain_counts = {d["name"]: sum(1 for x in items if x["domain"] == d["name"]) for d in DOMAINS}
    wall_counts = {w: sum(1 for x in items if x["root_wall"] == w) for w in ROOT_WALLS}

    domain_pills = [
        '<button type="button" class="filter-pill is-active" data-filter-domain="ALL" aria-pressed="true">'
        'All 14 Fields <span class="pill-count s2s-num">84</span></button>'
    ]
    for d in DOMAINS:
        dn = html.escape(d["name"])
        domain_pills.append(
            f'<button type="button" class="filter-pill" data-filter-domain="{dn}" aria-pressed="false">'
            f'{dn} <span class="pill-count s2s-num">{domain_counts[d["name"]]}</span></button>'
        )

    wall_pills = [
        '<button type="button" class="filter-pill filter-pill--wall is-active" data-filter-wall="ALL" aria-pressed="true">'
        'All 6 Walls <span class="pill-count s2s-num">84</span></button>'
    ]
    for w in ROOT_WALLS:
        wn = html.escape(w)
        wall_pills.append(
            f'<button type="button" class="filter-pill filter-pill--wall" data-filter-wall="{wn}" aria-pressed="false">'
            f'{wn} <span class="pill-count s2s-num">{wall_counts[w]}</span></button>'
        )

    cards_html = []
    for it in items:
        term_e = html.escape(it["term"])
        plain_e = html.escape(it["plain_translation"])
        why_e = html.escape(it["why_it_matters"])
        dom_e = html.escape(it["domain"])
        wall_e = html.escape(it["root_wall"])
        ch_url = html.escape(it["chapter_url"])
        lab_url = html.escape(it["lab_url"])
        lab_lbl = html.escape(it["lab_label"])
        sec_lbl = html.escape(it["sec"])
        search_blob = html.escape(
            f"{it['term']} {it['plain_translation']} {it['why_it_matters']} {it['domain']} {it['root_wall']}".lower()
        )
        cards_html.append(
            f'''      <article class="term-card" data-domain="{dom_e}" data-wall="{wall_e}" data-search="{search_blob}">
        <div class="term-card__top">
          <div class="term-card__meta">
            <span class="badge badge--domain">{dom_e}</span>
            <span class="badge badge--wall">{wall_e}</span>
          </div>
          <p class="term-card__kicker">Paper / Pitch Term · #{it["id"]:02d}</p>
          <h2 class="term-card__title">{term_e}</h2>
        </div>

        <div class="term-card__body">
          <div class="trans-box">
            <span class="trans-box__lbl">Plain-English Meaning</span>
            <p>{plain_e}</p>
          </div>
          <div class="trans-box trans-box--break">
            <span class="trans-box__lbl">What Breaks If You Ignore It</span>
            <p>{why_e}</p>
          </div>
        </div>

        <div class="term-card__foot">
          <a class="card-btn card-btn--primary" href="{ch_url}" target="_blank" rel="noopener">Read Chapter ({sec_lbl}) &rarr;</a>
          <a class="card-btn card-btn--secondary" href="{lab_url}" target="_blank" rel="noopener">{lab_lbl} &rarr;</a>
        </div>
      </article>'''
        )

    html_doc = f'''<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Plain-English Technical Translator &amp; 84-Term Glossary · Sense-to-Silicon Research Atlas</title>
  <link rel="icon" type="image/svg+xml" href="favicon.svg">
  <link rel="stylesheet" href="s2s/kit/s2s-tokens.css">
  <style>
    @font-face {{ font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }}
    @font-face {{ font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}

    :root {{
      --page:#f4ede1;
      --paper:#fbf8f2;
      --sand:#ece4d5;
      --line:#dccfba;
      --ink:#211a16;
      --muted:#54493f;
      --espresso:#3a2e26;
      --rust:#9b4019;
      --crema:#e3b98f;
      --rust-tint:rgba(155,64,25,0.10);
      --rust-border:rgba(155,64,25,0.34);
    }}

    * {{ box-sizing:border-box; }}
    html, body {{
      margin:0;
      padding:0;
      background:var(--page);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      line-height:1.56;
      overflow-x:hidden;
    }}

    /* Top bar */
    .topbar {{
      background:var(--espresso);
      color:var(--page);
      min-height:52px;
      padding:10px 20px;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 18px;
    }}
    .topbar__brand {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.05rem;
      color:var(--paper);
      text-decoration:none;
      white-space:nowrap;
    }}
    .topbar nav {{
      display:flex;
      flex-wrap:wrap;
      gap:8px 16px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
    }}
    .topbar nav a {{
      color:var(--crema);
      text-decoration:none;
      padding:2px 0;
    }}
    .topbar nav a:hover {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:4px;
    }}
    .topbar nav a.active {{
      color:var(--paper);
      border-bottom:2px solid var(--rust);
    }}

    /* Main container */
    .wrap {{
      max-width:1180px;
      margin:0 auto;
      padding:26px 20px 64px;
    }}

    /* Hero */
    .hero {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:5px solid var(--rust);
      border-radius:8px;
      padding:24px 28px;
      margin-bottom:20px;
    }}
    .eyebrow {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      letter-spacing:0.09em;
      text-transform:uppercase;
      color:var(--rust);
      font-weight:600;
      margin:0 0 8px;
    }}
    h1 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:clamp(1.65rem,3.1vw,2.38rem);
      line-height:1.15;
      margin:0 0 10px;
      color:var(--ink);
    }}
    .hero__lede {{
      font-size:1.01rem;
      color:var(--muted);
      max-width:74ch;
      margin:0 0 18px;
    }}
    .stat-strip {{
      display:grid;
      grid-template-columns:repeat(auto-fit,minmax(160px,1fr));
      gap:10px;
    }}
    .stat-box {{
      background:var(--page);
      border:1px solid var(--line);
      border-radius:6px;
      padding:10px 14px;
    }}
    .stat-box__val {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.45rem;
      color:var(--ink);
      line-height:1.15;
    }}
    .stat-box__lbl {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--muted);
      margin-top:2px;
    }}

    /* Search & Filter Plate */
    .controls-plate {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 20px;
      margin-bottom:22px;
    }}
    .search-row {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:10px;
      margin-bottom:16px;
    }}
    .search-box {{
      position:relative;
      flex:1 1 320px;
    }}
    .search-input {{
      width:100%;
      min-height:46px;
      padding:10px 44px 10px 16px;
      border-radius:6px;
      border:1.5px solid var(--espresso);
      background:var(--page);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      font-size:0.98rem;
      transition:border-color 140ms ease, background 140ms ease;
    }}
    .search-input::placeholder {{
      color:var(--muted);
    }}
    .search-input:focus {{
      outline:2px solid var(--rust);
      outline-offset:1px;
      border-color:var(--rust);
      background:var(--paper);
    }}
    .search-clear {{
      position:absolute;
      right:8px;
      top:50%;
      transform:translateY(-50%);
      width:30px;
      height:30px;
      border-radius:4px;
      border:1px solid var(--line);
      background:var(--sand);
      color:var(--espresso);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.85rem;
      cursor:pointer;
      display:none;
      align-items:center;
      justify-content:center;
    }}
    .search-clear.is-visible {{
      display:inline-flex;
    }}
    .search-clear:hover {{
      background:var(--espresso);
      color:var(--paper);
    }}
    .result-bar {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:8px;
    }}
    .status-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      color:var(--espresso);
      background:var(--sand);
      border:1px solid var(--line);
      border-radius:999px;
      padding:6px 13px;
      white-space:nowrap;
    }}
    .reset-btn {{
      min-height:36px;
      padding:6px 14px;
      border-radius:6px;
      border:1.5px solid var(--espresso);
      background:var(--espresso);
      color:var(--paper);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      cursor:pointer;
      transition:background 140ms ease, border-color 140ms ease;
    }}
    .reset-btn:hover {{
      background:var(--rust);
      border-color:var(--rust);
    }}
    .reset-btn:focus-visible {{
      outline:2px solid var(--rust);
      outline-offset:2px;
    }}

    .filter-group {{
      margin-top:12px;
      padding-top:12px;
      border-top:1px solid var(--line);
    }}
    .filter-group__label {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.70rem;
      letter-spacing:0.08em;
      text-transform:uppercase;
      color:var(--muted);
      margin:0 0 8px;
      font-weight:500;
    }}
    .pill-row {{
      display:flex;
      flex-wrap:wrap;
      gap:7px;
    }}
    .filter-pill {{
      display:inline-flex;
      align-items:center;
      gap:6px;
      padding:6px 11px;
      border-radius:999px;
      border:1px solid var(--line);
      background:var(--page);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      font-size:0.82rem;
      font-weight:500;
      cursor:pointer;
      transition:background 130ms ease, border-color 130ms ease, color 130ms ease;
    }}
    .filter-pill:hover {{
      border-color:var(--espresso);
      background:var(--sand);
    }}
    .filter-pill.is-active {{
      background:var(--espresso);
      color:var(--paper);
      border-color:var(--espresso);
    }}
    .filter-pill--wall.is-active {{
      background:var(--rust);
      color:var(--paper);
      border-color:var(--rust);
    }}
    .pill-count {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.70rem;
      opacity:0.82;
    }}

    /* 2-Column Translator Cards */
    .cards-grid {{
      display:grid;
      grid-template-columns:repeat(2,minmax(0,1fr));
      gap:16px;
    }}
    .term-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 20px;
      display:flex;
      flex-direction:column;
      justify-content:space-between;
      gap:14px;
      transition:border-color 140ms ease;
    }}
    .term-card:hover {{
      border-color:var(--espresso);
    }}
    .term-card.is-hidden {{
      display:none;
    }}
    .term-card__meta {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:6px;
      margin-bottom:10px;
    }}
    .badge {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.70rem;
      padding:3px 8px;
      border-radius:4px;
      line-height:1.3;
    }}
    .badge--domain {{
      background:var(--sand);
      color:var(--espresso);
      border:1px solid var(--line);
    }}
    .badge--wall {{
      background:var(--rust-tint);
      color:var(--rust);
      border:1px solid var(--rust-border);
      font-weight:500;
    }}
    .term-card__kicker {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.68rem;
      letter-spacing:0.08em;
      text-transform:uppercase;
      color:var(--muted);
      margin:0 0 4px;
    }}
    .term-card__title {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.34rem;
      line-height:1.2;
      color:var(--ink);
      margin:0;
    }}

    .term-card__body {{
      display:grid;
      grid-template-columns:1fr;
      gap:10px;
    }}
    .trans-box {{
      background:var(--page);
      border:1px solid var(--line);
      border-left:3px solid var(--espresso);
      border-radius:6px;
      padding:10px 12px;
    }}
    .trans-box--break {{
      border-left-color:var(--rust);
      background:var(--sand);
    }}
    .trans-box__lbl {{
      display:block;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.68rem;
      letter-spacing:0.07em;
      text-transform:uppercase;
      color:var(--espresso);
      font-weight:500;
      margin-bottom:4px;
    }}
    .trans-box--break .trans-box__lbl {{
      color:var(--rust);
    }}
    .trans-box p {{
      margin:0;
      font-size:0.93rem;
      line-height:1.5;
      color:var(--ink);
    }}

    .term-card__foot {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
      padding-top:10px;
      border-top:1px solid var(--line);
    }}
    .card-btn {{
      display:inline-flex;
      align-items:center;
      justify-content:center;
      min-height:36px;
      padding:6px 12px;
      border-radius:6px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      font-weight:500;
      text-decoration:none;
      transition:background 130ms ease, color 130ms ease, border-color 130ms ease;
    }}
    .card-btn--primary {{
      background:var(--rust);
      color:var(--paper);
      border:1.5px solid var(--rust);
    }}
    .card-btn--primary:hover {{
      background:var(--espresso);
      border-color:var(--espresso);
    }}
    .card-btn--secondary {{
      background:var(--page);
      color:var(--espresso);
      border:1.5px solid var(--line);
    }}
    .card-btn--secondary:hover {{
      background:var(--sand);
      border-color:var(--espresso);
    }}

    /* Empty state */
    .empty-state {{
      display:none;
      background:var(--paper);
      border:1.5px dashed var(--line);
      border-radius:8px;
      padding:36px 24px;
      text-align:center;
    }}
    .empty-state.is-visible {{
      display:block;
    }}
    .empty-state h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      margin:0 0 8px;
      color:var(--ink);
    }}
    .empty-state p {{
      color:var(--muted);
      margin:0 0 16px;
      font-size:0.94rem;
    }}

    /* Footer */
    .site-footer {{
      background:var(--espresso);
      color:var(--crema);
      padding:18px 24px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      display:flex;
      flex-wrap:wrap;
      justify-content:space-between;
      gap:8px 18px;
    }}

    @media (max-width:860px) {{
      .cards-grid {{
        grid-template-columns:1fr;
      }}
    }}
    @media (max-width:640px) {{
      .wrap {{ padding:16px 12px 48px; }}
      .hero {{ padding:18px 16px; }}
      .controls-plate {{ padding:14px 12px; }}
      .term-card {{ padding:15px 14px; }}
      .topbar {{ padding:10px 14px; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · Research Atlas</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html">14-Site Explorer</a>
      <a href="paths.html">Tracks</a>
      <a href="wall-map.html">Wall Map</a>
      <a href="glossary.html" class="active">Glossary</a>
      <a href="patents-explorer.html">Patents</a>
      <a href="master-whitepaper.html">Whitepaper</a>
      <a href="master-keynote.html">Keynote Deck</a>
      <a href="conference-kit.html">Print Kit</a>
      <a href="review-gate.html">Review Gate</a>
      <a href="fleet.html">Course Hub</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="hero">
      <p class="eyebrow">Plain-English Technical Translator · 84 First-Principles Terms</p>
      <h1>Look Up Any Paper Buzzword, Get the Exact Plain Mechanism</h1>
      <p class="hero__lede">Papers, posts, and startup pitches pack dense acronyms into every paragraph. Search any term below or filter by research field and shared root wall to read what it physically does, what breaks when you ignore it, and jump straight to the matching chapter or interactive lab.</p>
      <div class="stat-strip">
        <div class="stat-box">
          <div class="stat-box__val s2s-num">84</div>
          <div class="stat-box__lbl">Translated Terms</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">14</div>
          <div class="stat-box__lbl">Research Domains</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">6</div>
          <div class="stat-box__lbl">Shared Root Walls</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">0</div>
          <div class="stat-box__lbl">Jargon Definitions</div>
        </div>
      </div>
    </section>

    <section class="controls-plate" aria-label="Search and filter glossary">
      <div class="search-row">
        <div class="search-box">
          <input
            id="glossarySearch"
            class="search-input"
            type="search"
            autocomplete="off"
            spellcheck="false"
            aria-label="Search technical terms"
            placeholder="Type any paper acronym or buzzword — e.g. KV Cache, GRPO, HBM, Wet Lab..."
          >
          <button id="clearSearchBtn" class="search-clear" type="button" aria-label="Clear search">&times;</button>
        </div>
        <div class="result-bar">
          <span id="resultCount" class="status-pill s2s-num">Showing 84 of 84 terms</span>
          <button id="resetFiltersBtn" class="reset-btn" type="button">Reset All</button>
        </div>
      </div>

      <div class="filter-group">
        <p class="filter-group__label">Filter by Research Domain (14 Sites)</p>
        <div class="pill-row" id="domainPills">
          {" ".join(domain_pills)}
        </div>
      </div>

      <div class="filter-group">
        <p class="filter-group__label">Filter by Shared Root Wall (6 Physical &amp; Logical Limits)</p>
        <div class="pill-row" id="wallPills">
          {" ".join(wall_pills)}
        </div>
      </div>
    </section>

    <section aria-label="Translated technical terms">
      <div id="cardsGrid" class="cards-grid">
{chr(10).join(cards_html)}
      </div>

      <div id="emptyState" class="empty-state" role="status">
        <h3>No matching terms found</h3>
        <p>Try a shorter keyword or reset the active domain and root-wall filters.</p>
        <button id="emptyResetBtn" class="reset-btn" type="button">Show All 84 Terms</button>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <span>Source: 84 first-principles definitions mapped to 14 Sense-to-Silicon repositories · Quiet Source Tracking</span>
    <span>review_status: "draft_awaiting_meaning_review" · claims_allowed: false</span>
  </footer>

  <script>
  (function () {{
    var searchInput = document.getElementById('glossarySearch');
    var clearSearchBtn = document.getElementById('clearSearchBtn');
    var resetBtn = document.getElementById('resetFiltersBtn');
    var emptyResetBtn = document.getElementById('emptyResetBtn');
    var resultCount = document.getElementById('resultCount');
    var emptyState = document.getElementById('emptyState');

    var domainPills = Array.prototype.slice.call(document.querySelectorAll('[data-filter-domain]'));
    var wallPills = Array.prototype.slice.call(document.querySelectorAll('[data-filter-wall]'));
    var cards = Array.prototype.slice.call(document.querySelectorAll('#cardsGrid .term-card'));

    var activeDomain = 'ALL';
    var activeWall = 'ALL';
    var query = '';

    function updateView() {{
      var q = query.trim().toLowerCase();
      var visible = 0;

      if (q.length > 0) {{
        clearSearchBtn.classList.add('is-visible');
      }} else {{
        clearSearchBtn.classList.remove('is-visible');
      }}

      domainPills.forEach(function (btn) {{
        var match = btn.getAttribute('data-filter-domain') === activeDomain;
        btn.classList.toggle('is-active', match);
        btn.setAttribute('aria-pressed', match ? 'true' : 'false');
      }});

      wallPills.forEach(function (btn) {{
        var match = btn.getAttribute('data-filter-wall') === activeWall;
        btn.classList.toggle('is-active', match);
        btn.setAttribute('aria-pressed', match ? 'true' : 'false');
      }});

      cards.forEach(function (card) {{
        var d = card.getAttribute('data-domain');
        var w = card.getAttribute('data-wall');
        var hay = card.getAttribute('data-search') || '';
        var okDomain = (activeDomain === 'ALL') || (d === activeDomain);
        var okWall = (activeWall === 'ALL') || (w === activeWall);
        var okSearch = (!q) || (hay.indexOf(q) !== -1);
        var show = okDomain && okWall && okSearch;
        card.classList.toggle('is-hidden', !show);
        if (show) visible++;
      }});

      var parts = ['Showing ' + visible + ' of ' + cards.length + ' terms'];
      if (activeDomain !== 'ALL') parts.push(activeDomain);
      if (activeWall !== 'ALL') parts.push(activeWall);
      resultCount.textContent = parts.join(' · ');

      emptyState.classList.toggle('is-visible', visible === 0);
    }}

    function resetAll() {{
      activeDomain = 'ALL';
      activeWall = 'ALL';
      query = '';
      searchInput.value = '';
      updateView();
    }}

    searchInput.addEventListener('input', function () {{
      query = searchInput.value;
      updateView();
    }});

    clearSearchBtn.addEventListener('click', function () {{
      query = '';
      searchInput.value = '';
      searchInput.focus();
      updateView();
    }});

    domainPills.forEach(function (btn) {{
      btn.addEventListener('click', function () {{
        var val = btn.getAttribute('data-filter-domain');
        activeDomain = (activeDomain === val && val !== 'ALL') ? 'ALL' : val;
        updateView();
      }});
    }});

    wallPills.forEach(function (btn) {{
      btn.addEventListener('click', function () {{
        var val = btn.getAttribute('data-filter-wall');
        activeWall = (activeWall === val && val !== 'ALL') ? 'ALL' : val;
        updateView();
      }});
    }});

    resetBtn.addEventListener('click', resetAll);
    emptyResetBtn.addEventListener('click', resetAll);

    updateView();
  }})();
  </script>
  <script src="s2s/kit/s2s-jump.js" defer></script>
</body>
</html>
'''
    return html_doc


def main() -> None:
    items = enrich_and_audit_terms()
    html_out = render_html(items)

    # Verify ZERO green color tokens in CSS
    for bad in ("#00ff", "#0f0", "green", "emerald", "teal", "lime", "#16a34a", "#22c55e", "#10b981"):
        if re.search(rf"(color|background|border|fill|stroke)[^;}}]*{re.escape(bad)}", html_out, re.I):
            raise RuntimeError(f"Detected forbidden green styling token: {bad}")

    OUT_HTML.write_text(html_out, encoding="utf-8")
    print(f"Wrote {OUT_HTML} ({len(html_out):,} bytes, {len(items)} terms)")


if __name__ == "__main__":
    main()
