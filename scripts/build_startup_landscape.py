#!/usr/bin/env python3
"""Build the Evidence-Pinned 11-Area Plain-Language Research, Startup, Patent & White-Space Dataset.

Strict Editorial Standard:
  - Zero cliches, zero jargon, zero unexplained acronyms, ZERO analogies.
  - Everyday words anyone with no technical background can understand.
  - Direct cause-and-effect explanations grounded in verified 2025-2026 sources.
  - All records remain review_status="draft_awaiting_meaning_review" and claims_allowed=false.

Outputs:
  - data/startup-patent-landscape.json
  - analysis/landscape/STARTUP_PATENT_SOTA_LANDSCAPE.md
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
        "name": "Checked Thinking & Clean Learning Loops",
        "short_name": "Checked Thinking",
        "category": "Core AI",
        "binding_wall": "incentive_or_proxy_gap",
        "wall_plain": "Loose Score vs. Real Goal",
        "horizon_year": 2027,
        "maturity_stage": "Early Commercial",
        "crowding_score": 68,
        "white_space_value": 88,
        "patent_density": 48,
        "ip_whitespace_score": 82,
        "sota_today": "Programs that try several answers and check each one with an exact pass-fail test now beat much larger programs on math and code.",
        "what_breaks_today": "Work in law, medicine, and finance rarely has an automatic pass-fail test, so programs chase smooth wording instead of true facts.",
        "fix_step": "Build exact pass-fail rule checkers for each industry before saving answers.",
        "startups_and_incumbents": [
            {"company": "OpenAI / Anthropic / DeepMind", "problem": "Multi-step errors in long answers", "uvp": "Programs that think through extra steps and run built-in math and code checks.", "stage": "Incumbent"},
            {"company": "Scale AI / Surge / Mercor", "problem": "No reliable grading rules for hard jobs", "uvp": "Human specialists writing strict grading checklists for real office and lab tasks.", "stage": "Growth"},
            {"company": "Harmonic / Lean Ecosystem", "problem": "Hidden logic mistakes in proofs", "uvp": "Step-by-step computer proof checkers that reject every unproved jump.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Large labs hold patents on step-scoring methods; exact industry rule checkers remain mostly open.",
            "heavily_patented": "General answer ranking and simple text filtering.",
            "open_ip_whitespace": "Exact pass-fail audit logs for tax, legal, and medical rules that record every checked step.",
        },
        "white_spaces_and_gaps": "Exact pass-fail checking tools for regulated industries where one hidden mistake costs real money.",
        "sources": [
            "https://research.google/blog/grounding-ai-agents-in-biological-reality-building-blocks-for-autonomous-wet-labs/",
            "whitepapers/wp-01-verifiable-reasoning-and-data-flywheels.md",
        ],
    },
    {
        "id": "memory-bandwidth-serving-and-hardware-codesign",
        "code": "AREA-02",
        "name": "Faster Chip Memory & Lower Running Costs",
        "short_name": "Chip Memory & Speed",
        "category": "Infrastructure",
        "binding_wall": "waiting_or_movement",
        "wall_plain": "Waiting on Memory Wires",
        "horizon_year": 2027,
        "maturity_stage": "Scaling Fast",
        "crowding_score": 84,
        "white_space_value": 82,
        "patent_density": 86,
        "ip_whitespace_score": 44,
        "sota_today": "Storing numbers with fewer digits, grouping many users together, and keeping memory right next to math units cuts wait time 4x to 10x.",
        "what_breaks_today": "Long back-and-forth sessions pile up huge saved notes, forcing fast computer chips to sit idle while waiting on narrow memory wires.",
        "fix_step": "Pack stored numbers tightly and route traffic to keep math units busy.",
        "startups_and_incumbents": [
            {"company": "Cerebras", "problem": "Slow wires between memory and processor", "uvp": "Giant single-wafer chip that holds memory directly beside the math circuits ($510M 2025 revenue).", "stage": "Public"},
            {"company": "Groq", "problem": "Slow, unpredictable word-by-word replies", "uvp": "Custom chip built for steady on-chip memory speed ($20B non-exclusive license with NVIDIA).", "stage": "Licensed"},
            {"company": "Inferact (vLLM) / Together AI", "problem": "Wasted chip capacity on live traffic", "uvp": "Tight memory packing and user-grouping software ($150M seed for Inferact).", "stage": "Startup"},
            {"company": "Etched / d-Matrix / SambaNova", "problem": "High electricity and dollar cost per answer", "uvp": "Specialized chips wired specifically for running modern language programs.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "NVIDIA, Cerebras, Groq, AMD, and TSMC hold dense patents on chip layout, stacking, and fast interconnects.",
            "heavily_patented": "Chip math arrays, stacked memory hardware, and custom silicon circuits.",
            "open_ip_whitespace": "Smart routing software that picks the cheapest chip, number size, and user batch automatically.",
        },
        "white_spaces_and_gaps": "Chip-neutral routing software that cuts live running bills 3x to 4x without locking a company into one chip maker.",
        "sources": [
            "https://www.opencurious.com/ai-inference-companies",
            "https://newmarketpitch.com/blogs/news/ai-inference-chips-growing-startup",
        ],
    },
    {
        "id": "world-models-and-embodied-physical-control",
        "code": "AREA-03",
        "name": "3D Physical Maps & Contact-Safe Robots",
        "short_name": "3D Maps & Robots",
        "category": "Physical AI",
        "binding_wall": "boundary_constraint",
        "wall_plain": "Hard Physical Limits",
        "horizon_year": 2029,
        "maturity_stage": "Early Pilots",
        "crowding_score": 76,
        "white_space_value": 92,
        "patent_density": 62,
        "ip_whitespace_score": 78,
        "sota_today": "General robot programs and steady 3D maps now let arms and walking machines handle messy shelves and varied objects.",
        "what_breaks_today": "Video-only programs ignore solid contact force; tiny millimeter slips jam stiff arms or cause costly collisions on factory floors.",
        "fix_step": "Add hard force ceilings and live camera checks before every motor move.",
        "startups_and_incumbents": [
            {"company": "Physical Intelligence / Skild AI", "problem": "Writing new code for every robot task", "uvp": "One general control brain trained across many different robot bodies.", "stage": "Growth"},
            {"company": "World Labs (acquired by AMD)", "problem": "Objects vanishing when cameras move", "uvp": "Steady 3D maps that remember solid shapes from every angle.", "stage": "Acquired (Nov 2026)"},
            {"company": "Figure AI / 1X Technologies", "problem": "Labor shortages in warehouses and factories", "uvp": "Two-legged robot hardware paired with direct vision-to-motion control.", "stage": "Growth"},
            {"company": "Field AI / Moonlake AI", "problem": "Unsafe motion outdoors and slow training", "uvp": "Risk-aware outdoor steering and physics-checked training simulators.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Boston Dynamics, Tesla, Fanuc, and ABB hold mechanical joint patents; new startups are filing sensor-to-action patents fast.",
            "heavily_patented": "Robot joint hardware, classical arm math, and basic self-driving camera pipelines.",
            "open_ip_whitespace": "Live force-limit safety shields that check and block unsafe commands before motors move.",
        },
        "white_spaces_and_gaps": "Independent safety software that proves a robot cannot exceed safe force limits so insurers can cover live fleets.",
        "sources": [
            "https://www.opencurious.com/explore-physical-ai",
            "https://www.therobotreport.com/physical-ai-race-will-be-won-in-patent-office/",
        ],
    },
    {
        "id": "ai-native-software-factories-and-vericoding",
        "code": "AREA-04",
        "name": "Checked Code Factories & Bug Gates",
        "short_name": "Checked Code",
        "category": "Software",
        "binding_wall": "boundary_constraint",
        "wall_plain": "Hard Logic & Rule Limits",
        "horizon_year": 2027,
        "maturity_stage": "Mainstream Early",
        "crowding_score": 88,
        "white_space_value": 80,
        "patent_density": 54,
        "ip_whitespace_score": 70,
        "sota_today": "Companies spent over $13B on coding helpers in 2026; automated tools now write whole features, upgrades, and tests.",
        "what_breaks_today": "About 1 in 3 AI-written code samples contains a security flaw or quiet bug, flooding human reviewers and causing live outages.",
        "fix_step": "Run automated tests, permission rules, and proof gates before humans review code.",
        "startups_and_incumbents": [
            {"company": "Snyk / Semgrep / Checkmarx", "problem": "Flawed AI code reaching live servers", "uvp": "Automated code scanners that block known security flaws before release.", "stage": "Incumbent"},
            {"company": "Socket / Endor Labs", "problem": "Fake or unsafe third-party code libraries", "uvp": "Automatic checks that block malicious or unused software packages.", "stage": "Startup"},
            {"company": "Pixee / Mobb / Cycode", "problem": "Long security alert lists nobody fixes", "uvp": "Automated tools that write and test the actual security repair.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Microsoft/GitHub, Snyk, and Checkmarx hold pattern-scanning patents; rule-proof gates for AI edits remain open.",
            "heavily_patented": "Editor autocomplete screens and fixed bug-pattern scanners.",
            "open_ip_whitespace": "Automated rule-checking gates that prove a code edit cannot break billing, data, or access rules.",
        },
        "white_spaces_and_gaps": "Automated verification rooms that prove every AI code change obeys real business rules before a human spends time reading it.",
        "sources": [
            "https://konghq.com/blog/enterprise/how-to-manage-and-secure-ai-coding-agents",
            "https://nexusvoidai.com/blog/best-ai-code-security-tools-2026",
        ],
    },
    {
        "id": "alignment-interpretability-and-tool-safety",
        "code": "AREA-05",
        "name": "Tool Permission Locks & Program Identity",
        "short_name": "Tool Safety & Locks",
        "category": "Security",
        "binding_wall": "incentive_or_proxy_gap",
        "wall_plain": "Loose Score vs. Real Goal",
        "horizon_year": 2027,
        "maturity_stage": "Urgent Adoption",
        "crowding_score": 64,
        "white_space_value": 94,
        "patent_density": 42,
        "ip_whitespace_score": 86,
        "sota_today": "Live permission firewalls and short-lived access keys now check every action an automated assistant tries to take.",
        "what_breaks_today": "52% of surveyed companies had an AI-assistant security or privacy incident in 2026 because hidden outside text can trick assistants.",
        "fix_step": "Lock tool permissions outside the text program with instant undo switches.",
        "startups_and_incumbents": [
            {"company": "Aembit / Oasis Security / Entro", "problem": "Assistants holding wide permanent passwords", "uvp": "Temporary, task-specific access keys checked on every action.", "stage": "Startup"},
            {"company": "Astrix (Cisco) / Veza (ServiceNow)", "problem": "Unknown automated programs accessing company data", "uvp": "Clear map of exactly which files and tools each automated program can touch.", "stage": "Acquired"},
            {"company": "Prompt Security", "problem": "Hidden text traps hijacking live tools", "uvp": "Live traffic filter that blocks unsafe commands between assistant and company tools.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Okta, Microsoft, Cisco, and CyberArk hold human login patents; action-escrow locks for automated tools are still wide open.",
            "heavily_patented": "Human login screens, static permission roles, and basic word filters.",
            "open_ip_whitespace": "Strict action vaults that hold risky money or data writes until policy checks and undo records are sealed.",
        },
        "white_spaces_and_gaps": "Action-lock and instant-undo control planes that let security leaders approve live automated payments and database updates.",
        "sources": [
            "https://aembit.io/blog/ranking-the-top-10-ai-agent-identity-security-vendors-for-2026/",
            "https://alicelabs.ai/en/insights/ai-agent-security-risks",
        ],
    },
    {
        "id": "geometry-invariants-and-scientific-discovery",
        "code": "AREA-06",
        "name": "Virtual Cells, New Drugs & Automated Labs",
        "short_name": "Bio & Science Labs",
        "category": "Science & Bio",
        "binding_wall": "sample_support",
        "wall_plain": "Too Few Real Examples",
        "horizon_year": 2029,
        "maturity_stage": "Clinical & Lab Pilots",
        "crowding_score": 72,
        "white_space_value": 90,
        "patent_density": 74,
        "ip_whitespace_score": 68,
        "sota_today": "Physics-aware programs predict how tightly molecules bind and how human cells react, paired with automated wet labs that test designs.",
        "what_breaks_today": "Unchecked programs propose molecules that cannot be made in a lab; published papers hide failed tests, wasting millions in lab time.",
        "fix_step": "Build physical laws into models and record every failed lab test.",
        "startups_and_incumbents": [
            {"company": "Isomorphic Labs", "problem": "Years of trial-and-error drug design", "uvp": "High-accuracy molecule binding prediction backed by $2.1B funding and major pharma deals.", "stage": "Growth"},
            {"company": "Insilico Medicine / Generate:Biomedicines", "problem": "Proving computer-designed drugs work in people", "uvp": "Active human clinical trials (Phase 2 and 3) testing computer-designed medicines.", "stage": "Public / Late"},
            {"company": "Recursion / Xaira Therapeutics", "problem": "Not enough clean cell measurements", "uvp": "Large automated lab benches generating millions of real cell images for training.", "stage": "Public / Growth"},
            {"company": "Rivercell", "problem": "Predicting how whole human cells respond", "uvp": "Virtual cell software ($25M seed, Oct 2026) to catch bad drug ideas early.", "stage": "Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Drug companies, Isomorphic, Recursion, and IBM/Google hold molecule and expert-guided materials patents (US12135927B2, US12347530B2).",
            "heavily_patented": "Specific drug molecules and standard lab-on-a-chip hardware.",
            "open_ip_whitespace": "Failed-test learning loops and human-inventor audit logs that meet court patent rules.",
        },
        "white_spaces_and_gaps": "Shared failed-experiment logs and lab-ready synthesis checks that double real wet-lab success rates.",
        "sources": [
            "https://visionlifesciences.com/insights/ai-drug-discovery-companies",
            "https://patents.google.com/patent/US12135927B2/en",
            "https://www.goodwinlaw.com/en/insights/publications/2025/12/insights-lifesciences-ip-ai-drug-discovery-tests-the-limits-of-patent-law",
        ],
    },
    {
        "id": "strategic-agents-markets-and-collective-cascades",
        "code": "AREA-07",
        "name": "Automated Markets, Deposits & Crash Brakes",
        "short_name": "Automated Markets",
        "category": "Markets & Ops",
        "binding_wall": "feedback_or_delay",
        "wall_plain": "Late Feedback & Swings",
        "horizon_year": 2028,
        "maturity_stage": "Emerging",
        "crowding_score": 32,
        "white_space_value": 89,
        "patent_density": 35,
        "ip_whitespace_score": 88,
        "sota_today": "Automated buying, pricing, and ad-bidding programs are rolling out with early spending caps and rate limits to curb spam.",
        "what_breaks_today": "Thousands of programs using the same base weights react together on delayed prices, causing sudden price crashes or quiet price fixing.",
        "fix_step": "Require held deposits, speed caps, and automatic market pause switches.",
        "startups_and_incumbents": [
            {"company": "Stripe / Visa / Mastercard", "problem": "Safe payments made by automated shoppers", "uvp": "Capped payment credentials and clear dispute rules for automated buying.", "stage": "Incumbent"},
            {"company": "Cloudflare / Akamai", "problem": "Automated bots flooding websites", "uvp": "Verified program identity and paid access controls at the network door.", "stage": "Incumbent"},
            {"company": "Early Clearinghouse Startups", "problem": "No deposit or penalty for flaky bot quotes", "uvp": "Held-deposit vaults and group crash simulators tested before launch.", "stage": "Early Startup"},
        ],
        "patent_landscape": {
            "key_holders": "Stock exchanges hold old trading-halt patents; multi-program crash detection and deposit vaults are wide open.",
            "heavily_patented": "Fast stock order matching and legacy card-fraud scoring.",
            "open_ip_whitespace": "Early-warning swing detectors and automated deposit clearinghouses for program-to-program trade.",
        },
        "white_spaces_and_gaps": "Group stress-testing and deposit clearing software for online marketplaces, ad exchanges, and automated buying.",
        "sources": [
            "whitepapers/wp-07-strategic-agents-markets-and-collective-cascades.md",
            "https://www.weforum.org/stories/artificial-intelligence/ai-guardrails-adopt-ai-agents-safely",
        ],
    },
    {
        "id": "information-convexity-causality-and-quorum-ops",
        "code": "AREA-08",
        "name": "Cause-and-Effect Proof & Majority-Vote Logs",
        "short_name": "Cause Proof & Logs",
        "category": "Core Systems",
        "binding_wall": "information",
        "wall_plain": "Missing Information",
        "horizon_year": 2028,
        "maturity_stage": "Early Commercial",
        "crowding_score": 40,
        "white_space_value": 86,
        "patent_density": 46,
        "ip_whitespace_score": 80,
        "sota_today": "Controlled change-test tools and crash-safe task logs separate real cause from coincidence and stop duplicate actions.",
        "what_breaks_today": "Teams ship changes based on misleading past logs and suffer double charges or split records when network links drop.",
        "fix_step": "Run controlled change tests and save shared state only on a strict majority vote.",
        "startups_and_incumbents": [
            {"company": "Temporal / Restate", "problem": "Long automated tasks crashing halfway", "uvp": "Durable task logs that pick up cleanly without repeating past steps.", "stage": "Growth"},
            {"company": "Statsig / Eppo (Datadog)", "problem": "Guessing what caused a business jump", "uvp": "Automated controlled experiments with clear safety checks.", "stage": "Growth"},
            {"company": "CockroachDB / FoundationDB", "problem": "Conflicting database saves during outages", "uvp": "Strict majority-vote saving that keeps one true history across servers.", "stage": "Growth"},
        ],
        "patent_landscape": {
            "key_holders": "Cloud giants hold core server-consensus patents; cause-and-effect checkers for automated assistants remain open.",
            "heavily_patented": "Standard server replication engines and basic web test dashboards.",
            "open_ip_whitespace": "Automated hidden-bias detectors and exact-once majority-vote logs built for automated tool actions.",
        },
        "white_spaces_and_gaps": "Cause-checking and exact-once action logs that prevent automated assistants from double-charging or acting on false trends.",
        "sources": [
            "whitepapers/wp-08-information-convexity-causality-and-quorum-ops.md",
            "prototypes/causal_dag_eval_engine.py",
        ],
    },
    {
        "id": "energy-grid-and-power-control",
        "code": "AREA-09",
        "name": "High-Voltage Data-Center Power & Grid Control",
        "short_name": "Energy & Power Grid",
        "category": "Physical Vertical",
        "binding_wall": "boundary_constraint",
        "wall_plain": "Hard Physical Limits",
        "horizon_year": 2028,
        "maturity_stage": "Rapid Deployment",
        "crowding_score": 52,
        "white_space_value": 95,
        "patent_density": 78,
        "ip_whitespace_score": 74,
        "sota_today": "800-volt direct-current power racks (400 to 900 kilowatts per rack), fast power chips, and grid-steadying inverters feed huge computing loads.",
        "what_breaks_today": "Utility power lines take 5+ years to connect, copper wires overheat at high rack loads, and sudden computing spikes shake local grid frequency.",
        "fix_step": "Link computing schedules directly to 800-volt battery buffers and grid-steadying controls.",
        "startups_and_incumbents": [
            {"company": "Vertiv / Delta / Schneider", "problem": "Delivering 400–900 kW per rack safely", "uvp": "In-row 800-volt power racks that drop into existing buildings without rewiring.", "stage": "Incumbent"},
            {"company": "Emerald AI", "problem": "Power utilities blocking new data centers", "uvp": "Software that dials computing power up and down in seconds to steady the grid.", "stage": "Startup"},
            {"company": "Fervo Energy / Capstone + MG4AI", "problem": "Waiting years for utility grid hookups", "uvp": "Round-the-clock geothermal power and self-contained 800-volt power blocks.", "stage": "Growth"},
        ],
        "patent_landscape": {
            "key_holders": "GE Vernova, TMEIC, ABB, Vestas, and Siemens Gamesa hold the largest share of grid-steadying inverter patents (PatSnap 2026).",
            "heavily_patented": "Heavy power inverters, high-voltage switches, and legacy utility hardware.",
            "open_ip_whitespace": "Weather-aware software that coordinates computing bursts with on-site battery buffers and local grid frequency.",
        },
        "white_spaces_and_gaps": "Unified power-and-computing schedulers that turn giant data centers from grid hazards into grid stabilizers.",
        "sources": [
            "https://www.insidedeeptech.com/800-vdc-power-distribution-ai-data-centers-full-guide/",
            "https://eureka.patsnap.com/resources/blog/rd-blog/grid-forming-inverter-patent-landscape/",
            "https://explainx.ai/blog/top-10-ai-climate-tech-startups-2026",
        ],
    },
    {
        "id": "physical-sensing-and-new-senses",
        "code": "AREA-10",
        "name": "Touch Skin, Light Wires & 4D Radar Sensing",
        "short_name": "Physical Sensing",
        "category": "Physical Vertical",
        "binding_wall": "information",
        "wall_plain": "Missing Information",
        "horizon_year": 2029,
        "maturity_stage": "Inflection Point",
        "crowding_score": 45,
        "white_space_value": 91,
        "patent_density": 70,
        "ip_whitespace_score": 76,
        "sota_today": "Soft touch-sensing skins, solid-state laser depth sensors, 4D imaging radar, and light-based chip links measure touch, force, and depth directly.",
        "what_breaks_today": "Camera-only robots cannot feel when an object slips or cracks; early touch skins wear out quickly on factory grippers.",
        "fix_step": "Pair tough, replaceable touch pads with millisecond slip detection.",
        "startups_and_incumbents": [
            {"company": "Proception / GelSight", "problem": "Robots dropping or crushing delicate goods", "uvp": "High-detail soft touch sensors and nimble hands that feel exact grip force.", "stage": "Startup"},
            {"company": "Tesla Robotics (Touch Patents)", "problem": "Affordable multi-point touch on robot hands", "uvp": "Flexible multi-zone touch skins filed for closed-loop grasping (Oct 2026).", "stage": "Incumbent"},
            {"company": "Ayar Labs / Lightmatter / Celestial AI", "problem": "Copper wires hitting heat and speed walls", "uvp": "Optical links moving data with light pulses instead of hot copper traces.", "stage": "Growth"},
        ],
        "patent_landscape": {
            "key_holders": "Auto suppliers and chip foundries hold 4D radar, solid-state laser, and light-chip patents (KnowMade & PatSnap 2026).",
            "heavily_patented": "Laser beam steering, standard camera chips, and optical plug modules.",
            "open_ip_whitespace": "Tough, self-calibrating touch skins fused with fast slip-reflex chips for factories and surgery.",
        },
        "white_spaces_and_gaps": "Snap-on, wear-resistant touch fingertips with instant force calibration that any robot arm can plug in.",
        "sources": [
            "https://eureka.patsnap.com/resources/blog/articles/tactile-sensing-patent-landscape-2026-key-innovators/",
            "https://www.knowmade.com/technology-news/semiconductor-news/sensing-imaging-news/mapping-the-global-patent-landscape-of-4d-imaging-radar-in-autonomous-driving/",
            "https://www.humanoidsdaily.com/news/tesla-patent-flexible-touch-sensors-robot-hands",
        ],
    },
    {
        "id": "nature-climate-and-earth-systems",
        "code": "AREA-11",
        "name": "Earth Weather Models, Satellites & Risk Alerts",
        "short_name": "Nature & Weather",
        "category": "Physical Vertical",
        "binding_wall": "sample_support",
        "wall_plain": "Too Few Real Examples",
        "horizon_year": 2028,
        "maturity_stage": "Enterprise Adoption",
        "crowding_score": 48,
        "white_space_value": 87,
        "patent_density": 58,
        "ip_whitespace_score": 79,
        "sota_today": "New weather programs and digital Earth models (European Destination Earth, NVIDIA Earth-2) forecast storms 1,000x faster than old simulators.",
        "what_breaks_today": "Pure pattern-matching weather models underestimate rare extreme storms and heat waves because past records contain too few extreme cases.",
        "fix_step": "Lock physical conservation laws into local storm, wildfire, and leak alerts.",
        "startups_and_incumbents": [
            {"company": "Tomorrow.io / ClimaSens", "problem": "Sudden severe weather halting flights and grids", "uvp": "Private weather satellites paired with fast local storm forecasting.", "stage": "Growth"},
            {"company": "GHGSat / Kayrros", "problem": "Hidden gas leaks across oil and gas sites", "uvp": "High-detail satellites that spot exact facility-level methane leaks.", "stage": "Growth"},
            {"company": "Overstory / Watershed", "problem": "Trees sparking grid wildfires and carbon audits", "uvp": "Satellite tree-risk tracking for utilities and audit-ready emissions records.", "stage": "Growth"},
        ],
        "patent_landscape": {
            "key_holders": "Weather firms, satellite makers, and cloud labs hold weather-model patents (PatSnap 2026: 26% long-range climate, 18% hazard tracking).",
            "heavily_patented": "Satellite cameras and classic numerical weather software.",
            "open_ip_whitespace": "Physics-checked extreme-event forecasts wired directly into automatic utility shutoffs and storm insurance.",
        },
        "white_spaces_and_gaps": "Verified neighborhood-level wildfire, flood, and crop-risk alerts trusted by insurers, utilities, and food suppliers.",
        "sources": [
            "https://explainx.ai/blog/top-10-ai-climate-tech-startups-2026",
            "https://eureka.patsnap.com/resources/blog/rd-blog/ai-climate-modeling-technology-2026-patsnap-eureka/",
            "https://www.eurekalert.org/news-releases/1114783",
        ],
    },
]


def render_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# Frontier Signal Atlas — 11-Area Plain-Language Research, Startup, Patent & White-Space Survey",
        "",
        "> **Review Gate:** `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Standard:** Plain everyday words, zero clichés, zero jargon, zero analogies.",
        "",
        "## Executive Summary Matrix",
        "",
        "| Code | Area | Hard Limit | Horizon | Crowding | Open Gap | Patents Held | Open Patent Room |",
        "|---|---|---|---|---:|---:|---:|---:|",
    ]
    for a in payload["areas"]:
        lines.append(
            f"| **{a['code']}** | {a['name']} | {a['wall_plain']} | {a['horizon_year']} | "
            f"{a['crowding_score']}/100 | **{a['white_space_value']}/100** | {a['patent_density']}/100 | **{a['ip_whitespace_score']}/100** |"
        )
    lines.append("")
    for a in payload["areas"]:
        lines.extend([
            "---",
            f"## {a['code']}: {a['name']} ({a['category']} · {a['wall_plain']})",
            "",
            f"- **What Works Today:** {a['sota_today']}",
            f"- **What Still Breaks:** {a['what_breaks_today']}",
            f"- **Direct Fix:** {a['fix_step']}",
            f"- **Open Business Gap:** {a['white_spaces_and_gaps']}",
            "",
            "### Real Companies (Problem Solved & Why Buyers Pay)",
            "",
            "| Company | Problem Solved | Why Buyers Pay | Stage |",
            "|---|---|---|---|",
        ])
        for s in a["startups_and_incumbents"]:
            lines.append(f"| **{s['company']}** | {s['problem']} | {s['uvp']} | `{s['stage']}` |")
        pl = a["patent_landscape"]
        lines.extend([
            "",
            "### Patent Landscape",
            "",
            f"- **Who Holds Patents Today:** {pl['key_holders']}",
            f"- **Crowded Patent Zones:** {pl['heavily_patented']}",
            f"- **Open Patent Room:** {pl['open_ip_whitespace']}",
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
    print(f"build_startup_landscape: wrote {len(AREAS)} plain-language areas (sha256:{sha}) -> {out_json} & {out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
