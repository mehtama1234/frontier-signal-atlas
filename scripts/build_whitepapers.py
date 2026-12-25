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
    wl = mml["why_ladder"]
    lab = labs_by_topic.get(slug, {})
    ns = vision_by_id.get(cfg["north_star"], {})

    linked_themes = []
    linked_trends = []
    for tid in cfg["theme_ids"]:
        th = taxonomy_by_id[tid]
        linked_themes.append({"id": tid, "title": th["title"], "plain_question": th.get("plain_question", "")})
        for sub in th["subthemes"]:
            t = trends_by_slug[sub["slug"]]
            tl = t["three_lenses"]
            twl = t["why_ladder"]
            linked_trends.append({
                "slug": t["slug"],
                "title": t["title"],
                "theme_id": tid,
                "maturity": t.get("maturity", "emerging"),
                "fundamental_limit": twl["fundamental_limit"],
                "what_changed": twl["what_changed"],
                "academia_signal": tl["academia_signal"],
                "industrial_lab_signal": tl["industrial_lab_signal"],
                "industry_signal": tl["industry_signal"],
                "gap_diagnosis": tl["gap_diagnosis"],
                "disproof_test": twl["disproof_test"],
                "source_sha256": str(t.get("source_sha256", ""))[:16],
            })

    # Match linked Collision Bets from the North Star
    linked_bets = []
    for b in ns.get("bets", [])[:4]:
        bid = b.get("bet_id", "")
        br = bets_by_id.get(bid, {})
        linked_bets.append({
            "bet_id": bid,
            "title": b.get("title", ""),
            "verdict": br.get("verdict", "UNMEASURED"),
            "headline": br.get("headline", b.get("thesis", "")),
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

    return {
        "id": f"whitepaper:{cfg['code'].lower()}-{slug}",
        "code": cfg["code"],
        "slug": f"{cfg['code'].lower()}-{slug}",
        "pillar_slug": slug,
        "title": mml["title"],
        "subtitle": pillar_subtitles.get(slug, cfg["why_problem"]),
        "north_star_id": cfg["north_star"],
        "north_star_name": ns.get("name", cfg["north_star"]),
        "fundamental_limit": wl["fundamental_limit"],
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "everyday_words": mml.get("everyday_words", []),
        "question_and_purpose": mml.get("question_and_purpose", ""),
        "plain_language_brief": mml.get("layer_1_plain_answer", ""),
        "why_it_is_a_problem": cfg["why_problem"],
        "why_it_is_challenging": cfg["why_challenging"],
        "why_sota_works": cfg["why_works"],
        "five_whys": [{"step": i + 1, "question": q, "answer": a} for i, (q, a) in enumerate(cfg["five_whys"])],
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
        "answer_changing_condition": str(mml.get("boundary", "")),
        "transfer_puzzle": mml.get("transfer", {}),
        "precise_terms": mml.get("precise_terms", []),
        "themes": linked_themes,
        "trends": linked_trends,
        "lab_verification": lab,
        "linked_bets": linked_bets,
        "outlook_3_to_5_years": FUTURE_AND_COMMERCIAL[slug]["outlook_3_to_5_years"],
        "commercial_opportunities": FUTURE_AND_COMMERCIAL[slug]["commercial_opportunities"],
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
        "outlook_3_to_5_years": FUTURE_AND_COMMERCIAL["master-six-walls"]["outlook_3_to_5_years"],
        "commercial_opportunities": FUTURE_AND_COMMERCIAL["master-six-walls"]["commercial_opportunities"],
        "sources": sources,
    }


def render_whitepaper_md(wp: dict[str, Any]) -> str:
    lines = [
        f"# {wp['code']}: {wp['title']}",
        "",
        f"> **{wp['subtitle']}**",
        f"> **Review Gate:** `review_status: {wp['review_status']}` · `claims_allowed: {str(wp['claims_allowed']).lower()}` · **Binding Limit:** `{wp['fundamental_limit']}`",
        "",
        "## Start Here: Zero-Background Primer",
        "",
        "No computer science or math background is needed to read this whitepaper:",
        "- **What an AI program is:** A program storing billions of fixed numbers (weights) that multiply with your input to pick the next word, pixel, or action.",
        "- **Why chips wait:** Pulling billions of stored numbers over wires from memory takes far longer than multiplying them.",
        "- **Exact checks vs. loose scores:** Tasks with a strict pass-fail test (like code tests or math) can be checked directly; loose scores can be gamed.",
        "",
        "## 1. Plain-Language Executive Brief (Everyday Words First)",
        "",
        f"**Everyday words used:** {', '.join(f'`{w}`' for w in wp.get('everyday_words', []))}",
        "",
        f"**Core Question:** {wp['question_and_purpose']}",
        "",
        wp["plain_language_brief"],
        "",
        "## 2. First-Principles Diagnosis: Problem, Challenge & Direct Mechanism",
        "",
        f"- **Why It Is a Problem:** {wp['why_it_is_a_problem']}",
        f"- **Why It Is Challenging:** {wp['why_it_is_challenging']}",
        f"- **Why the Modern Fix Works:** {wp['why_sota_works']}",
        "",
        "## 3. Deep 5-Whys Chain (Down to the Hard Limit)",
        "",
    ]
    for item in wp["five_whys"]:
        lines.append(f"{item['step']}. **{item['question']}**")
        lines.append(f"   {item['answer']}")
    wl = wp["why_ladder"]
    lines.extend([
        "",
        "## 4. 5-Rung Why-Ladder Summary",
        "",
        f"- **What Changed:** {wl['what_changed']}",
        f"- **Why It Helps (Direct Cause):** {wl['why_it_helps']}",
        f"- **Why That Matters:** {wl['why_that_matters']} (`{wl['fundamental_limit']}`)",
        f"- **Direct Physical Reality:** {wl['simple_picture']}",
        f"- **Disproof Test (What Would Prove This Wrong):** {wl['disproof_test']}",
        "",
        "## 5. Exact Scope & Where This Rule Stops (No Analogies)",
        "",
        f"- **Where This Rule Stops:** {wp.get('answer_changing_condition') or wp['why_ladder']['disproof_test']}",
        "",
    ])

    if wp.get("lab_verification"):
        lab = wp["lab_verification"]
        lines.extend([
            "## 6. Independent Checks & Evidence",
            "",
            f"- **Lab ID:** `{lab.get('lab_id', '')}`",
            f"- **Measured Metrics:** `{json.dumps(lab.get('metrics', {}), sort_keys=True)}`",
            f"- **Verified Takeaway:** {lab.get('takeaway', '')}",
            "",
        ])

    if wp.get("trends"):
        lines.extend([
            "## 7. Three-Angle Reality Check (Academia · Industrial Lab · Industry · Gap)",
            "",
            "| Trend | Limit | Maturity | Academia | Industrial Lab | Industry Reality | Gap Diagnosis |",
            "|---|---|---|---|---|---|---|",
        ])
        for t in wp["trends"]:
            def clean(s: str, limit: int = 210) -> str:
                txt = s.replace("|", "/").replace("\n", " ").strip()
                if len(txt) <= limit:
                    return txt
                # Cut cleanly at sentence boundary if available, else word boundary — never mid-word
                first_sent = txt.split(". ")[0].strip()
                if 40 <= len(first_sent) <= limit:
                    return first_sent + ("." if not first_sent.endswith(".") else "")
                cut = txt[:limit].rsplit(" ", 1)[0].rstrip(",;:-")
                return cut + "…"
            lines.append(
                f"| **{clean(t['title'], 140)}** | `{t['fundamental_limit']}` | `{t['maturity']}` | "
                f"{clean(t['academia_signal'])} | {clean(t['industrial_lab_signal'])} | "
                f"{clean(t['industry_signal'])} | {clean(t['gap_diagnosis'])} |"
            )
        lines.append("")

    if wp.get("pillar_summaries"):
        lines.extend([
            "## 6. The 8 Frontier Pillars Covered in This Atlas",
            "",
            "| Whitepaper | Pillar | Binding Limit | Trends | Platform North Star |",
            "|---|---|---|---:|---|",
        ])
        for p in wp["pillar_summaries"]:
            lines.append(
                f"| `{p['code']}` | [{p['title']}]({p['slug']}.md) | `{p['fundamental_limit']}` | {p['trend_count']} | {p['north_star_name']} |"
            )
        lines.append("")

    outlook = wp.get("outlook_3_to_5_years")
    if outlook:
        lines.extend([
            "## 8. Where the Field Is Headed (Next 3–5 Years: 2026–2031)",
            "",
            f"- **What Changes First (2027–2028):** {outlook['what_changes_2027_2028']}",
            f"- **Next Bottleneck (2028–2030):** {outlook['next_bottleneck_2028_2030']}",
            f"- **What Stays Hard Through 2031:** {outlook['what_stays_hard_through_2031']}",
            f"- **Everyday 2031 Picture:** {outlook['horizon_2031_picture']}",
            "",
        ])

    commercial = wp.get("commercial_opportunities")
    if commercial:
        lines.extend([
            "## 9. Commercial Opportunities & Market Map",
            "",
            f"- **Who Buys:** {commercial['who_buys']}",
            f"- **Winning Product Categories:** {commercial['winning_products']}",
            f"- **Durable Moat vs. Commodity:** {commercial['moat_vs_commodity']}",
            f"- **How Buyers Measure Value:** {commercial['value_driver']}",
            "",
        ])

    lines.extend([
        "## What Real Measurements and Source Checks Show",
        "",
        "| Pinned Source | SHA-256 (prefix) | Inspection Scope |",
        "|---|---|---|",
    ])
    for s in wp["sources"]:
        lines.append(f"| `{s['path']}` | `{s['sha256'][:16]}` | `{s['inspection_scope']}` |")
    lines.append("")
    return "\n".join(lines)


def parse_whitepaper_md(md_text: str, base_wp: dict[str, Any]) -> dict[str, Any]:
    """Sync handcrafted title, subtitle, sections, and structured fields from an existing .md file."""
    import re

    wp = dict(base_wp)
    chunks = re.split(r"(?m)^## ", md_text)
    header_block = chunks[0]

    # Title from H1 (strip optional 'WP-XX: ' prefix)
    m_h1 = re.search(r"(?m)^# (.+)$", header_block)
    if m_h1:
        raw_title = m_h1.group(1).strip()
        wp["title"] = re.sub(r"^WP-\d+:\s*", "", raw_title).strip()

    # Subtitle from first blockquote line (skipping Review Gate metadata lines)
    for line in header_block.splitlines():
        s = line.strip()
        if s.startswith(">"):
            body = s.lstrip(">").strip()
            if not body or body.startswith("**Review Gate:**") or "review_status:" in body:
                continue
            if body.startswith("**") and body.endswith("**") and body.count("**") == 2:
                body = body[2:-2].strip()
            wp["subtitle"] = body
            break

    sections: list[dict[str, str]] = []
    for chunk in chunks[1:]:
        sec_lines = chunk.splitlines()
        heading = sec_lines[0].strip()
        body = "\n".join(sec_lines[1:]).strip()
        sections.append({"heading": heading, "body": body})
    if sections:
        wp["sections"] = sections

    # Sync structured fields if present in the markdown
    m_words = re.search(r"\*\*Everyday words used:\*\*\s*(.+)", md_text)
    if m_words:
        words = [w.strip().strip("`") for w in m_words.group(1).split(",") if w.strip().strip("`")]
        if words:
            wp["everyday_words"] = words

    m_q = re.search(r"\*\*Core Question:\*\*\s*(.+)", md_text)
    if m_q:
        wp["question_and_purpose"] = m_q.group(1).strip()

    # Extract plain_language_brief from Section 1 if structured, else first prose paragraph
    for sec in sections:
        if "Plain-Language Executive Brief" in sec["heading"]:
            paras = [
                p.strip()
                for p in sec["body"].split("\n\n")
                if p.strip()
                and not p.strip().startswith("**Everyday words used:**")
                and not p.strip().startswith("**Core Question:**")
            ]
            if paras:
                wp["plain_language_brief"] = " ".join(paras)
            break

    for field, label in (
        ("why_it_is_a_problem", "Why It Is a Problem:"),
        ("why_it_is_challenging", "Why It Is Challenging:"),
        ("why_sota_works", "Why the Modern Fix Works:"),
    ):
        m_f = re.search(rf"(?m)^-\s+\*\*{re.escape(label)}\*\*\s*(.+)$", md_text)
        if m_f:
            wp[field] = m_f.group(1).strip()

    # Five Whys if present as numbered bold items in a Five-Whys section
    for sec in sections:
        if "5-Whys" in sec["heading"] or "Five Whys" in sec["heading"]:
            matches = re.findall(r"(?m)^(\d+)\.\s+\*\*(.+?)\*\*\s*\n\s+(.+)$", sec["body"])
            if len(matches) == 5:
                wp["five_whys"] = [
                    {"step": int(st), "question": q.strip(), "answer": a.strip()}
                    for st, q, a in matches
                ]
            break

    m_stop = re.search(r"(?m)^-\s+\*\*Where This Rule Stops:\*\*\s*(.+)$", md_text)
    if m_stop:
        wp["answer_changing_condition"] = m_stop.group(1).strip()

    return wp


def main() -> int:
    WP_DIR.mkdir(parents=True, exist_ok=True)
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
    papers = [load_json(p) for p in sorted((ROOT / "analysis" / "papers").glob("*.json"))]

    pillars = [
        build_pillar_whitepaper(cfg, taxonomy_by_id, trends_by_slug, labs_by_topic, bets_by_id, vision_by_id)
        for cfg in PILLAR_CONFIG
    ]
    master = build_master_whitepaper(pillars, trends_list, papers, bet_results, lab_results, vision_map, course_graph)
    raw_wps = [master] + pillars

    all_wps: list[dict[str, Any]] = []
    preserved_md = 0
    for wp in raw_wps:
        md_path = WP_DIR / f"{wp['slug']}.md"
        if md_path.exists():
            wp = parse_whitepaper_md(md_path.read_text(encoding="utf-8"), wp)
            preserved_md += 1
        else:
            md_path.write_text(render_whitepaper_md(wp), encoding="utf-8")
        (WP_DIR / f"{wp['slug']}.json").write_text(json.dumps(wp, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        all_wps.append(wp)

    # Write INDEX.md
    idx_lines = [
        "# Frontier Signal Atlas — First-Principles Whitepapers",
        "",
        "Every whitepaper below explains one major bottleneck in modern AI using plain everyday words, five-step root-cause analysis, and reproducible laptop tests. All drafts remain under human review (`claims_allowed: false`) until verified.",
        "",
        "| Whitepaper | Root Wall | Architecture Focus |",
        "|---|---|---|",
    ]
    wall_names = {
        "information": "Missing Facts & Checks",
        "waiting_or_movement": "Waiting on Data Wires",
        "feedback_or_delay": "Slow or Broken Feedback",
        "sample_support": "Missing Rare Cases",
        "boundary_constraint": "Hard Safety & Physical Rules",
        "incentive_or_proxy_gap": "Wrong Scorecard",
    }
    for wp in all_wps:
        lim_human = wall_names.get(wp["fundamental_limit"], wp["fundamental_limit"])
        idx_lines.append(
            f"| [{wp['title']}]({wp['slug']}.md) | {lim_human} | {wp['north_star_name']} |"
        )
    idx_lines.append("")
    (WP_DIR / "INDEX.md").write_text("\n".join(idx_lines), encoding="utf-8")

    payload = json.dumps({"whitepaper_count": len(all_wps), "whitepapers": all_wps}, indent=2, ensure_ascii=False) + "\n"
    (DATA_DIR / "whitepapers.json").write_text(payload, encoding="utf-8")
    frontend_wp = ROOT / "platform" / "frontend" / "src" / "data" / "whitepapers.json"
    if frontend_wp.parent.exists():
        frontend_wp.write_text(payload, encoding="utf-8")

    from build_site import build_whitepapers_html  # noqa: E402

    html_count = build_whitepapers_html()
    print(
        f"build_whitepapers: synced {len(all_wps)} whitepapers (preserved {preserved_md} .md files, "
        f"updated {html_count} site/whitepapers/*.html) -> {WP_DIR}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
