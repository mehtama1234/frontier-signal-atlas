#!/usr/bin/env python3
"""Build the Evidence-Pinned 11-Area Research SOTA, Startup Landscape, Patent & White-Space Dataset.

Covers:
  - All 8 Core AI, Systems, Robotics & Science Frontier Pillars
  - 3 Physical-World Verticals: Energy & Grid Control, Physical Sensing, Nature & Climate Tech

Outputs:
  - data/startup-patent-landscape.json
  - analysis/landscape/STARTUP_PATENT_SOTA_LANDSCAPE.md

Zero marketing cliches, zero circular why-words, zero assumed technical jargon.
All entries remain review_status="draft_awaiting_meaning_review" and claims_allowed=false.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT_MD_DIR = ROOT / "analysis" / "landscape"


AREAS: list[dict[str, Any]] = [
    {
        "id": "verifiable-reasoning-and-data-flywheels",
        "code": "AREA-01",
        "name": "Checkable Reasoning & Clean Data Loops",
        "short_name": "Verifiable Reasoning",
        "category": "Core AI",
        "binding_wall": "incentive_or_proxy_gap",
        "horizon_year": 2027,
        "maturity_stage": "Early Commercial",
        "crowding_score": 68,
        "white_space_value": 88,
        "patent_density": 48,
        "ip_whitespace_score": 82,
        "sota_today": "Multi-try reasoning checked by exact math, code, and test runners now beats much larger one-shot models on logic tasks.",
        "what_breaks_today": "Open-ended enterprise tasks (law, medicine, compliance) lack exact pass-fail checkers, so search loops game noisy scorers.",
        "startups_and_incumbents": [
            {"company": "OpenAI / Anthropic / DeepMind", "problem": "General multi-step reasoning", "uvp": "Large reasoning models paired with code and math verifiers.", "stage": "Incumbent"},
            {"company": "Scale AI / Surge / Mercor", "problem": "Expert grading data", "uvp": "Human domain specialists writing hard test rubrics and verifiable tasks.", "stage": "Growth"},
            {"company": "Harmonic / Lean Ecosystem", "problem": "Formal math and proof checking", "uvp": "Machine-checked proofs with zero silent logic errors.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Frontier labs hold process-reward and test-time search filings; most domain-specific executable verifier workflows remain unpatented.",
            "heavily_patented": "Generic chain-of-thought prompting, preference-model ranking, and synthetic text filtering.",
            "open_ip_whitespace": "Domain-specific executable audit ledgers (finance, tax, clinical rules) that seal every step with SHA-256 provenance.",
        },
        "white_spaces_and_gaps": "Vertical pass-fail verifier factories for regulated industries where a human-audited pass-fail rule replaces vague style scores.",
        "sources": [
            "https://research.google/blog/grounding-ai-agents-in-biological-reality-building-blocks-for-autonomous-wet-labs/",
            "whitepapers/wp-01-verifiable-reasoning-and-data-flywheels.md",
        ],
    },
    {
        "id": "memory-bandwidth-serving-and-hardware-codesign",
        "code": "AREA-02",
        "name": "Memory-First Serving & Custom AI Chips",
        "short_name": "Serving & Silicon",
        "category": "Infrastructure",
        "binding_wall": "waiting_or_movement",
        "horizon_year": 2027,
        "maturity_stage": "Scaling Fast",
        "crowding_score": 84,
        "white_space_value": 82,
        "patent_density": 86,
        "ip_whitespace_score": 44,
        "sota_today": "4-bit weight packing, split prompt-reading vs. word-writing clusters, and wafer-scale or on-chip SRAM accelerators cut wait time 4x–10x.",
        "what_breaks_today": "Long multi-turn agent sessions blow up saved conversation memory, leaving expensive clusters bottlenecked by memory wires and network handoffs.",
        "startups_and_incumbents": [
            {"company": "Cerebras (WSE-3)", "problem": "Off-chip memory wire slowdown", "uvp": "Wafer-scale chip keeps huge memory right next to math units ($510M 2025 rev).", "stage": "Public"},
            {"company": "Groq (LPU)", "problem": "Predictable ultra-fast word streaming", "uvp": "Deterministic on-chip memory architecture; $20B non-exclusive license to NVIDIA.", "stage": "Growth / Licensed"},
            {"company": "Inferact (vLLM) / Together AI", "problem": "Wasted GPU capacity during live serving", "uvp": "Paged memory packing and high-throughput serving runtimes ($150M seed for Inferact).", "stage": "Startup / Growth"},
            {"company": "Etched / d-Matrix / SambaNova", "problem": "Energy and cost per served word", "uvp": "Specialized transformer chips and in-memory compute for high-volume serving.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "NVIDIA, Cerebras, Groq, AMD, and TSMC hold dense silicon packaging, interconnect, and systolic-array patents.",
            "heavily_patented": "Chip-level matrix-multiply units, HBM stacking, and low-bit hardware datapaths.",
            "open_ip_whitespace": "Workload-aware serving routers that switch precision, memory tier, and batch size dynamically per user latency budget.",
        },
        "white_spaces_and_gaps": "Hardware-agnostic serving planners that cut live serving bills 3x–4x without forcing companies to rewrite apps for one custom chip.",
        "sources": [
            "https://www.opencurious.com/ai-inference-companies",
            "https://newmarketpitch.com/blogs/news/ai-inference-chips-growing-startup",
        ],
    },
    {
        "id": "world-models-and-embodied-physical-control",
        "code": "AREA-03",
        "name": "3D World Models & Contact-Safe Robotics",
        "short_name": "World Models & Robotics",
        "category": "Physical AI",
        "binding_wall": "boundary_constraint",
        "horizon_year": 2029,
        "maturity_stage": "Early Pilots",
        "crowding_score": 76,
        "white_space_value": 92,
        "patent_density": 62,
        "ip_whitespace_score": 78,
        "sota_today": "Robot foundation models and 3D spatial world models control dexterous hands and mobile platforms across cluttered real-world tasks.",
        "what_breaks_today": "Video-first predictors ignore solid contact forces; small millimeter slips jam stiff arms or cause unsafe collisions on factory floors.",
        "startups_and_incumbents": [
            {"company": "Physical Intelligence / Skild AI", "problem": "One brain across many robot bodies", "uvp": "General robot foundation models trained on broad manipulation data.", "stage": "Growth"},
            {"company": "World Labs (acquired by AMD)", "problem": "Persistent 3D spatial understanding", "uvp": "Spatial world models that keep 3D object geometry steady over time.", "stage": "Acquired (Nov 2026)"},
            {"company": "Figure AI / 1X Technologies", "problem": "General-purpose warehouse and home labor", "uvp": "Full-stack humanoid hardware paired with vision-to-action policies.", "stage": "Growth"},
            {"company": "Field AI / Moonlake AI", "problem": "Safe off-road autonomy and realistic training sims", "uvp": "Risk-aware field autonomy and physics-grounded simulation environments.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Boston Dynamics, Tesla, Fanuc, and ABB hold mechanical actuator patents; Physical AI startups are racing to file sensor-to-action IP.",
            "heavily_patented": "Humanoid joint mechanics, classical inverse kinematics, and autonomous driving perception pipelines.",
            "open_ip_whitespace": "Runtime contact-force safety shields and uncertainty-gated short-horizon controllers that certify motions before motor execution.",
        },
        "white_spaces_and_gaps": "Hardware-agnostic safety-certification middleware that guarantees zero hard-limit crashes so insurers can underwrite live robot fleets.",
        "sources": [
            "https://www.opencurious.com/explore-physical-ai",
            "https://www.therobotreport.com/physical-ai-race-will-be-won-in-patent-office/",
        ],
    },
    {
        "id": "ai-native-software-factories-and-vericoding",
        "code": "AREA-04",
        "name": "Checked Code Factories & Automated Verification",
        "short_name": "Vericoding & Factories",
        "category": "Software",
        "binding_wall": "boundary_constraint",
        "horizon_year": 2027,
        "maturity_stage": "Mainstream Early",
        "crowding_score": 88,
        "white_space_value": 80,
        "patent_density": 54,
        "ip_whitespace_score": 70,
        "sota_today": "AI coding tool spend topped $13B in 2026; agents generate full pull requests, migrations, and test suites across large repositories.",
        "what_breaks_today": "Roughly 1 in 3 AI-generated code samples ships with a security flaw or logic bug, overwhelming human reviewers and spiking outages.",
        "startups_and_incumbents": [
            {"company": "Snyk / Semgrep / Checkmarx", "problem": "Insecure AI-written code entering production", "uvp": "Automated static scanning and custom security rules across pull requests.", "stage": "Incumbent / Growth"},
            {"company": "Socket / Endor Labs", "problem": "Hallucinated or poisoned open-source packages", "uvp": "Dependency reachability and supply-chain blocking before merge.", "stage": "Startup"},
            {"company": "Pixee / Mobb / Cycode", "problem": "Security alert backlogs nobody fixes", "uvp": "Automated verified security patches opened directly as pull requests.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "GitHub/Microsoft, Snyk, and Checkmarx hold code-scanning and static-analysis filings; formal-spec verification for AI diffs is wide open.",
            "heavily_patented": "IDE autocomplete UX, static pattern scanners, and vulnerability signature matching.",
            "open_ip_whitespace": "Specification-first proof airlocks that verify business invariants and blast-radius bounds on AI code changes before human review.",
        },
        "white_spaces_and_gaps": "End-to-end 'vericoding' airlocks that prove an AI edit preserves database, billing, and permission invariants—not just syntax.",
        "sources": [
            "https://konghq.com/blog/enterprise/how-to-manage-and-secure-ai-coding-agents",
            "https://nexusvoidai.com/blog/best-ai-code-security-tools-2026",
        ],
    },
    {
        "id": "alignment-interpretability-and-tool-safety",
        "code": "AREA-05",
        "name": "Agent Tool Firewalls & Non-Human Identity",
        "short_name": "Agent Security & IAM",
        "category": "Security",
        "binding_wall": "incentive_or_proxy_gap",
        "horizon_year": 2027,
        "maturity_stage": "Urgent Adoption",
        "crowding_score": 64,
        "white_space_value": 94,
        "patent_density": 42,
        "ip_whitespace_score": 86,
        "sota_today": "Runtime tool-call firewalls and dedicated non-human identity brokers enforce per-action permissions outside the language model.",
        "what_breaks_today": "52% of enterprises reported an agent security or privacy incident in 2026 because outside text can still hijack shared prompt streams.",
        "startups_and_incumbents": [
            {"company": "Aembit / Oasis Security / Entro", "problem": "Agents holding overly broad permanent API keys", "uvp": "Short-lived, context-checked credentials for non-human agent workloads.", "stage": "Startup"},
            {"company": "Astrix Security (Cisco) / Veza (ServiceNow)", "problem": "Shadow agent access across SaaS apps", "uvp": "Authorization graph mapping what every human and AI agent can touch.", "stage": "Acquired / Growth"},
            {"company": "Prompt Security", "problem": "Prompt injection and unsafe live tool calls", "uvp": "Runtime inspection and policy blocking at the agent-to-tool boundary.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Okta, Microsoft, Cisco, and CyberArk hold human IAM patents; cryptographic capability-escrow for autonomous agents is still early.",
            "heavily_patented": "Single sign-on (SSO), static role-based access control, and keyword content filters.",
            "open_ip_whitespace": "Hardware-enforced capability escrow cages that require deterministic policy proof and rollback receipts before any high-impact tool write.",
        },
        "white_spaces_and_gaps": "Deterministic action-escrow and instant rollback control planes that let CISOs safely unlock autonomous payments and data edits.",
        "sources": [
            "https://aembit.io/blog/ranking-the-top-10-ai-agent-identity-security-vendors-for-2026/",
            "https://alicelabs.ai/en/insights/ai-agent-security-risks",
        ],
    },
    {
        "id": "geometry-invariants-and-scientific-discovery",
        "code": "AREA-06",
        "name": "Virtual Cells, Drug Design & Closed-Loop Labs",
        "short_name": "Bio & Materials Labs",
        "category": "Science & Bio",
        "binding_wall": "sample_support",
        "horizon_year": 2029,
        "maturity_stage": "Clinical & Lab Pilots",
        "crowding_score": 72,
        "white_space_value": 90,
        "patent_density": 74,
        "ip_whitespace_score": 68,
        "sota_today": "Physics-aware structure models predict binding affinity and cell responses while automated wet labs synthesize and test candidates in closed loops.",
        "what_breaks_today": "Unconstrained models hallucinate molecules that cannot be synthesized; published datasets omit failed lab runs, wasting bench budgets.",
        "startups_and_incumbents": [
            {"company": "Isomorphic Labs", "problem": "Slow, costly small-molecule drug design", "uvp": "Next-generation binding prediction backed by $2.1B Series B and pharma deals.", "stage": "Growth"},
            {"company": "Insilico Medicine / Generate:Biomedicines", "problem": "Moving AI-designed drugs into real human trials", "uvp": "Clinical-stage pipelines (Phase IIa/III) proving real biological efficacy.", "stage": "Public / Late"},
            {"company": "Recursion / Xaira Therapeutics", "problem": "Sparse, noisy biological measurements", "uvp": "Massive automated wet-lab phenomics paired with foundation biology models.", "stage": "Public / Growth"},
            {"company": "Rivercell", "problem": "Predicting how human cells react to new drugs", "uvp": "AI Virtual Cell models ($25M seed, Oct 2026) to cut late-stage trial failure.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Pharma majors, Isomorphic, Recursion, and IBM/Google hold composition-of-matter and expert-in-the-loop materials patents (e.g., US12135927B2, US12347530B2).",
            "heavily_patented": "Specific drug molecules (composition of matter) and standard organ-on-chip hardware.",
            "open_ip_whitespace": "Negative-result (failed-run) active-learning loops and human-conception audit trails that satisfy Federal Circuit AI-inventorship patent rules.",
        },
        "white_spaces_and_gaps": "Failed-experiment data exchanges and closed-loop synthesis verifiers that double physical oven and wet-lab hit rates.",
        "sources": [
            "https://visionlifesciences.com/insights/ai-drug-discovery-companies",
            "https://patents.google.com/patent/US12135927B2/en",
            "https://www.goodwinlaw.com/en/insights/publications/2025/12/insights-lifesciences-ip-ai-drug-discovery-tests-the-limits-of-patent-law",
        ],
    },
    {
        "id": "strategic-agents-markets-and-collective-cascades",
        "code": "AREA-07",
        "name": "Multi-Agent Markets, Escrow & Crash Brakes",
        "short_name": "Agent Markets & Risk",
        "category": "Markets & Ops",
        "binding_wall": "feedback_or_delay",
        "horizon_year": 2028,
        "maturity_stage": "Emerging",
        "crowding_score": 32,
        "white_space_value": 89,
        "patent_density": 35,
        "ip_whitespace_score": 88,
        "sota_today": "Automated procurement, ad bidding, and agent-to-agent commerce are emerging, with early escrow deposits and rate limits to curb bot spam.",
        "what_breaks_today": "Thousands of agents sharing the same base model react in lockstep to delayed prices, triggering flash crashes or unintended price collusion.",
        "startups_and_incumbents": [
            {"company": "Stripe / Visa / Mastercard (Agentic Commerce)", "problem": "Authenticated payments by AI agents", "uvp": "Tokenized payment rails with spend caps and dispute rules for shopping agents.", "stage": "Incumbent"},
            {"company": "Cloudflare / Akamai (Bot Governance)", "problem": "Uncontrolled scraping and bot traffic floods", "uvp": "Verified agent identity and pay-per-crawl metering at the network edge.", "stage": "Incumbent"},
            {"company": "Early Agent-Clearinghouse Startups", "problem": "No escrow or penalty for flaky agent quotes", "uvp": "Programmable commitment vaults and multi-agent stress-test simulators.", "stage": "Early Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Financial exchanges hold classical circuit-breaker patents; multi-agent AI cascade detection and escrow clearinghouses are largely open.",
            "heavily_patented": "High-frequency order-book matching and legacy credit-card fraud scoring.",
            "open_ip_whitespace": "Early-warning synchronization detectors (critical slowing down) and programmable escrow clearing protocols for agent swarms.",
        },
        "white_spaces_and_gaps": "Mandatory multi-agent stress-testing and clearinghouse software for marketplaces, ad exchanges, and automated B2B procurement.",
        "sources": [
            "whitepapers/wp-07-strategic-agents-markets-and-collective-cascades.md",
            "https://www.weforum.org/stories/artificial-intelligence/ai-guardrails-adopt-ai-agents-safely",
        ],
    },
    {
        "id": "information-convexity-causality-and-quorum-ops",
        "code": "AREA-08",
        "name": "Causal Proof & Majority-Vote Agent State",
        "short_name": "Causal & Quorum Ops",
        "category": "Core Systems",
        "binding_wall": "information",
        "horizon_year": 2028,
        "maturity_stage": "Early Commercial",
        "crowding_score": 40,
        "white_space_value": 86,
        "patent_density": 46,
        "ip_whitespace_score": 80,
        "sota_today": "Controlled causal experimentation platforms and durable workflow engines separate true cause from log noise and prevent duplicate agent writes.",
        "what_breaks_today": "Teams tune live agents on biased observational dashboards and suffer duplicate charges or split-brain state when retries cross network drops.",
        "startups_and_incumbents": [
            {"company": "Temporal / Restate", "problem": "Multi-step workflows failing mid-flight", "uvp": "Durable execution logs that resume crashed agent tasks cleanly.", "stage": "Growth / Startup"},
            {"company": "Statsig / Eppo (Datadog)", "problem": "Shipping product changes on noisy correlations", "uvp": "Automated controlled experimentation and metric guardrails.", "stage": "Growth / Acquired"},
            {"company": "CockroachDB / FoundationDB", "problem": "Split-brain database corruption", "uvp": "Strict majority-vote consensus keeping shared state consistent across outages.", "stage": "Growth"},
        ],
        "patent_landscape": {
            "key_holders": "Cloud hyperscalers hold distributed consensus infrastructure patents; causal-DAG evaluation gates for AI agents remain wide open.",
            "heavily_patented": "Classical Paxos/Raft storage engines and generic A/B web-testing UIs.",
            "open_ip_whitespace": "Automated collider-bias detectors and exact-once majority-vote commit ledgers built specifically for multi-agent tool calls.",
        },
        "white_spaces_and_gaps": "Causal-audit and exact-once state layers that stop agents from double-executing financial or operational actions during outages.",
        "sources": [
            "whitepapers/wp-08-information-convexity-causality-and-quorum-ops.md",
            "prototypes/causal_dag_eval_engine.py",
        ],
    },
    {
        "id": "energy-grid-and-power-control",
        "code": "AREA-09",
        "name": "800 VDC AI Power & Grid-Forming Control",
        "short_name": "Energy & Grid Control",
        "category": "Physical Vertical",
        "binding_wall": "boundary_constraint",
        "horizon_year": 2028,
        "maturity_stage": "Rapid Deployment",
        "crowding_score": 52,
        "white_space_value": 95,
        "patent_density": 78,
        "ip_whitespace_score": 74,
        "sota_today": "In-row 800 VDC power sidecars (400–900 kW per rack), GaN step-down converters, and grid-forming inverters stabilize megawatt AI loads.",
        "what_breaks_today": "Grid connection queues take 5+ years, copper losses soar at 400+ kW per rack, and sudden AI training spikes destabilize local grid frequency.",
        "startups_and_incumbents": [
            {"company": "Vertiv (PowerDirect 5000) / Delta / Schneider", "problem": "Delivering 400–900 kW per AI rack safely", "uvp": "In-row AC-to-800 VDC sidecars that drop into existing data-center rows.", "stage": "Incumbent"},
            {"company": "Emerald AI", "problem": "Utilities refusing new data-center hookups", "uvp": "Software that flexes AI compute load in real time to protect grid stability.", "stage": "Startup"},
            {"company": "Fervo Energy / Capstone + MG4AI", "problem": "24/7 firm power independent of slow grids", "uvp": "Enhanced geothermal baseload and turnkey behind-the-meter 800 VDC power blocks.", "stage": "Growth / Startup"},
        ],
        "patent_landscape": {
            "key_holders": "GE Vernova, TMEIC, ABB, Vestas, and Siemens Gamesa hold the top share of grid-forming inverter patents (PatSnap 2026); power semis lead GaN step-down IP.",
            "heavily_patented": "Inverter power electronics, high-voltage switchgear, and legacy utility SCADA.",
            "open_ip_whitespace": "Weather-coupled software controllers that co-schedule GPU training ramps with 800 VDC battery buffers and local grid frequency.",
        },
        "white_spaces_and_gaps": "Co-designed compute-and-power orchestration software linking GPU job schedulers directly to 800 VDC battery and grid-forming controls.",
        "sources": [
            "https://www.insidedeeptech.com/800-vdc-power-distribution-ai-data-centers-full-guide/",
            "https://eureka.patsnap.com/resources/blog/rd-blog/grid-forming-inverter-patent-landscape/",
            "https://explainx.ai/blog/top-10-ai-climate-tech-startups-2026",
        ],
    },
    {
        "id": "physical-sensing-and-new-senses",
        "code": "AREA-10",
        "name": "Tactile Skin, Silicon Photonics & 4D Radar",
        "short_name": "Physical Sensing",
        "category": "Physical Vertical",
        "binding_wall": "information",
        "horizon_year": 2029,
        "maturity_stage": "Inflection Point",
        "crowding_score": 45,
        "white_space_value": 91,
        "patent_density": 70,
        "ip_whitespace_score": 76,
        "sota_today": "Vision-based deformable tactile skin, solid-state LiDAR (MEMS/OPA), 4D imaging radar, and silicon photonics capture touch, force, and depth directly.",
        "what_breaks_today": "Camera-only robots cannot feel slip, texture, or hidden contact forces; brittle tactile skins wear out quickly in industrial grippers.",
        "startups_and_incumbents": [
            {"company": "Proception (YC) / GelSight", "problem": "Robots dropping or crushing fragile objects", "uvp": "High-resolution deformable touch sensors and dexterous robotic hands.", "stage": "Startup"},
            {"company": "Tesla Robotics (Touch IP)", "problem": "Scalable multi-pixel touch on humanoid hands", "uvp": "Flexible multi-region contact skin patent filings for closed-loop grasping.", "stage": "Incumbent"},
            {"company": "Ayar Labs / Lightmatter / Celestial AI", "problem": "Copper wire speed and heat walls in AI racks", "uvp": "Silicon photonics moving data with light instead of electrical copper traces.", "stage": "Growth"},
        ],
        "patent_landscape": {
            "key_holders": "Automotive Tier-1s and foundries hold 4D radar, solid-state LiDAR, and silicon photonics IP (KnowMade & PatSnap 2026); tactile AI fusion is surging.",
            "heavily_patented": "LiDAR beam steering (MEMS/OPA), standard CMOS cameras, and optical transceivers.",
            "open_ip_whitespace": "Durable self-calibrating tactile skin fused with low-latency neuromorphic slip detectors for unstructured manufacturing and surgery.",
        },
        "white_spaces_and_gaps": "Field-replaceable tactile sensor modules with plug-and-play force calibration that any robot arm can adopt in minutes.",
        "sources": [
            "https://eureka.patsnap.com/resources/blog/articles/tactile-sensing-patent-landscape-2026-key-innovators/",
            "https://www.knowmade.com/technology-news/semiconductor-news/sensing-imaging-news/mapping-the-global-patent-landscape-of-4d-imaging-radar-in-autonomous-driving/",
            "https://www.humanoidsdaily.com/news/tesla-patent-flexible-touch-sensors-robot-hands",
        ],
    },
    {
        "id": "nature-climate-and-earth-systems",
        "code": "AREA-11",
        "name": "Earth Digital Twins, Weather & Climate Intelligence",
        "short_name": "Nature & Climate",
        "category": "Physical Vertical",
        "binding_wall": "sample_support",
        "horizon_year": 2028,
        "maturity_stage": "Enterprise Adoption",
        "crowding_score": 48,
        "white_space_value": 87,
        "patent_density": 58,
        "ip_whitespace_score": 79,
        "sota_today": "AI weather models and Earth digital twins (ECMWF DestinE, NVIDIA Earth-2) run 1,000x faster than classical physics solvers for extreme-event prediction.",
        "what_breaks_today": "Purely data-driven weather models underestimate unseen tail extremes (record heat domes, flash floods) and lack verifiable local ground truth.",
        "startups_and_incumbents": [
            {"company": "Tomorrow.io / ClimaSens", "problem": "Sudden extreme weather disrupting airlines and grids", "uvp": "Proprietary weather satellite constellations fused with AI local forecasting.", "stage": "Growth"},
            {"company": "GHGSat / Kayrros", "problem": "Unmeasured methane leaks and industrial emissions", "uvp": "High-resolution satellite sensing that pinpoints facility-level leaks.", "stage": "Growth"},
            {"company": "Overstory / Watershed", "problem": "Wildfire grid risk and audited carbon accounting", "uvp": "Satellite vegetation intelligence for utilities and audit-grade emissions ledgers.", "stage": "Growth"},
        ],
        "patent_landscape": {
            "key_holders": "Weather platforms, satellite operators, and cloud labs hold AI forecasting filings (PatSnap 2026: 26% long-range climate sim, 18% hazard attribution).",
            "heavily_patented": "Satellite spectrometer hardware and standard numerical weather assimilation.",
            "open_ip_whitespace": "Physics-constrained extreme-tail predictors tied directly to parametric insurance payouts and automated utility wildfire shutoffs.",
        },
        "white_spaces_and_gaps": "Verifiable local micro-climate and wildfire/flood risk engines calibrated for insurers, utilities, and agricultural supply chains.",
        "sources": [
            "https://explainx.ai/blog/top-10-ai-climate-tech-startups-2026",
            "https://eureka.patsnap.com/resources/blog/rd-blog/ai-climate-modeling-technology-2026-patsnap-eureka/",
            "https://www.eurekalert.org/news-releases/1114783",
        ],
    },
]


def render_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# Frontier Signal Atlas — 11-Area Research SOTA, Startup Landscape, Patents & White-Space Survey",
        "",
        "> **Review Gate:** `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Coverage:** 11 Frontier Areas (8 Core AI/Systems/Robotics/Science + 3 Physical Verticals: Energy, Sensing, Nature/Climate)",
        "",
        "## Executive Summary Matrix",
        "",
        "| Code | Frontier Area | Binding Wall | Horizon | Crowding | White Space | Patent Density | Open IP Wedge |",
        "|---|---|---|---|---:|---:|---:|---:|",
    ]
    for a in payload["areas"]:
        lines.append(
            f"| **{a['code']}** | {a['name']} | `{a['binding_wall']}` | {a['horizon_year']} | "
            f"{a['crowding_score']}/100 | **{a['white_space_value']}/100** | {a['patent_density']}/100 | **{a['ip_whitespace_score']}/100** |"
        )
    lines.append("")
    for a in payload["areas"]:
        lines.extend([
            f"---",
            f"## {a['code']}: {a['name']} (`{a['category']}` · `{a['binding_wall']}`)",
            "",
            f"- **SOTA Today:** {a['sota_today']}",
            f"- **What Still Breaks:** {a['what_breaks_today']}",
            f"- **True White Space & Gap:** {a['white_spaces_and_gaps']}",
            "",
            "### Real Startups & Incumbents (Problems & Unique Value Propositions)",
            "",
            "| Company | Problem Solved | Unique Value Proposition | Stage |",
            "|---|---|---|---|",
        ])
        for s in a["startups_and_incumbents"]:
            lines.append(f"| **{s['company']}** | {s['problem']} | {s['uvp']} | `{s['stage']}` |")
        pl = a["patent_landscape"]
        lines.extend([
            "",
            "### Patent & IP Landscape",
            "",
            f"- **Key Patent Holders:** {pl['key_holders']}",
            f"- **Heavily Patented:** {pl['heavily_patented']}",
            f"- **Open IP White Space:** {pl['open_ip_whitespace']}",
            "",
            "### Pinned Sources",
            "",
        ])
        for src in a["sources"]:
            lines.append(f"- `{src}`")
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MD_DIR.mkdir(parents=True, exist_ok=True)

    payload = {
        "area_count": len(AREAS),
        "core_ai_areas": sum(1 for a in AREAS if a["category"] != "Physical Vertical"),
        "physical_vertical_areas": sum(1 for a in AREAS if a["category"] == "Physical Vertical"),
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "areas": AREAS,
    }
    json_bytes = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    out_json = DATA_DIR / "startup-patent-landscape.json"
    out_json.write_bytes(json_bytes)

    out_md = OUT_MD_DIR / "STARTUP_PATENT_SOTA_LANDSCAPE.md"
    out_md.write_text(render_markdown(payload), encoding="utf-8")

    sha = hashlib.sha256(json_bytes).hexdigest()[:16]
    print(f"build_startup_landscape: wrote {len(AREAS)} areas (sha256:{sha}) -> {out_json} & {out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
