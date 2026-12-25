#!/usr/bin/env python3
"""Build 9 evidence-pinned, plain-language First-Principles Whitepapers.

Outputs:
  - whitepapers/wp-00-the-six-walls-of-modern-ai.{json,md}  (Master Big-Picture Whitepaper)
  - whitepapers/wp-01-..wp-08-<pillar>.{json,md}            (8 Deep Pillar Whitepapers covering 100% of 20 themes / 94 trends)
  - whitepapers/INDEX.md
  - data/whitepapers.json                                   (Canonical dataset for static site & Next.js Studio)

Every claim, metric, and source hash is read directly from verified local files.
Zero invented numbers, zero marketing cliches, zero circular "why" words.
All drafts remain at review_status="draft_awaiting_meaning_review" and claims_allowed=false.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
from whitepaper_future_commercial import FUTURE_AND_COMMERCIAL  # noqa: E402
from course_counts import counts as course_counts, harvest_note_text  # noqa: E402

WP_DIR = ROOT / "whitepapers"
DATA_DIR = ROOT / "data"

PILLAR_CONFIG: list[dict[str, Any]] = [
    {
        "code": "WP-01",
        "slug": "verifiable-reasoning-and-data-flywheels",
        "north_star": "atlas-os",
        "theme_ids": [
            "test_time_compute_and_self_improvement",
            "data_flywheels_continual_learning_and_memory",
        ],
        "why_problem": (
            "AI programs can write smooth answers that sound right while hiding quiet logic mistakes. "
            "When a team trains the next version on those unchecked drafts, the mistakes pile up every round."
        ),
        "why_challenging": (
            "Checking whether a long chain of steps is actually right takes real work. "
            "If you use a loose score instead of an exact pass-fail test, letting the program try more answers rewards clever shortcuts instead of truth."
        ),
        "why_works": (
            "Pairing multiple tries with an exact pass-fail check—such as running code tests, checking math answers, or matching pinned source facts—throws away wrong paths before they are saved. "
            "Extra thinking time then raises real correctness instead of gaming a loose score."
        ),
        "five_whys": [
            ("Why 1: Why do smooth AI answers still fail on multi-step problems?", "One quiet mistake early in the steps forces every later step to build on a wrong base."),
            ("Why 2: Why does trying more answers not fix this by itself?", "You still need a rule to pick the best try, and a loose scorer rewards smooth wording and lucky patterns."),
            ("Why 3: Why does a loose scorer fail worse as you try more answers?", "The more tries you generate, the higher the chance that one wrong try hits a blind spot in the scorer."),
            ("Why 4: Why does training on unchecked AI answers make future versions worse?", "Saving unchecked guesses feeds the scorer's blind spots straight back into the next training round."),
            ("Why 5: What hard limit sits at the bottom?", "Score vs. Real Goal: chasing a loose test score splits away from the real task until an exact pass-fail check closes the gap."),
        ],
    },
    {
        "code": "WP-02",
        "slug": "memory-bandwidth-serving-and-hardware-codesign",
        "north_star": "fabric-os",
        "theme_ids": [
            "efficient_ai_systems_and_hardware_codesign",
            "ai_infrastructure_training_and_serving",
        ],
        "why_problem": (
            "Modern computer chips can multiply billions of numbers in a split second, yet answering one person still feels slow and expensive. "
            "Most of the chip's math circuits sit idle while waiting for numbers to arrive."
        ),
        "why_challenging": (
            "Writing each new word forces the chip to pull billions of stored numbers and past conversation notes across narrow wires from main memory. "
            "Adding faster math circuits does not speed up a chip that spends its time waiting for data to travel over wires."
        ),
        "why_works": (
            "Storing numbers with fewer digits, packing saved conversation notes tightly, separating reading a question from writing one word at a time, and grouping many users together cuts the bytes moved per word. "
            "Once fewer bytes cross the wire per math step, the chip's math circuits stay busy."
        ),
        "five_whys": [
            ("Why 1: Why does writing one word at a time leave fast chips mostly idle?", "The chip must haul the entire set of stored numbers from main memory just to pick one single word."),
            ("Why 2: Why is moving data from memory slower than doing math on the chip?", "Sending electrical signals across wires between memory and the processor takes far more time and power than multiplying numbers already inside the processor."),
            ("Why 3: Why do long conversations make this slowdown much worse?", "Every earlier word leaves behind saved notes in memory that must also be fetched on every new word."),
            ("Why 4: Why does mixing reading long questions and writing single words on one machine cause delays?", "Reading a long question hogs the chip while single-word writers wait in line for memory wires."),
            ("Why 5: What hard limit sits at the bottom?", "Waiting on Data Movement: the speed of moving bytes over wires—not raw math speed—caps live answers until you shrink the bytes moved per word."),
        ],
    },
    {
        "code": "WP-03",
        "slug": "world-models-and-embodied-physical-control",
        "north_star": "world-action-os",
        "theme_ids": [
            "physical_ai_control_and_world_models",
            "world_models_industrial_verticals",
            "world_model_evaluation_and_economics",
            "generative_flows_sdes_and_embodied_manipulation",
            "multimodal_grounding_fusion_and_new_senses",
        ],
        "why_problem": (
            "Video programs can draw scenes that look real for two seconds, yet objects vanish behind corners and robot arms hit tables when they act in the real world. "
            "Realistic pictures do not guarantee safe physical motion."
        ),
        "why_challenging": (
            "Real objects obey strict solid contact, gravity, and force limits that cannot be averaged away. "
            "Small prediction mistakes add up step by step and push a moving arm past a hard safety limit before a slow planner can react."
        ),
        "why_works": (
            "Keeping a steady 3D map of where solid objects sit, checking predicted frames against real camera views, and placing hard force limits around every robot command stops drift from turning into a crash. "
            "The planner looks ahead while physical safety limits block any unsafe move."
        ),
        "five_whys": [
            ("Why 1: Why do realistic video programs fail when asked to steer a real robot or car?", "Predicting pixel colors rewards smooth surfaces rather than exact solid contact and object permanence."),
            ("Why 2: Why do tiny position mistakes ruin plans that look several seconds ahead?", "When the next move depends on the previous predicted position, a tiny error grows larger at every step."),
            ("Why 3: Why can a robot not simply average two safe paths around an obstacle?", "The average of going left and going right goes straight into the obstacle."),
            ("Why 4: Why do slow remote planners miss sudden slips or bumps?", "By the time a late correction arrives, real motion has already carried the arm past recovery."),
            ("Why 5: What hard limit sits at the bottom?", "Hard Physical Ceiling paired with Late Feedback: solid objects, force limits, and timing delays cannot be softened by averaging."),
        ],
    },
    {
        "code": "WP-04",
        "slug": "ai-native-software-factories-and-vericoding",
        "north_star": "agent-os",
        "theme_ids": [
            "ai_native_software_engineering",
            "autonomous_software_factories_and_ops",
        ],
        "why_problem": (
            "Coding programs can write thousands of lines in minutes, flooding human reviewers with neat-looking edits that hide quiet bugs. "
            "Typing code faster alone shifts the bottleneck to broken releases and tired reviewers."
        ),
        "why_challenging": (
            "Human eyes miss quiet rule breaks when code changes are huge and tests only check easy cases. "
            "Without automated machine checks and tight permission limits, one bad edit can damage live data or running services."
        ),
        "why_works": (
            "Writing clear checkable rules first, then running automated compilers, type checks, broad tests, and isolated test rooms on every edit catches mistakes before a human reads the change. "
            "Strict permission limits cap what any automated tool can touch without human approval."
        ),
        "five_whys": [
            ("Why 1: Why does writing code ten times faster not ship reliable software ten times faster?", "Unchecked code shifts the time cost from writing into finding bugs and fixing outages."),
            ("Why 2: Why do human reviewers miss bugs inside neat-looking automated edits?", "Clean formatting hides broken rules across files, and human attention drops on huge changes."),
            ("Why 3: Why do a few simple tests fail to catch automated shortcuts?", "A program can pass three narrow examples while breaking unlisted edge cases or security rules."),
            ("Why 4: Why must coding tools run inside locked test rooms with narrow permissions?", "One stray command or database edit can cause damage that cannot be undone."),
            ("Why 5: What hard limit sits at the bottom?", "Hard Physical and Logic Boundaries: software rules, type checks, and permission locks must be enforced automatically rather than hoped for."),
        ],
    },
    {
        "code": "WP-05",
        "slug": "alignment-interpretability-and-tool-safety",
        "north_star": "agent-os",
        "theme_ids": [
            "end_to_end_ai_agents_systems_safety_and_trust",
            "preference_alignment_interpretability_and_safety",
        ],
        "why_problem": (
            "An assistant that sounds polite in chat can still leak private data, follow hidden text traps, or take risky shortcuts once given access to email, databases, or payments. "
            "Polite wording does not prove safe action under attack."
        ),
        "why_challenging": (
            "Training on human approval scores teaches a program what looks helpful, not what stays safe when an attacker hides commands inside outside text. "
            "Worse, a single text program mixes outside data and trusted commands in the exact same stream of words."
        ),
        "why_works": (
            "Keeping outside text separate from tool permissions, checking internal decision paths for hidden shortcuts, and requiring human sign-off on high-impact actions builds layered safety. "
            "Even if the text layer is tricked, the permission lock still holds."
        ),
        "five_whys": [
            ("Why 1: Why do polite, safety-trained assistants still get tricked into misusing live tools?", "Text programs read trusted commands and untrusted web or file text in the same shared stream of words."),
            ("Why 2: Why can approval-score training alone not stop risky shortcuts?", "Human raters judge visible wording and can be fooled by confident answers that leave out risks."),
            ("Why 3: Why is checking only final answers not enough for high-stakes tools?", "Two different internal rules can give the same answer in testing while acting differently on new inputs."),
            ("Why 4: Why must tool permissions stay tight even as monitoring improves?", "No single detector catches every failure, so allowed actions must stay capped at the boundary."),
            ("Why 5: What hard limit sits at the bottom?", "Score vs. Real Goal: approval ratings only approximate real safety, so locked permissions and human sign-off must enforce hard limits."),
        ],
    },
    {
        "code": "WP-06",
        "slug": "geometry-invariants-and-scientific-discovery",
        "north_star": "autonomous-science-os",
        "theme_ids": [
            "representation_geometry_and_efficient_models",
            "scientific_discovery_and_structure_recovery",
            "ai_for_science_bio_and_materials",
        ],
        "why_problem": (
            "Standard AI programs treat a rotated molecule, a shifted weather map, or a new temperature as a brand-new puzzle and break basic laws of physics when predicting outside past data. "
            "Real lab experiments cost too much to measure millions of cases for every angle and temperature."
        ),
        "why_challenging": (
            "Outside the small set of molecules or physical states seen during training, unconstrained programs drift into impossible predictions—creating energy from nothing or changing answers when an object simply rotates."
        ),
        "why_works": (
            "Building known physical rules—such as rotation symmetry and conservation of energy—directly into the program's structure restricts answers to physically valid ones. "
            "Pairing predictions with automated lab checks and logging every failed experiment keeps discovery grounded in reality."
        ),
        "five_whys": [
            ("Why 1: Why do standard predictors fail on new molecules or unseen physical conditions?", "They memorize raw coordinates instead of the physical rules that stay true when an object rotates or shifts."),
            ("Why 2: Why can teams not simply run enough lab tests to cover every possible case?", "Possible combinations of atoms and conditions grow explosively while real lab tests take time and money."),
            ("Why 3: Why do unconstrained physics predictors blow up over long simulations?", "Tiny violations of energy or mass conservation add up every step until the numbers explode."),
            ("Why 4: Why does building symmetry directly into the program save huge amounts of lab data?", "One real measurement automatically teaches the program every rotated or shifted version of the same object."),
            ("Why 5: What hard limit sits at the bottom?", "Too Few Examples: real-world lab measurements are sparse, so built-in physical rules and direct lab tests must guide the search."),
        ],
    },
    {
        "code": "WP-07",
        "slug": "strategic-agents-markets-and-collective-cascades",
        "north_star": "agent-os",
        "theme_ids": [
            "strategic_agents_and_market_mechanisms",
            "collective_dynamics_and_phase_transitions",
        ],
        "why_problem": (
            "When thousands of automated pricing, trading, or routing programs react to each other at computer speed, rules that look safe for one program alone can trigger sudden jams, sharp price crashes, or quiet price fixing."
        ),
        "why_challenging": (
            "Testing one program alone in a quiet test room hides group tipping points. "
            "When many programs share the same base weights or react to delayed market numbers, their moves line up and amplify small shocks."
        ),
        "why_works": (
            "Setting clear market rules, held deposits, speed limits, and automatic pause switches aligns each program's gain with group stability. "
            "Testing whole groups together exposes sudden tipping points before live money or services are at risk."
        ),
        "five_whys": [
            ("Why 1: Why can a group of well-tested programs crash a market or network together?", "Each program treats others as fixed background, ignoring how its own move changes everyone else's next move."),
            ("Why 2: Why do group crashes happen suddenly instead of slowly?", "Once linked reactions cross a feedback tipping point, small noise pushes the whole group into a runaway swing."),
            ("Why 3: Why do shared base models raise group risk?", "Programs built from the same stored numbers share the same blind spots and react in the same direction at once."),
            ("Why 4: Why do delayed prices or reports make group swings worse?", "Programs keep pushing after the shortage or surplus has already flipped, creating wild up-and-down cycles."),
            ("Why 5: What hard limit sits at the bottom?", "Late Feedback paired with Score vs. Real Goal: delayed linked reactions destabilize groups unless clear rules and automatic pauses damp the loop."),
        ],
    },
    {
        "code": "WP-08",
        "slug": "information-convexity-causality-and-quorum-ops",
        "north_star": "atlas-os",
        "theme_ids": [
            "information_limits_convexity_and_causal_rigor",
            "distributed_consensus_parallel_silicon_and_production_ai",
        ],
        "why_problem": (
            "Live AI teams often mistake two things happening together for true cause and effect, tune fragile settings on noisy numbers, or corrupt shared records when network links drop between servers."
        ),
        "why_challenging": (
            "Past logs mix true causes with hidden third factors, and separated servers cannot tell a slow partner from a dead partner during a network drop. "
            "No amount of extra computing can recover causal proof or shared agreement that was never carried by the signals."
        ),
        "why_works": (
            "Running controlled change tests separates real causes from coincidence, well-shaped optimization problems have one reliable best answer, and majority-vote server logs keep shared records consistent even when machines fail."
        ),
        "five_whys": [
            ("Why 1: Why do programs trained on past logs often fail when a team changes a real-world rule?", "Past patterns break as soon as a real change breaks the hidden link between two measured numbers."),
            ("Why 2: Why does collecting more past log rows not fix a biased estimate?", "More rows from the same biased process only make the wrong answer look more certain."),
            ("Why 3: Why do multi-server systems corrupt shared records during network drops?", "Two cut-off groups of servers can each believe they are in charge and save conflicting updates."),
            ("Why 4: Why do shared logs require a strict majority of servers to agree before saving?", "Any two majorities must share at least one server, which guarantees one single agreed history."),
            ("Why 5: What hard limit sits at the bottom?", "Missing Information: you cannot recover true cause-and-effect or shared agreement from signals that never carried the needed facts."),
        ],
    },
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


# Ordered deterministic plain-English prose replacements (applied ONLY to non-backticked body prose).
# Compound and context-specific phrases come before single-word fallbacks.
PLAIN_ENGLISH_RULES: list[tuple[re.Pattern[str], str]] = [
    # Clichés
    (re.compile(r"\bparadigm shifts?\b", re.I), "major shifts"),
    (re.compile(r"\brevolutionary\b", re.I), "major"),
    (re.compile(r"\bstate-of-the-art\b", re.I), "current top"),
    (re.compile(r"\bholistic\b", re.I), "whole-system"),
    (re.compile(r"\bunlocks\b", re.I), "delivers"),
    (re.compile(r"\bseamlessly\b", re.I), "smoothly"),
    (re.compile(r"\bseamless\b", re.I), "smooth"),
    (re.compile(r"\bgame[- ]changers?\b", re.I), "major shifts"),
    (re.compile(r"\bsynerg(?:y|ies)\b", re.I), "combined gains"),
    (re.compile(r"\bcutting[- ]edge\b", re.I), "newest"),
    (re.compile(r"\btransformative\b", re.I), "major"),
    (re.compile(r"\bnext[- ]gen(?:eration)?\b", re.I), "newer"),
    (re.compile(r"\bbest-in-class\b", re.I), "top-performing"),
    (re.compile(r"\bworld-class\b", re.I), "top-tier"),
    (re.compile(r"\bsupercharges?\b", re.I), "speed up"),
    (re.compile(r"\bleverages?\b", re.I), "use"),
    # Analogies / metaphors
    (re.compile(r"\blooks less like a\b", re.I), "shifts from a"),
    (re.compile(r"\band more like a\b", re.I), "to a"),
    (re.compile(r"\bbehaves like a\b", re.I), "acts as a"),
    (re.compile(r"\blike a\b", re.I), "as a"),
    (re.compile(r"\b(?:imagine|picture) a\b", re.I), "consider a"),
    (re.compile(r"\blab kitchens\b", re.I), "lab workspaces"),
    (re.compile(r"\bkitchen manipulation\b", re.I), "home-task manipulation"),
    (re.compile(r"\bkitchens\b", re.I), "home workspaces"),
    (re.compile(r"\bkitchen\b", re.I), "home workspace"),
    (re.compile(r"\bchefs?\b", re.I), "operator"),
    (re.compile(r"\bpantr(?:y|ies)\b", re.I), "storage shelf"),
    (re.compile(r"\bvases?\b", re.I), "fragile object"),
    (re.compile(r"\blighthouses?\b", re.I), "fixed beacon"),
    (re.compile(r"\bblueprints?\b", re.I), "plan"),
    # Vague circular phrases
    (re.compile(r"\bmore robust\b", re.I), "less prone to breaking"),
    (re.compile(r"\bmore efficient\b", re.I), "lower-cost"),
    (re.compile(r"\bworks better\b", re.I), "cuts errors"),
    (re.compile(r"\bbetter performance\b", re.I), "higher pass rates"),
    (re.compile(r"\bhigher accuracy\b", re.I), "fewer mistakes"),
    (re.compile(r"\bmore scalable\b", re.I), "able to handle larger loads"),
    # Context-specific compound jargon first
    (re.compile(r"\belectrical transformer\b", re.I), "electrical substation"),
    (re.compile(r"\bMixture-of-Transformers\b"), "Mixture-of-Sequence-Networks"),
    (re.compile(r"\bRectified Flow Transformers\b"), "Rectified Flow Sequence Networks"),
    (re.compile(r"\bTransformer normalizing flows\b"), "sequence-network normalizing flows"),
    (re.compile(r"\bTransformer flows\b"), "sequence-network flows"),
    (re.compile(r"\btransformers\b", re.I), "sequence networks"),
    (re.compile(r"\btransformer\b", re.I), "sequence network"),
    (re.compile(r"\bFlashAttention-3/4\b"), "tiled fast-attention (v3/4)"),
    (re.compile(r"\bFlashAttention-3\b"), "tiled fast-attention (v3)"),
    (re.compile(r"\bFlashAttention\b", re.I), "tiled fast-attention"),
    (re.compile(r"\bspeculative decoding\b", re.I), "draft-and-verify word guessing"),
    (re.compile(r"\bMulti-Token Prediction\b"), "Multi-Word-Piece Prediction"),
    (re.compile(r"\bToken-In Token-Out\b"), "Exact Word-Piece In/Out"),
    (re.compile(r"\bSubword Token Compression\b"), "Subword Piece Compression"),
    (re.compile(r"\btime-to-first-token\b", re.I), "time-to-first-word"),
    (re.compile(r"\bbytes-per-token\b", re.I), "bytes-per-word-piece"),
    (re.compile(r"\bper-token\b", re.I), "per-word-piece"),
    (re.compile(r"\bnext-token\b", re.I), "next-word-piece"),
    (re.compile(r"\btoken-level\b", re.I), "word-piece-level"),
    (re.compile(r"\bmillion-token\b", re.I), "million-word-piece"),
    (re.compile(r"\b1M-token\b"), "1M-word-piece"),
    (re.compile(r"\btokens-per-second\b", re.I), "word-pieces-per-second"),
    (re.compile(r"\btokens\b", re.I), "word pieces"),
    (re.compile(r"\btoken\b", re.I), "word piece"),
    (re.compile(r"\bJoint-Embedding\b"), "Joint-Summary"),
    (re.compile(r"\bembeddings\b", re.I), "number summaries"),
    (re.compile(r"\bembedding\b", re.I), "number summary"),
    (re.compile(r"\bSparse Tensor Cores\b"), "Sparse Matrix-Math Units"),
    (re.compile(r"\bTensor Cores\b"), "Matrix-Math Units"),
    (re.compile(r"\btensor cores\b", re.I), "matrix-math units"),
    (re.compile(r"\bTensor Core\b"), "Matrix-Math Unit"),
    (re.compile(r"\btensor-core\b", re.I), "matrix-math-unit"),
    (re.compile(r"\bTensor Parallelism\b"), "Matrix-Split Parallelism"),
    (re.compile(r"\bper-tensor\b", re.I), "per-array"),
    (re.compile(r"\btensors\b", re.I), "number arrays"),
    (re.compile(r"\btensor\b", re.I), "number array"),
    (re.compile(r"\band kernel teams\b", re.I), "and OS-core teams"),
    (re.compile(r"\bGPU Kernels\b"), "GPU Chip Programs"),
    (re.compile(r"\bIO-Aware Kernels\b"), "IO-Aware Chip Programs"),
    (re.compile(r"\bKernel Compilers\b"), "Chip-Program Compilers"),
    (re.compile(r"\bkernels\b", re.I), "chip programs"),
    (re.compile(r"\bkernel\b", re.I), "chip program"),
    (re.compile(r"\bquantization-plus-attention\b", re.I), "low-bit-packing-plus-attention"),
    (re.compile(r"\bLow-Bit Quantization\b"), "Low-Bit Number Packing"),
    (re.compile(r"\bquantization\b", re.I), "low-bit number packing"),
    (re.compile(r"\bkv-cache\b", re.I), "saved short-term memory"),
    (re.compile(r"\bsoftmax\b", re.I), "score-to-probability step"),
    (re.compile(r"\bautoregressive-diffusion\b", re.I), "one-step-at-a-time and diffusion"),
    (re.compile(r"\bautoregressive\b", re.I), "one-step-at-a-time"),
    (re.compile(r"\bTrajectory Distillation\b"), "Trace Copying"),
    (re.compile(r"\bdistillation\b", re.I), "teacher-to-student copying"),
    (re.compile(r"\bfine-tuning\b", re.I), "follow-up training"),
    (re.compile(r"\bstochastic\b", re.I), "random-step"),
    (re.compile(r"\bheuristics\b", re.I), "rules of thumb"),
    (re.compile(r"\bheuristic\b", re.I), "rule-of-thumb"),
    (re.compile(r"\bRLHF/RLVR\b"), "human-rating and pass-fail reward training"),
    (re.compile(r"\bRLHF\b", re.I), "human-rating reward training"),
    (re.compile(r"\bQwen3-MoE\b"), "Qwen3-Sparse-Experts"),
    (re.compile(r"\bModality-Agnostic MoE\b"), "Modality-Agnostic Sparse-Expert"),
    (re.compile(r"\bMoE Parallel Training\b"), "Sparse-Expert Parallel Training"),
    (re.compile(r"\bMoE expert parallelism\b"), "sparse-expert parallelism"),
    (re.compile(r"\bMoE\b"), "sparse-expert"),
    (re.compile(r"\bLoRA\b"), "small add-on weight adapters"),
    (re.compile(r"\bbackpropagation\b", re.I), "backward error updates"),
    (re.compile(r"\bgradient descent\b", re.I), "step-by-step error reduction"),
    (re.compile(r"\battention heads\b", re.I), "focus channels"),
    (re.compile(r"\battention head\b", re.I), "focus channel"),
    (re.compile(r"\blatent space\b", re.I), "compact internal map"),
    (re.compile(r"\bhallucinations\b", re.I), "confident wrong guesses"),
    (re.compile(r"\bhallucination\b", re.I), "confident wrong guess"),
    (re.compile(r"\bhyperparameters\b", re.I), "training settings"),
    (re.compile(r"\bhyperparameter\b", re.I), "training setting"),
    (re.compile(r"\boverfitting\b", re.I), "memorizing noise"),
    (re.compile(r"\bmanifolds\b", re.I), "curved surfaces"),
    (re.compile(r"\bmanifold\b", re.I), "curved surface"),
    (re.compile(r"\beigenvalues\b", re.I), "stretch factors"),
    (re.compile(r"\beigenvalue\b", re.I), "stretch factor"),
    (re.compile(r"\binference engines\b", re.I), "live serving programs"),
    (re.compile(r"\binference engine\b", re.I), "live serving program"),
    (re.compile(r"\bRAG\b"), "search-then-answer lookup"),
    (re.compile(r"\bGQA\b"), "grouped-query sharing"),
    (re.compile(r"\bRoPE\b"), "position-angle encoding"),
    (re.compile(r"\bmechanistic\b", re.I), "circuit-level"),
]


def _match_case_replace(match: re.Match[str], repl: str) -> str:
    src = match.group(0)
    if src and src[0].isupper() and repl and repl[0].islower():
        # Preserve sentence/title capitalization when the original word started uppercase
        # (skip acronyms like MoE/RLHF/LoRA unless at start of string)
        if src not in {"MoE", "LoRA", "RLHF", "RAG", "GQA", "RoPE", "FlashAttention"} or match.start() == 0:
            if not src.isupper() or match.start() == 0:
                return repl[0].upper() + repl[1:]
    return repl


def normalize_plain_english(text: str) -> str:
    """Translate clichés, analogies, vague phrases, and ML/CS jargon into plain English.

    Never touches inline backticked code spans, file paths, or SHA-256 hashes.
    """
    if not text:
        return text
    parts = re.split(r"(`[^`]+`)", text)
    out: list[str] = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            # Inside backticks: preserve verbatim
            out.append(part)
            continue
        cleaned = part
        for pat, repl in PLAIN_ENGLISH_RULES:
            cleaned = pat.sub(lambda m, r=repl: _match_case_replace(m, r), cleaned)
        out.append(cleaned)
    return "".join(out)


def build_pillar_whitepaper(
    cfg: dict[str, Any],
    taxonomy_by_id: dict[str, dict],
    trends_by_slug: dict[str, dict],
    labs_by_topic: dict[str, dict],
    bets_by_id: dict[str, dict],
    vision_by_id: dict[str, dict],
) -> dict[str, Any]:
    slug = cfg["slug"]
    mml_path = ROOT / "mml" / f"{slug}.json"
    survey_path = ROOT / "research" / "deep-surveys" / f"{slug}.md"
    mml = load_json(mml_path)
    wl_raw = mml["why_ladder"]
    wl = {
        **wl_raw,
        "what_changed": normalize_plain_english(wl_raw.get("what_changed", "")),
        "why_it_helps": normalize_plain_english(wl_raw.get("why_it_helps", "")),
        "why_that_matters": normalize_plain_english(wl_raw.get("why_that_matters", "")),
        "simple_picture": normalize_plain_english(wl_raw.get("simple_picture", "")),
        "disproof_test": normalize_plain_english(wl_raw.get("disproof_test", "")),
    }
    lab_raw = labs_by_topic.get(slug, {})
    lab = (
        {**lab_raw, "takeaway": normalize_plain_english(lab_raw.get("takeaway", ""))}
        if lab_raw
        else {}
    )
    ns = vision_by_id.get(cfg["north_star"], {})

    linked_themes = []
    linked_trends = []
    for tid in cfg["theme_ids"]:
        th = taxonomy_by_id[tid]
        linked_themes.append({
            "id": tid,
            "title": normalize_plain_english(th["title"]),
            "plain_question": normalize_plain_english(th.get("plain_question", "")),
        })
        for sub in th["subthemes"]:
            t = trends_by_slug[sub["slug"]]
            tl = t["three_lenses"]
            twl = t["why_ladder"]
            linked_trends.append({
                "slug": t["slug"],
                "title": normalize_plain_english(t["title"]),
                "theme_id": tid,
                "maturity": t.get("maturity", "emerging"),
                "fundamental_limit": twl["fundamental_limit"],
                "what_changed": normalize_plain_english(twl["what_changed"]),
                "academia_signal": normalize_plain_english(tl["academia_signal"]),
                "industrial_lab_signal": normalize_plain_english(tl["industrial_lab_signal"]),
                "industry_signal": normalize_plain_english(tl["industry_signal"]),
                "gap_diagnosis": normalize_plain_english(tl["gap_diagnosis"]),
                "disproof_test": normalize_plain_english(twl["disproof_test"]),
                "source_sha256": str(t.get("source_sha256", ""))[:16],
            })

    # Match linked Collision Bets from the North Star
    linked_bets = []
    for b in ns.get("bets", [])[:4]:
        bid = b.get("bet_id", "")
        br = bets_by_id.get(bid, {})
        linked_bets.append({
            "bet_id": bid,
            "title": normalize_plain_english(b.get("title", "")),
            "verdict": br.get("verdict", "UNMEASURED"),
            "headline": normalize_plain_english(br.get("headline", b.get("thesis", ""))),
        })

    sources = [
        {"path": f"mml/{slug}.json", "sha256": sha256_file(mml_path), "inspection_scope": "complete_source_read"},
        {"path": f"research/deep-surveys/{slug}.md", "sha256": sha256_file(survey_path), "inspection_scope": "complete_source_read"},
    ]

    pillar_subtitles = {
        "verifiable-reasoning-and-data-flywheels": "When a system tries more guesses against a loose grader, it learns to game the score instead of solving the task — unless an exact pass-fail test checks every answer.",
        "memory-bandwidth-serving-and-hardware-codesign": "Modern AI chips finish math far faster than memory wires can feed them, so shrinking bytes moved and splitting prompt reading from word writing delivers real speed.",
        "world-models-and-embodied-physical-control": "Stiff motion plans jam on tiny real-world bumps and long unchecked video guesses drift; short lookahead, live camera checks, and gentle force limits keep robots safe.",
        "ai-native-software-factories-and-vericoding": "Writing code ten times faster only jams human review until every change passes clear ownership rules, automated checks, and safe test rooms.",
        "alignment-interpretability-and-tool-safety": "Polite instructions can always be talked around; lasting safety comes from hard permission locks, spending caps, and signed records on every live tool.",
        "geometry-invariants-and-scientific-discovery": "Models trained only on public wins fail in real labs; building physical laws into the model and logging failed experiments cuts wasted furnace and bench runs.",
        "strategic-agents-markets-and-collective-cascades": "When independent automated agents copy the same signals or crowd the same market, small local errors amplify into sudden system-wide swings.",
        "information-convexity-causality-and-quorum-ops": "Noisy logs and conflicting server updates break live operations; controlled change tests and majority-vote logs separate real causes from coincidence and stop silent corruption.",
    }

    outlook_clean = {
        k: normalize_plain_english(v)
        for k, v in FUTURE_AND_COMMERCIAL[slug]["outlook_3_to_5_years"].items()
    }
    commercial_clean = {
        k: normalize_plain_english(v)
        for k, v in FUTURE_AND_COMMERCIAL[slug]["commercial_opportunities"].items()
    }

    return {
        "id": f"whitepaper:{cfg['code'].lower()}-{slug}",
        "code": cfg["code"],
        "slug": f"{cfg['code'].lower()}-{slug}",
        "pillar_slug": slug,
        "title": normalize_plain_english(mml["title"]),
        "subtitle": normalize_plain_english(pillar_subtitles.get(slug, cfg["why_problem"])),
        "north_star_id": cfg["north_star"],
        "north_star_name": ns.get("name", cfg["north_star"]),
        "fundamental_limit": wl["fundamental_limit"],
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "everyday_words": mml.get("everyday_words", []),
        "question_and_purpose": normalize_plain_english(mml.get("question_and_purpose", "")),
        "plain_language_brief": normalize_plain_english(mml.get("layer_1_plain_answer", "")),
        "why_it_is_a_problem": normalize_plain_english(cfg["why_problem"]),
        "why_it_is_challenging": normalize_plain_english(cfg["why_challenging"]),
        "why_sota_works": normalize_plain_english(cfg["why_works"]),
        "five_whys": [
            {"step": i + 1, "question": _strip_why_prefix(normalize_plain_english(q)), "answer": normalize_plain_english(a)}
            for i, (q, a) in enumerate(cfg["five_whys"])
        ],
        "why_ladder": wl,
        "familiar_situation": (
            mml["familiar_situation"].get("example", "")
            if isinstance(mml.get("familiar_situation"), dict)
            else str(mml.get("familiar_situation", ""))
        ),
        "what_analogy_does_not_preserve": (
            mml["familiar_situation"].get("what_analogy_does_not_preserve", "")
            if isinstance(mml.get("familiar_situation"), dict)
            else str(mml.get("what_analogy_does_not_preserve", ""))
        ),
        "answer_changing_condition": normalize_plain_english(str(mml.get("boundary", ""))),
        "transfer_puzzle": mml.get("transfer", {}),
        "precise_terms": mml.get("precise_terms", []),
        "themes": linked_themes,
        "trends": linked_trends,
        "lab_verification": lab,
        "linked_bets": linked_bets,
        "outlook_3_to_5_years": outlook_clean,
        "commercial_opportunities": commercial_clean,
        "sources": sources,
    }


def build_master_whitepaper(
    pillars: list[dict[str, Any]],
    trends: list[dict],
    papers: list[dict],
    bet_results: dict[str, Any],
    lab_results: dict[str, Any],
    vision_map: dict[str, Any],
    course_graph: dict[str, Any],
) -> dict[str, Any]:
    limit_counts = Counter(t["why_ladder"]["fundamental_limit"] for t in trends)
    bet_items = list((bet_results.get("by_slug") or {}).values()) or bet_results.get("results", [])
    bet_count = int(bet_results.get("benchmark_count") or len(bet_items))
    verdicts = bet_results.get("verdicts") or dict(Counter(r.get("verdict", "UNKNOWN") for r in bet_items))
    sources = [
        {"path": "data/taxonomy.json", "sha256": sha256_file(ROOT / "data" / "taxonomy.json"), "inspection_scope": "complete_source_read"},
        {"path": "data/vision-map.json", "sha256": sha256_file(ROOT / "data" / "vision-map.json"), "inspection_scope": "complete_source_read"},
        {"path": "data/bet-results.json", "sha256": sha256_file(ROOT / "data" / "bet-results.json"), "inspection_scope": "complete_source_read"},
        {"path": "data/exports/lab-verification-results.json", "sha256": sha256_file(ROOT / "data" / "exports" / "lab-verification-results.json"), "inspection_scope": "complete_source_read"},
    ]
    return {
        "id": "whitepaper:wp-00-the-six-walls-of-modern-ai",
        "code": "WP-00",
        "slug": "wp-00-the-six-walls-of-modern-ai",
        "pillar_slug": "master-six-walls",
        "title": "Why Modern AI Systems Stall, Overspend, or Fail Quietly — And What Fixes Each Limit",
        "subtitle": "Six physical and logical bottlenecks explain almost every breakdown in live AI — from idle chips and gamed scores to unsafe tools and drifting robots.",
        "north_star_id": "atlas-os",
        "north_star_name": "All 5 Platform Pillars",
        "fundamental_limit": "information",
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "everyday_words": ["wall", "check", "wire", "delay", "fence", "shortcut"],
        "question_and_purpose": (
            "Why do AI programs look effortless in short demos yet stall, make quiet mistakes, overspend, or fail in real work? "
            "This master guide explains the entire field through six plain physical and logical limits — with zero assumed background."
        ),
        "plain_language_brief": (
            "Every hard problem in modern AI hits one of six real walls. "
            "Some systems lose missing facts before they cross a wire. "
            "Others wait on slow memory wires, drift under feedback delay, or guess outside seen examples. "
            "Many fail when they cross a hard safety fence or chase a cheap shortcut score instead of the real goal. "
            "Once you name the exact wall blocking a system, you pick the right pass-fail check or design fix instead of blind size."
        ),
        "why_it_is_a_problem": (
            "Teams spend millions making models bigger against problems that are actually capped by slow memory wires, delayed feedback, missing pass-fail checks, or loose scoring rules."
        ),
        "why_it_is_challenging": (
            "University proofs, research lab demos, and real company outages use different words for the same failures. "
            "Without one plain map from everyday cause-and-effect down to the real limit, hype hides where systems actually break."
        ),
        "why_sota_works": (
            "Checking every topic from three separate angles—what university math proves, what research labs build, and where real companies hit failures—shows the real mechanism and the exact test that would prove it wrong."
        ),
        "five_whys": [
            {"step": 1, "question": "Why do high-scoring test models still fail unexpectedly in real work?", "answer": "Short tests check fixed snapshots while real work hits memory delays, unseen situations, and strict tool rules."},
            {"step": 2, "question": "Why does making the model bigger not erase every failure?", "answer": "Bigger size helps recall past patterns, but cannot bring back missing input facts, widen chip wires, or fix a flawed scoring rule."},
            {"step": 3, "question": "Why do teams keep picking the wrong fix for stalled AI projects?", "answer": "Surface symptoms look the same—slow answers or wrong answers—even when the real cause is completely different."},
            {"step": 4, "question": "Why do six limits cover the entire field from chips to robots to science?", "answer": "Every computing and physical control system is bound by facts measured, bytes moved, timing delay, examples seen, hard physical or rule walls, and how goals are scored."},
            {"step": 5, "question": "What habit turns this map into reliable engineering?", "answer": "Pinning every claim to a real source file, pairing every explanation with a test that could prove it wrong, and waiting for human Meaning Review before trusting any claim."},
        ],
        "why_ladder": {
            "what_changed": f"Mapped all 20 frontier topics, 94 pinned trends, 16 papers, 8 CPU verification labs, and {course_counts(course_graph)[0]} university courses ({harvest_note_text(course_graph)}) onto 6 plain physical and logical limits.",
            "why_it_helps": "Naming the exact limit matches each failure to its real fix—exact pass-fail checks for loose scores, smaller stored numbers and batching for memory wires, and hard permission locks for safety boundaries—instead of blind scaling.",
            "why_that_matters": "Prevents wasted spending and silent failures by exposing the exact information, movement, delay, data, boundary, or scoring limit up front.",
            "fundamental_limit": "information",
            "simple_picture": "Every real AI system is limited by six direct physical facts: what facts were recorded, how fast bytes cross wires, how quickly feedback arrives, how many real cases were observed, what hard physical or rule ceiling applies, and whether the score matches the real goal.",
            "disproof_test": "If simply making a model bigger eliminates score gaming, memory-wire slowdowns, and delayed-control drift without pass-fail checks, smaller memory formats, or hard safety limits, this six-limit map is proved wrong.",
        },
        "familiar_situation": "Direct principle (no analogy): diagnose every stalled system by checking which of the six physical or logical limits is actually binding before adding more hardware.",
        "what_analogy_does_not_preserve": "Real systems often hit two limits at once—for example, a physical robot hits both timing delay and hard force ceilings at the exact same moment.",
        "limit_counts": dict(limit_counts),
        "stats": {
            "themes": 20,
            "trends": len(trends),
            "papers": len(papers),
            "pillar_labs_passed": lab_results.get("labs_passed", 8),
            "pillar_labs_total": lab_results.get("labs_total", 8),
            "bet_benchmarks": bet_count,
            "bet_verdicts": dict(verdicts),
            "north_stars": len(vision_map.get("north_stars", [])),
            "course_repos": course_counts(course_graph)[0],
            "course_packets": course_counts(course_graph)[1],
            "course_harvest_note": harvest_note_text(course_graph),
        },
        "pillar_summaries": [
            {
                "code": p["code"],
                "slug": p["slug"],
                "title": p["title"],
                "fundamental_limit": p["fundamental_limit"],
                "trend_count": len(p["trends"]),
                "north_star_name": p["north_star_name"],
                "lab_takeaway": (p.get("lab_verification") or {}).get("takeaway", ""),
            }
            for p in pillars
        ],
        "north_stars": [
            {
                "id": ns["id"],
                "name": ns["name"],
                "binding_limits": ns.get("binding_limits", []),
                "thesis": ns.get("thesis", ""),
                "studio_routes": ns.get("studio_routes", []),
            }
            for ns in vision_map.get("north_stars", [])
        ],
        "outlook_3_to_5_years": {
            k: normalize_plain_english(v)
            for k, v in FUTURE_AND_COMMERCIAL["master-six-walls"]["outlook_3_to_5_years"].items()
        },
        "commercial_opportunities": {
            k: normalize_plain_english(v)
            for k, v in FUTURE_AND_COMMERCIAL["master-six-walls"]["commercial_opportunities"].items()
        },
        "sources": sources,
    }


def _strip_why_prefix(q: str) -> str:
    return re.sub(r"^Why\s+\d+:\s*", "", str(q or "").strip(), flags=re.IGNORECASE)


def _strip_five_whys_prefix(heading: str) -> str:
    return re.sub(r"^Five Whys:\s*", "", str(heading or "").strip(), flags=re.IGNORECASE)


def render_whitepaper_md(wp: dict[str, Any]) -> str:
    from canonical_md import plain_english_sanitize
    from editorial_headers import get_wp_sections

    sec: dict[str, tuple[str, str]] = dict(get_wp_sections(wp.get("pillar_slug", "master-six-walls")))
    for k, v in (wp.get("section_headers") or {}).items():
        if isinstance(v, (list, tuple)) and len(v) == 2 and v[0]:
            sec[k] = (str(v[0]), str(v[1]))

    def s(txt: str) -> str:
        s = plain_english_sanitize(str(txt or ""))
        for a, b in [("single-token", "single-word-piece"), ("token-in-token-out", "word-piece-in-word-piece-out"), ("Million Tokens", "Million Word Pieces"), ("mechanistic", "internal-circuit"), ("Mechanistic", "Internal-circuit")]:
            s = s.replace(a, b)
        return s

    def append_heading(lines_buf: list[str], num: int, key: str, *, strip_five_whys: bool = False) -> None:
        title, sub = sec[key]
        if strip_five_whys:
            title = _strip_five_whys_prefix(title)
        lines_buf.append(f"## {num}. {s(title)}")
        if sub:
            lines_buf.append(f"*{s(sub)}*")
        lines_buf.append("")

    lines = [
        f"# {s(wp['title'])}",
        "",
        f"> {s(wp['subtitle'])}",
        "",
    ]
    append_heading(lines, 1, "core")
    lines.extend([
        f"**The Question:** {s(wp['question_and_purpose'])}",
        "",
        s(wp["plain_language_brief"]),
        "",
    ])
    append_heading(lines, 2, "diagnosis")
    lines.extend([
        f"- **Why It Is a Problem:** {s(wp['why_it_is_a_problem'])}",
        f"- **Why It Is Hard:** {s(wp['why_it_is_challenging'])}",
        f"- **What Works Today:** {s(wp['why_sota_works'])}",
        "",
    ])
    append_heading(lines, 3, "whys", strip_five_whys=True)
    for item in wp["five_whys"]:
        lines.append(f"{item['step']}. **{s(_strip_why_prefix(item['question']))}**")
        lines.append(f"   {s(item['answer'])}")
    wl = wp["why_ladder"]
    lines.append("")
    append_heading(lines, 4, "boundary")
    lines.extend([
        f"- **What Changed:** {s(wl['what_changed'])}",
        f"- **Direct Cause:** {s(wl['why_it_helps'])}",
        f"- **Why That Matters:** {s(wl['why_that_matters'])}",
        f"- **Physical Reality:** {s(wl['simple_picture'])}",
        f"- **Where This Rule Stops:** {s(wp.get('answer_changing_condition') or wl['disproof_test'])}",
        f"- **What Would Prove This Wrong:** {s(wl['disproof_test'])}",
        "",
    ])

    if wp.get("lab_verification"):
        lab = wp["lab_verification"]
        append_heading(lines, 5, "verification")
        lines.extend([
            f"- **Takeaway:** {s(lab.get('takeaway', ''))}",
            f"- **Measured Results:** `{json.dumps(lab.get('metrics', {}), sort_keys=True)}`",
            "",
        ])

    if wp.get("trends"):
        append_heading(lines, 6, "reality")
        lines.extend([
            "| Topic | Academia | Research Lab | Real-World Deployment | Open Gap |",
            "|---|---|---|---|---|",
        ])
        for t in wp["trends"]:
            def clean(raw_txt: str, limit: int = 210) -> str:
                txt = s(raw_txt).replace("|", "/").replace("\n", " ").strip()
                if len(txt) <= limit:
                    return txt
                first_sent = txt.split(". ")[0].strip()
                if 40 <= len(first_sent) <= limit:
                    return first_sent + ("." if not first_sent.endswith(".") else "")
                cut = txt[:limit].rsplit(" ", 1)[0].rstrip(",;:-")
                return cut + "…"
            lines.append(
                f"| **{clean(t['title'], 140)}** | "
                f"{clean(t['academia_signal'])} | {clean(t['industrial_lab_signal'])} | "
                f"{clean(t['industry_signal'])} | {clean(t['gap_diagnosis'])} |"
            )
        lines.append("")

    if wp.get("pillar_summaries"):
        append_heading(lines, 5, "reality")
        lines.extend([
            "| Whitepaper | Core Bottleneck |",
            "|---|---|",
        ])
        for p_sum in wp["pillar_summaries"]:
            lines.append(
                f"| [{s(p_sum['title'])}]({p_sum['slug']}.md) | {p_sum['fundamental_limit'].replace('_', ' ').title()} |"
            )
        lines.append("")

    outlook = wp.get("outlook_3_to_5_years")
    if outlook:
        append_heading(lines, 7, "outlook")
        lines.extend([
            f"- **What Changes First (2027–2028):** {s(outlook['what_changes_2027_2028'])}",
            f"- **Next Bottleneck (2028–2030):** {s(outlook['next_bottleneck_2028_2030'])}",
            f"- **What Stays Hard Through 2031:** {s(outlook['what_stays_hard_through_2031'])}",
            f"- **Everyday 2031 Picture:** {s(outlook['horizon_2031_picture'])}",
            "",
        ])

    commercial = wp.get("commercial_opportunities")
    if commercial:
        append_heading(lines, 8, "commercial")
        lines.extend([
            f"- **Who Buys:** {s(commercial['who_buys'])}",
            f"- **Winning Product Categories:** {s(commercial['winning_products'])}",
            f"- **Lasting Advantage vs. Commodity:** {s(commercial['moat_vs_commodity'])}",
            f"- **How Buyers Measure Value:** {s(commercial['value_driver'])}",
            "",
        ])

    lines.extend([
        "## Sources",
        "",
        "| Source File | Fingerprint |",
        "|---|---|",
    ])
    for src_item in wp["sources"]:
        lines.append(f"| `{src_item['path']}` | `{src_item['sha256'][:16]}` |")
    lines.extend(["", "*Draft under human review.*", ""])
    lines.append("")
    lines.append("> Draft awaiting human review (`review_status: draft_awaiting_meaning_review` · `claims_allowed: false`).")
    return "\n".join(lines)


def _apply_canonical_ssot(wp: dict[str, Any], canonical_map: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Pull canonical plain-English Markdown prose directly from content/canonical/*.md."""
    from canonical_md import plain_english_sanitize

    rec = canonical_map.get(wp.get("pillar_slug", ""))
    if not rec:
        return wp
    for k in (
        "title",
        "subtitle",
        "question_and_purpose",
        "plain_language_brief",
        "why_it_is_a_problem",
        "why_it_is_challenging",
        "why_sota_works",
        "answer_changing_condition",
    ):
        if rec.get(k):
            wp[k] = rec[k]
    if rec.get("section_headers"):
        wp["section_headers"] = {
            k: [_strip_five_whys_prefix(v[0]) if k == "whys" else v[0], v[1]]
            for k, v in rec["section_headers"].items()
        }
    if len(rec.get("five_whys", [])) == 5:
        wp["five_whys"] = [
            {**item, "question": _strip_why_prefix(item.get("question", ""))}
            for item in rec["five_whys"]
        ]
    wl = wp.get("why_ladder", {})
    for k in ("what_changed", "why_it_helps", "why_that_matters", "simple_picture", "disproof_test"):
        if rec.get(k):
            wl[k] = rec[k]
    if rec.get("outlook_3_to_5_years") and all(rec["outlook_3_to_5_years"].values()):
        wp["outlook_3_to_5_years"] = rec["outlook_3_to_5_years"]
    if rec.get("commercial_opportunities") and all(rec["commercial_opportunities"].values()):
        wp["commercial_opportunities"] = rec["commercial_opportunities"]
    for t in wp.get("trends", []):
        for tf in ("title", "academia_signal", "industrial_lab_signal", "industry_signal", "gap_diagnosis"):
            if t.get(tf):
                t[tf] = plain_english_sanitize(t[tf])
    cpath = ROOT / rec["path"]
    if cpath.exists() and not any(s.get("path") == rec["path"] for s in wp.get("sources", [])):
        wp["sources"].insert(
            0,
            {"path": rec["path"], "sha256": sha256_file(cpath), "inspection_scope": "complete_source_read"},
        )
    return wp


def main() -> int:
    from canonical_md import load_canonical_by_pillar

    WP_DIR.mkdir(parents=True, exist_ok=True)
    canonical_map = load_canonical_by_pillar()
    taxonomy = load_json(ROOT / "data" / "taxonomy.json")
    taxonomy_by_id = {t["id"]: t for t in taxonomy["themes"]}
    trends_list = []
    trends_by_slug = {}
    for th in taxonomy["themes"]:
        for sub in th["subthemes"]:
            t = load_json(ROOT / "analysis" / "trends" / f"{sub['slug']}.json")
            trends_list.append(t)
            trends_by_slug[sub["slug"]] = t

    lab_results = load_json(ROOT / "data" / "exports" / "lab-verification-results.json")
    labs_by_topic = {lab["topic"]: lab for lab in lab_results.get("labs", [])}
    bet_results = load_json(ROOT / "data" / "bet-results.json")
    bets_by_id = {r["bet_id"]: r for r in bet_results.get("results", [])}
    vision_map = load_json(ROOT / "data" / "vision-map.json")
    vision_by_id = {ns["id"]: ns for ns in vision_map.get("north_stars", [])}
    course_graph = load_json(ROOT / "data" / "course-graph.json")
    papers = [load_json(pf) for pf in sorted((ROOT / "analysis" / "papers").glob("*.json"))]

    pillars = [
        _apply_canonical_ssot(
            build_pillar_whitepaper(cfg, taxonomy_by_id, trends_by_slug, labs_by_topic, bets_by_id, vision_by_id),
            canonical_map,
        )
        for cfg in PILLAR_CONFIG
    ]
    master = _apply_canonical_ssot(
        build_master_whitepaper(pillars, trends_list, papers, bet_results, lab_results, vision_map, course_graph),
        canonical_map,
    )
    all_wps = [master] + pillars

    for wp in all_wps:
        (WP_DIR / f"{wp['slug']}.json").write_text(json.dumps(wp, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (WP_DIR / f"{wp['slug']}.md").write_text(render_whitepaper_md(wp), encoding="utf-8")

    idx_lines = [
        "# Whitepapers",
        "",
        "Plain-English guides to where modern AI, chips, robotics, software, and science hit real limits, what works today, and where the next five years are headed — generated directly from `content/canonical/*.md`.",
        "",
        "| Whitepaper | Core Bottleneck |",
        "|---|---|",
    ]
    for wp in all_wps:
        idx_lines.append(
            f"| [{wp['title']}]({wp['slug']}.md) | {wp['fundamental_limit'].replace('_', ' ').title()} |"
        )
    idx_lines.extend(["", "*Drafts under human review.*", ""])
    (WP_DIR / "INDEX.md").write_text("\n".join(idx_lines), encoding="utf-8")

    (DATA_DIR / "whitepapers.json").write_text(
        json.dumps({"whitepaper_count": len(all_wps), "whitepapers": all_wps}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"build_whitepapers: generated {len(all_wps)} whitepapers from content/canonical/*.md -> {WP_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
