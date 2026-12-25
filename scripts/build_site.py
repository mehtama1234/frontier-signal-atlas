#!/usr/bin/env python3
"""Phase 4 (v2): Build the full Frontier Signal Desk v2 static site into site/."""
from __future__ import annotations

import html
import json
from collections import Counter, defaultdict
from pathlib import Path

from labs_bundle import LAB_META, LABS_JS, THEME_TO_LAB, lab_container_html
from studio_builder import build_studio_page
from atlas_views import (
    build_graph_page,
    build_papers_page,
    build_search_page,
    build_vision_page,
    direction_label,
    esc_plain,
    lens_label,
    maturity_label,
    plain_english,
    repo_label,
    review_status_label,
    scope_label,
)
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
        ("world_models", f"{prefix}world-models.html", "World Models"),
        ("matrix", f"{prefix}matrix.html", "Compare Views"),
        ("labs", f"{prefix}labs.html", "Interactive Demos"),
        ("workbench", f"{prefix}workbench.html", "Review Desk"),
        ("watchlist", f"{prefix}watchlist.html", "Open Risks"),
        ("opportunities", f"{prefix}opportunities.html", "Stress Tests"),
        ("papers", f"{prefix}papers.html", "Papers"),
        ("whitepapers", f"{prefix}whitepapers.html", "Whitepapers"),
        ("decks", f"{prefix}decks.html", "Slide Decks"),
        ("prototypes", f"{prefix}prototypes.html", "Live Demos"),
        ("vision", f"{prefix}vision.html", "Vision"),
        ("digest", f"{prefix}digest.html", "Summary"),
        ("bridge", f"{prefix}course-bridge.html", "Course Guides"),
        ("graph", f"{prefix}graph.html", "Topic Map"),
        ("search", f"{prefix}search.html", "Search"),
        ("fleet", f"{prefix}fleet.html", "Course Library"),
        ("radar", f"{prefix}opportunities-radar.html", "2027–2031 Outlook"),
        ("studio", f"{prefix}studio.html", "Practice Studio"),
        ("os_studio", f"{prefix}os/index.html", "Workspace"),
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
  <footer>Frontier Signal Atlas · Draft — awaiting human review.</footer>{js_line}
</body>
</html>
""")


def build_index(taxonomy: dict, trends: dict[str, dict], graph: dict, bets: list[dict], signals: list[dict]) -> str:
    hero = ""
    opening = f"""{drawing_defs()}<section class="hs-open" aria-labelledby="atlas-h">
  <div class="hs-open__text">
    <p class="hk-kicker"><span>University Research</span><span>Research Labs</span><span>Real-World Companies</span></p>
    <h1 id="atlas-h">Where Modern Technology Works — and <em>Where It Breaks</em></h1>
    <p class="hs-lede">Plain-English guides across AI, chips, robotics, energy, sensing, and science — comparing what university math proves, what labs build, and where real companies still hit hard physical and human limits.</p>
  </div>
  {atlas_system_figure(1)}
</section>"""

    filter_pills = ['<button class="pill active" data-limit="all">All limits</button>'] + [
        f'<button class="pill" data-limit="{k}">{esc(v)}</button>' for k, v in LIMIT_LABELS.items()
    ]
    limit_counts = dict(Counter(t["why_ladder"]["fundamental_limit"] for t in trends.values()))
    sections = [
        f'<div class="panel" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:1rem;align-items:center;margin-bottom:1.4rem;"><div><p class="eyebrow">Field Guides &amp; Presentations</p><h2 style="margin-top:0;">Whitepapers, Slide Decks, Startups &amp; Live Demos</h2><p>Explore where each field is headed over the next five years, which companies are solving real problems, where patents are crowded versus open, and runnable demos you can test on any laptop.</p><div style="display:flex;flex-wrap:wrap;gap:0.5rem;"><a class="pill active" href="whitepapers.html">Whitepapers</a><a class="pill" href="decks/deck-06-investor-and-enterprise-pitch.html">Investor Pitch</a><a class="pill" href="decks.html">Slide Decks</a><a class="pill" href="prototypes.html">Live Demos</a><a class="pill" style="background:#9e4222;color:#fffdf9;border-color:#9e4222;font-weight:700;" href="startup-landscape.html">Startups &amp; Patents</a><a class="pill" href="decks/deck-07-sota-startup-patent-whitespace.html">Startup &amp; Patent Deck</a></div></div><div>{chart_figure(limit_chart(limit_counts, LIMIT_WALL_LABELS, "Where Bottlenecks Sit"), 2, "How bottlenecks spread across tracked topics", "Measured")}</div></div>',
        f'<div class="filters" id="limit-filters">{"".join(filter_pills)}</div>',
    ]

    for theme in taxonomy["themes"]:
        cards = []
        for sub in theme["subthemes"]:
            t = trends[sub["slug"]]
            lim = t["why_ladder"]["fundamental_limit"]
            l1 = t["mml"]["layer_1"]
            cards.append(f"""<article class="card trend-card" data-limit="{esc(lim)}">
  <p class="eyebrow">{esc(repo_label(t['source_repo']))}</p>
  <h3><a href="trends/{esc(sub['slug'])}.html">{esc_plain(t['title'])}</a></h3>
  <p>{esc_plain(l1['question_and_purpose'])}</p>
  <p><strong>Where it breaks in real use:</strong> {esc_plain(t['three_lenses']['gap_diagnosis'])}</p>
  <div class="chips">
    <span class="chip limit">{esc(LIMIT_LABELS.get(lim, lim))}</span>
    <span class="chip maturity">{esc(maturity_label(t['maturity']))}</span>
    <a class="chip" href="trends/{esc(sub['slug'])}.html">Read the guide &amp; try the demo →</a>
  </div>
</article>""")
        sections.append(f"""<section class="theme-block" id="{esc(theme['id'])}">
  <h2>{esc_plain(theme['title'])}</h2>
  <p>{esc_plain(theme['plain_question'])}</p>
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
    return shell("Themes", "index", hero, "\n".join(sections) + script, depth=0, extra_head=kit_head(""), open_html=opening)


def build_matrix(taxonomy: dict, trends: dict[str, dict]) -> str:
    hero = """<p class="eyebrow">Compare Views</p>
<h1>Where University Math, Research Labs, and Real Products Disagree</h1>
<p class="lede">Side-by-side comparison showing what university math proves, what research labs are scaling, where real systems hit memory wire, wait-time, or checking walls, and the exact test that would prove each claim wrong.</p>"""
    rows = []
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            t = trends[sub["slug"]]
            tl = t["three_lenses"]
            wl = t["why_ladder"]
            rows.append(f"""<tr>
  <td><strong><a href="trends/{esc(sub['slug'])}.html">{esc_plain(t['title'])}</a></strong><br/><span class="chip limit">{esc(LIMIT_LABELS.get(wl['fundamental_limit'], wl['fundamental_limit']))}</span> <span class="chip maturity">{esc(maturity_label(t['maturity']))}</span></td>
  <td>{esc_plain(tl['academia_signal'])}</td>
  <td>{esc_plain(tl['industrial_lab_signal'])}</td>
  <td>{esc_plain(tl['industry_signal'])}</td>
  <td>{esc_plain(tl['gap_diagnosis'])}</td>
  <td>{esc_plain(wl['disproof_test'])}</td>
</tr>""")
    table = f"""<div class="table-wrap"><table>
  <thead>
    <tr><th>Topic &amp; Limit</th><th>University Research</th><th>Research Labs</th><th>Real-World Companies</th><th>Where It Breaks in Real Use</th><th>What Would Prove This Wrong</th></tr>
  </thead>
  <tbody>{"".join(rows)}</tbody>
</table></div>"""
    return shell("Compare Views", "matrix", hero, table, depth=0)


def build_labs_page() -> str:
    hero = """<p class="eyebrow">Interactive Demos · Runs Right in Your Browser</p>
<h1>Interactive Demos</h1>
<p class="lede">Drag a single slider to watch modern AI and physical systems cross their breaking point — from slow memory wires and gamed scores to slow feedback and physical safety limits — right in your browser.</p>"""
    body = "\n".join(lab_container_html(m[0]) for m in LAB_META)
    return shell("Interactive Demos", "labs", hero, body, depth=0, extra_js="labs.js")


def build_workbench(taxonomy: dict, trends: dict[str, dict], review_ledger: dict) -> str:
    hero = """<p class="eyebrow">Practice &amp; Human Review</p>
<h1>Test Your Intuition Before Checking the Answer</h1>
<p class="lede">Predict how a physical, information, or scorecard limit plays out in an unfamiliar setting before unlocking the answer key, grade your own answer, and record your human review decision.</p>"""

    cards = []
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            t = trends[sub["slug"]]
            l1 = t["mml"]["layer_1"]
            l2 = t["mml"]["layer_2"]
            pid = t["id"]
            status_txt = review_status_label(t.get("review_status", ""), t.get("claims_allowed"))
            cards.append(f"""<article class="panel wb-card" data-pid="{esc(pid)}" data-slug="{esc(sub['slug'])}">
  <p class="eyebrow">{esc_plain(theme['title'])}</p>
  <h3><a href="trends/{esc(sub['slug'])}.html">{esc_plain(t['title'])}</a> <span class="chip warn wb-status">{esc(status_txt)}</span></h3>
  <p><strong>Everyday puzzle:</strong> {esc_plain(l1['question_and_purpose'])}</p>
  <p><strong>Step 1 — Predict before peeking:</strong> {esc_plain(l2['transfer']['prompt'])}</p>
  <textarea class="wb-attempt" placeholder="Write your own prediction before revealing the answer key..."></textarea>
  <div style="margin:0.6rem 0"><button type="button" class="btn primary wb-unlock">Reveal Answer Key &amp; Unlock Review</button></div>
  <div class="wb-stage2 hidden">
    <div class="lens">
      <p><strong>Strong answer:</strong> {esc_plain(l2['transfer']['rubric']['strong'])}</p>
      <p><strong>Partial answer:</strong> {esc_plain(l2['transfer']['rubric']['partial'])}</p>
      <p><strong>Common trap:</strong> {esc_plain(l2['transfer']['rubric']['misconception'])}</p>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:0.7rem;align-items:center;margin-top:0.75rem">
      <label>Self-grade:
        <select class="wb-grade">
          <option value="strong">Strong (+45d revisit)</option>
          <option value="partial">Partial (+14d revisit)</option>
          <option value="misconception">Needs revisit (+3d)</option>
        </select>
      </label>
      <label>Decision:
        <select class="wb-decision">
          <option value="accept">Accept (mark as reviewed)</option>
          <option value="revise">Revise</option>
          <option value="reject">Reject</option>
        </select>
      </label>
      <input type="text" class="wb-note" placeholder="Reviewer note (e.g. Checked source and limit)" style="min-width:240px;flex:1" />
      <button type="button" class="btn primary wb-save">Save Review</button>
    </div>
    <pre class="wb-cli hidden"></pre>
  </div>
</article>""")

    main = f"""<section class="panel" id="wb-summary">
  <p class="eyebrow">Session Progress &amp; Revisit Queue</p>
  <p id="wb-progress">Reviewed in this session: <strong>0</strong></p>
  <div style="display:flex;flex-wrap:wrap;gap:0.6rem">
    <button type="button" class="btn" id="wb-export">Download saved reviews</button>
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
    q.innerHTML = '<strong>Revisit Queue:</strong><ul>' + entries.map(e => `<li><code>${{e.packet_id}}</code> — <strong>${{e.decision}}</strong> (${{e.self_grade}}), next revisit <code>${{e.next_revisit_utc.slice(0,10)}}</code></li>`).join('') + '</ul>';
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
      unlockBtn.textContent = 'Answer Key Unlocked';
    }});
    saveBtn.addEventListener('click', () => {{
      const grade = card.querySelector('.wb-grade').value;
      const decision = card.querySelector('.wb-decision').value;
      const note = (card.querySelector('.wb-note').value || 'Reviewed via Review Desk').trim();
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
    return shell("Review Desk", "workbench", hero, main, depth=0)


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

    hero = """<p class="eyebrow">Live Evidence &amp; Risk Tracker</p>
<h1>Open Risks &amp; Warning Signs</h1>
<p class="lede">Every claim in this atlas carries a clear test that would prove it wrong. Track primary papers, hardware measurements, and real-world failure reports that either back up an idea or show where memory wires, wait time, or score limits break it.</p>"""

    triage_html = ""
    if drift_report:
        ds = drift_report.get("summary", {})
        watch_lis = "".join(
            f'<li><a href="opportunities.html#{esc(a["slug"])}"><strong>{esc_plain(a["slug"].replace("-", " ").title())}</strong></a> <span class="verdict-badge verdict-{esc(a["verdict"])}">{esc(a["verdict"])}</span> — {esc_plain(a["kill_check"])}</li>'
            for a in drift_report.get("bet_watch_alerts", [])
        ) or "<li>No active stress-test alerts right now.</li>"
        bn_lis = "".join(
            f'<li><a href="trends/{esc(b["slug"])}.html"><strong>{esc_plain(b["title"])}</strong></a> — {esc_plain(b["gap_diagnosis"])}</li>'
            for b in drift_report.get("single_signal_bottlenecks", [])[:6]
        ) or "<li>All blocked topics are backed by multiple sources.</li>"
        cand_lis = "".join(
            f'<li><code>{esc(c.get("published") or "unverified")}</code> · <a href="{esc(c["url"])}" target="_blank" rel="noopener">{esc_plain(c["title"])}</a> (Draft — awaiting human review)</li>'
            for c in drift_report.get("candidate_signals", [])[:6]
        ) or "<li>No unreviewed new papers waiting right now.</li>"
        triage_html = f"""<section class="panel" id="signal-triage">
  <p class="eyebrow">What Changed Recently</p>
  <h2>Where New Evidence Challenges Existing Assumptions</h2>
  <p>The items below flag where a stress test hit a warning threshold, where a real-world bottleneck rests on only one source, or where new evidence is waiting for human review.</p>
  <div class="grid">
    <div class="card"><h3>Active Stress-Test Alerts</h3><ul>{watch_lis}</ul></div>
    <div class="card"><h3>Bottlenecks Needing More Evidence</h3><ul>{bn_lis}</ul></div>
    <div class="card"><h3>New Evidence Awaiting Review</h3><ul>{cand_lis}</ul></div>
  </div>
</section>"""

    mat_pills = ['<button class="pill active" data-mat="all">All stages</button>'] + [
        f'<button class="pill" data-mat="{m}">{esc(maturity_label(m))}</button>' for m in ["emerging", "inflecting", "deploying", "bottlenecked"]
    ]
    cards = []
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            slug = sub["slug"]
            t = trends[slug]
            st = status_by_slug[slug]
            items = "".join(
                f'<li><code>{esc(s["date"])}</code> · <strong>{esc(direction_label(s["direction"]))}</strong> ({esc(lens_label(s["institution_type"]))}) — {esc_plain(s["summary"])}</li>'
                for s in by_slug[slug]
            )
            drift_txt = str(st["drift_status"]).replace("_", " ").capitalize()
            cards.append(f"""<article class="panel watch-card" data-mat="{esc(t['maturity'])}">
  <p class="eyebrow">{esc_plain(theme['title'])} · Status: {esc(drift_txt)} · Stage: {esc(maturity_label(t['maturity']))}</p>
  <h3><a href="trends/{esc(slug)}.html">{esc_plain(t['title'])}</a></h3>
  <p><strong>What would prove this wrong:</strong> {esc_plain(t['why_ladder']['disproof_test'])}</p>
  <ul>{items}</ul>
</article>""")

    cli_help = """<section class="panel"><p class="eyebrow">Add a New Evidence Note</p><p>Contributors can record a new source-checked observation locally using <code>scripts/signal_cli.py</code>.</p></section>"""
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
            else ("Source is a verified hardware measurement bundle" if isinstance(hardware_link, dict) else "Source unavailable")
        )
        review_link = candidate.get("meaning_review_link")
        if isinstance(review_link, dict):
            review_html = f' · {esc(review_status_label(review_link.get("review_status", ""), review_link.get("claims_allowed")))}'
        else:
            review_html = " · Draft — awaiting human review"
        candidate_rows.append(
            f'<li><strong>{esc_plain(str(candidate.get("signal_id", "observation")).replace("_", " "))}</strong> · '
            f'proposed stage: {esc(maturity_label(candidate.get("proposed_status", "unknown")))} · '
            f'{esc(str(candidate.get("observed_value", "unknown")))} {esc_plain(candidate.get("unit", ""))} · '
            f'recorded {esc(candidate.get("recorded_at", "unknown"))} · {source_html}{review_html}</li>'
        )
    observation_html = f'''<section class="panel" id="reviewable-watchlist-candidates">
  <p class="eyebrow">Draft Proposals Awaiting Human Review</p>
  <h2>Observations for Human Review</h2>
  <p>These observations do not automatically change any status. A human reviewer must check every proposed change first.</p>
  <ul>{"".join(candidate_rows) or "<li>No pending observations right now.</li>"}</ul>
</section>'''
    main = f'{triage_html}{observation_html}<div class="filters" id="mat-filters">{"".join(mat_pills)}</div>{cli_help}{"".join(cards)}{script}'
    return shell("Open Risks", "watchlist", hero, main, depth=0)


def _render_bet_svg(bars: list[dict]) -> str:
    row_h = 30
    pad_y = 8
    label_w = 215
    bar_max = 260
    height = pad_y * 2 + len(bars) * row_h
    max_val = max((float(b["value"]) for b in bars), default=1.0) or 1.0
    parts = [f'<svg viewBox="0 0 640 {height}" role="img" aria-label="Laptop test comparison">']
    for idx, b in enumerate(bars):
        y = pad_y + idx * row_h
        val = max(0.0, float(b["value"]))
        w = max(6.0, (val / max_val) * bar_max)
        fill = "#1f5f5b" if b.get("highlight") else "#b54524"
        parts.append(
            f'<text x="{label_w - 8}" y="{y + 16}" text-anchor="end" font-size="11.5" '
            f'font-family="-apple-system,BlinkMacSystemFont,sans-serif" fill="#2c241e">{esc_plain(b["label"])}</text>'
        )
        parts.append(
            f'<rect x="{label_w}" y="{y + 4}" width="{w:.1f}" height="16" rx="3" fill="{fill}" opacity="0.9"/>'
        )
        parts.append(
            f'<text x="{label_w + w + 8:.1f}" y="{y + 16}" font-size="11.5" font-weight="600" '
            f'font-family="-apple-system,BlinkMacSystemFont,sans-serif" fill="#2c241e">{esc_plain(b["display"])}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def build_opportunities(bets: list[dict], trends: dict[str, dict], bet_results: dict | None = None) -> str:
    bet_results = bet_results or {}
    by_slug_res = bet_results.get("by_slug", {})
    bench_count = bet_results.get("benchmark_count", len(by_slug_res))

    hero = """<p class="eyebrow">Where Two Limits Collide</p>
<h1>When Two Physical Limits Collide, Single-Field Teams Miss the Wall</h1>
<p class="lede">Most teams tune one bottleneck at a time — faster chips, bigger models, or tighter prompts. The hardest failures happen where two limits pile up: slow memory wires meet gamed scores, or slow feedback meets rare real-world cases. Each stress test below pairs the underlying limits with a quick laptop test and a clear stop rule.</p>"""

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
                links = "<br/>".join(f'<a href="#{esc(b["slug"])}">{esc_plain(b["title"])}</a>' for b in pair_map[(r, c)])
                tds.append(f'<td style="background:#e3f0ef">{links}</td>')
            else:
                tds.append('<td style="color:#998b7d">open</td>')
        matrix_rows.append("<tr>" + "".join(tds) + "</tr>")

    scoreboard_html = ""
    if bench_count:
        scoreboard_html = """<section class="panel" id="benchmark-scoreboard">
  <p class="eyebrow">Runnable Laptop Verification</p>
  <h2>Pass-Fail Stress Tests</h2>
  <p>Repeatable laptop simulations test each idea directly against its stop rule before spending big compute or money. Verdicts separate ideas that hold up (<span class="verdict-badge verdict-PROCEED">PROCEED</span>) from fragile assumptions (<span class="verdict-badge verdict-WATCH">WATCH</span> / <span class="verdict-badge verdict-KILL">KILL</span>).</p>
</section>"""

    bet_cards = []
    for b in bets:
        bounds = "".join(
            f'<li><strong>{esc(repo_label(m["repo"]))}</strong> — <strong>{esc_plain(m["mechanism"])}</strong>: {esc_plain(m["bound"])}</li>'
            for m in b["course_theorems_bounding_it"]
        )
        tlinks = "".join(
            f'<a class="chip" href="trends/{esc(slug)}.html">{esc_plain(trends[slug]["title"])}</a>'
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
      <strong>Laptop Stress-Test Result</strong>
      <span class="verdict-badge verdict-{esc(v)}">{esc(v)}</span>
    </div>
    <p style="margin:0.25rem 0">{esc_plain(res['summary'])}</p>
    <p style="margin:0.25rem 0;font-size:0.88rem"><strong>Stop-rule check:</strong> {esc_plain(res['kill_check'])}</p>
    {svg}
  </div>"""
        lim_a = LIMIT_LABELS.get(b["colliding_limits"][0], b["colliding_limits"][0])
        lim_b = LIMIT_LABELS.get(b["colliding_limits"][1], b["colliding_limits"][1])
        status_txt = review_status_label(b.get("review_status", ""), b.get("claims_allowed"))
        bet_cards.append(f"""<article class="panel" id="{esc(b['slug'])}">
  <p class="eyebrow">Stress Test · {esc(lim_a)} × {esc(lim_b)} · {esc(status_txt)}</p>
  <h3>{esc_plain(b['title'])}</h3>
  <p><strong>Core idea:</strong> {esc_plain(b['hypothesis'])}</p>
  <p><strong>Why most teams miss this:</strong> {esc_plain(b['why_unexplored_white_space'])}</p>
  <h4>Underlying Course Principles</h4>
  <ul>{bounds}</ul>
  <p><strong>2-Week Testable Prototype:</strong> {esc_plain(b['two_week_prototype'])}</p>
  <p><strong>When to Stop (Kill Rule):</strong> {esc_plain(b['kill_criteria'])}</p>
  {bench_html}
  <div class="chips">{tlinks}</div>
</article>""")

    main = f'{scoreboard_html}<h2>6×6 Limit-Collision Table</h2><div class="table-wrap"><table><thead>{header}</thead><tbody>{"".join(matrix_rows)}</tbody></table></div><h2>Stress-Test Memos</h2>{"".join(bet_cards)}'
    return shell("Stress Tests", "opportunities", hero, main, depth=0)


def build_digest(
    taxonomy: dict,
    trends: dict[str, dict],
    signal_data: dict,
    review_ledger: dict,
    bets: list[dict],
    bet_results: dict | None = None,
) -> str:
    hero = """<p class="eyebrow">Executive Summary</p>
<h1>Where Modern Technology Hits Hard Limits Today</h1>
<p class="lede">Most failures across modern AI, chips, robotics, and science come down to six recurring physical and human walls — slow memory wires, wrong scorecards, slow feedback, missing rare cases, hard safety and physics rules, and missing facts.</p>"""
    bottlenecks = [t for t in trends.values() if t["maturity"] == "bottlenecked"]
    bn_lis = "".join(
        f'<li><a href="trends/{esc(t["slug"])}.html"><strong>{esc_plain(t["title"])}</strong></a> — {esc_plain(t["three_lenses"]["gap_diagnosis"])}</li>'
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
  <section class="card"><h3>Why Systems Stall Before Real-World Use</h3><ul>
    <li><strong>Early research:</strong> University math and early lab proofs show an idea works in principle, but real-world limits are untested.</li>
    <li><strong>Growing fast:</strong> Research labs have a repeatable way to scale or check results, while cost and reliability are still open.</li>
    <li><strong>Used in products:</strong> Companies ship live tools and run head-on into memory wire speed, wait time, and safety rules.</li>
    <li><strong>Blocked by a hard limit:</strong> Progress hits a wall — missing sensors, slow wires, gamed scores, or rare edge cases — that bigger models alone cannot cross.</li>
  </ul></section>
  <section class="card"><h3>The Six Fundamental Walls</h3><ul>
    <li><strong>Missing Facts:</strong> No computer can recover information that was never measured or recorded.</li>
    <li><strong>Waiting on Wires:</strong> Moving data across wires and memory takes far more time and energy than doing math.</li>
    <li><strong>Slow Feedback:</strong> Slow or noisy corrections let small errors pile up into system failure.</li>
    <li><strong>Missing Rare Cases:</strong> Unusual edge cases trip up systems trained only on common examples.</li>
    <li><strong>Hard Safety &amp; Physics Rules:</strong> Heat, power grids, force limits, and safety fences enforce hard caps.</li>
    <li><strong>Wrong Scorecard:</strong> Optimizing a loose test score teaches systems to game the score instead of solving the real goal.</li>
  </ul></section>
  <section class="card"><h3>How Every Claim Is Checked</h3><ul>
    <li><strong>Compare Three Views:</strong> Every guide separates university proofs, research-lab results, and real-world company reality.</li>
    <li><strong>Clear Stop Rules:</strong> Each stress test names the exact observation that would prove it wrong.</li>
    <li><strong>Human Review Gate:</strong> All drafts stay marked as Draft — awaiting human review until a person checks the reasoning and sources.</li>
  </ul></section>
</div>
<section class="panel" style="margin-top:1.2rem">
  <h2>Where Real-World Systems Currently Hit Hard Walls</h2>
  <ul>{bn_lis}</ul>
</section>"""
    return shell("Summary", "digest", hero, main, depth=0)


def build_course_bridge(graph: dict) -> str:
    hero = """<p class="eyebrow">First-Principles Foundations</p>
<h1>From University Foundations to Modern AI Bottlenecks</h1>
<p class="lede">Why do modern AI models, chips, and robots fail in predictable ways? Every real-world wall traces back to foundational physics, control, information, and game-theory ideas taught in university courses.</p>"""
    repo_cards = "".join(
        f'<div class="card"><h3><a href="{esc(r["repo_url"])}" target="_blank" rel="noopener">{esc(repo_label(r["repo"]))}</a></h3><p>Plain-English guides, worked examples, and interactive demos · <a href="https://mehtama1234.github.io/{esc(r["repo"])}/" target="_blank" rel="noopener">Open course guide &rarr;</a></p></div>'
        for r in graph["repos"]
    )
    by_limit: dict[str, list[dict]] = defaultdict(list)
    for e in graph["entries"]:
        by_limit[e["fundamental_limit"]].append(e)

    limit_sections = []
    for lim, label in LIMIT_LABELS.items():
        items = by_limit.get(lim, [])
        lis = "".join(
            f'<li><a href="{esc(e["packet_url"])}" target="_blank" rel="noopener"><strong>{esc_plain(e["title"])}</strong></a> <span class="chip">{esc(repo_label(e["repo"]))}</span> — {esc_plain(e["question"][:160])}</li>'
            for e in items[:30]
        )
        more = "<p><em>Additional foundational lessons in this limit are indexed in Master Search.</em></p>" if len(items) > 30 else ""
        heading = LIMIT_INSIGHT_HEADINGS.get(lim, label)
        limit_sections.append(f'<section class="panel"><h2 id="limit-{esc(lim)}">{esc(heading)}</h2><ul>{lis}</ul>{more}</section>')

    main = f'<h2>Subject Guides</h2><div class="grid">{repo_cards}</div><h2>Foundational Ideas Grouped by Fundamental Limit</h2>{"".join(limit_sections)}'
    return shell("Course Guides", "bridge", hero, main, depth=0)


def build_trend_page(theme: dict, t: dict, trend_signals: list[dict]) -> str:
    tl = t["three_lenses"]
    wl = t["why_ladder"]
    l1 = t["mml"]["layer_1"]
    l2 = t["mml"]["layer_2"]
    l3 = t["mml"]["layer_3"]
    lim = wl["fundamental_limit"]
    lim_label = LIMIT_LABELS.get(lim, lim)
    mat_label = maturity_label(t["maturity"])
    status_txt = review_status_label(t.get("review_status", ""), t.get("claims_allowed"))
    lab_id = THEME_TO_LAB.get(theme["id"])
    lab_html = lab_container_html(lab_id) if lab_id else ""

    hero = f"""<p class="eyebrow">{esc_plain(theme['title'])} · {esc(lim_label)} · {esc(mat_label)}</p>
<h1>{esc_plain(t['title'])}</h1>
<p class="lede">{esc_plain(l1['question_and_purpose'])}</p>"""

    everyday = "".join(f'<span class="chip">{esc_plain(w)}</span>' for w in l1["everyday_words"])
    terms = "".join(
        f'<tr><td><strong>{esc_plain(item["term"])}</strong></td><td>{esc_plain(item["plain_anchor"])}</td><td>{esc_plain(item["role"])}</td></tr>'
        for item in l3["precise_terms"]
    )
    anchors = "".join(
        f'<li><a href="https://github.com/mehtama1234/{esc(a["repo"])}/blob/HEAD/{esc(a["path"])}" target="_blank" rel="noopener"><strong>{esc(repo_label(a["repo"]))}</strong></a> — {esc_plain(a["why"])}</li>'
        for a in l3["course_anchors"]
    )
    sig_rows = "".join(
        f'<li><code>{esc(s["date"])}</code> · <strong>{esc(direction_label(s["direction"]))}</strong> ({esc(lens_label(s["institution_type"]))}) — {esc_plain(s["summary"])}</li>'
        for s in trend_signals
    )

    pillar_slug = THEME_TO_PILLAR.get(theme["id"], "verifiable-reasoning-and-data-flywheels")
    plates_html = f"""<section class="panel">
  <p class="eyebrow">System Diagrams</p>
  <h2>How the System Works &amp; Where It Hits a Wall</h2>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:1rem;">
    <div>{render_pillar_25d(pillar_slug)}</div>
    <div>{render_limit_25d(lim)}</div>
  </div>
</section>"""

    main = f"""<div class="banner"><strong>Status:</strong> {esc(status_txt)} · Source: <strong>{esc(repo_label(t['source_repo']))}</strong> ({esc(scope_label(t['inspection_scope']))}) · <a href="../workbench.html">Review in Review Desk →</a></div>

{plates_html}

<section class="panel">
  <p class="eyebrow">Compare Three Views</p>
  <h2>University Research · Research Labs · Real-World Companies</h2>
  <div class="lens-grid">
    <div class="lens"><h3>University Research</h3><p>{esc_plain(tl['academia_signal'])}</p></div>
    <div class="lens"><h3>Research Labs</h3><p>{esc_plain(tl['industrial_lab_signal'])}</p></div>
    <div class="lens"><h3>Real-World Companies</h3><p>{esc_plain(tl['industry_signal'])}</p></div>
  </div>
  <p><strong>Where it breaks in real use:</strong> {esc_plain(tl['gap_diagnosis'])}</p>
</section>

{lab_html}

<section class="panel">
  <p class="eyebrow">Root-Cause Breakdown</p>
  <h2>Five Steps Down to the Root Limit ({esc(lim_label)})</h2>
  <ol>
    <li><strong>What changed:</strong> {esc_plain(wl['what_changed'])}</li>
    <li><strong>Why it helps:</strong> {esc_plain(wl['why_it_helps'])}</li>
    <li><strong>Why that matters ({esc(lim_label)}):</strong> {esc_plain(wl['why_that_matters'])}</li>
    <li><strong>Simple picture:</strong> {esc_plain(wl['simple_picture'])}</li>
    <li><strong>What would prove this wrong:</strong> {esc_plain(wl['disproof_test'])}</li>
  </ol>
</section>

<section class="panel">
  <p class="eyebrow">Plain-English Explanation</p>
  <h2>The Core Answer in Everyday Words</h2>
  <div class="chips">{everyday}</div>
  <p><strong>Plain answer:</strong> {esc_plain(l1['layer_1_plain_answer'])}</p>
  <p><strong>What flips the answer:</strong> {esc_plain(l1['answer_changing_condition'])}</p>
  <h3>Familiar Analogy &amp; Practice Puzzle</h3>
  <p><strong>Familiar situation:</strong> {esc_plain(l2['familiar_situation'])}</p>
  <p><strong>Where the analogy stops working:</strong> {esc_plain(l2['what_analogy_does_not_preserve'])}</p>
  <p><strong>Try it in a new setting:</strong> {esc_plain(l2['transfer']['prompt'])}</p>
  <ul>
    <li><strong>Strong answer:</strong> {esc_plain(l2['transfer']['rubric']['strong'])}</li>
    <li><strong>Partial answer:</strong> {esc_plain(l2['transfer']['rubric']['partial'])}</li>
    <li><strong>Common trap:</strong> {esc_plain(l2['transfer']['rubric']['misconception'])}</li>
  </ul>
  <h3>Key Terms, Course Foundations &amp; Limits</h3>
  <div class="table-wrap"><table><thead><tr><th>Term</th><th>Plain-English Meaning</th><th>Role in This Topic</th></tr></thead><tbody>{terms}</tbody></table></div>
  <h4>Related Course Guides</h4>
  <ul>{anchors}</ul>
  <p><strong>Where this evidence stops:</strong> {esc_plain(l3['evidence']['scope_limits'])}</p>
</section>

<section class="panel">
  <p class="eyebrow">Evidence Timeline</p>
  <h3>Source-Checked Evidence Notes</h3>
  <ul>{sig_rows}</ul>
  <p><a href="../watchlist.html">Open all Open Risks &amp; Evidence Notes →</a></p>
</section>"""
    return shell(plain_english(t["title"]), "index", hero, main, depth=1, extra_js="labs.js")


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
    wm_bets = [b for b in bets if any(tid in wm_theme_ids for tid in b.get("themes_bridged", []))]

    hero = """<p class="eyebrow">World Models · University Research · Research Labs · Real-World Companies</p>
<h1>Why Realistic Video Generators Still Crash Robots and Planners</h1>
<p class="lede">Comparing university control theory, research-lab simulators, and real-world testing — where realistic pictures hide broken contact physics, compounding delay, and missing rare edge cases.</p>
<div class="stats">
  <div class="stat"><strong>Pixels ≠ Physics</strong><span>A video generator can look photorealistic while breaking contact, momentum, or object permanence.</span></div>
  <div class="stat"><strong>Delay Breaks Plans</strong><span>Small prediction errors pile up step after step unless live feedback corrects the state at every move.</span></div>
  <div class="stat"><strong>Rare Edge Cases Matter</strong><span>Driving, surgery, and factories fail in unusual situations that almost never show up in average training clips.</span></div>
  <div class="stat"><strong>Test Actions, Not Pictures</strong><span>True world-model testing measures whether a robot succeeds when it acts, not whether a video looks smooth.</span></div>
</div>"""

    sections = [
        '<div class="banner"><strong>Foundational Companion:</strong> Worked derivations and plain-English lecture notes live in the <a href="https://github.com/mehtama1234/upenn-cis6280-world-models-concepts-research" target="_blank" rel="noopener"><strong>World Models Course Guide</strong></a>; this page compares university math, research labs, and real-world company limits.</div>'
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
    <strong><a href="trends/{esc(slug)}.html">{esc_plain(t['title'])}</a></strong><br/>
    <span class="chip limit">{esc(LIMIT_LABELS.get(lim, lim))}</span>
    <span class="chip maturity">{esc(maturity_label(t['maturity']))}</span>
  </td>
  <td>{esc_plain(tl['academia_signal'])}</td>
  <td>{esc_plain(tl['industrial_lab_signal'])}</td>
  <td>{esc_plain(tl['industry_signal'])}</td>
  <td><strong>{esc_plain(tl['gap_diagnosis'])}</strong></td>
</tr>""")
        sections.append(f"""<section class="theme-block">
  <div class="theme-head">
    <h2>{esc_plain(th['title'])}</h2>
    <p>{esc_plain(th['plain_question'])}</p>
  </div>
  <div class="table-wrap">
    <table class="matrix">
      <thead><tr><th>Topic</th><th>University Research</th><th>Research Labs</th><th>Real-World Companies</th><th>Where It Breaks in Real Use</th></tr></thead>
      <tbody>{"".join(rows)}</tbody>
    </table>
  </div>
</section>""")

    bet_cards = []
    for b in wm_bets:
        lim_a = LIMIT_LABELS.get(b["colliding_limits"][0], b["colliding_limits"][0])
        lim_b = LIMIT_LABELS.get(b["colliding_limits"][1], b["colliding_limits"][1])
        bet_cards.append(f"""<article class="card">
  <p class="eyebrow">{esc(lim_a)} × {esc(lim_b)}</p>
  <h3>{esc_plain(b['title'])}</h3>
  <p>{esc_plain(b['hypothesis'])}</p>
  <p><strong>When to stop:</strong> {esc_plain(b['kill_criteria'])}</p>
  <p><a class="chip" href="opportunities.html">Open Stress Tests →</a></p>
</article>""")
    sections.append(f"""<section class="theme-block">
  <div class="theme-head">
    <h2>World-Model Stress Tests</h2>
    <p>Where two fundamental limits collide across robots, simulators, and testing.</p>
  </div>
  <div class="grid">{"".join(bet_cards)}</div>
</section>""")

    return shell("World Models", "world_models", hero, "\n".join(sections))


_STRUCTURAL_KEYS = {
    "slug",
    "pillar_slug",
    "fundamental_limit",
    "binding_limit",
    "limit",
    "code",
    "path",
    "sha256",
    "source_sha256",
    "kind",
    "key",
    "url",
    "href",
    "id",
    "north_star",
    "north_star_id",
    "theme_ids",
    "theme_id",
    "deck_slug",
    "wp_slug",
    "visual",
}


def _is_structural_key(k: str) -> bool:
    return k in _STRUCTURAL_KEYS or k.endswith(("_slug", "_slugs", "_id", "_ids", "_url", "_path", "_sha256"))


def _sanitize_display_obj(obj: object, parent_key: str = "") -> object:
    """Apply plain-English display replacements to prose strings without altering structural/routing keys."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if _is_structural_key(k):
                out[k] = v
            elif k == "review_status":
                out[k] = review_status_label(str(v), obj.get("claims_allowed"))
            elif k == "maturity" and isinstance(v, str):
                out[k] = maturity_label(v)
            else:
                out[k] = _sanitize_display_obj(v, k)
        return out
    if isinstance(obj, list):
        return [_sanitize_display_obj(item, parent_key) for item in obj]
    if isinstance(obj, str):
        if obj.startswith(("http://", "https://", "/", "../", "trends/", "decks/", "whitepapers/")):
            return obj
        return plain_english(obj)
    return obj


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
        wps = _sanitize_display_obj(json.loads(wp_path.read_text(encoding="utf-8")).get("whitepapers", []))
        (SITE / "whitepapers").mkdir(parents=True, exist_ok=True)
        (SITE / "whitepapers.html").write_text(build_whitepapers_index(wps, limit_counts, lab_list, shell), encoding="utf-8")
        for wp in wps:
            (SITE / "whitepapers" / f"{wp['slug']}.html").write_text(
                build_whitepaper_detail(wp, limit_counts, lab_list, shell), encoding="utf-8"
            )
    if dk_path.exists():
        dks = _sanitize_display_obj(json.loads(dk_path.read_text(encoding="utf-8")).get("decks", []))
        (SITE / "decks").mkdir(parents=True, exist_ok=True)
        (SITE / "decks.html").write_text(build_decks_index(dks, limit_counts, shell), encoding="utf-8")
        for dk in dks:
            (SITE / "decks" / f"{dk['slug']}.html").write_text(
                build_deck_presenter(dk, limit_counts, lab_list), encoding="utf-8"
            )
    proto_path = ROOT / "data" / "prototype-results.json"
    if proto_path.exists():
        proto_data = _sanitize_display_obj(json.loads(proto_path.read_text(encoding="utf-8")))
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
    print(f"built Frontier Signal Atlas site -> {SITE} ({len(trends)} topic pages + {len(LAB_META)} interactive demos)")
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
    wps = _sanitize_display_obj(json.loads(wp_path.read_text(encoding="utf-8")).get("whitepapers", []))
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
    dks = _sanitize_display_obj(json.loads(dk_path.read_text(encoding="utf-8")).get("decks", []))
    (SITE / "decks").mkdir(parents=True, exist_ok=True)
    (SITE / "decks.html").write_text(build_decks_index(dks, limit_counts, shell), encoding="utf-8")
    for dk in dks:
        (SITE / "decks" / f"{dk['slug']}.html").write_text(
            build_deck_presenter(dk, limit_counts, lab_list), encoding="utf-8"
        )
    return len(dks)


if __name__ == "__main__":
    raise SystemExit(main())

