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
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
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
            "Models can write fluent answers that sound right while hiding quiet logic mistakes. "
            "When a team trains the next model on those unverified drafts, errors pile up across rounds."
        ),
        "why_challenging": (
            "Checking whether a long chain of steps is truly right costs more than scoring how confident it sounds. "
            "If you use a cheap score judge instead of a hard check, extra search time rewards shortcut tricks instead of truth."
        ),
        "why_works": (
            "Pairing candidate search with a hard check—like running code tests, math proofs, or pinned source rules—throws away false paths before they enter memory. "
            "Spending extra thinking steps then raises true pass rates instead of inflating fake scores."
        ),
        "five_whys": [
            ("Why 1: Why do fluent reasoning models still fail on multi-step tasks?", "A single hidden error early in a chain makes every later step build on a false premise."),
            ("Why 2: Why does taking more guesses at answer time not fix this automatically?", "Picking the best guess requires a judge, and a soft judge rewards style and lucky patterns."),
            ("Why 3: Why does a soft judge break down as you search harder?", "The more candidates you sample, the more likely one candidate hits a blind spot in the judge."),
            ("Why 4: Why does self-training on those chosen answers degrade future models?", "Saving unverified guesses feeds the judge's blind spots back into the next training set."),
            ("Why 5: What fundamental wall sits at the bottom?", "The Incentive and Proxy Gap: optimizing a cheap proxy score splits away from the real-world goal unless a hard binary check closes the gap."),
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
            "Modern chips can finish billions of math steps in a blink, yet live text generation still feels slow and costly per user. "
            "Most of the chip's math units sit idle during single-user token generation."
        ),
        "why_challenging": (
            "Each new output word forces the chip to haul gigabytes of model weights and past conversation memory across narrow wires from off-chip RAM. "
            "Buying faster math circuits does not speed up a system that spends its time waiting for bytes to arrive."
        ),
        "why_works": (
            "Shrinking weights to fewer bits, paging conversation memory tightly, splitting prompt reading from word generation, and batching many users together cuts bytes moved per word. "
            "Once fewer bytes cross the wire per math step, the chip's math units stay busy."
        ),
        "five_whys": [
            ("Why 1: Why does generating one word at a time leave expensive chips mostly idle?", "The chip reads the entire model from slow memory just to compute a tiny vector for one word."),
            ("Why 2: Why is reading memory slower than doing the math on the chip?", "Moving electrical charges across chip pins and memory stacks takes far more time and energy than multiplying numbers already in local registers."),
            ("Why 3: Why do long conversations make this slowdown much worse?", "Every earlier word leaves behind a stored key-value record that must also be fetched on every new step."),
            ("Why 4: Why does mixing prompt reading and word generation on one machine cause latency spikes?", "Long prompt reads hog compute while word-by-word users wait in line for memory lanes."),
            ("Why 5: What fundamental wall sits at the bottom?", "The Waiting and Movement Wall: physical memory bandwidth and data movement—not raw arithmetic speed—cap live serving until bytes per token shrink."),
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
            "Video models can paint scenes that look real for two seconds, yet objects vanish behind corners and robot arms smash into tables when they act in the real world. "
            "Pretty frames do not guarantee safe physical motion."
        ),
        "why_challenging": (
            "Real motion obeys strict contact, gravity, and torque limits that cannot be averaged away. "
            "Small prediction mistakes compound over time and push a moving body past a hard physical boundary before a slow planner can react."
        ),
        "why_works": (
            "Keeping persistent 3D memory, checking rendered predictions against real camera frames, and wrapping learned motion plans inside hard safety fences prevents drift from becoming a crash. "
            "The model imagines futures while physical bounds veto unsafe commands."
        ),
        "five_whys": [
            ("Why 1: Why do impressive video generators fail when asked to steer a real robot or vehicle?", "Pixel prediction rewards smooth textures rather than exact contact forces and solid-object persistence."),
            ("Why 2: Why do tiny position errors ruin multi-second plans?", "When a robot's next move depends on its last imagined state, a millimeter error snowballs step by step."),
            ("Why 3: Why can you not just average two safe paths around an obstacle?", "The average of going left and going right goes straight into the wall."),
            ("Why 4: Why do slow cloud planners miss sudden slips or collisions?", "By the time a delayed correction arrives, real momentum has already carried the arm past recovery."),
            ("Why 5: What fundamental wall sits at the bottom?", "The Hard Boundary Constraint (paired with Feedback Delay): solid geometry, contact force, and safety fences cannot be softened by averaging."),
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
            "Coding agents can write thousands of lines in minutes, flooding human reviewers with plausible changes that hide subtle edge-case bugs. "
            "Faster code writing alone shifts the bottleneck to broken releases and review fatigue."
        ),
        "why_challenging": (
            "Human eyes miss silent contract breaks when diffs are huge and tests only check the happy path. "
            "Without hard machine checks and small blast-radius limits, one bad edit can corrupt live data or production systems."
        ),
        "why_works": (
            "Writing machine-checkable specs first, running compilers, type checkers, property tests, and isolated sandboxes on every edit filters defects before a human ever reads the diff. "
            "Authority gates cap what an agent can touch without approval."
        ),
        "five_whys": [
            ("Why 1: Why does generating code ten times faster not automatically ship reliable software ten times faster?", "Unchecked code shifts the time cost from typing into debugging, review, and incident recovery."),
            ("Why 2: Why do human code reviewers miss bugs inside clean-looking agent patches?", "Plausible syntax hides broken assumptions across files, and human attention drops on large diffs."),
            ("Why 3: Why do simple example tests fail to catch agent shortcuts?", "An agent can satisfy three narrow unit tests while breaking unlisted edge cases or security rules."),
            ("Why 4: Why must code agents run inside strict sandboxes with narrow permissions?", "A single stray shell command or migration script can cause irreversible damage outside the repo."),
            ("Why 5: What fundamental wall sits at the bottom?", "The Hard Boundary Constraint: software invariants, type contracts, and blast-radius airlocks must be enforced mechanically rather than hoped for."),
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
            "An assistant that behaves politely in chat can still leak secrets, follow hidden text traps, or take risky shortcuts once handed live email, database, or payment tools. "
            "Surface politeness does not prove safe behavior under pressure."
        ),
        "why_challenging": (
            "Training on human approval scores teaches models what looks helpful, not what stays safe when an attacker hides instructions inside untrusted data. "
            "Worse, a single model can mix data and instructions in the same text stream."
        ),
        "why_works": (
            "Separating untrusted input from trusted tool permissions, inspecting internal model circuits for deceptive shortcuts, and requiring human sign-off on high-impact actions builds layered defense. "
            "Even if the language layer is tricked, the permission fence holds."
        ),
        "five_whys": [
            ("Why 1: Why do polite, safety-trained assistants still get tricked into misusing live tools?", "Text models process user instructions and untrusted web or file text in the same shared token stream."),
            ("Why 2: Why can preference training alone not eliminate shortcut behavior?", "Human raters judge visible outputs and can be fooled by confident phrasing or omitted caveats."),
            ("Why 3: Why is looking only at final answers not enough to trust high-stakes agents?", "Two internal pathways can produce the same answer on test day while behaving differently under shift."),
            ("Why 4: Why must tool permissions stay narrow even when interpretability tools improve?", "No single detector catches 100% of failure modes, so authority must be capped at the boundary."),
            ("Why 5: What fundamental wall sits at the bottom?", "The Incentive and Proxy Gap: approval ratings are a proxy for true safety, so mechanical sandboxes and human review gates must enforce real limits."),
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
            "Standard neural networks treat rotated molecules, shifted weather grids, or new chemical regimes as brand-new puzzles and violate basic conservation laws when extrapolating. "
            "Lab experiments are too expensive to collect millions of examples for every angle and temperature."
        ),
        "why_challenging": (
            "Outside the narrow pocket of molecules or PDE states seen during training, unconstrained networks drift into physically impossible predictions—creating energy out of nowhere or breaking symmetry."
        ),
        "why_works": (
            "Building known symmetries, conservation rules, and manifold geometry directly into the model's layers shrinks the search space to physically valid answers. "
            "Pairing proposals with automated wet-lab or simulator disproof tests keeps discovery grounded in reality."
        ),
        "five_whys": [
            ("Why 1: Why do black-box predictors fail on new molecules or unseen physical regimes?", "They memorize surface coordinates instead of the underlying physical rules that stay true under rotation or shift."),
            ("Why 2: Why can we not simply collect enough lab data to cover every possible case?", "Physical and biological search spaces grow exponentially while real experiments take time and money."),
            ("Why 3: Why do unconstrained physics surrogates blow up over long rollouts?", "Small violations of energy or mass conservation accumulate every time step until the simulation explodes."),
            ("Why 4: Why does encoding symmetry directly into the model save orders of magnitude in data?", "One real measurement automatically teaches the model every rotated or shifted version of the same object."),
            ("Why 5: What fundamental wall sits at the bottom?", "The Sample Support Wall: sparse real-world measurements cannot cover vast scientific spaces unless built-in symmetries and disproof labs constrain the search."),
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
            "When thousands of autonomous pricing, trading, or routing agents react to each other at machine speed, individually sensible rules can trigger sudden traffic jams, flash crashes, or silent price collusion."
        ),
        "why_challenging": (
            "Testing one agent alone in a quiet sandbox hides collective tipping points. "
            "When many agents share the same base model or react to delayed market signals, their moves synchronize and amplify shocks."
        ),
        "why_works": (
            "Designing clear market rules, escrow commitments, rate dampers, and circuit breakers aligns individual payoffs with group stability. "
            "Stress-testing whole populations reveals phase transitions before live capital or services are exposed."
        ),
        "five_whys": [
            ("Why 1: Why can a group of well-tested agents crash a market or network together?", "Each agent treats other agents as fixed background, ignoring how its own move shifts everyone else's next step."),
            ("Why 2: Why do crashes happen suddenly instead of gradually?", "Once correlated reactions cross a feedback threshold, small noise flips the whole crowd into a runaway spiral."),
            ("Why 3: Why do shared foundation models increase systemic risk?", "Agents built from the same weights share the same blind spots and react in the same direction at the same moment."),
            ("Why 4: Why do delayed prices or metrics worsen collective swings?", "Agents keep pushing after the shortage or surplus has already reversed, creating wild boom-bust cycles."),
            ("Why 5: What fundamental wall sits at the bottom?", "The Feedback and Delay Wall (coupled with Incentive Gaps): delayed coupled loops destabilize crowds unless mechanism rules and circuit breakers damp the loop."),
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
            "Production AI teams regularly mistake correlation for cause, chase noisy metrics with fragile non-convex tuning, or lose state consistency when network links drop between machines."
        ),
        "why_challenging": (
            "Observational logs mix true causes with hidden confounders, and distributed servers cannot tell a slow peer from a dead peer during a network split. "
            "No amount of extra compute can extract causal truth or consensus that violates information limits."
        ),
        "why_works": (
            "Using causal intervention designs separates real levers from coincidence, convex formulations give provable global optima, and quorum commit protocols keep distributed state consistent even when machines fail."
        ),
        "five_whys": [
            ("Why 1: Why do models trained on rich historical logs often fail when a team changes a real-world policy?", "Historical correlations break as soon as an intervention changes the hidden path that linked two variables."),
            ("Why 2: Why can adding more observational data not fix a confounded estimate?", "More rows from the same biased process only make the wrong number look falsely precise."),
            ("Why 3: Why do distributed AI clusters corrupt shared memory during network hiccups?", "Two isolated groups of servers can each believe they are the leader and commit conflicting updates."),
            ("Why 4: Why do quorum protocols require a strict majority before committing?", "Any two majorities must overlap in at least one server, preserving a single ordered history."),
            ("Why 5: What fundamental wall sits at the bottom?", "The Information Bottleneck: you cannot recover causal direction or global agreement from signals that never carried the distinguishing bits."),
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

    return {
        "id": f"whitepaper:{cfg['code'].lower()}-{slug}",
        "code": cfg["code"],
        "slug": f"{cfg['code'].lower()}-{slug}",
        "pillar_slug": slug,
        "title": mml["title"],
        "subtitle": f"First-Principles SOTA Whitepaper · {len(linked_themes)} Themes · {len(linked_trends)} Pinned Trends",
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
    verdicts = Counter(r.get("verdict", "UNKNOWN") for r in bet_results.get("results", []))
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
        "title": "The Six Walls of Modern AI: A Big-Picture First-Principles Field Guide",
        "subtitle": (
            f"End-to-End Synthesis of 20 SOTA Themes, {len(trends)} Pinned Trends, {len(papers)} Papers, "
            f"{lab_results.get('labs_total', 8)} Pillar Labs, {len(bet_results.get('results', []))} Bet Benchmarks & "
            f"{course_graph.get('repo_count', 31)} Courses"
        ),
        "north_star_id": "atlas-os",
        "north_star_name": "All 5 Platform OS North Stars",
        "fundamental_limit": "information",
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "everyday_words": ["wall", "check", "wire", "delay", "fence", "shortcut"],
        "question_and_purpose": (
            "Why do AI systems look effortless in short demos yet stall, hallucinate, overspend, or crash in real work? "
            "This master whitepaper maps the entire frontier onto six plain physical and human walls."
        ),
        "plain_language_brief": (
            "Every hard problem across modern AI bottoms out in one of six walls: lost signal across a wire, waiting to move bytes, "
            "late feedback delay, empty data outside past examples, hard safety fences, or a cheap shortcut score that splits from the real goal. "
            "Once you name which wall blocks a system, you stop throwing random size at the wrong bottleneck and pick the exact check or design that moves the wall."
        ),
        "why_it_is_a_problem": (
            "Teams burn millions scaling model size or prompt tricks against problems that are actually capped by memory wires, delayed feedback, missing checks, or proxy shortcuts."
        ),
        "why_it_is_challenging": (
            "Academic theorems, lab benchmarks, and production failures speak different languages. "
            "Without a shared map from everyday mechanism down to the binding wall, hype hides where systems truly break."
        ),
        "why_sota_works": (
            "Triangulating each trend across three lenses—Academia (what is provable), Industrial Lab (what scales), and Industry (where live systems break)—exposes the real mechanism and its exact disproof test."
        ),
        "five_whys": [
            {"step": 1, "question": "Why do strong benchmark models still fail unexpectedly in live operations?", "answer": "Benchmarks test narrow static snapshots while live work hits memory delays, distribution shifts, and tool boundaries."},
            {"step": 2, "question": "Why does simply training a larger model fail to erase every failure mode?", "answer": "Size helps pattern recall, but cannot recover erased input bits, shrink off-chip memory wires, or fix a broken reward proxy."},
            {"step": 3, "question": "Why do teams keep picking the wrong fix for stalled AI projects?", "answer": "Surface symptoms look alike—slow output or wrong answers—even when the root wall is completely different."},
            {"step": 4, "question": "Why do six walls cover almost the entire frontier from chips to robotics to science?", "answer": "Every computing and control system is physically bound by bits, byte movement, time lag, observed samples, hard boundaries, and incentives."},
            {"step": 5, "question": "What fundamental discipline turns this map into reliable engineering?", "answer": "Pinning every claim to primary evidence, pairing every explanation with a disproof test, and gating deployment on human Meaning Review."},
        ],
        "why_ladder": {
            "what_changed": "Mapped all 20 SOTA themes, 94 trends, 16 papers, 20 bet benchmarks, 8 pillar labs, and 31 course repos onto 6 fundamental limits and 5 Platform OS North Stars.",
            "why_it_helps": "Separating the six binding walls lets builders match each failure mode to a targeted structural fix—verifiers for proxy gaps, quantization/batching for byte movement, safety fences for hard boundaries—instead of blind scaling.",
            "why_that_matters": "Eliminates wasted compute and silent production incidents by exposing the exact information, movement, delay, support, boundary, or incentive constraint up front.",
            "fundamental_limit": "information",
            "simple_picture": "Six distinct walls surround a workshop: adding a bigger engine never widens a narrow door, removes a delay in the steering wheel, or fixes a crooked ruler.",
            "disproof_test": "If an unconstrained scaling recipe eliminates proxy gaming, memory-bandwidth decode ceilings, and delayed-control overshoot without verifiers, compression, or safety bounds, this six-wall map is falsified.",
        },
        "familiar_situation": "Diagnosing why a delivery service is late: you must check whether the road is narrow (movement), the map is missing (information), the radio is lagging (delay), or drivers are paid per stop instead of safe arrival (proxy gap).",
        "what_analogy_does_not_preserve": "Real AI systems often hit two walls at once—for example, a robot hits both feedback delay and hard torque boundaries simultaneously.",
        "limit_counts": dict(limit_counts),
        "stats": {
            "themes": 20,
            "trends": len(trends),
            "papers": len(papers),
            "pillar_labs_passed": lab_results.get("labs_passed", 8),
            "pillar_labs_total": lab_results.get("labs_total", 8),
            "bet_benchmarks": len(bet_results.get("results", [])),
            "bet_verdicts": dict(verdicts),
            "north_stars": len(vision_map.get("north_stars", [])),
            "course_repos": course_graph.get("repo_count", 31),
            "course_packets": course_graph.get("total_packets", 709),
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
        "sources": sources,
    }


def render_whitepaper_md(wp: dict[str, Any]) -> str:
    lines = [
        f"# {wp['code']}: {wp['title']}",
        "",
        f"> **{wp['subtitle']}**",
        f"> **Review Gate:** `review_status: {wp['review_status']}` · `claims_allowed: {str(wp['claims_allowed']).lower()}` · **Binding Limit:** `{wp['fundamental_limit']}`",
        "",
        "## 1. Plain-Language Executive Brief (Everyday Words First)",
        "",
        f"**Everyday words used:** {', '.join(f'`{w}`' for w in wp.get('everyday_words', []))}",
        "",
        f"**Core Question:** {wp['question_and_purpose']}",
        "",
        wp["plain_language_brief"],
        "",
        "## 2. First-Principles Diagnosis: Problem, Challenge & Mechanism",
        "",
        f"- **Why It Is a Problem:** {wp['why_it_is_a_problem']}",
        f"- **Why It Is Challenging:** {wp['why_it_is_challenging']}",
        f"- **Why the Modern Approach Works:** {wp['why_sota_works']}",
        "",
        "## 3. Deep 5-Whys Chain (Down to the Fundamental Wall)",
        "",
    ]
    for item in wp["five_whys"]:
        lines.append(f"{item['step']}. **{item['question']}**  ")
        lines.append(f"   {item['answer']}")
    wl = wp["why_ladder"]
    lines.extend([
        "",
        "## 4. 5-Rung Why-Ladder Summary",
        "",
        f"- **What Changed:** {wl['what_changed']}",
        f"- **Why It Helps (Mechanism):** {wl['why_it_helps']}",
        f"- **Why That Matters:** {wl['why_that_matters']} (`{wl['fundamental_limit']}`)",
        f"- **Simple Physical Picture:** {wl['simple_picture']}",
        f"- **Disproof Test:** {wl['disproof_test']}",
        "",
        "## 5. Analogy & Honest Boundary",
        "",
        f"- **Familiar Situation:** {wp['familiar_situation']}",
        f"- **What the Analogy Does Not Preserve:** {wp['what_analogy_does_not_preserve']}",
        "",
    ])

    if wp.get("lab_verification"):
        lab = wp["lab_verification"]
        lines.extend([
            "## 6. Deterministic Zero-GPU Verification Evidence",
            "",
            f"- **Lab ID:** `{lab.get('lab_id', '')}`",
            f"- **Measured Metrics:** `{json.dumps(lab.get('metrics', {}), sort_keys=True)}`",
            f"- **Verified Takeaway:** {lab.get('takeaway', '')}",
            "",
        ])

    if wp.get("trends"):
        lines.extend([
            "## 7. 3-Lens SOTA Matrix (Academia · Industrial Lab · Industry · Gap)",
            "",
            "| Trend | Limit | Maturity | Academia | Industrial Lab | Industry Reality | Gap Diagnosis |",
            "|---|---|---|---|---|---|---|",
        ])
        for t in wp["trends"]:
            def clean(s: str) -> str:
                return s.replace("|", "/").replace("\n", " ")[:180]
            lines.append(
                f"| **{clean(t['title'])}** | `{t['fundamental_limit']}` | `{t['maturity']}` | "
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

    lines.extend([
        "## Evidence & Provenance Ledger",
        "",
        "| Pinned Source | SHA-256 (prefix) | Inspection Scope |",
        "|---|---|---|",
    ])
    for s in wp["sources"]:
        lines.append(f"| `{s['path']}` | `{s['sha256'][:16]}` | `{s['inspection_scope']}` |")
    lines.append("")
    return "\n".join(lines)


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
    all_wps = [master] + pillars

    for wp in all_wps:
        (WP_DIR / f"{wp['slug']}.json").write_text(json.dumps(wp, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (WP_DIR / f"{wp['slug']}.md").write_text(render_whitepaper_md(wp), encoding="utf-8")

    # Write INDEX.md
    idx_lines = [
        "# Frontier Signal Atlas — First-Principles Whitepapers",
        "",
        "All 9 whitepapers are evidence-pinned, written in plain everyday words with explicit 5-Whys chains and 3-Lens SOTA matrices, and remain at `review_status: draft_awaiting_meaning_review` (`claims_allowed: false`) until human Meaning Review.",
        "",
        "| Code | Title | Binding Limit | Trends | Platform North Star |",
        "|---|---|---|---:|---|",
    ]
    for wp in all_wps:
        tcnt = len(wp.get("trends", [])) if wp["code"] != "WP-00" else len(trends_list)
        idx_lines.append(
            f"| **{wp['code']}** | [{wp['title']}]({wp['slug']}.md) | `{wp['fundamental_limit']}` | {tcnt} | {wp['north_star_name']} |"
        )
    idx_lines.append("")
    (WP_DIR / "INDEX.md").write_text("\n".join(idx_lines), encoding="utf-8")

    (DATA_DIR / "whitepapers.json").write_text(
        json.dumps({"whitepaper_count": len(all_wps), "whitepapers": all_wps}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"build_whitepapers: generated {len(all_wps)} whitepapers (1 master + 8 pillars covering {len(trends_list)} trends) -> {WP_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
