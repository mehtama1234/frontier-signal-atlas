#!/usr/bin/env python3
"""Build data/vision-map.json unifying Platform North-Star OSes, vision/ charters,
signal-desk-ui modules, Paper Findings, 3-Lens Trends, and Zero-GPU Bet Verdicts."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"
PAPERS_DIR = ROOT / "analysis" / "papers"
BETS_DIR = ROOT / "analysis" / "bets"
BET_RESULTS_PATH = ROOT / "data" / "bet-results.json"
OUT_PATH = ROOT / "data" / "vision-map.json"

NORTH_STAR_SPECS = [
    {
        "id": "atlas-os",
        "name": "AtlasOS — Evidence-Pinned Research & Claim Governance",
        "category": "Core Platform OS",
        "charter_docs": ["vision/00-PLATFORM-VISION.md", "vision/03-NORTH-STAR-ATLAS-OS.md", "vision/14-PERSISTENT-PLATFORM-END-STATE.md"],
        "studio_routes": ["/atlas", "/evidence", "/blind", "/overview"],
        "signal_desk_ui_modules": [
            "@mehtama1234/signal-desk-ui/vision (ProvenanceDrawer, CoordEvidenceCanvas)",
            "@mehtama1234/signal-desk-ui/boards (AtlasPage, AtlasChanges, EaGov, Benchmark, Leaderboard)",
            "@mehtama1234/signal-desk-ui/decide (Decide, FindNext, LookAgain)",
        ],
        "binding_limits": ["information", "incentive_or_proxy_gap"],
        "thesis": "Turns raw papers, course theorems, and production postmortems into SHA-256-pinned claims that stay gated until independent human Meaning Review, preventing proxy hype and unverified drift.",
        "anti_patterns": [
            "Auto-promoting LLM summaries into canonical truth without SHA-256 provenance or human Meaning Review.",
            "Using raw small-slice metrics (n<10) as hard release gates without hierarchical partial pooling.",
        ],
        "theme_ids": [
            "test_time_compute_and_self_improvement",
            "data_flywheels_continual_learning_and_memory",
            "information_limits_convexity_and_causal_rigor",
            "preference_alignment_interpretability_and_safety",
        ],
        "roadmap": {
            "now_2w": "Unify Paper Findings Vault (`analysis/papers/`) with Watchlist drift radar and blind Meaning Review.",
            "next_90d": "Wire `@mehtama1234/signal-desk-ui` ProvenanceDrawer & Atlas boards into `/atlas` and `/evidence` after PR #85.",
            "north_star_12m": "Continuous multi-tenant epistemic ledger linking every production decision back to pinned primary evidence.",
        },
        "kill_gates": "Pause expansion if Meaning Review turnaround blocks weekly curation or if partial-pooling eval gates fail to cut false rollbacks by >=50%.",
    },
    {
        "id": "fabric-os",
        "name": "FabricOS — Roofline-Native Serving, Shared Memory Lanes & Quorum State",
        "category": "Core Platform OS",
        "charter_docs": ["vision/00-PLATFORM-VISION.md", "vision/02-NORTH-STAR-FABRIC-OS.md", "vision/04-SYSTEM-ARCHITECTURE-BACKEND-FRONTEND.md"],
        "studio_routes": ["/fabric", "/labs", "/operations"],
        "signal_desk_ui_modules": [
            "@mehtama1234/signal-desk-ui/charts (Pareto & Roofline plots)",
            "@mehtama1234/signal-desk-ui/boards (Chips, Crate, Seesaw, Payoff)",
            "@mehtama1234/signal-desk-ui/flow (Disaggregated Prefill/Decode & KV topology)",
        ],
        "binding_limits": ["waiting_or_movement", "information"],
        "thesis": "Co-designs memory-bandwidth-aware serving (disaggregated prefill/decode, shared prefix KV fabric, low-bit quantization, regime-aware routing) with idempotent Raft state so agent fleets scale without stalling or duplicating side effects.",
        "anti_patterns": [
            "Buying faster FLOPs while single-user decode remains memory-bandwidth bound on off-chip HBM.",
            "Retrying failed external tool calls without idempotent quorum receipts.",
        ],
        "theme_ids": [
            "efficient_ai_systems_and_hardware_codesign",
            "ai_infrastructure_training_and_serving",
            "distributed_consensus_parallel_silicon_and_production_ai",
        ],
        "roadmap": {
            "now_2w": "Benchmark regime-aware routing + shared prefix KV fabric + idempotent quorum handoffs in Fabric planner.",
            "next_90d": "Connect FabricOS `/fabric` plans directly into live RooflineOS Mission Control telemetry & hardware traces.",
            "north_star_12m": "Self-tuning serving & state fabric that auto-switches quantization, speculation, and disaggregation by live prefix load.",
        },
        "kill_gates": "Kill regime switching if KV migration adds >15 ms overhead or fails to beat the best static serving profile by >=20% goodput.",
    },
    {
        "id": "agent-os",
        "name": "AgentOS — Verifier-Caged Software Factories & Bounded Execution",
        "category": "Core Platform OS",
        "charter_docs": ["vision/00-PLATFORM-VISION.md", "vision/01-NORTH-STAR-AGENT-OS.md", "vision/14-PERSISTENT-PLATFORM-END-STATE.md"],
        "studio_routes": ["/agents", "/operations", "/"],
        "signal_desk_ui_modules": [
            "@mehtama1234/signal-desk-ui/agent (Agent, Approve, Feedback, Rubric, TaskParts)",
            "@mehtama1234/signal-desk-ui/boards (AgenticAudit, AgenticBudget, AgenticKillSwitch, Bets)",
            "@mehtama1234/signal-desk-ui/flow (Execution & Authority-Map DAGs)",
        ],
        "binding_limits": ["boundary_constraint", "incentive_or_proxy_gap"],
        "thesis": "Runs autonomous coding and operations agents inside least-privilege tool locks, authority maps, immutable replay cages, and formal property oracles—turning review from manual diff reading into verified invariant discharge.",
        "anti_patterns": [
            "Relying on probabilistic prompt-refusal guards instead of deterministic least-privilege tool locks.",
            "Generating 10x more PRs without automated property oracles or authority-map linting.",
        ],
        "theme_ids": [
            "ai_native_software_engineering",
            "autonomous_software_factories_and_ops",
            "end_to_end_ai_agents_systems_safety_and_trust",
            "strategic_agents_and_market_mechanisms",
            "collective_dynamics_and_phase_transitions",
        ],
        "roadmap": {
            "now_2w": "Enforce least-privilege tool locks + authority maps + TITO verified trace logging in durable AgentOS runs.",
            "next_90d": "Embed `@mehtama1234/signal-desk-ui/agent` approval & kill-switch boards into `/agents` and `/operations`.",
            "north_star_12m": "Closed-loop software & SRE factory with formal property oracles, truthful compute markets, and cascade early warnings.",
        },
        "kill_gates": "Kill formal-oracle authoring if invariant maintenance exceeds 3 engineer-days/module or auto-discharge falls below 60%.",
    },
    {
        "id": "world-action-os",
        "name": "World-Action OS — Compliant Embodied Control & 3D World Simulators",
        "category": "Domain Vertical North Star",
        "charter_docs": ["vision/00-PLATFORM-VISION.md"],
        "studio_routes": ["/labs", "/atlas"],
        "signal_desk_ui_modules": [
            "@mehtama1234/signal-desk-ui/vision (ControlGraphStage, ReflexTelemetryHUD, SensorSpectrumViewer, SplatViewport)",
            "@mehtama1234/signal-desk-ui/three (3D point-anchor & splat viewports)",
        ],
        "binding_limits": ["feedback_or_delay", "boundary_constraint"],
        "thesis": "Combines 4-step straight optimal-transport flow policies, soft impedance compliance, 3D persistent point scaffolds, and uncertainty-gated short MPC horizons so physical robots and driving simulators stay safe under contact jitter and rollout drift.",
        "anti_patterns": [
            "Running 50-step curved diffusion with rigid high-gain stiffness in contact-rich manipulation.",
            "Planning fixed long horizons (H=25) with uncalibrated world models that diverge quadratically.",
        ],
        "theme_ids": [
            "physical_ai_control_and_world_models",
            "world_models_industrial_verticals",
            "world_model_evaluation_and_economics",
            "generative_flows_sdes_and_embodied_manipulation",
        ],
        "roadmap": {
            "now_2w": "Validate 4-step OT flow + impedance compliance + async 2 Hz physics conservation probes in Zero-GPU sims.",
            "next_90d": "Wire `@mehtama1234/signal-desk-ui/vision` ReflexTelemetryHUD and SplatViewport into world-model eval labs.",
            "north_star_12m": "Real-time hardware-in-the-loop world-action stack with verifiable conservation probes and 3D scene permanence.",
        },
        "kill_gates": "Kill 3D point hybridization if loop-closure mismatch drop is <3x or if rare-event diversity collapses to static log replay.",
    },
    {
        "id": "autonomous-science-os",
        "name": "Autonomous Science OS — Symmetry-Guided Discovery & Wet-Lab Funnels",
        "category": "Domain Vertical North Star",
        "charter_docs": ["vision/00-PLATFORM-VISION.md"],
        "studio_routes": ["/labs", "/evidence"],
        "signal_desk_ui_modules": [
            "@mehtama1234/signal-desk-ui/boards (Concept, DeckMap, Flagship, Proof, Why)",
            "@mehtama1234/signal-desk-ui/charts (Active-learning funnel & hit-lift charts)",
        ],
        "binding_limits": ["sample_support", "information"],
        "thesis": "Embeds rotational equivariance, topological invariants, and negative wet-lab failure logging into active discovery funnels so sparse physical furnace and assay budgets yield >2x realized hits.",
        "anti_patterns": [
            "Training discovery models only on published positive hits while discarding failed bench/furnace outcomes.",
            "Ignoring SE(3) symmetry and topological conservation when discovering equations from noisy trajectories.",
        ],
        "theme_ids": [
            "representation_geometry_and_efficient_models",
            "scientific_discovery_and_structure_recovery",
            "ai_for_science_bio_and_materials",
        ],
        "roadmap": {
            "now_2w": "Quantify negative-label active-learning hit lift and invariant-filtered SINDy recovery at 12% noise.",
            "next_90d": "Integrate equivariant Koopman & wet-lab pass/fail ledgers into AtlasOS evidence intake.",
            "north_star_12m": "Closed-loop computational-to-wet-lab discovery OS with auditable negative-result provenance.",
        },
        "kill_gates": "Kill negative-label active filtering if realized physical hit lift is <1.5x per 100 furnace runs.",
    },
]


def main() -> int:
    tax = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    themes_by_id = {th["id"]: th for th in tax["themes"]}
    bet_results = json.loads(BET_RESULTS_PATH.read_text(encoding="utf-8")).get("by_slug", {}) if BET_RESULTS_PATH.exists() else {}
    bets = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(BETS_DIR.glob("*.json"))]
    papers = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(PAPERS_DIR.glob("*.json"))] if PAPERS_DIR.exists() else []

    assembled = []
    for spec in NORTH_STAR_SPECS:
        ns_id = spec["id"]
        ns_themes = [themes_by_id[tid] for tid in spec["theme_ids"] if tid in themes_by_id]
        ns_trend_slugs = [sub["slug"] for th in ns_themes for sub in th["subthemes"]]
        ns_trend_set = set(ns_trend_slugs)

        ns_papers = [
            {
                "slug": p["slug"],
                "title": p["title"],
                "lens": p["lens"],
                "fundamental_limit": p["fundamental_limit"],
                "core_claim": p["core_claim"],
            }
            for p in papers
            if ns_id in p.get("north_star_ids", [])
        ]

        ns_bets = []
        for b in bets:
            if set(b.get("related_trends", [])) & ns_trend_set:
                r = bet_results.get(b["slug"], {})
                ns_bets.append(
                    {
                        "slug": b["slug"],
                        "title": b["title"],
                        "verdict": r.get("verdict", "UNBENCHED"),
                        "summary": r.get("summary", b["hypothesis"]),
                    }
                )

        assembled.append(
            {
                **spec,
                "counts": {
                    "themes": len(ns_themes),
                    "trends": len(ns_trend_slugs),
                    "papers": len(ns_papers),
                    "bets": len(ns_bets),
                    "proceed_bets": sum(1 for b in ns_bets if b["verdict"] == "PROCEED"),
                    "watch_bets": sum(1 for b in ns_bets if b["verdict"] == "WATCH"),
                },
                "trend_slugs": ns_trend_slugs,
                "papers": ns_papers,
                "bets": ns_bets,
            }
        )

    payload = {
        "north_star_count": len(assembled),
        "total_papers": len(papers),
        "signal_desk_ui_package": "@mehtama1234/signal-desk-ui@0.4.0",
        "north_stars": assembled,
    }
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"build_vision_map: wrote {len(assembled)} Product North Stars ({len(papers)} papers linked) -> {OUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
