#!/usr/bin/env python3
"""Phase 4 (v2): Build the full Frontier Signal Desk v2 static site into site/."""
from __future__ import annotations

import html
import json
from collections import Counter, defaultdict
from pathlib import Path

from labs_bundle import LAB_META, LABS_JS, THEME_TO_LAB, lab_container_html
from studio_builder import build_studio_page
from atlas_views import build_graph_page, build_papers_page, build_search_page, build_vision_page
from whitepapers_decks_views import (
    build_deck_presenter,
    build_decks_index,
    build_prototypes_page,
    build_whitepaper_detail,
    build_whitepapers_index,
)
from house_figures import atlas_system_figure, chart_figure, drawing_defs, kit_head, limit_chart
from iso25d_illustrations import (
    PALETTES,
    render_limit_25d,
    render_pillar_25d,
    svg_limit_distribution_chart,
)
from signal_cli import compute_trend_status
from course_counts import harvest_note_html
from plain_text_rewriter import rewrite_html_visible, rewrite_plain_text

ROOT = Path(__file__).resolve().parents[1]
# The chart's own row names ("Information Wall", ...), as the earlier chart printed them.
LIMIT_WALL_LABELS = {k: v["label"] for k, v in PALETTES.items()}
SITE = ROOT / "site"
TRENDS_DIR = ROOT / "analysis" / "trends"
BETS_DIR = ROOT / "analysis" / "bets"

THEME_TO_PILLAR = {
    "test_time_compute_and_self_improvement": "verifiable-reasoning-and-data-flywheels",
    "data_flywheels_continual_learning_and_memory": "verifiable-reasoning-and-data-flywheels",
    "efficient_ai_systems_and_hardware_codesign": "memory-bandwidth-serving-and-hardware-codesign",
    "ai_infrastructure_training_and_serving": "memory-bandwidth-serving-and-hardware-codesign",
    "physical_ai_control_and_world_models": "world-models-and-embodied-physical-control",
    "world_models_industrial_verticals": "world-models-and-embodied-physical-control",
    "world_model_evaluation_and_economics": "world-models-and-embodied-physical-control",
    "generative_flows_sdes_and_embodied_manipulation": "world-models-and-embodied-physical-control",
    "multimodal_grounding_fusion_and_new_senses": "world-models-and-embodied-physical-control",
    "ai_native_software_engineering": "ai-native-software-factories-and-vericoding",
    "autonomous_software_factories_and_ops": "ai-native-software-factories-and-vericoding",
    "end_to_end_ai_agents_systems_safety_and_trust": "alignment-interpretability-and-tool-safety",
    "preference_alignment_interpretability_and_safety": "alignment-interpretability-and-tool-safety",
    "representation_geometry_and_efficient_models": "geometry-invariants-and-scientific-discovery",
    "scientific_discovery_and_structure_recovery": "geometry-invariants-and-scientific-discovery",
    "ai_for_science_bio_and_materials": "geometry-invariants-and-scientific-discovery",
    "strategic_agents_and_market_mechanisms": "strategic-agents-markets-and-collective-cascades",
    "collective_dynamics_and_phase_transitions": "strategic-agents-markets-and-collective-cascades",
    "information_limits_convexity_and_causal_rigor": "information-convexity-causality-and-quorum-ops",
    "distributed_consensus_parallel_silicon_and_production_ai": "information-convexity-causality-and-quorum-ops",
}

LIMIT_LABELS = {
    "information": "Information",
    "incentive_or_proxy_gap": "Incentive / Proxy Gap",
    "feedback_or_delay": "Feedback / Delay",
    "sample_support": "Sample Support",
    "boundary_constraint": "Boundary Constraint",
    "waiting_or_movement": "Waiting / Movement",
}

LIMIT_INSIGHT_HEADINGS = {
    "information": "Information — Lost Context Cannot Be Rebuilt",
    "incentive_or_proxy_gap": "Incentive / Proxy Gap — Loose Scores Reward Shortcuts",
    "feedback_or_delay": "Feedback / Delay — Delayed Signals Cause Runaway Swings",
    "sample_support": "Sample Support — Sparse Examples Break Naive Averages",
    "boundary_constraint": "Boundary Constraint — Hard Walls Break Soft Averages",
    "waiting_or_movement": "Waiting / Movement — Moving Data Costs More Than Math",
}

REPO_DISPLAY_NAMES = {
    "mit-65940-efficient-ai-concepts-research": "MIT 6.5940 — Efficient AI",
    "berkeley-ee290-scalable-ai-concepts-research": "UC Berkeley EE290 — Large-Scale AI",
    "rl-first-principles": "Reinforcement Learning from First Principles",
    "upenn-cis6280-world-models-concepts-research": "UPenn CIS 6280 — World Models",
    "ai-for-systems-unified-concepts-research": "AI for Systems — Unified Foundations",
    "llm-architecture-and-reasoning-concepts-research": "LLM Architecture & Reasoning",
    "agentic-engineering-and-harness-verification-concepts-research": "Agentic Engineering & Harness Verification",
    "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research": "AI for Biology & Virtual Cells",
    "oxford-aics-ai-cognition-society-concepts-research": "Oxford AICS — AI, Cognition & Society",
}


def humanize_repo_title(slug: str) -> str:
    if slug in REPO_DISPLAY_NAMES:
        return REPO_DISPLAY_NAMES[slug]
    title = slug.removesuffix("-concepts-research").replace("-", " ").title()
    for abbr, repl in (
        ("Ai", "AI"), ("Llm", "LLM"), ("Mit", "MIT"), ("Mcp", "MCP"),
        ("Rlvr", "RLVR"), ("Cmu", "CMU"), ("Upenn", "UPenn"), ("Lmu", "LMU"),
        ("Aics", "AICS"), ("Rl", "RL"), ("Gpu", "GPU"), ("Jax", "JAX"),
        ("Ee290", "EE290"), ("Cs", "CS"), ("65940", "6.5940"), ("64210", "6.4210"),
        ("65840", "6.5840"), ("68210", "6.8210"), ("6s184", "6.S184"),
    ):
        title = f" {title} ".replace(f" {abbr} ", f" {repl} ").strip()
    return title

STYLE_CSS = """\
/* style.css: layout for every atlas page, drawn in the house style. Colours, type and sizes are house-kit tokens,
   loaded by signal-desk-theme.css (which imports site/house-kit/tokens.css). No raw colours, no green, text >= 14px. */
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font: 400 var(--t-read)/1.6 var(--font-read);
  overflow-x: clip;
}
a { color: var(--ink); text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: .18em; }
a:hover { text-decoration-thickness: 2px; }
.topbar {
  background: var(--bar);
  color: var(--on-bar);
  border-bottom: 1px solid var(--bar-line);
  min-height: var(--bar-h);
  padding: 0 var(--s3);
  display: flex;
  align-items: center;
  gap: var(--s2);
  font-family: var(--font-ui);
}
.brand { display: inline-flex; align-items: center; min-height: var(--hit); font: italic 400 var(--t-lede)/1 var(--font-display); color: var(--on-bar); text-decoration: none; white-space: nowrap; }
.nav { display: flex; align-items: stretch; flex: 1; min-width: 0; align-self: stretch; overflow-x: auto; scrollbar-width: thin; scrollbar-color: var(--bar-line) transparent; }
.nav a { display: inline-flex; align-items: center; min-height: var(--bar-h); padding: 0 var(--s15); font: 400 var(--t-body)/1 var(--font-ui); color: var(--on-bar-mute); white-space: nowrap; text-decoration: none; box-shadow: inset 0 -2px 0 transparent; }
.nav a:hover { color: var(--on-bar); }
.nav a.active { color: var(--on-bar); box-shadow: inset 0 -2px 0 var(--on-bar); }
.topbar :focus-visible { outline: 2px solid var(--on-bar); outline-offset: -2px; }
@media (max-width: 760px) {
  .topbar { flex-wrap: wrap; gap: 0 var(--s15); padding: 0 var(--gutter); }
  .nav { flex-basis: 100%; order: 3; margin: 0 calc(-1 * var(--gutter)); padding: 0 var(--s1); }
  .nav a { min-height: var(--hit); }
}
.hero { background: var(--paper); color: var(--ink); padding: var(--s5) var(--s4) var(--s4); border-bottom: 1px solid var(--line); }
.hero-inner, .wrap { max-width: 1160px; margin: 0 auto; }
.eyebrow { font: 500 var(--t-label)/1.4 var(--font-mono); text-transform: uppercase; letter-spacing: var(--track-kicker); color: var(--mute); margin: 0 0 var(--s1); }
.card .eyebrow, .panel .eyebrow { color: var(--mute); }
h1 { font: 400 var(--t-board)/1.1 var(--font-display); letter-spacing: -0.015em; margin: 0 0 var(--s2); text-wrap: balance; overflow-wrap: anywhere; }
h2 { font: 400 var(--t-h2)/1.2 var(--font-display); margin: var(--s4) 0 var(--s15); color: var(--ink); text-wrap: balance; }
h3 { font: 600 var(--t-h3)/1.25 var(--font-display); margin: var(--s15) 0 var(--s1); color: var(--ink); }
.lede { max-width: 66ch; color: var(--mute); font-size: var(--t-read); margin: 0 0 var(--s3); }
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 0; margin-top: var(--s3); background: var(--card); border: 1px solid var(--line); border-radius: 10px; overflow: hidden; }
.stat { padding: var(--s2) var(--s3); border-left: 1px solid var(--line); font-family: var(--font-ui); min-width: 0; }
.stat:first-child { border-left: 0; }
.stat strong { display: block; font: 400 var(--t-panel)/1.15 var(--font-display); color: var(--ink); font-variant-numeric: lining-nums tabular-nums; }
.stat span { font: 500 var(--t-label)/1.35 var(--font-ui); color: var(--mute); }
@media (max-width: 600px) { .hero { padding: var(--s4) var(--gutter) var(--s3); } .stat { border-left: 0; border-top: 1px solid var(--line); } .stat:first-child { border-top: 0; } }
main.wrap { padding: var(--s4) var(--s4) var(--s6); }
@media (max-width: 600px) { main.wrap { padding: var(--s3) var(--gutter) var(--s5); } }
.banner { background: var(--sand); border: 1px dashed var(--mute); padding: var(--s15) var(--s2); border-radius: var(--r); margin: 0 0 var(--s3); font: 400 var(--t-body)/1.5 var(--font-ui); }
.filters { display: flex; flex-wrap: wrap; gap: var(--s1); margin: 0 0 var(--s3); font-family: var(--font-ui); }
.pill, button.btn {
  display: inline-flex; align-items: center; justify-content: center;
  min-height: var(--hit); min-width: var(--hit);
  background: var(--card);
  border: 1px solid var(--mute);
  color: var(--ink);
  padding: 0 var(--s2);
  border-radius: 999px;
  font: 500 var(--t-label)/1.2 var(--font-ui);
  text-decoration: none;
  cursor: pointer;
}
.pill.active, button.btn.primary { background: var(--espresso); color: var(--on-dark); border-color: var(--espresso); }
button.btn { border-radius: var(--r); }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 310px), 1fr)); gap: var(--s2); }
.card, .panel { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: var(--s3); min-width: 0; }
.panel { margin-bottom: var(--s3); }
@media (max-width: 600px) { .card, .panel { padding: var(--s2); } }
.chips { display: flex; flex-wrap: wrap; gap: var(--s1); margin: var(--s15) 0 0; font-family: var(--font-ui); }
.chip { display: inline-flex; align-items: center; min-height: 28px; font: 500 var(--t-label)/1.2 var(--font-ui); padding: var(--s0) var(--s15); border-radius: 4px; background: var(--sand); color: var(--ink); border: 1px solid var(--line); }
a.chip { min-height: var(--hit); text-decoration: underline; }
.chip.limit { background: var(--card); color: var(--ink); border-color: var(--ink); }
.chip.maturity { background: var(--sand); color: var(--ink); border-style: dashed; border-color: var(--mute); }
.bet-bench { margin: var(--s2) 0; padding: var(--s2) var(--s3); background: var(--card); border: 1px solid var(--line); border-top: 4px solid var(--ink); border-radius: var(--r); }
.bet-bench.verdict-card-WATCH { border-top-style: dashed; }
.bet-bench.verdict-card-KILL { border-top-style: double; }
.bet-bench-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--s1); margin-bottom: var(--s1); font: 400 var(--t-label)/1.4 var(--font-ui); }
.verdict-badge { display: inline-block; padding: 2px var(--s1); border-radius: 4px; font: 600 var(--t-label)/1.3 var(--font-mono); letter-spacing: .06em; text-transform: uppercase; border: 1.25px solid var(--ink); }
.verdict-PROCEED { background: var(--card); color: var(--ink); }
.verdict-WATCH { background: var(--sand); color: var(--ink); border-style: dashed; }
.verdict-KILL { background: var(--sand); color: var(--ink); border-style: double; border-width: 3px; }
.bet-bench svg { width: 100%; max-width: 640px; height: auto; display: block; margin-top: var(--s1); }
.chip.warn { background: var(--sand); color: var(--ink); border-style: dashed; border-color: var(--mute); }
.lens-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 250px), 1fr)); gap: var(--s2); margin: var(--s2) 0; }
.lens { background: var(--paper); border: 1px solid var(--line); border-radius: var(--r); padding: var(--s2); }
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; background: var(--card); border: 1px solid var(--line); font: 400 var(--t-body)/1.45 var(--font-ui); }
th, td { border-bottom: 1px solid var(--line); padding: var(--s15); text-align: left; vertical-align: top; }
th { background: var(--sand); font: 500 var(--t-label)/1.3 var(--font-mono); text-transform: uppercase; letter-spacing: .06em; }
code, pre { font-family: var(--font-mono); font-size: max(.86em, 14px); background: var(--sand); border-radius: 3px; }
code { padding: 1px 4px; overflow-wrap: anywhere; }
pre { padding: var(--s15) var(--s2); overflow-x: auto; }
textarea, select, input[type="text"] {
  font: 400 var(--t-body)/1.4 var(--font-ui);
  min-height: var(--hit);
  padding: var(--s1) var(--s15);
  border: 1px solid var(--mute);
  border-radius: var(--r);
  background: var(--card);
  color: var(--ink);
  max-width: 100%;
}
textarea { width: 100%; min-height: 76px; }
.lab-readout { font: 400 var(--t-body)/1.5 var(--font-ui); background: var(--sand); padding: var(--s15) var(--s2); border-radius: var(--r); margin-top: var(--s15); }
footer { border-top: 1px solid var(--line); padding: var(--s3); text-align: center; color: var(--mute); font: 400 var(--t-label)/1.5 var(--font-ui); }
.hidden { display: none !important; }
small { font-size: max(.85em, 14px); }
"""


def esc(val: str) -> str:
    return html.escape(str(val), quote=True)


def clean_public_text(val: str) -> str:
    s = str(val)
    for old, new in (
        ("Zero-GPU", "Laptop simulation"),
        ("zero-GPU", "laptop simulation"),
        ("zero-gpu", "laptop simulation"),
        ("Kill criteria", "When this breaks"),
        ("kill criteria", "when this breaks"),
        ("Signal Ledger", "Source Checks"),
        ("review ledger", "verified source checks"),
        ("Review Ledger", "Verified Source Checks"),
        ("Dual-Ledger", "Dual-State"),
        ("dual-ledger", "dual-state"),
        ("Dual Ledgers", "Dual State Logs"),
        ("Task Ledger", "Task Log"),
        ("Progress Ledger", "Progress Log"),
        ("Ledger", "Measured Evidence"),
        ("ledger", "source checks"),
        ("rl-first-principles", "Reinforcement Learning from First Principles"),
        ("stanford-cs329a-self-improving-ai-agents-concepts-research", "Stanford CS329A — Self-Improving AI Agents"),
        ("berkeley-ee290-scalable-ai-concepts-research", "UC Berkeley EE290 — Large-Scale AI"),
        ("upenn-cis6280-world-models-concepts-research", "UPenn CIS 6280 — World Models"),
        ("mit-65940-efficient-ai-concepts-research", "MIT 6.5940 — Efficient AI"),
    ):
        s = s.replace(old, new)
    return rewrite_plain_text(s)


def esc_prose(val: str) -> str:
    return esc(clean_public_text(val))


def shell(title: str, active: str, hero_html: str, main_html: str, depth: int = 0, extra_js: str = "", extra_head: str = "", open_html: str = "") -> str:
    prefix = "../" * depth
    nav_items = [
        ("index", f"{prefix}index.html", "Themes"),
        ("world_models", f"{prefix}world-models.html", "World Models Radar"),
        ("matrix", f"{prefix}matrix.html", "3-Lens Matrix"),
        ("labs", f"{prefix}labs.html", "Interactive Labs"),
        ("workbench", f"{prefix}workbench.html", "Review Workbench"),
        ("watchlist", f"{prefix}watchlist.html", "Watchlist"),
        ("opportunities", f"{prefix}opportunities.html", "Collision Bets"),
        ("papers", f"{prefix}papers.html", "Papers"),
        ("whitepapers", f"{prefix}whitepapers.html", "Whitepapers"),
        ("decks", f"{prefix}decks.html", "Conference Decks"),
        ("prototypes", f"{prefix}prototypes.html", "Prototypes"),
        ("vision", f"{prefix}vision.html", "Vision"),
        ("digest", f"{prefix}digest.html", "Digest"),
        ("bridge", f"{prefix}course-bridge.html", "Course Portal"),
        ("graph", f"{prefix}graph.html", "Concept Graph"),
        ("search", f"{prefix}search.html", "Master Search"),
        ("fleet", f"{prefix}fleet.html", "Course Hub"),
        ("radar", f"{prefix}opportunities-radar.html", "2027-2031 Radar"),
        ("studio", f"{prefix}studio.html", "Studio"),
        ("os_studio", f"{prefix}os/index.html", "Interactive Studio"),
    ]
    nav_html = "".join(
        f'<a href="{href}" class="{"active" if key == active else ""}">{label}</a>'
        for key, href, label in nav_items
    )
    js_line = f'\n  <script src="{prefix}{extra_js}"></script>' if extra_js else ""
    head_line = f"\n  {extra_head}" if extra_head else ""
    # A page may replace the dark-free hero with a house-style opening (kicker, headline, signature drawing).
    opening = open_html or f'<section class="hero"><div class="hero-inner">{hero_html}</div></section>'
    return rewrite_html_visible(f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)} · Frontier Signal Atlas</title>
  <link rel="stylesheet" href="{prefix}style.css" />
  <link rel="stylesheet" href="{prefix}signal-desk-theme.css" />
  <script defer src="{prefix}cmd-palette.js"></script>{head_line}
</head>
<body>
  <header class="topbar">
    <a class="brand" href="{prefix}index.html">Frontier Signal Atlas</a>
    <nav class="nav">{nav_html}</nav>
  </header>
  {opening}
  <main class="wrap">{main_html}</main>
  <footer>Frontier Signal Atlas · Research drafts awaiting human review.</footer>{js_line}
</body>
</html>
""")


def build_index(taxonomy: dict, trends: dict[str, dict], graph: dict, bets: list[dict], signals: list[dict]) -> str:
    hero = ""
    opening = f"""{drawing_defs()}<section class="hs-open" aria-labelledby="atlas-h">
  <div class="hs-open__text">
    <p class="hk-kicker"><span>Academia</span><span>Research Labs</span><span>Real-World Deployment</span></p>
    <h1 id="atlas-h">Where Modern Technology Works — and <em>Where It Breaks</em></h1>
    <p class="hs-lede">Plain-English research guides across AI, chips, robotics, energy, sensing, and science — comparing what university math proves, what labs build, and where real companies still hit hard physical and human limits.</p>
  </div>
  {atlas_system_figure(1)}
</section>"""

    filter_pills = ['<button class="pill active" data-limit="all">All limits</button>'] + [
        f'<button class="pill" data-limit="{k}">{esc(v)}</button>' for k, v in LIMIT_LABELS.items()
    ]
    limit_counts = dict(Counter(t["why_ladder"]["fundamental_limit"] for t in trends.values()))
    sections = [
        '<div class="panel" style="margin-bottom:1.4rem;"><p class="eyebrow">Six Surprising Truths Behind Modern AI</p><h2 style="margin-top:0.2rem;">Why Demos Look Effortless While Real Systems Stall — and What Actually Fixes Them</h2><div class="grid" style="margin:0.85rem 0 1.1rem;"><div class="card"><div class="eyebrow">Chips &amp; Speed</div><h3 style="margin:0.2rem 0 0.35rem;"><a href="whitepapers/wp-02-memory-bandwidth-serving-and-hardware-codesign.html">Fast Chips Spend Most of Their Time Waiting on Wires</a></h3><p style="margin:0;font-size:0.88rem;">Writing one word at a time hauls billions of stored numbers for a tiny burst of math. Shrinking weights and grouping users cuts that wait dramatically.</p></div><div class="card"><div class="eyebrow">Reasoning &amp; Checks</div><h3 style="margin:0.2rem 0 0.35rem;"><a href="whitepapers/wp-01-verifiable-reasoning-and-data-flywheels.html">Extra Thinking Time Backfires When the Judge Can Be Fooled</a></h3><p style="margin:0;font-size:0.88rem;">Without an exact pass-fail test, more search guesses only hunt for wording loopholes instead of real truth.</p></div><div class="card"><div class="eyebrow">Security &amp; Tools</div><h3 style="margin:0.2rem 0 0.35rem;"><a href="whitepapers/wp-05-alignment-interpretability-and-tool-safety.html">Polite Assistants Still Leak Data Without Hard Tool Locks</a></h3><p style="margin:0;font-size:0.88rem;">Hidden sentences inside incoming emails hijack live tools unless external permission vaults block risky actions before they run.</p></div><div class="card"><div class="eyebrow">Robotics &amp; Physics</div><h3 style="margin:0.2rem 0 0.35rem;"><a href="whitepapers/wp-03-world-models-and-embodied-physical-control.html">Realistic Video Is Not Physics: Soft Grips Beat Rigid Plans</a></h3><p style="margin:0;font-size:0.88rem;">A two-millimeter error jams a stiff robot arm instantly; short lookahead and gentle force caps keep real contact safe.</p></div><div class="card"><div class="eyebrow">Software Engineering</div><h3 style="margin:0.2rem 0 0.35rem;"><a href="whitepapers/wp-04-ai-native-software-factories-and-vericoding.html">Faster Code Writing Slows Shipping Without Hard Test Gates</a></h3><p style="margin:0;font-size:0.88rem;">Flooding human reviewers with neat-looking diffs hides quiet bugs until automated test rooms and ownership maps filter changes first.</p></div><div class="card"><div class="eyebrow">Science &amp; Discovery</div><h3 style="margin:0.2rem 0 0.35rem;"><a href="whitepapers/wp-06-geometry-invariants-and-scientific-discovery.html">Logging Failed Lab Runs Beats Scraping More Published Wins</a></h3><p style="margin:0;font-size:0.88rem;">Baking rotation and energy laws into models and recording failed experiments doubles real lab yield on scarce data.</p></div></div><div style="display:flex;flex-wrap:wrap;gap:0.5rem;"><a class="pill active" href="whitepapers.html">Read Whitepapers</a><a class="pill" href="decks.html">Explore Slide Decks</a><a class="pill" style="background:#9e4222;color:#fffdf9;border-color:#9e4222;font-weight:700;" href="startup-landscape.html">Startups, Patents &amp; Open Gaps</a><a class="pill" href="decks/deck-06-investor-and-enterprise-commercial-strategy.html">Investor &amp; Market Shift</a><a class="pill" href="prototypes.html">Run Laptop Proof Demos</a></div></div>',
        f'<div class="filters" id="limit-filters">{"".join(filter_pills)}</div>',
    ]

    for theme in taxonomy["themes"]:
        cards = []
        for sub in theme["subthemes"]:
            t = trends[sub["slug"]]
            lim = t["why_ladder"]["fundamental_limit"]
            l1 = t["mml"]["layer_1"]
            cards.append(f"""<article class="card trend-card" data-limit="{esc(lim)}">
  <p class="eyebrow">{esc(humanize_repo_title(t['source_repo']))}</p>
  <h3><a href="trends/{esc(sub['slug'])}.html">{esc_prose(t['title'])}</a></h3>
  <p>{esc_prose(l1['question_and_purpose'])}</p>
  <p><strong>Gap diagnosis:</strong> {esc_prose(t['three_lenses']['gap_diagnosis'])}</p>
  <div class="chips">
    <span class="chip limit">{esc(LIMIT_LABELS.get(lim, lim))}</span>
    <span class="chip maturity">{esc(t['maturity'])}</span>
    <a class="chip" href="trends/{esc(sub['slug'])}.html">Open 3-lens brief + lab →</a>
  </div>
</article>""")
        sections.append(f"""<section class="theme-block" id="{esc(theme['id'])}">
  <h2>{esc(theme['title'])}</h2>
  <p>{esc(theme['plain_question'])}</p>
  <div class="grid">{"".join(cards)}</div>
</section>""")

    script = """<script>
document.querySelectorAll('#limit-filters .pill').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#limit-filters .pill').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const lim = btn.dataset.limit;
    document.querySelectorAll('.trend-card').forEach(c => {
      c.classList.toggle('hidden', lim !== 'all' && c.dataset.limit !== lim);
    });
  });
});
</script>"""
    return shell("Themes & Trends", "index", hero, "\n".join(sections) + script, depth=0, extra_head=kit_head(""), open_html=opening)


def build_matrix(taxonomy: dict, trends: dict[str, dict]) -> str:
    hero = """<p class="eyebrow">Triangulation View</p>
<h1>Academia vs. Industrial Lab vs. Industry Gap Matrix</h1>
<p class="lede">Compare what theorems establish, what labs are scaling, where production systems hit walls, and what observable test would falsify each trend.</p>"""
    rows = []
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            t = trends[sub["slug"]]
            tl = t["three_lenses"]
            wl = t["why_ladder"]
            rows.append(f"""<tr>
  <td><strong><a href="trends/{esc(sub['slug'])}.html">{esc(t['title'])}</a></strong><br/><span class="chip limit">{esc(LIMIT_LABELS.get(wl['fundamental_limit'], wl['fundamental_limit']))}</span> <span class="chip maturity">{esc(t['maturity'])}</span></td>
  <td>{esc_prose(tl['academia_signal'])}</td>
  <td>{esc_prose(tl['industrial_lab_signal'])}</td>
  <td>{esc_prose(tl['industry_signal'])}</td>
  <td>{esc_prose(tl['gap_diagnosis'])}</td>
  <td>{esc_prose(wl['disproof_test'])}</td>
</tr>""")
    table = f"""<div class="table-wrap"><table>
  <thead>
    <tr><th>Trend &amp; Limit</th><th>Academia</th><th>Industrial Lab</th><th>Industry Reality</th><th>Gap Diagnosis</th><th>Disproof / Plateau Test</th></tr>
  </thead>
  <tbody>{"".join(rows)}</tbody>
</table></div>"""
    return shell("3-Lens Gap Matrix", "matrix", hero, table, depth=0)


def build_labs_page() -> str:
    hero = """<p class="eyebrow">Interactive Browser Experiments · No GPU Needed</p>
<h1>See Where AI and Systems Break — Live in Your Browser</h1>
<p class="lede">Drag a single slider to watch each system cross its breaking point and see the exact test that proves or disproves the fix.</p>"""
    body = "\n".join(lab_container_html(m[0]) for m in LAB_META)
    return shell("Interactive Labs", "labs", hero, body, depth=0, extra_js="labs.js")


def build_workbench(taxonomy: dict, trends: dict[str, dict], review_ledger: dict) -> str:
    hero = """<p class="eyebrow">Recall-First Mastery &amp; Human Meaning Review</p>
<h1>Meaning-Review Workbench &amp; Spaced-Revisit Queue</h1>
<p class="lede">Attempt the unfamiliar transfer puzzle before unlocking the rubric, self-grade your recall, record Accept / Revise / Reject, and export the exact CLI command to commit your verified source checks.</p>"""

    cards = []
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            t = trends[sub["slug"]]
            l1 = t["mml"]["layer_1"]
            l2 = t["mml"]["layer_2"]
            pid = t["id"]
            cards.append(f"""<article class="panel wb-card" data-pid="{esc(pid)}" data-slug="{esc(sub['slug'])}">
  <p class="eyebrow">{esc(theme['title'])} · <code>{esc(pid)}</code></p>
  <h3><a href="trends/{esc(sub['slug'])}.html">{esc(t['title'])}</a> <span class="chip warn wb-status">draft_awaiting_meaning_review</span></h3>
  <p><strong>Layer 1 puzzle:</strong> {esc_prose(l1['question_and_purpose'])}</p>
  <p><strong>Stage 1 — Recall-First Transfer Puzzle:</strong> {esc_prose(l2['transfer']['prompt'])}</p>
  <textarea class="wb-attempt" placeholder="Write your own transfer prediction before revealing the rubric..."></textarea>
  <div style="margin:0.6rem 0"><button type="button" class="btn primary wb-unlock">Reveal Rubric &amp; Unlock Review</button></div>
  <div class="wb-stage2 hidden">
    <div class="lens">
      <p><strong>Strong:</strong> {esc_prose(l2['transfer']['rubric']['strong'])}</p>
      <p><strong>Partial:</strong> {esc_prose(l2['transfer']['rubric']['partial'])}</p>
      <p><strong>Misconception:</strong> {esc_prose(l2['transfer']['rubric']['misconception'])}</p>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:0.7rem;align-items:center;margin-top:0.75rem">
      <label>Self-grade:
        <select class="wb-grade">
          <option value="strong">Strong (+45d revisit)</option>
          <option value="partial">Partial (+14d revisit)</option>
          <option value="misconception">Misconception (+3d revisit)</option>
        </select>
      </label>
      <label>Decision:
        <select class="wb-decision">
          <option value="accept">Accept (promote claims_allowed)</option>
          <option value="revise">Revise</option>
          <option value="reject">Reject</option>
        </select>
      </label>
      <input type="text" class="wb-note" placeholder="Reviewer note (e.g. Verified source + limit)" style="min-width:240px;flex:1" />
      <button type="button" class="btn primary wb-save">Save Review</button>
    </div>
    <pre class="wb-cli hidden"></pre>
  </div>
</article>""")

    main = f"""<section class="panel" id="wb-summary">
  <p class="eyebrow">Session Progress &amp; Spaced-Revisit Queue</p>
  <p id="wb-progress">Reviewed in browser: <strong>0</strong> · Verified source checks recorded: <strong>{len(review_ledger.get('entries', []))}</strong></p>
  <div style="display:flex;flex-wrap:wrap;gap:0.6rem">
    <button type="button" class="btn" id="wb-export">Download review-export.json</button>
    <button type="button" class="btn" id="wb-clear">Reset browser drafts</button>
  </div>
  <div id="wb-queue" style="margin-top:0.8rem"></div>
</section>
{"".join(cards)}
<script>
(function () {{
  const KEY = 'fsa_v2_reviews';
  const DAYS = {{ strong: 45, partial: 14, misconception: 3 }};
  let store = {{}};
  try {{ store = JSON.parse(localStorage.getItem(KEY) || '{{}}'); }} catch (e) {{ store = {{}}; }}

  function refreshSummary() {{
    const entries = Object.values(store);
    document.getElementById('wb-progress').innerHTML = `Reviewed in browser: <strong>${{entries.length}}</strong> · Verified source checks recorded: <strong>{len(review_ledger.get('entries', []))}</strong>`;
    const q = document.getElementById('wb-queue');
    if (!entries.length) {{ q.innerHTML = '<em>No browser reviews saved yet. Unlock any card below to begin.</em>'; return; }}
    q.innerHTML = '<strong>Spaced-Revisit Queue:</strong><ul>' + entries.map(e => `<li><code>${{e.packet_id}}</code> — <strong>${{e.decision}}</strong> (${{e.self_grade}}), next revisit <code>${{e.next_revisit_utc.slice(0,10)}}</code></li>`).join('') + '</ul>';
  }}

  document.querySelectorAll('.wb-card').forEach(card => {{
    const pid = card.dataset.pid;
    const unlockBtn = card.querySelector('.wb-unlock');
    const stage2 = card.querySelector('.wb-stage2');
    const saveBtn = card.querySelector('.wb-save');
    const cliPre = card.querySelector('.wb-cli');
    const badge = card.querySelector('.wb-status');

    function applySaved(rec) {{
      stage2.classList.remove('hidden');
      badge.textContent = `${{rec.decision}} (${{rec.self_grade}})`;
      badge.className = 'chip limit wb-status';
      cliPre.classList.remove('hidden');
      cliPre.textContent = `python3 scripts/review_ledger.py record --id "${{rec.packet_id}}" --decision ${{rec.decision}} --grade ${{rec.self_grade}} --note "${{rec.reviewer_note.replace(/"/g, "'")}}"`;
    }}
    if (store[pid]) applySaved(store[pid]);

    unlockBtn.addEventListener('click', () => {{
      stage2.classList.remove('hidden');
      unlockBtn.textContent = 'Rubric Unlocked';
    }});
    saveBtn.addEventListener('click', () => {{
      const grade = card.querySelector('.wb-grade').value;
      const decision = card.querySelector('.wb-decision').value;
      const note = (card.querySelector('.wb-note').value || 'Reviewed via Workbench').trim();
      const now = new Date();
      const next = new Date(now.getTime() + DAYS[grade] * 86400000);
      const rec = {{
        packet_id: pid,
        decision,
        self_grade: grade,
        reviewer_note: note,
        timestamp_utc: now.toISOString(),
        next_revisit_utc: next.toISOString(),
      }};
      store[pid] = rec;
      try {{ localStorage.setItem(KEY, JSON.stringify(store)); }} catch (e) {{}}
      applySaved(rec);
      refreshSummary();
    }});
  }});

  document.getElementById('wb-export').addEventListener('click', () => {{
    const blob = new Blob([JSON.stringify({{ version: '1.0', entries: Object.values(store) }}, null, 2)], {{ type: 'application/json' }});
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'review-export.json';
    a.click();
  }});
  document.getElementById('wb-clear').addEventListener('click', () => {{
    store = {{}};
    try {{ localStorage.removeItem(KEY); }} catch (e) {{}}
    location.reload();
  }});
  refreshSummary();
}})();
</script>"""
    return shell("Meaning-Review Workbench", "workbench", hero, main, depth=0)


def build_watchlist(
    taxonomy: dict,
    trends: dict[str, dict],
    signal_data: dict,
    drift_report: dict | None = None,
    observation_candidates: dict | None = None,
) -> str:
    signals = signal_data["signals"]
    status_by_slug = compute_trend_status(signals)
    by_slug: dict[str, list[dict]] = defaultdict(list)
    for s in signals:
        by_slug[s["trend_slug"]].append(s)

    hero = """<p class="eyebrow">Live Evidence &amp; Falsification Tracker</p>
<h1>Watchlist &amp; Source Checks</h1>
<p class="lede">Every frontier's append-only evidence timeline, drift status, and falsification trigger. Append new papers or production postmortems via <code>scripts/signal_cli.py add</code> or run <code>scripts/ingest_signals.py --fetch-live</code>.</p>"""

    triage_html = ""
    if drift_report:
        ds = drift_report.get("summary", {})
        watch_lis = "".join(
            f'<li><a href="opportunities.html#{esc(a["slug"])}"><strong>{esc(a["slug"])}</strong></a> <span class="verdict-badge verdict-{esc(a["verdict"])}">{esc(a["verdict"])}</span> — {esc_prose(a["kill_check"])}</li>'
            for a in drift_report.get("bet_watch_alerts", [])
        ) or "<li>No active WATCH/KILL bet escalations.</li>"
        bn_lis = "".join(
            f'<li><a href="trends/{esc(b["slug"])}.html"><strong>{esc(b["title"])}</strong></a> (needs corroboration) — {esc_prose(b["gap_diagnosis"])}</li>'
            for b in drift_report.get("single_signal_bottlenecks", [])[:6]
        ) or "<li>All bottlenecked frontiers have multi-source corroboration.</li>"
        cand_lis = "".join(
            f'<li><code>{esc(c.get("published") or "unverified")}</code> · <a href="{esc(c["url"])}" target="_blank" rel="noopener">{esc(c["title"])}</a> (<code>{esc(c["trend_slug"])}</code>, <code>claims_allowed: false</code>)</li>'
            for c in drift_report.get("candidate_signals", [])[:6]
        ) or "<li>No pending unverified arXiv candidates. Run <code>python3 scripts/ingest_signals.py --fetch-live</code> (or wait for Monday weekly GitHub Action) to pull SHA-256-pinned candidates.</li>"
        triage_html = f"""<section class="panel" id="signal-triage">
  <p class="eyebrow">Automated Frontier Drift &amp; Signal Triage · <code>scripts/ingest_signals.py</code></p>
  <h2>Signal Triage &amp; Drift Radar (Ref: {esc(drift_report.get('reference_signal_date', ''))})</h2>
  <div class="chips" style="margin-bottom:0.8rem">
    <span class="chip">Early-evidence bottlenecks tracked</span>
    <span class="chip">Freshness checks active (&ge;30d)</span>
    <span class="verdict-badge verdict-WATCH">Bet WATCH alerts: {ds.get('bet_watch_alerts', 0)}</span>
    <span class="chip">Candidate papers awaiting review</span>
  </div>
  <div class="grid">
    <div class="card"><h3>Active Bet Escalations</h3><ul>{watch_lis}</ul></div>
    <div class="card"><h3>Bottlenecks Needing Corroboration</h3><ul>{bn_lis}</ul></div>
    <div class="card"><h3>Candidate Signals Awaiting Meaning Review</h3><ul>{cand_lis}</ul></div>
  </div>
</section>"""

    mat_pills = ['<button class="pill active" data-mat="all">All maturities</button>'] + [
        f'<button class="pill" data-mat="{m}">{m}</button>' for m in ["emerging", "inflecting", "deploying", "bottlenecked"]
    ]
    cards = []
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            slug = sub["slug"]
            t = trends[slug]
            st = status_by_slug[slug]
            items = "".join(
                f'<li><code>{esc(s["date"])}</code> · <strong>{esc(s["direction"])}</strong> ({esc(s["institution_type"])}) — {esc_prose(s["summary"])} <code>sha256:{esc(s["source_sha256"][:8])}</code></li>'
                for s in by_slug[slug]
            )
            cards.append(f"""<article class="panel watch-card" data-mat="{esc(t['maturity'])}">
  <p class="eyebrow">{esc(theme['title'])} · Drift: <code>{esc(st['drift_status'])}</code> · Maturity: <code>{esc(t['maturity'])}</code></p>
  <h3><a href="trends/{esc(slug)}.html">{esc(t['title'])}</a></h3>
  <p><strong>Disproof trigger to watch:</strong> {esc_prose(t['why_ladder']['disproof_test'])}</p>
  <ul>{items}</ul>
</article>""")

    cli_help = """<section class="panel"><p class="eyebrow">Append a New Live Signal</p><pre>python3 scripts/signal_cli.py add --trend rlvr-verifiable-reasoning --institution academia --direction strengthens --source "https://arxiv.org/abs/..." --sha256 "&lt;digest&gt;" --summary "Key result" --note "Effect on disproof test"</pre></section>"""
    script = """<script>
document.querySelectorAll('#mat-filters .pill').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#mat-filters .pill').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const m = btn.dataset.mat;
    document.querySelectorAll('.watch-card').forEach(c => {
      c.classList.toggle('hidden', m !== 'all' && c.dataset.mat !== m);
    });
  });
});
</script>"""
    candidate_rows = []
    for candidate in (observation_candidates or {}).get("entries", []):
        source = candidate.get("source_url")
        hardware_link = candidate.get("hardware_evidence_link")
        source_html = (
            f'<a href="{esc(source)}" target="_blank" rel="noopener">Open evidence source ↗</a>'
            if isinstance(source, str) and source.startswith("https://")
            else ("Source is an authenticated hardware evidence bundle" if isinstance(hardware_link, dict) else "Source unavailable")
        )
        hardware_html = (
            f' · bundle <code>{esc(hardware_link.get("bundle_id", "unknown"))}</code>'
            f' · bundle sha256 <code>{esc(hardware_link.get("bundle_sha256", ""))}</code>'
            f' · report sha256 <code>{esc(hardware_link.get("verification_report_sha256", ""))}</code>'
            f' · measurement review <code>{esc(hardware_link.get("review_id", "unknown"))}</code>'
            f' · mapped reviewer <code>{esc(hardware_link.get("reviewer_id", "unknown"))}</code>'
            f' · evidence class <code>{esc(hardware_link.get("evidence_class", "unknown"))}</code>'
            if isinstance(hardware_link, dict)
            else ""
        )
        agentos_link = candidate.get("agentos_run_link")
        agentos_html = (
            f' · evidence class <code>{esc(candidate.get("evidence_class", "unknown"))}</code>'
            f' · AgentOS run <code>{esc(agentos_link.get("agent_run_id", "unknown"))}</code>'
            f' · receipt <code>sha256:{esc(agentos_link.get("decision_receipt_sha256", ""))}</code>'
            + (
                f' · replay <code>{esc(agentos_link.get("agent_replay_run_id", ""))}</code>'
                f' · comparison <code>sha256:{esc(agentos_link.get("replay_comparison_sha256", ""))}</code>'
                if agentos_link and agentos_link.get("agent_replay_run_id") else ""
            )
            if isinstance(agentos_link, dict)
            else " · no linked AgentOS run"
        )
        review_link = candidate.get("meaning_review_link")
        if isinstance(review_link, dict):
            reviewer_html = (
                f' · mapped reviewer ID <code>{esc(review_link.get("reviewer_id", "unknown"))}</code>'
                if review_link.get("reviewer_id") else ""
            )
            review_html = (
                f' · Meaning Review <code>{esc(review_link.get("review_id", "unknown"))}</code>'
                + reviewer_html
                + f' ({esc(review_link.get("review_status", "unknown"))}; claims_allowed: {esc(str(review_link.get("claims_allowed", False)).lower())})'
                + f' · source <code>sha256:{esc(review_link.get("source_sha256", ""))}</code>'
            )
        else:
            review_html = " · no linked Meaning Review"
        candidate_rows.append(
            f'<li><strong>{esc(candidate.get("signal_id", "unknown signal"))}</strong> · '
            f'candidate {esc(candidate.get("proposed_status", "unknown"))} · '
            f'{esc(str(candidate.get("observed_value", "unknown")))} {esc(candidate.get("unit", ""))} · '
            f'operator label: {esc(candidate.get("evaluator") or "unattributed")} (unverified) · '
            f'<code>{esc(candidate.get("recorded_at", "unknown"))}</code> · '
            f'<code>sha256:{esc(candidate.get("evidence_sha256", ""))}</code> · {source_html}{hardware_html}{review_html}{agentos_html}</li>'
        )
    observation_html = f'''<section class="panel" id="reviewable-watchlist-candidates">
  <p class="eyebrow">Merged proposals remain candidates</p>
  <h2>Watchlist Observations for Human Review</h2>
  <p>These evidence-linked observations do not change canonical signal status. A human must review any proposed status change.</p>
  <ul>{"".join(candidate_rows) or "<li>No published observation candidates.</li>"}</ul>
</section>'''
    main = f'{triage_html}{observation_html}<div class="filters" id="mat-filters">{"".join(mat_pills)}</div>{cli_help}{"".join(cards)}{script}'
    return shell("Watchlist & Source Checks", "watchlist", hero, main, depth=0)


def _render_bet_svg(bars: list[dict]) -> str:
    row_h = 30
    pad_y = 8
    label_w = 215
    bar_max = 260
    height = pad_y * 2 + len(bars) * row_h
    max_val = max((float(b["value"]) for b in bars), default=1.0) or 1.0
    parts = [f'<svg viewBox="0 0 640 {height}" role="img" aria-label="Laptop simulation benchmark comparison">']
    for idx, b in enumerate(bars):
        y = pad_y + idx * row_h
        val = max(0.0, float(b["value"]))
        w = max(6.0, (val / max_val) * bar_max)
        fill = "#1f5f5b" if b.get("highlight") else "#b54524"
        parts.append(
            f'<text x="{label_w - 8}" y="{y + 16}" text-anchor="end" font-size="11.5" '
            f'font-family="-apple-system,BlinkMacSystemFont,sans-serif" fill="#2c241e">{esc(b["label"])}</text>'
        )
        parts.append(
            f'<rect x="{label_w}" y="{y + 4}" width="{w:.1f}" height="16" rx="3" fill="{fill}" opacity="0.9"/>'
        )
        parts.append(
            f'<text x="{label_w + w + 8:.1f}" y="{y + 16}" font-size="11.5" font-weight="600" '
            f'font-family="-apple-system,BlinkMacSystemFont,sans-serif" fill="#2c241e">{esc(b["display"])}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def build_opportunities(bets: list[dict], trends: dict[str, dict], bet_results: dict | None = None) -> str:
    bet_results = bet_results or {}
    by_slug_res = bet_results.get("by_slug", {})
    verdicts = bet_results.get("verdicts", {})
    bench_count = bet_results.get("benchmark_count", len(by_slug_res))

    hero = """<p class="eyebrow">White-Space Collision Radar</p>
<h1>Where Two Hard Limits Collide — Concrete Engineering Bets</h1>
<p class="lede">When two physical or logical walls meet at once, single-field teams miss the interaction. Each memo pins the bounding course ideas, a two-week prototype, and the exact stop rule.</p>"""

    lim_keys = list(LIMIT_LABELS.keys())
    pair_map: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for b in bets:
        a, c = b["colliding_limits"]
        pair_map[(a, c)].append(b)
        pair_map[(c, a)].append(b)

    header = "<tr><th>Limit × Limit</th>" + "".join(f"<th>{esc(LIMIT_LABELS[k])}</th>" for k in lim_keys) + "</tr>"
    matrix_rows = []
    for r in lim_keys:
        tds = [f"<th>{esc(LIMIT_LABELS[r])}</th>"]
        for c in lim_keys:
            if r == c:
                tds.append("<td>—</td>")
            elif pair_map.get((r, c)):
                links = "<br/>".join(f'<a href="#{esc(b["slug"])}">{esc(b["slug"])}</a>' for b in pair_map[(r, c)])
                tds.append(f'<td style="background:#e3f0ef">{links}</td>')
            else:
                tds.append('<td style="color:#998b7d">open</td>')
        matrix_rows.append("<tr>" + "".join(tds) + "</tr>")

    scoreboard_html = ""
    if bench_count:
        n_proceed = verdicts.get("PROCEED", 0)
        n_watch = verdicts.get("WATCH", 0)
        n_kill = verdicts.get("KILL", 0)
        scoreboard_html = f"""<section class="panel" id="benchmark-scoreboard">
  <p class="eyebrow">Reproducible Laptop Benchmarks</p>
  <h2>How Each Engineering Bet Performs in Controlled Tests</h2>
  <p>Standalone Python simulations stress-testing each engineering bet directly against its stop rule.</p>
  <div class="chips">
    <span class="chip">Controlled laptop benchmarks</span>
    <span class="verdict-badge verdict-PROCEED">PROCEED: {n_proceed}</span>
    <span class="verdict-badge verdict-WATCH">WATCH: {n_watch}</span>
    <span class="verdict-badge verdict-KILL">KILL: {n_kill}</span>
  </div>
</section>"""

    bet_cards = []
    for b in bets:
        bounds = "".join(
            f'<li><code>{esc(humanize_repo_title(m["repo"]))}</code> — <strong>{esc(m["mechanism"])}</strong>: {esc_prose(m["bound"])}</li>'
            for m in b["course_theorems_bounding_it"]
        )
        tlinks = "".join(
            f'<a class="chip" href="trends/{esc(slug)}.html">{esc(trends[slug]["title"])}</a>'
            for slug in b["related_trends"]
            if slug in trends
        )
        res = by_slug_res.get(b["slug"])
        bench_html = ""
        if res:
            v = res["verdict"]
            svg = _render_bet_svg(res.get("bars", []))
            bench_html = f"""<div class="bet-bench verdict-card-{esc(v)}">
    <div class="bet-bench-head">
      <strong>Controlled Mechanism Benchmark</strong>
      <span class="verdict-badge verdict-{esc(v)}">{esc(v)}</span>
    </div>
    <p style="margin:0.25rem 0">{esc_prose(res['summary'])}</p>
    <p style="margin:0.25rem 0;font-size:0.88rem"><strong>Stop-rule check:</strong> {esc_prose(res['kill_check'])}</p>
    {svg}
  </div>"""
        bet_cards.append(f"""<article class="panel" id="{esc(b['slug'])}">
  <p class="eyebrow">Collision Bet · <code>{esc(LIMIT_LABELS.get(b['colliding_limits'][0], b['colliding_limits'][0]))}</code> × <code>{esc(LIMIT_LABELS.get(b['colliding_limits'][1], b['colliding_limits'][1]))}</code></p>
  <h3>{esc(b['title'])}</h3>
  <p><strong>Hypothesis:</strong> {esc_prose(b['hypothesis'])}</p>
  <p><strong>Why white space:</strong> {esc_prose(b['why_unexplored_white_space'])}</p>
  <h4>Bounding Course Mechanisms</h4>
  <ul>{bounds}</ul>
  <p><strong>2-Week Falsifiable Prototype:</strong> {esc_prose(b['two_week_prototype'])}</p>
  <p><strong>Stop Rule:</strong> {esc_prose(b['kill_criteria'])}</p>
  {bench_html}
  <div class="chips">{tlinks}</div>
</article>""")

    main = f'{scoreboard_html}<h2>Where Limits Collide Across Fields</h2><div class="table-wrap"><table><thead>{header}</thead><tbody>{"".join(matrix_rows)}</tbody></table></div><h2>Engineering &amp; Product Bet Memos</h2>{"".join(bet_cards)}'
    return shell("Collision Bets", "opportunities", hero, main, depth=0)


def build_digest(
    taxonomy: dict,
    trends: dict[str, dict],
    signal_data: dict,
    review_ledger: dict,
    bets: list[dict],
    bet_results: dict | None = None,
) -> str:
    bet_results = bet_results or {}
    verdicts = bet_results.get("verdicts", {})
    mat_counts = Counter(t["maturity"] for t in trends.values())
    lim_counts = Counter(t["why_ladder"]["fundamental_limit"] for t in trends.values())
    hero = """<p class="eyebrow">Executive Snapshot</p>
<h1>Signal Desk Digest</h1>
<p class="lede">Portfolio-level view of maturity stages, fundamental-limit concentration, laptop simulation bet benchmark verdicts, review-gate completion, and active falsification bottlenecks.</p>"""
    bottlenecks = [t for t in trends.values() if t["maturity"] == "bottlenecked"]
    bn_lis = "".join(
        f'<li><a href="trends/{esc(t["slug"])}.html"><strong>{esc(t["title"])}</strong></a> — {esc_prose(t["three_lenses"]["gap_diagnosis"])}</li>'
        for t in bottlenecks
    )
    mat_descriptions = {
        "emerging": "Early university proofs & initial lab prototypes",
        "inflecting": "Crossing from research demos into production trials",
        "deploying": "Live enterprise adoption with active operational trade-offs",
        "bottlenecked": "Stalled by a hard physical, memory, or verification wall",
    }
    mat_lis = "".join(
        f"<li><strong>{esc(k)}</strong> — {esc(mat_descriptions.get(k, 'Active frontier stage'))}</li>"
        for k in sorted(mat_counts.keys())
    )
    lim_lis = "".join(
        f"<li><strong>{esc(LIMIT_INSIGHT_HEADINGS.get(k, LIMIT_LABELS.get(k, k)))}</strong></li>"
        for k, _ in lim_counts.most_common()
    )
    main = f"""<div class="grid">
  <section class="card"><h3>Maturity Stages</h3><ul>{mat_lis}</ul></section>
  <section class="card"><h3>Six Binding Physical &amp; Logical Walls</h3><ul>{lim_lis}</ul></section>
  <section class="card"><h3>Verification &amp; Evidence Discipline</h3><ul>
    <li>Every brief pairs university theory, lab scaling, and live production reality</li>
    <li>Primary source hashes and inspection scopes pinned before publication</li>
    <li>Human meaning-review gate separates verified proofs from open drafts</li>
    <li>Engineering bets tested via reproducible laptop simulations (<strong>{verdicts.get('PROCEED', 0)} PROCEED</strong>, <strong>{verdicts.get('WATCH', 0)} WATCH</strong>, <strong>{verdicts.get('KILL', 0)} KILL</strong>)</li>
  </ul></section>
</div>
<section class="panel" style="margin-top:1.2rem">
  <h2>Active Bottlenecked Frontiers</h2>
  <ul>{bn_lis}</ul>
</section>"""
    return shell("Signal Digest", "digest", hero, main, depth=0)


def build_course_bridge(graph: dict) -> str:
    hero = f"""<p class="eyebrow">Cross-Course Foundations</p>
<h1>How University Course Ideas Explain Modern AI Bottlenecks</h1>
<p class="lede">Foundational proofs and mechanisms from leading university courses, organized by the six physical and logical limits they explain.</p>
<p class="hs-note">{harvest_note_html(graph)}</p>"""
    repo_cards = "".join(
        f'<div class="card"><h3><a href="{esc(r["repo_url"])}" target="_blank" rel="noopener">{esc(humanize_repo_title(r["repo"]))}</a></h3><p>Foundational lessons · <a href="https://mehtama1234.github.io/{esc(r["repo"])}/" target="_blank" rel="noopener">Open Course Guide &rarr;</a></p></div>'
        for r in graph["repos"]
    )
    by_limit: dict[str, list[dict]] = defaultdict(list)
    for e in graph["entries"]:
        by_limit[e["fundamental_limit"]].append(e)

    limit_sections = []
    for lim, label in LIMIT_LABELS.items():
        items = by_limit.get(lim, [])
        lis = "".join(
            f'<li><a href="{esc(e["packet_url"])}" target="_blank" rel="noopener"><strong>{esc(e["title"])}</strong></a> <span class="chip">{esc(humanize_repo_title(e["repo"]))}</span> — {esc_prose(e["question"][:160])}</li>'
            for e in items[:30]
        )
        more = "<p><em>Additional foundational lessons in this limit are indexed in Master Search.</em></p>" if len(items) > 30 else ""
        heading = LIMIT_INSIGHT_HEADINGS.get(lim, label)
        limit_sections.append(f'<section class="panel"><h2 id="limit-{esc(lim)}">{esc(heading)}</h2><ul>{lis}</ul>{more}</section>')

    main = f'<h2>University Courses Behind the Atlas</h2><div class="grid">{repo_cards}</div><h2>Foundational Lessons Grouped by What Limits Them</h2>{"".join(limit_sections)}'
    return shell("Course Foundations Portal", "bridge", hero, main, depth=0)


def build_trend_page(theme: dict, t: dict, trend_signals: list[dict]) -> str:
    tl = t["three_lenses"]
    wl = t["why_ladder"]
    l1 = t["mml"]["layer_1"]
    l2 = t["mml"]["layer_2"]
    l3 = t["mml"]["layer_3"]
    lim = wl["fundamental_limit"]
    lab_id = THEME_TO_LAB.get(theme["id"])
    lab_html = lab_container_html(lab_id) if lab_id else ""

    hero = f"""<p class="eyebrow">{esc(theme['title'])} · {esc(LIMIT_LABELS.get(lim, lim))} · {esc(t['maturity'])}</p>
<h1>{esc_prose(t['title'])}</h1>
<p class="lede">{esc_prose(l1['question_and_purpose'])}</p>"""

    everyday = "".join(f'<span class="chip">{esc(w)}</span>' for w in l1["everyday_words"])
    terms = "".join(
        f'<tr><td><code>{esc(item["term"])}</code></td><td>{esc_prose(item["plain_anchor"])}</td><td>{esc_prose(item["role"])}</td></tr>'
        for item in l3["precise_terms"]
    )
    anchors = "".join(
        f'<li><a href="https://github.com/mehtama1234/{esc(a["repo"])}/blob/HEAD/{esc(a["path"])}" target="_blank" rel="noopener">{esc(humanize_repo_title(a["repo"]))} · <code>{esc(a["path"])}</code></a> — {esc_prose(a["why"])}</li>'
        for a in l3["course_anchors"]
    )
    sig_rows = "".join(
        f'<li><code>{esc(s["date"])}</code> · <strong>{esc(s["direction"])}</strong> ({esc(s["institution_type"])}) — {esc_prose(s["summary"])}</li>'
        for s in trend_signals
    )

    pillar_slug = THEME_TO_PILLAR.get(theme["id"], "verifiable-reasoning-and-data-flywheels")
    plates_html = f"""<section class="panel">
  <p class="eyebrow">Bespoke 2.5D Coffee &amp; Cream Architectural Plates</p>
  <h2>System Architecture &amp; Binding Fundamental Limit</h2>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:1rem;">
    <div>{render_pillar_25d(pillar_slug)}</div>
    <div>{render_limit_25d(lim)}</div>
  </div>
</section>"""

    main = f"""<div class="banner"><strong>Review Gate:</strong> <code>{esc(t['review_status'])}</code> · <code>claims_allowed: {str(t['claims_allowed']).lower()}</code> · Pinned source: {esc(humanize_repo_title(t['source_repo']))} · <code>{esc(t['source_path'])}</code> (<code>sha256: {esc(t['source_sha256'][:12])}…</code>, {esc(t['inspection_scope'])}) · <a href="../workbench.html">Review in Workbench →</a></div>

{plates_html}

<section class="panel">
  <p class="eyebrow">Three-Lens Triangulation</p>
  <h2>Academia · Industrial Lab · Industry Reality</h2>
  <div class="lens-grid">
    <div class="lens"><h3>Academia Signal</h3><p>{esc_prose(tl['academia_signal'])}</p></div>
    <div class="lens"><h3>Industrial Lab Signal</h3><p>{esc_prose(tl['industrial_lab_signal'])}</p></div>
    <div class="lens"><h3>Industry Deployment Signal</h3><p>{esc_prose(tl['industry_signal'])}</p></div>
  </div>
  <p><strong>Gap diagnosis:</strong> {esc_prose(tl['gap_diagnosis'])}</p>
</section>

{lab_html}

<section class="panel">
  <p class="eyebrow">5-Rung Why-Ladder</p>
  <h2>Down to the Fundamental Limit ({esc(LIMIT_LABELS.get(lim, lim))})</h2>
  <ol>
    <li><strong>What changed:</strong> {esc_prose(wl['what_changed'])}</li>
    <li><strong>Why it helps:</strong> {esc_prose(wl['why_it_helps'])}</li>
    <li><strong>Why that matters ({esc(lim)}):</strong> {esc_prose(wl['why_that_matters'])}</li>
    <li><strong>Simple picture:</strong> {esc_prose(wl['simple_picture'])}</li>
    <li><strong>Disproof / plateau test:</strong> {esc_prose(wl['disproof_test'])}</li>
  </ol>
</section>

<section class="panel">
  <p class="eyebrow">MML 3-Layer Plain-Language Brief</p>
  <h2>Layer 1 — Everyday Words First</h2>
  <div class="chips">{everyday}</div>
  <p><strong>Plain answer:</strong> {esc_prose(l1['layer_1_plain_answer'])}</p>
  <p><strong>What flips the answer:</strong> {esc_prose(l1['answer_changing_condition'])}</p>
  <h3>Layer 2 — Familiar Analogy &amp; Transfer</h3>
  <p><strong>Familiar situation:</strong> {esc_prose(l2['familiar_situation'])}</p>
  <p><strong>What the analogy does not preserve:</strong> {esc_prose(l2['what_analogy_does_not_preserve'])}</p>
  <p><strong>Transfer puzzle:</strong> {esc_prose(l2['transfer']['prompt'])}</p>
  <ul>
    <li><strong>Strong:</strong> {esc_prose(l2['transfer']['rubric']['strong'])}</li>
    <li><strong>Partial:</strong> {esc_prose(l2['transfer']['rubric']['partial'])}</li>
    <li><strong>Misconception:</strong> {esc_prose(l2['transfer']['rubric']['misconception'])}</li>
  </ul>
  <h3>Layer 3 — Precise Terms, Course Anchors &amp; Scope Limits</h3>
  <div class="table-wrap"><table><thead><tr><th>Term</th><th>Plain Anchor</th><th>Technical Role</th></tr></thead><tbody>{terms}</tbody></table></div>
  <h4>Course Anchors</h4>
  <ul>{anchors}</ul>
  <p><strong>Scope limits:</strong> {esc_prose(l3['evidence']['scope_limits'])}</p>
</section>

<section class="panel">
  <p class="eyebrow">Signal Timeline</p>
  <h3>Pinned Evidence Signals</h3>
  <ul>{sig_rows}</ul>
  <p><a href="../watchlist.html">Open full Watchlist &amp; Source Checks →</a></p>
</section>"""
    return shell(t["title"], "index", hero, main, depth=1, extra_js="labs.js")


def build_world_models_radar(
    taxonomy: dict,
    trends: dict[str, dict],
    bets: list[dict],
    by_slug_sigs: dict[str, list[dict]],
) -> str:
    wm_theme_ids = {
        "physical_ai_control_and_world_models",
        "world_models_industrial_verticals",
        "world_model_evaluation_and_economics",
    }
    wm_themes = [th for th in taxonomy["themes"] if th["id"] in wm_theme_ids]
    wm_slugs = [sub["slug"] for th in wm_themes for sub in th["subthemes"]]
    wm_bets = [b for b in bets if any(tid in wm_theme_ids for tid in b.get("themes_bridged", []))]

    hero = """<p class="eyebrow">End-to-End World Models Radar · Academia · Industrial Labs · Industry</p>
<h1>World Models End-to-End: Mechanisms, Production Verticals &amp; Evaluation</h1>
<p class="lede">Unifies core world-model mechanisms (UPenn CIS 6280, AA203, RL), industrial-lab &amp; production verticals (Waymo World Model / Genie 3, NVIDIA Cosmos, Wayve GAIA, DeepMind GenCast, AIDO Cell, CWM/WorldCoder), and physics/control evaluation (WorldMark, Physics-IQ Verified, WorldModelBench, WorldScore) into one living 3-lens radar.</p>
<div class="stats">
  <div class="stat"><strong>3 Lenses</strong><span>Academia · Labs · Industry</span></div>
  <div class="stat"><strong>10 Hz → 500 Hz</strong><span>Control &amp; Physics Loop Gap</span></div>
  <div class="stat"><strong>6 Limits</strong><span>Physical &amp; Verification Walls</span></div>
  <div class="stat"><strong>Disproof Tests</strong><span>Falsifiable Engineering Bets</span></div>
</div>"""

    sections = [
        f'<div class="banner"><strong>Course Grounding:</strong> First-principles lecture derivations &amp; core syllabus resources live in <a href="https://github.com/mehtama1234/upenn-cis6280-world-models-concepts-research" target="_blank" rel="noopener">{esc(humanize_repo_title("upenn-cis6280-world-models-concepts-research"))}</a>; this Radar tracks cross-ecosystem Academia · Industrial Lab · Industry signals and falsification tests.</div>'
    ]
    for th in wm_themes:
        rows = []
        for sub in th["subthemes"]:
            slug = sub["slug"]
            t = trends[slug]
            tl = t["three_lenses"]
            lim = t["why_ladder"]["fundamental_limit"]
            rows.append(f"""<tr>
  <td>
    <strong><a href="trends/{esc(slug)}.html">{esc(t['title'])}</a></strong><br/>
    <span class="chip limit">{esc(LIMIT_LABELS.get(lim, lim))}</span>
    <span class="chip maturity">{esc(t['maturity'])}</span>
  </td>
  <td>{esc_prose(tl['academia_signal'])}</td>
  <td>{esc_prose(tl['industrial_lab_signal'])}</td>
  <td>{esc_prose(tl['industry_signal'])}</td>
  <td><strong>{esc_prose(tl['gap_diagnosis'])}</strong></td>
</tr>""")
        sections.append(f"""<section class="theme-block">
  <div class="theme-head">
    <h2>{esc(th['title'])}</h2>
    <p>{esc(th['plain_question'])}</p>
  </div>
  <div class="table-wrap">
    <table class="matrix">
      <thead><tr><th>Subtheme / Trend</th><th>Academia</th><th>Industrial Lab</th><th>Industry</th><th>Gap Diagnosis</th></tr></thead>
      <tbody>{"".join(rows)}</tbody>
    </table>
  </div>
</section>""")

    bet_cards = []
    for b in wm_bets:
        bet_cards.append(f"""<article class="card">
  <p class="eyebrow">{esc(b['colliding_limits'][0])} × {esc(b['colliding_limits'][1])}</p>
  <h3>{esc(b['title'])}</h3>
  <p>{esc_prose(b['hypothesis'])}</p>
  <p><strong>When this breaks:</strong> {esc_prose(b['kill_criteria'])}</p>
  <p><a class="chip" href="opportunities.html">Open Collision Bets →</a></p>
</article>""")
    sections.append(f"""<section class="theme-block">
  <div class="theme-head">
    <h2>World-Model White-Space Collision Bets</h2>
    <p>Where two fundamental limits collide across mechanisms, verticals, and evaluation.</p>
  </div>
  <div class="grid">{"".join(bet_cards)}</div>
</section>""")

    return shell("World Models Radar", "world_models", hero, "\n".join(sections))


def main() -> int:
    taxonomy = json.loads((ROOT / "data" / "taxonomy.json").read_text(encoding="utf-8"))
    graph = json.loads((ROOT / "data" / "course-graph.json").read_text(encoding="utf-8"))
    signal_data = json.loads((ROOT / "data" / "signal-ledger.json").read_text(encoding="utf-8"))
    review_ledger = json.loads((ROOT / "data" / "review-ledger.json").read_text(encoding="utf-8"))
    bets = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(BETS_DIR.glob("*.json"))]
    bet_results_path = ROOT / "data" / "bet-results.json"
    bet_results = json.loads(bet_results_path.read_text(encoding="utf-8")) if bet_results_path.exists() else {}
    drift_path = ROOT / "data" / "signal-candidates.json"
    drift_report = json.loads(drift_path.read_text(encoding="utf-8")) if drift_path.exists() else {}
    observation_candidates_path = ROOT / "data" / "watchlist-observation-candidates.json"
    observation_candidates = (
        json.loads(observation_candidates_path.read_text(encoding="utf-8"))
        if observation_candidates_path.exists()
        else {"version": "1.0", "entries": []}
    )
    if (
        observation_candidates.get("version") not in {"1.0", "1.1", "1.2"}
        or not isinstance(observation_candidates.get("entries"), list)
    ):
        raise ValueError("watchlist-observation-candidates.json has an invalid version or entries list")

    trends: dict[str, dict] = {}
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            p = TRENDS_DIR / f"{sub['slug']}.json"
            trends[sub["slug"]] = json.loads(p.read_text(encoding="utf-8"))

    by_slug_sigs: dict[str, list[dict]] = defaultdict(list)
    for s in signal_data["signals"]:
        by_slug_sigs[s["trend_slug"]].append(s)

    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / "trends").mkdir(parents=True, exist_ok=True)
    (SITE / "style.css").write_text(STYLE_CSS, encoding="utf-8")
    (SITE / "labs.js").write_text(LABS_JS, encoding="utf-8")
    (SITE / "index.html").write_text(build_index(taxonomy, trends, graph, bets, signal_data["signals"]), encoding="utf-8")
    (SITE / "world-models.html").write_text(build_world_models_radar(taxonomy, trends, bets, by_slug_sigs), encoding="utf-8")
    (SITE / "matrix.html").write_text(build_matrix(taxonomy, trends), encoding="utf-8")
    (SITE / "labs.html").write_text(build_labs_page(), encoding="utf-8")
    (SITE / "workbench.html").write_text(build_workbench(taxonomy, trends, review_ledger), encoding="utf-8")
    (SITE / "watchlist.html").write_text(
        build_watchlist(taxonomy, trends, signal_data, drift_report, observation_candidates),
        encoding="utf-8",
    )
    papers_dir = ROOT / "analysis" / "papers"
    papers = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(papers_dir.glob("*.json"))] if papers_dir.exists() else []
    vision_map_path = ROOT / "data" / "vision-map.json"
    vision_map = json.loads(vision_map_path.read_text(encoding="utf-8")) if vision_map_path.exists() else {}

    (SITE / "opportunities.html").write_text(build_opportunities(bets, trends, bet_results), encoding="utf-8")
    (SITE / "papers.html").write_text(build_papers_page(papers, trends, bets, vision_map, shell), encoding="utf-8")
    (SITE / "vision.html").write_text(build_vision_page(vision_map, trends, shell), encoding="utf-8")
    (SITE / "digest.html").write_text(build_digest(taxonomy, trends, signal_data, review_ledger, bets, bet_results), encoding="utf-8")
    (SITE / "course-bridge.html").write_text(build_course_bridge(graph), encoding="utf-8")
    (SITE / "graph.html").write_text(build_graph_page(taxonomy, trends, graph, bets, bet_results, shell), encoding="utf-8")
    atlas_search_html = build_search_page(taxonomy, trends, graph, bets, bet_results, signal_data, shell)
    (SITE / "atlas-search.html").write_text(atlas_search_html, encoding="utf-8")
    if not (SITE / "search.html").exists() or "Cross-Course Master Search" not in (SITE / "search.html").read_text(encoding="utf-8", errors="ignore"):
        (SITE / "search.html").write_text(atlas_search_html, encoding="utf-8")
    (SITE / "studio.html").write_text(build_studio_page(taxonomy, trends, graph, shell), encoding="utf-8")

    wp_path = ROOT / "data" / "whitepapers.json"
    dk_path = ROOT / "data" / "decks.json"
    lab_res_path = ROOT / "data" / "exports" / "lab-verification-results.json"
    limit_counts = dict(Counter(t["why_ladder"]["fundamental_limit"] for t in trends.values()))
    lab_list = json.loads(lab_res_path.read_text(encoding="utf-8")).get("labs", []) if lab_res_path.exists() else []
    if wp_path.exists():
        wps = json.loads(wp_path.read_text(encoding="utf-8")).get("whitepapers", [])
        (SITE / "whitepapers").mkdir(parents=True, exist_ok=True)
        (SITE / "whitepapers.html").write_text(build_whitepapers_index(wps, limit_counts, lab_list, shell), encoding="utf-8")
        for wp in wps:
            (SITE / "whitepapers" / f"{wp['slug']}.html").write_text(
                build_whitepaper_detail(wp, limit_counts, lab_list, shell), encoding="utf-8"
            )
    if dk_path.exists():
        dks = json.loads(dk_path.read_text(encoding="utf-8")).get("decks", [])
        (SITE / "decks").mkdir(parents=True, exist_ok=True)
        (SITE / "decks.html").write_text(build_decks_index(dks, limit_counts, shell), encoding="utf-8")
        for dk in dks:
            (SITE / "decks" / f"{dk['slug']}.html").write_text(
                build_deck_presenter(dk, limit_counts, lab_list), encoding="utf-8"
            )
    proto_path = ROOT / "data" / "prototype-results.json"
    if proto_path.exists():
        proto_data = json.loads(proto_path.read_text(encoding="utf-8"))
        (SITE / "prototypes.html").write_text(build_prototypes_page(proto_data, shell), encoding="utf-8")
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            slug = sub["slug"]
            (SITE / "trends" / f"{slug}.html").write_text(
                build_trend_page(theme, trends[slug], by_slug_sigs[slug]), encoding="utf-8"
            )
    from drawing_set_site import build as build_drawing_set  # drawing-set pages under site/guide/

    drawing_set_pages = build_drawing_set()
    print(f"built drawing-set pages -> {SITE / 'guide'} ({drawing_set_pages} pages)")
    print(f"built Signal Desk v2 site -> {SITE} (14 hub pages + {len(trends)} trend pages + {len(LAB_META)} Zero-GPU labs)")
    return 0


def _load_limit_counts_and_labs() -> tuple[dict[str, int], list[dict]]:
    taxonomy = json.loads((ROOT / "data" / "taxonomy.json").read_text(encoding="utf-8"))
    trends: dict[str, dict] = {}
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            p = TRENDS_DIR / f"{sub['slug']}.json"
            trends[sub["slug"]] = json.loads(p.read_text(encoding="utf-8"))
    limit_counts = dict(Counter(t["why_ladder"]["fundamental_limit"] for t in trends.values()))
    lab_res_path = ROOT / "data" / "exports" / "lab-verification-results.json"
    lab_list = json.loads(lab_res_path.read_text(encoding="utf-8")).get("labs", []) if lab_res_path.exists() else []
    return limit_counts, lab_list


def build_whitepapers_html() -> int:
    wp_path = ROOT / "data" / "whitepapers.json"
    if not wp_path.exists():
        return 0
    limit_counts, lab_list = _load_limit_counts_and_labs()
    wps = json.loads(wp_path.read_text(encoding="utf-8")).get("whitepapers", [])
    (SITE / "whitepapers").mkdir(parents=True, exist_ok=True)
    (SITE / "whitepapers.html").write_text(build_whitepapers_index(wps, limit_counts, lab_list, shell), encoding="utf-8")
    for wp in wps:
        (SITE / "whitepapers" / f"{wp['slug']}.html").write_text(
            build_whitepaper_detail(wp, limit_counts, lab_list, shell), encoding="utf-8"
        )
    return len(wps)


def build_decks_html() -> int:
    dk_path = ROOT / "data" / "decks.json"
    if not dk_path.exists():
        return 0
    limit_counts, lab_list = _load_limit_counts_and_labs()
    dks = json.loads(dk_path.read_text(encoding="utf-8")).get("decks", [])
    (SITE / "decks").mkdir(parents=True, exist_ok=True)
    (SITE / "decks.html").write_text(build_decks_index(dks, limit_counts, shell), encoding="utf-8")
    for dk in dks:
        (SITE / "decks" / f"{dk['slug']}.html").write_text(
            build_deck_presenter(dk, limit_counts, lab_list), encoding="utf-8"
        )
    return len(dks)


if __name__ == "__main__":
    raise SystemExit(main())
