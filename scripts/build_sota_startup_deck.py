#!/usr/bin/env python3
"""Build DECK-07 (18-Slide Plain-English Research, Startup, Patent & White-Space Deck)
and site/startup-landscape.html (Interactive Visual Field Explorer).

Strict Editorial & Visual Standard:
  - Coffee, Cream & Espresso colors ONLY, with occasional Rust (#9e4222).
  - Magazine-grade human headers — zero internal codes, zero meta-talk, zero arbitrary /100 numbers.
  - Plain everyday words, zero cliches, zero jargon, ZERO analogies.
  - Data records preserve review_status="draft_awaiting_meaning_review" and claims_allowed=false.
"""
from __future__ import annotations

import hashlib
import html
import json
from pathlib import Path
from typing import Any

from executive_charts import (
    svg_adoption_scurve,
    svg_area_infographic,
    svg_domain_icon,
    svg_patent_heatmap,
    svg_value_chain_flow,
    svg_wall_breakdown_bars,
    svg_whitespace_quadrant,
)

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "startup-patent-landscape.json"
DECKS_DIR = ROOT / "decks"
SITE_DIR = ROOT / "site"
PDF_DIR = SITE_DIR / "pdf" / "decks"
PPTX_DIR = SITE_DIR / "pptx" / "decks"


def esc(val: Any) -> str:
    return html.escape(str(val or ""))


def _crowd_badge(score: int) -> str:
    if score >= 75:
        return "Crowded Market"
    if score >= 50:
        return "Active Competition"
    return "Low Competition"


def _gap_badge(score: int) -> str:
    return "High Open Opportunity" if score >= 85 else "Growing Opportunity"


def _patent_badge(score: int) -> str:
    if score >= 75:
        return "Wide-Open Patent Room"
    if score >= 55:
        return "Selective Patent Room"
    return "Crowded Patent Field"


def build_deck_07(landscape: dict[str, Any]) -> dict[str, Any]:
    areas: list[dict[str, Any]] = landscape["areas"]
    src_sha = hashlib.sha256(DATA_PATH.read_bytes()).hexdigest()

    slides: list[dict[str, Any]] = [
        {
            "number": 1,
            "kicker": "Field Guide · 2026–2031",
            "title": "Where Modern Technology Is Headed: What Works, Who Is Building It, and What Is Still Unsolved",
            "subtitle": "Software, Chips, Robots, Energy Grids, Physical Sensing, Science Labs, and Weather Systems",
            "bullets": [
                "Separates what works reliably today from what still breaks in real use",
                "Shows which real companies are solving each problem and why customers pay them",
                "Maps where patents are already crowded versus where new inventions remain open",
                "Highlights the biggest unsolved gaps across software and the physical world",
            ],
            "visual_kind": "wall_bars",
            "visual_key": "all",
            "timing_min": 2.0,
            "speaker_notes": "Open by framing the whole landscape: every bottleneck across software, chips, robots, power grids, and science comes down to a handful of concrete physical or logical limits.",
        },
        {
            "number": 2,
            "kicker": "Competition & Open Problems",
            "title": "Where Competitors Crowd Together vs. Where Open Problems Remain",
            "subtitle": "Code helpers and chip rentals are crowded; tool locks, power control, touch sensing, and market brakes are wide open.",
            "bullets": [
                "Wide-open opportunities: Tool Safety Locks, Automated Market Brakes, Power Grid Control, Physical Sensing",
                "Active battlegrounds: 3D Maps & Robots, Bio & Science Labs, Checked Thinking",
                "Crowded markets: General coding helpers and plain chip rental clouds",
                "Winning rule: enter where a hard physical, safety, or checking limit is still unsolved",
            ],
            "visual_kind": "quadrant",
            "visual_key": "all",
            "timing_min": 2.5,
            "speaker_notes": "Walk through the top-left corner: that is where few competitors exist while customer pain is already urgent.",
        },
        {
            "number": 3,
            "kicker": "2026–2031 Timing",
            "title": "When Each Field Moves From Lab Tests to Everyday Business Use",
            "subtitle": "Code checking, faster chip memory, and tool locks scale today; robots, touch skin, and automated labs surge in 2028–2031.",
            "bullets": [
                "Scaling now: Checked Code, Chip Memory & Speed, Tool Safety Locks, Checked Thinking",
                "Growing fast: High-Voltage Power & Grid Control, Earth Weather Alerts, Cause Proof & Logs",
                "Next physical wave: Contact-Safe Robots, Touch & Radar Sensing, Automated Science Labs, Market Brakes",
                "Each field moves forward only when its real physical, speed, or checking limit is solved",
            ],
            "visual_kind": "scurve",
            "visual_key": "all",
            "timing_min": 2.5,
            "speaker_notes": "Use the rust dots for immediate budgets today and the espresso dots for the 2028–2031 physical wave.",
        },
        {
            "number": 4,
            "kicker": "Where Profit Moves",
            "title": "Prices Fall on Base Programs While Lasting Profit Moves to Checked Layers",
            "subtitle": "Base language programs face rapid price drops; durable profit builds up in checking, safety, power, and real-world sensor layers.",
            "bullets": [
                "Shrinking-margin layers: Thin chat wrappers, unchecked base programs, and plain chip rentals",
                "Lasting layer: Exact pass-fail checks and tool permission locks that prevent costly errors",
                "Lasting layer: Memory-first routing and 800-volt power control cutting bills 3x to 4x right away",
                "Lasting layer: Physical robot safety shields, touch sensors, and automated lab data loops",
            ],
            "visual_kind": "value_chain",
            "visual_key": "all",
            "timing_min": 2.5,
            "speaker_notes": "Owning the right-hand side protects a business even as base models get cheaper every six months.",
        },
        {
            "number": 5,
            "kicker": "Patents & Protection",
            "title": "Where Patents Are Already Crowded vs. Where New Patents Are Open",
            "subtitle": "Hardware chips, grid inverters, and drug molecules are heavily patented; live safety checks, locks, and power software remain open.",
            "bullets": [
                "Heavily patented today: Custom chips, grid power inverters, drug molecules, and laser depth hardware",
                "Wide-open patent room: Automated market brakes, tool permission vaults, exact industry checking logs",
                "Strong physical-software bridge: Computing-linked 800-volt power control, tough touch skin, live robot force shields",
                "Legal reality: In science and medicine, recording human decisions is required to win strong patents",
            ],
            "visual_kind": "patent_heatmap",
            "visual_key": "all",
            "timing_min": 2.5,
            "speaker_notes": "Contrast the espresso blocks (existing patent walls) against the rust blocks (open room for new defensible filings).",
        },
    ]

    for idx, a in enumerate(areas, start=6):
        top_companies = ", ".join(s["company"] for s in a["startups_and_incumbents"][:3])
        first_co = a["startups_and_incumbents"][0]
        slides.append({
            "number": idx,
            "kicker": a["short_name"],
            "title": a["name"],
            "subtitle": a["sota_today"],
            "bullets": [
                f"What still breaks: {a['what_breaks_today']}",
                f"Active companies: {top_companies} — e.g., {first_co['company']}: {first_co['uvp']}",
                f"Open patent room: {a['patent_landscape']['open_ip_whitespace']}",
                f"Unsolved opportunity: {a['white_spaces_and_gaps']}",
            ],
            "visual_kind": "area_infographic",
            "visual_key": a["id"],
            "area_id": a["id"],
            "timing_min": 2.0,
            "speaker_notes": (
                f"Bottleneck: {a['wall_plain']}. Direct fix: {a['fix_step']} "
                f"Patents held today: {a['patent_landscape']['key_holders']}"
            ),
        })

    slides.extend([
        {
            "number": 17,
            "kicker": "Where to Build Next",
            "title": "Five Wide-Open Opportunities With Strong Patent Room",
            "subtitle": "Where low competition, urgent customer budgets, and open patent space line up today.",
            "bullets": [
                "Tool Permission Vaults & Instant Undo — lets companies trust live automated actions",
                "Computing-Linked 800-Volt Power Control — solves 5-year utility power connection waits",
                "Live Robot Force Shields & Tough Touch Skin — makes factory robots safe to insure",
                "Automated Market Deposits & Crash Brakes — stops synchronized bot price crashes",
                "Failed-Lab Logs & Exact Rule Checkers — doubles real lab and compliance success rates",
            ],
            "visual_kind": "quadrant",
            "visual_key": "all",
            "timing_min": 2.5,
            "speaker_notes": "Close the strategy arc with these five concrete, non-crowded opportunities.",
        },
        {
            "number": 18,
            "kicker": "Explore & Challenge",
            "title": "Inspect Every Company, Patent Note, and Open Problem",
            "subtitle": "Every claim in this guide is linked to public sources and stays open for human review.",
            "bullets": [
                "Browse all visual field cards and company tables in the interactive Field Explorer",
                "Download this deck as a crisp 16:9 PDF or editable PowerPoint file",
                "Run the local verification suite on any laptop to check every underlying source",
                "Challenge any claim or add new field evidence directly in the Review Workbench",
            ],
            "visual_kind": "value_chain",
            "visual_key": "all",
            "timing_min": 2.0,
            "speaker_notes": "Invite audience questions on any field, company, or patent opening.",
        },
    ])

    return {
        "id": "deck:deck-07-sota-startup-patent-whitespace",
        "code": "DECK-07",
        "slug": "deck-07-sota-startup-patent-whitespace",
        "north_star_id": "atlas-os",
        "pillar_slug": "verifiable-reasoning-and-data-flywheels",
        "title": "Where Modern Technology Is Headed (2026–2031): Startups, Patents & Open Gaps",
        "subtitle": "Plain-English Visual Field Guide · Software, Chips, Robots, Energy, Sensing & Science",
        "audience": "Conferences, Investors, Founders, Patent Teams & Company Leaders",
        "duration_min": 40,
        "slide_count": len(slides),
        "fundamental_limit": "information",
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "slides": slides,
        "sources": [
            {"path": "data/startup-patent-landscape.json", "sha256": src_sha, "inspection_scope": "complete_source_read"},
        ],
    }


def render_visual(slide: dict[str, Any], areas: list[dict[str, Any]], by_id: dict[str, dict[str, Any]]) -> str:
    kind = slide["visual_kind"]
    key = slide["visual_key"]
    if kind == "wall_bars":
        return svg_wall_breakdown_bars(areas)
    if kind == "quadrant":
        return svg_whitespace_quadrant(areas)
    if kind == "patent_heatmap":
        return svg_patent_heatmap(areas)
    if kind == "scurve":
        return svg_adoption_scurve(areas)
    if kind == "value_chain":
        return svg_value_chain_flow()
    return svg_area_infographic(by_id[key])


def render_deck_md(deck: dict[str, Any]) -> str:
    lines = [
        f"# {deck['title']}",
        "",
        f"> **{deck['subtitle']}**",
        f"> **Audience:** {deck['audience']} · **Slides:** {deck['slide_count']} · `review_status: {deck['review_status']}` · `claims_allowed: false`",
        "",
    ]
    for s in deck["slides"]:
        lines.extend([
            "---",
            f"## Slide {s['number']}: {s['title']}",
            f"*{s['kicker']}*",
            "",
            f"**{s['subtitle']}**",
            "",
        ])
        for b in s["bullets"]:
            lines.append(f"- {b}")
        lines.extend(["", f"> **Speaker Notes:** {s['speaker_notes']}", ""])
    return "\n".join(lines)


def render_deck_html(deck: dict[str, Any], areas: list[dict[str, Any]]) -> str:
    by_id = {a["id"]: a for a in areas}
    slides_html = []
    for s in deck["slides"]:
        icon = svg_domain_icon(s["area_id"], 28) + " " if s.get("area_id") else ""
        bullets = "".join(f"<li>{esc(b)}</li>" for b in s["bullets"])
        vis = render_visual(s, areas, by_id)
        slides_html.append(f"""<section class="slide" data-idx="{s['number'] - 1}">
  <div class="slide-head">
    <span class="kicker">{esc(s['kicker'])}</span>
    <span class="meta">{s['number']} / {deck['slide_count']}</span>
  </div>
  <h2>{icon}{esc(s['title'])}</h2>
  <p class="sub">{esc(s['subtitle'])}</p>
  <div class="slide-body">
    <ul class="bullets">{bullets}</ul>
    <div class="visual-box">{vis}</div>
  </div>
  <div class="slide-foot">
    <span>Frontier Signal Atlas · Field Guide 2026–2031</span>
    <span>Draft under human review</span>
  </div>
  <aside class="notes"><strong>Speaker Notes:</strong> {esc(s['speaker_notes'])}</aside>
</section>""")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(deck['title'])}</title>
  <link rel="stylesheet" href="../house-kit/fonts.css" />
  <link rel="stylesheet" href="../house-kit/tokens.css" />
  <style>
    :root {{ --cream:#f4ede1; --paper:#fbf8f2; --latte:#ece3d3; --espresso:#2a1f19; --roast:#54493f; --rust:#9b4019; --border:#dccfba; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:#ece3d3; color:var(--espresso); font-family:"Fraunces",Georgia,"Times New Roman",serif; }}
    .toolbar {{ position:sticky; top:0; z-index:20; background:var(--espresso); color:var(--cream); padding:0.55rem 1.2rem; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.6rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.82rem; }}
    .toolbar a {{ color:#e4d3be; text-decoration:none; font-weight:600; }}
    .toolbar button, .toolbar .dl-btn {{ background:#3d2c22; color:var(--cream); border:1px solid rgba(250,246,240,0.26); padding:0.3rem 0.65rem; border-radius:6px; cursor:pointer; font-size:0.78rem; text-decoration:none; }}
    .toolbar .dl-btn.primary {{ background:var(--rust); border-color:#c97c5e; font-weight:700; color:var(--paper); }}
    .stage {{ max-width:1240px; margin:1.2rem auto; padding:0 1rem 2rem; }}
    .slide {{ display:none; background:var(--paper); border:1px solid var(--border); border-radius:12px; padding:1.5rem 1.85rem 1.2rem; box-shadow:0 12px 32px rgba(38,27,21,0.10); }}
    .slide.active {{ display:block; }}
    .slide-head {{ display:flex; justify-content:space-between; align-items:center; gap:0.8rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.74rem; letter-spacing:0.06em; text-transform:uppercase; color:var(--rust); font-weight:700; }}
    .slide-head .meta {{ color:var(--roast); font-family:ui-monospace,monospace; }}
    h2 {{ margin:0.35rem 0 0.25rem; font-size:1.58rem; line-height:1.18; color:var(--espresso); display:flex; align-items:center; gap:0.45rem; }}
    .sub {{ margin:0 0 0.95rem; color:var(--roast); font-size:0.96rem; line-height:1.4; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; }}
    .slide-body {{ display:grid; grid-template-columns:0.92fr 1.25fr; gap:1.25rem; align-items:center; }}
    .bullets {{ margin:0; padding-left:1.15rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.91rem; line-height:1.48; }}
    .bullets li {{ margin:0.48rem 0; }}
    .visual-box {{ width:100%; }}
    .slide-foot {{ margin-top:0.95rem; padding-top:0.5rem; border-top:1px solid var(--border); display:flex; justify-content:space-between; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.74rem; color:var(--roast); }}
    .notes {{ margin-top:0.8rem; padding:0.7rem 0.9rem; background:var(--latte); border-left:3px solid var(--rust); border-radius:6px; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.83rem; line-height:1.45; }}
    body.hide-notes .notes {{ display:none; }}
    body.grid-mode .stage {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(460px,1fr)); gap:1rem; max-width:1400px; }}
    body.grid-mode .slide {{ display:block; padding:1rem; }}
    @page {{ size: 13.333in 7.5in; margin: 0; }}
    @media print {{
      body {{ background:var(--paper); }}
      .toolbar, .notes {{ display:none !important; }}
      .stage {{ max-width:none; margin:0; padding:0; }}
      .slide {{ display:flex !important; flex-direction:column; justify-content:space-between; width:13.333in; height:7.5in; overflow:hidden; page-break-after:always; break-after:page; border:none; border-radius:0; box-shadow:none; padding:0.40in 0.52in 0.34in; }}
      .slide:last-child {{ page-break-after:auto; }}
    }}
  </style>
</head>
<body class="hide-notes">
  <div class="toolbar">
    <div>
      <a href="../startup-landscape.html">&larr; Field Explorer</a> ·
      <a href="../decks.html">All Decks</a>
    </div>
    <div style="display:flex;align-items:center;gap:0.45rem;flex-wrap:wrap;">
      <button id="prev-btn">&larr; Prev</button>
      <span id="counter" style="font-family:ui-monospace,monospace;">1 / {deck['slide_count']}</span>
      <button id="next-btn">Next &rarr;</button>
      <button id="notes-btn">Notes (N)</button>
      <button id="grid-btn">Grid (G)</button>
      <a class="dl-btn primary" href="../pdf/decks/{esc(deck['slug'])}.pdf" target="_blank" rel="noopener">Download PDF</a>
      <a class="dl-btn" href="../pptx/decks/{esc(deck['slug'])}.pptx">Download PowerPoint</a>
    </div>
  </div>
  <main class="stage">{"".join(slides_html)}</main>
  <script>
    const slides = Array.from(document.querySelectorAll('.slide'));
    let idx = 0;
    function show(n) {{
      idx = Math.max(0, Math.min(slides.length - 1, n));
      slides.forEach((s, i) => s.classList.toggle('active', i === idx));
      document.getElementById('counter').textContent = (idx + 1) + ' / ' + slides.length;
    }}
    show(0);
    document.getElementById('prev-btn').onclick = () => show(idx - 1);
    document.getElementById('next-btn').onclick = () => show(idx + 1);
    document.getElementById('notes-btn').onclick = () => document.body.classList.toggle('hide-notes');
    document.getElementById('grid-btn').onclick = () => document.body.classList.toggle('grid-mode');
    window.addEventListener('keydown', (e) => {{
      if (e.key === 'ArrowRight' || e.key === ' ') {{ e.preventDefault(); show(idx + 1); }}
      else if (e.key === 'ArrowLeft') show(idx - 1);
      else if (e.key.toLowerCase() === 'n') document.body.classList.toggle('hide-notes');
      else if (e.key.toLowerCase() === 'g') document.body.classList.toggle('grid-mode');
      else if (e.key.toLowerCase() === 'p') window.print();
    }});
  </script>
</body>
</html>"""


def render_landscape_explorer_html(landscape: dict[str, Any]) -> str:
    areas = landscape["areas"]
    cards = []
    for a in areas:
        icon = svg_domain_icon(a["id"], 28)
        rows = "".join(
            f"<tr><td><strong>{esc(s['company'])}</strong></td><td>{esc(s['problem'])}</td><td>{esc(s['uvp'])}</td><td><code>{esc(s['stage'])}</code></td></tr>"
            for s in a["startups_and_incumbents"]
        )
        pl = a["patent_landscape"]
        cards.append(f"""<article class="card area-card" data-category="{esc(a['category'])}" data-wall="{esc(a['binding_wall'])}">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:0.6rem;flex-wrap:wrap;">
    <div style="display:flex;align-items:center;gap:0.55rem;">
      {icon}
      <div>
        <div class="eyebrow">{esc(a['wall_plain'])}</div>
        <h3 style="margin:0;">{esc(a['name'])}</h3>
      </div>
    </div>
    <div style="display:flex;gap:0.4rem;flex-wrap:wrap;font-size:0.76rem;">
      <span class="chip">{esc(_crowd_badge(int(a['crowding_score'])))}</span>
      <span class="chip rust">{esc(_gap_badge(int(a['white_space_value'])))}</span>
      <span class="chip espresso">{esc(_patent_badge(int(a['ip_whitespace_score'])))}</span>
    </div>
  </div>
  <div class="two-col" style="margin-top:0.9rem;">
    <div>
      <p style="margin:0 0 0.5rem;"><strong>What Works Today:</strong> {esc(a['sota_today'])}</p>
      <p style="margin:0 0 0.5rem;"><strong>What Still Breaks:</strong> {esc(a['what_breaks_today'])}</p>
      <p style="margin:0 0 0.65rem;padding:0.6rem 0.75rem;background:#efe7dc;border-left:3px solid #9e4222;border-radius:4px;"><strong>Unsolved Opportunity:</strong> {esc(a['white_spaces_and_gaps'])}</p>
      <div style="font-size:0.86rem;">
        <p style="margin:0 0 0.35rem;"><strong>Who Holds Patents:</strong> {esc(pl['key_holders'])}</p>
        <p style="margin:0;"><strong>Open Patent Room:</strong> {esc(pl['open_ip_whitespace'])}</p>
      </div>
    </div>
    <div>{svg_area_infographic(a)}</div>
  </div>
  <div class="table-wrap" style="margin-top:0.9rem;">
    <table>
      <thead><tr><th>Company</th><th>Problem Solved</th><th>Why Buyers Pay</th><th>Stage</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
</article>""")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Frontier Signal Atlas · Where Modern Technology Is Headed (2026–2031)</title>
  <link rel="stylesheet" href="house-kit/fonts.css" />
  <link rel="stylesheet" href="house-kit/tokens.css" />
  <style>
    :root {{ --cream:#f4ede1; --paper:#fbf8f2; --latte:#ece3d3; --espresso:#2a1f19; --roast:#54493f; --rust:#9b4019; --rust-soft:#f6e9dc; --border:#dccfba; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--cream); color:var(--espresso); font-family:"Fraunces",Georgia,"Times New Roman",serif; line-height:1.55; }}
    .nav {{ background:var(--espresso); color:var(--cream); padding:0.7rem 1.5rem; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.8rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.84rem; }}
    .nav a {{ color:#e4d3be; text-decoration:none; font-weight:600; margin-right:0.9rem; }}
    .hero {{ background:var(--espresso); color:var(--cream); padding:2rem 1.5rem 2.2rem; border-bottom:4px solid var(--rust); }}
    .wrap {{ max-width:1200px; margin:0 auto; padding:1.6rem 1.2rem 4rem; }}
    .hero .wrap {{ padding:0 1.2rem; }}
    .eyebrow {{ font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.73rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:700; color:var(--rust); }}
    .hero .eyebrow {{ color:#e4d3be; }}
    h1 {{ margin:0.35rem 0 0.55rem; font-size:clamp(1.7rem,3vw,2.4rem); line-height:1.15; }}
    .lede {{ max-width:780px; color:#e6ddd1; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.98rem; }}
    .cta-row {{ display:flex; flex-wrap:wrap; gap:0.6rem; margin-top:1.1rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; }}
    .btn {{ display:inline-block; padding:0.48rem 0.95rem; border-radius:999px; font-size:0.84rem; font-weight:700; text-decoration:none; border:1px solid rgba(250,246,240,0.35); color:var(--cream); }}
    .btn.primary {{ background:var(--rust); border-color:#c97c5e; color:var(--paper); }}
    .charts-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(460px,1fr)); gap:1.15rem; margin-bottom:1.6rem; }}
    .filters {{ display:flex; flex-wrap:wrap; gap:0.5rem; margin:1.2rem 0; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; }}
    .pill {{ background:var(--paper); border:1px solid var(--border); color:var(--espresso); padding:0.38rem 0.85rem; border-radius:999px; cursor:pointer; font-size:0.82rem; font-weight:600; }}
    .pill.active {{ background:var(--espresso); color:var(--cream); border-color:var(--espresso); }}
    .card {{ background:var(--paper); border:1px solid var(--border); border-radius:10px; padding:1.25rem 1.35rem; margin-bottom:1.25rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; }}
    .two-col {{ display:grid; grid-template-columns:0.95fr 1.2fr; gap:1.2rem; align-items:center; }}
    @media (max-width: 860px) {{ .two-col, .charts-grid {{ grid-template-columns:1fr; }} }}
    .chip {{ background:var(--latte); color:var(--espresso); padding:0.22rem 0.6rem; border-radius:4px; font-weight:700; }}
    .chip.rust {{ background:var(--rust-soft); color:var(--rust); }}
    .chip.espresso {{ background:var(--espresso); color:var(--cream); }}
    .table-wrap {{ overflow-x:auto; }}
    table {{ width:100%; border-collapse:collapse; font-size:0.84rem; }}
    th, td {{ border-bottom:1px solid var(--border); padding:0.55rem 0.65rem; text-align:left; vertical-align:top; }}
    th {{ background:var(--latte); font-size:0.74rem; text-transform:uppercase; letter-spacing:0.05em; color:var(--espresso); }}
  </style>
</head>
<body>
  <nav class="nav">
    <div>
      <a href="index.html">Frontier Signal Atlas</a>
      <a href="whitepapers.html">Whitepapers</a>
      <a href="decks.html">Slide Decks</a>
      <a href="prototypes.html">Prototypes</a>
      <a href="opportunities-radar.html">Opportunity Radar</a>
    </div>
    <span>Draft under human review</span>
  </nav>
  <header class="hero">
    <div class="wrap">
      <div class="eyebrow">Field Guide · 2026–2031</div>
      <h1>Where Modern Technology Is Headed: Startups, Patents &amp; Open Gaps</h1>
      <p class="lede">See what works today, which real companies are solving each problem, where patents are already crowded versus wide open, and where lasting opportunities sit across software, chips, robots, power grids, sensing, and science.</p>
      <div class="cta-row">
        <a class="btn primary" href="decks/deck-07-sota-startup-patent-whitespace.html">Present Slide Deck</a>
        <a class="btn" href="pdf/decks/deck-07-sota-startup-patent-whitespace.pdf" target="_blank" rel="noopener">Download 16:9 PDF</a>
        <a class="btn" href="pptx/decks/deck-07-sota-startup-patent-whitespace.pptx">Download PowerPoint</a>
      </div>
    </div>
  </header>
  <main class="wrap">
    <section class="charts-grid">
      <div>{svg_whitespace_quadrant(areas)}</div>
      <div>{svg_patent_heatmap(areas)}</div>
      <div>{svg_adoption_scurve(areas)}</div>
      <div>{svg_value_chain_flow()}</div>
    </section>
    <section style="margin-bottom:1.5rem;">{svg_wall_breakdown_bars(areas)}</section>

    <div class="filters" id="cat-filters">
      <button class="pill active" data-cat="all">All Fields</button>
      <button class="pill" data-cat="Physical Vertical">Energy · Sensing · Nature</button>
      <button class="pill" data-cat="Core AI">Core AI</button>
      <button class="pill" data-cat="Infrastructure">Infrastructure</button>
      <button class="pill" data-cat="Physical AI">Robotics</button>
      <button class="pill" data-cat="Software">Software</button>
      <button class="pill" data-cat="Security">Security</button>
      <button class="pill" data-cat="Science &amp; Bio">Science &amp; Bio</button>
    </div>

    <section id="areas-list">{"".join(cards)}</section>
  </main>
  <script>
    const pills = document.querySelectorAll('#cat-filters .pill');
    const cards = document.querySelectorAll('.area-card');
    pills.forEach((btn) => {{
      btn.addEventListener('click', () => {{
        pills.forEach((p) => p.classList.remove('active'));
        btn.classList.add('active');
        const cat = btn.dataset.cat;
        cards.forEach((c) => {{
          c.style.display = (cat === 'all' || c.dataset.category === cat) ? 'block' : 'none';
        }});
      }});
    }});
  </script>
</body>
</html>"""


def export_deck_07_pdf(html_path: Path, pdf_path: Path) -> None:
    from playwright.sync_api import sync_playwright

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--disable-gpu"])
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.goto(html_path.resolve().as_uri(), wait_until="load")
        page.emulate_media(media="print")
        page.pdf(
            path=str(pdf_path),
            width="13.333in",
            height="7.5in",
            print_background=True,
            margin={"top": "0in", "bottom": "0in", "left": "0in", "right": "0in"},
        )
        browser.close()


def export_deck_07_pptx(deck: dict[str, Any], pptx_path: Path) -> None:
    try:
        from pptx import Presentation
        from pptx.dml.color import RGBColor
        from pptx.util import Inches, Pt
    except ImportError:
        print("python-pptx not installed; skipping PPTX export")
        return

    pptx_path.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    CREAM = RGBColor(0xFA, 0xF6, 0xF0)
    ESPRESSO = RGBColor(0x26, 0x1B, 0x15)
    RUST = RGBColor(0x9E, 0x42, 0x22)
    ROAST = RGBColor(0x69, 0x57, 0x4A)

    for s in deck["slides"]:
        slide = prs.slides.add_slide(blank)
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = CREAM

        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.38), Inches(12.1), Inches(0.35))
        p = tb.text_frame.paragraphs[0]
        p.text = f"{s['kicker'].upper()}   |   {s['number']} / {deck['slide_count']}"
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = RUST

        tb_t = slide.shapes.add_textbox(Inches(0.6), Inches(0.75), Inches(12.1), Inches(0.9))
        tb_t.text_frame.word_wrap = True
        pt = tb_t.text_frame.paragraphs[0]
        pt.text = s["title"]
        pt.font.name = "Georgia"
        pt.font.size = Pt(25)
        pt.font.bold = True
        pt.font.color.rgb = ESPRESSO

        tb_s = slide.shapes.add_textbox(Inches(0.6), Inches(1.65), Inches(12.1), Inches(0.6))
        tb_s.text_frame.word_wrap = True
        ps = tb_s.text_frame.paragraphs[0]
        ps.text = s["subtitle"]
        ps.font.size = Pt(14)
        ps.font.color.rgb = ROAST

        tb_b = slide.shapes.add_textbox(Inches(0.6), Inches(2.35), Inches(12.1), Inches(4.3))
        tb_b.text_frame.word_wrap = True
        for i, b in enumerate(s["bullets"]):
            pb = tb_b.text_frame.paragraphs[0] if i == 0 else tb_b.text_frame.add_paragraph()
            pb.text = f"•  {b}"
            pb.font.size = Pt(15)
            pb.font.color.rgb = ESPRESSO
            pb.space_after = Pt(10)

        tb_f = slide.shapes.add_textbox(Inches(0.6), Inches(6.95), Inches(12.1), Inches(0.35))
        pf = tb_f.text_frame.paragraphs[0]
        pf.text = "Frontier Signal Atlas · Field Guide 2026–2031 · Draft under human review"
        pf.font.size = Pt(9)
        pf.font.color.rgb = ROAST

        slide.notes_slide.notes_text_frame.text = s["speaker_notes"]

    prs.save(str(pptx_path))


def main() -> int:
    landscape = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    areas = landscape["areas"]
    deck = build_deck_07(landscape)

    from plain_text_rewriter import rewrite_html_visible, rewrite_plain_text

    DECKS_DIR.mkdir(parents=True, exist_ok=True)
    (DECKS_DIR / f"{deck['slug']}.json").write_text(json.dumps(deck, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (DECKS_DIR / f"{deck['slug']}.md").write_text(rewrite_plain_text(render_deck_md(deck)), encoding="utf-8")

    deck_html_path = SITE_DIR / "decks" / f"{deck['slug']}.html"
    deck_html_path.parent.mkdir(parents=True, exist_ok=True)
    deck_html_path.write_text(rewrite_html_visible(render_deck_html(deck, areas)), encoding="utf-8")

    explorer_path = SITE_DIR / "startup-landscape.html"
    explorer_path.write_text(rewrite_html_visible(render_landscape_explorer_html(landscape)), encoding="utf-8")

    pdf_path = PDF_DIR / f"{deck['slug']}.pdf"
    export_deck_07_pdf(deck_html_path, pdf_path)

    pptx_path = PPTX_DIR / f"{deck['slug']}.pptx"
    export_deck_07_pptx(deck, pptx_path)

    print(
        f"build_sota_startup_deck: generated {deck['code']} ({deck['slide_count']} slides), "
        f"{explorer_path.relative_to(ROOT)}, {pdf_path.relative_to(ROOT)} ({pdf_path.stat().st_size // 1024} KB)"
        + (f", {pptx_path.relative_to(ROOT)} ({pptx_path.stat().st_size // 1024} KB)" if pptx_path.exists() else "")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
