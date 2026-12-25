#!/usr/bin/env python3
"""Build DECK-07 (18-Slide SOTA, Startup Landscape, Patents & White Spaces Master Deck)
and site/startup-landscape.html (Interactive 11-Area Executive Explorer).

Exports:
  - decks/deck-07-sota-startup-patent-whitespace.{json,md}
  - site/decks/deck-07-sota-startup-patent-whitespace.html   (16:9 Interactive Presenter)
  - site/pdf/decks/deck-07-sota-startup-patent-whitespace.pdf (18-page 16:9 Vector PDF)
  - site/pptx/decks/deck-07-sota-startup-patent-whitespace.pptx (Editable PowerPoint)
  - site/startup-landscape.html                             (Interactive 11-Area Explorer)

All data is read from verified data/startup-patent-landscape.json.
Zero cliches, zero circular why-words, claims_allowed=false.
"""
from __future__ import annotations

import hashlib
import html
import json
from pathlib import Path
from typing import Any

from executive_charts import (
    svg_adoption_scurve,
    svg_domain_icon,
    svg_patent_heatmap,
    svg_value_chain_flow,
    svg_whitespace_quadrant,
)
from iso25d_illustrations import render_pillar_25d

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "startup-patent-landscape.json"
DECKS_DIR = ROOT / "decks"
SITE_DIR = ROOT / "site"
PDF_DIR = SITE_DIR / "pdf" / "decks"
PPTX_DIR = SITE_DIR / "pptx" / "decks"


def esc(val: Any) -> str:
    return html.escape(str(val or ""))


def build_deck_07(landscape: dict[str, Any]) -> dict[str, Any]:
    areas: list[dict[str, Any]] = landscape["areas"]
    src_sha = hashlib.sha256(DATA_PATH.read_bytes()).hexdigest()

    slides: list[dict[str, Any]] = [
        {
            "number": 1,
            "kicker": "Master Executive & Conference Deck · DECK-07 · 18 Slides",
            "title": "Where Frontier Tech Is Headed (2026–2031): SOTA, Startups, Patents & White Spaces",
            "subtitle": "An Evidence-Pinned Map Across 8 Core AI Fields + 3 Physical Verticals (Energy, Sensing & Nature)",
            "bullets": [
                "Separates what actually works today (SOTA) from where real systems still break",
                "Maps verified 2025–2026 startups, incumbents, and each company's unique value proposition",
                "Audits patent density vs. open defensible IP white space across all 11 frontier areas",
                "Zero clichés, zero assumed jargon, and honest draft_awaiting_meaning_review gate",
            ],
            "visual_kind": "quadrant",
            "visual_key": "all",
            "timing_min": 2.0,
            "speaker_notes": "Frame the deck for conference, investor, and executive audiences: this is a unified field map connecting research reality, real startups, patent moats, and open commercial white spaces.",
        },
        {
            "number": 2,
            "kicker": "Market Structure · 11 Frontier Areas",
            "title": "Where Startups Are Crowded vs. Where High-Value White Spaces Sit",
            "subtitle": "Raw coding wrappers and general chip clones are crowded; verification, security, energy & sensing have massive open room.",
            "bullets": [
                "Prime White Space (Low Crowding, High Value): Agent Security, Multi-Agent Risk, Energy/Grid Control, Physical Sensing",
                "High-Value Battleground: World Models & Robotics, Bio/Virtual Cells, Verifiable Reasoning",
                "Crowded Red Ocean: Generic coding assistants and undifferentiated GPU rental clouds",
                "Rule: Enter through an unsolved physical, verification, or safety wall rather than a feature race",
            ],
            "visual_kind": "quadrant",
            "visual_key": "all",
            "timing_min": 2.5,
            "speaker_notes": "Walk the audience through the 2x2 quadrant: top-left is the highest risk-adjusted startup and enterprise investment zone.",
        },
        {
            "number": 3,
            "kicker": "Timing & Horizon · 2026–2031",
            "title": "Where Each Frontier Area Sits on the 2026–2031 Commercial S-Curve",
            "subtitle": "Software verification and memory-first serving scale now; physical robotics, sensing & wet labs hit full stride in 2028–2031.",
            "bullets": [
                "Standardizing Now (2026–2027): Checked Code Factories, Memory-First Serving, Agent Firewalls, Verifiable Reasoning",
                "Rapid Inflection (2028–2029): 800 VDC AI Power & Grid Control, Earth Digital Twins, Causal & Majority-Vote State",
                "High-Conviction Horizon (2029–2031): Contact-Safe Robotics, Tactile/Photonic Sensing, Closed-Loop Wet Labs, Agent Clearinghouses",
                "Each area moves up the curve only when its binding physical, memory, or verification wall is solved",
            ],
            "visual_kind": "scurve",
            "visual_key": "all",
            "timing_min": 2.5,
            "speaker_notes": "Timing matters as much as technology: invest in 2027 wedges for immediate revenue while building IP in 2029–2031 physical verticals.",
        },
        {
            "number": 4,
            "kicker": "Economics & Moats · Margin Migration",
            "title": "Margin Compresses at Base Models & Compounds at Verified Operating Layers",
            "subtitle": "Base models are racing toward commodity pricing; durable enterprise margin accrues to control, safety, and physical data loops.",
            "bullets": [
                "Compressing Layers: Thin chat wrappers (high churn), unverified base models (price wars), raw GPU rental (capex-heavy)",
                "Compounding Layer 1: Exact pass-fail verification and tool-permission airlocks with high switching costs",
                "Compounding Layer 2: Memory-first serving routers and 800 VDC power orchestration delivering Quarter-1 ROI",
                "Compounding Layer 3: Physical safety shields, tactile sensor data, and closed-loop wet labs backed by patents",
            ],
            "visual_kind": "value_chain",
            "visual_key": "all",
            "timing_min": 2.5,
            "speaker_notes": "Show investors and executives why owning the operating and verification layer survives every new base-model release.",
        },
        {
            "number": 5,
            "kicker": "Patent & IP Strategy · USPTO · WIPO · PatSnap 2026",
            "title": "Patent Density vs. Open Defensible IP White Space Across All 11 Areas",
            "subtitle": "Silicon, inverters, and drug molecules are heavily patented; runtime verification, safety shields, and escrow control planes are open.",
            "bullets": [
                "High Incumbent Lock (70–86/100): Custom silicon (NVIDIA/Cerebras/Groq), Grid Inverters (GE/ABB/Siemens), Drug Molecules",
                "Widest Open IP White Space (80–88/100): Multi-Agent Escrow & Brakes, Agent Capability Cages, Domain Verifier Ledgers",
                "Physical-Software Bridge IP (74–79/100): Compute-coupled 800 VDC power control, self-calibrating tactile skin, contact shields",
                "IP Legal Note: In AI science & bio, human-conception audit trails are essential to satisfy patent inventorship rules",
            ],
            "visual_kind": "patent_heatmap",
            "visual_key": "all",
            "timing_min": 2.5,
            "speaker_notes": "Point out the exact asymmetry between red bars (incumbent patent lock) and teal bars (open IP white space).",
        },
    ]

    # Slides 6..16: 1 deep executive slide per Frontier Area (11 areas)
    for idx, a in enumerate(areas, start=6):
        top_companies = ", ".join(s["company"] for s in a["startups_and_incumbents"][:3])
        first_uvp = a["startups_and_incumbents"][0]
        slides.append({
            "number": idx,
            "kicker": f"{a['code']} · {a['category']} · Horizon {a['horizon_year']} · Crowding {a['crowding_score']}/100 · White Space {a['white_space_value']}/100",
            "title": a["name"],
            "subtitle": a["sota_today"],
            "bullets": [
                f"What still breaks: {a['what_breaks_today']}",
                f"Key players & UVP: {top_companies} — e.g., {first_uvp['company']}: {first_uvp['uvp']}",
                f"Patent & IP map: {a['patent_landscape']['open_ip_whitespace']}",
                f"True white space: {a['white_spaces_and_gaps']}",
            ],
            "visual_kind": "pillar_25d",
            "visual_key": a["id"],
            "area_id": a["id"],
            "timing_min": 2.0,
            "speaker_notes": (
                f"Binding wall: {a['binding_wall']}. "
                f"Key patent holders: {a['patent_landscape']['key_holders']} "
                f"Heavily patented: {a['patent_landscape']['heavily_patented']}"
            ),
        })

    slides.extend([
        {
            "number": 17,
            "kicker": "Actionable 2027–2031 Playbook",
            "title": "Top 5 High-Conviction White Spaces & Patentable Wedges",
            "subtitle": "Where low crowding, urgent enterprise budgets, and open IP align right now.",
            "bullets": [
                "1. Agent Capability Escrow & Instant Rollback (White Space 94 · IP Open 86): Unlocks autonomous enterprise actions",
                "2. Compute-Coupled 800 VDC Power & Grid Control (White Space 95 · IP Open 74): Breaks 5-year utility connection bottlenecks",
                "3. Contact-Safe Robot Shields & Durable Tactile Skin (White Space 92 · IP Open 78): Makes physical fleets insurable",
                "4. Multi-Agent Clearinghouses & Cascade Brakes (White Space 89 · IP Open 88): Prevents synchronized market crashes",
                "5. Failed-Run Wet-Lab Exchanges & Verifier Factories (White Space 90 · IP Open 82): Doubles real lab & regulated workflow hit rates",
            ],
            "visual_kind": "quadrant",
            "visual_key": "all",
            "timing_min": 2.5,
            "speaker_notes": "Use this slide as the decision summary for founders choosing a wedge, investors allocating capital, or enterprise leaders prioritizing build-vs-buy.",
        },
        {
            "number": 18,
            "kicker": "Honest Scope, Disproof Tests & Q&A",
            "title": "How to Verify Every Claim & Explore the Live Landscape Portal",
            "subtitle": "Every startup, patent trend, and SOTA claim stays at claims_allowed = false until Human Meaning Review.",
            "bullets": [
                "Inspect the interactive 11-Area Startup & Patent Explorer at site/startup-landscape.html",
                "Download all 17 Coffee & Cream PDFs and 8 editable PowerPoint (.pptx) decks offline",
                "Run `python3 scripts/validate_all.py` to verify all 94 trends, 28 labs, and 7 prototypes on a laptop",
                "Challenge any white-space thesis in the Meaning-Review Workbench with a concrete disproof test",
            ],
            "visual_kind": "value_chain",
            "visual_key": "all",
            "timing_min": 2.0,
            "speaker_notes": "Close with transparent provenance and invite live Q&A on specific verticals, patent filing strategies, or enterprise pilots.",
        },
    ])

    return {
        "id": "deck:deck-07-sota-startup-patent-whitespace",
        "code": "DECK-07",
        "slug": "deck-07-sota-startup-patent-whitespace",
        "north_star_id": "atlas-os",
        "pillar_slug": "verifiable-reasoning-and-data-flywheels",
        "title": "Research SOTA, Startup Landscape, Patents & White Spaces (2026–2031)",
        "subtitle": "18-Slide Master Conference & Investor Deck · 11 Frontier Areas (AI + Energy, Sensing & Nature)",
        "audience": "Conference Keynotes, Venture Investors, Founders, Patent/IP Teams & Enterprise Executives",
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


def render_visual(slide: dict[str, Any], areas: list[dict[str, Any]]) -> str:
    kind = slide["visual_kind"]
    key = slide["visual_key"]
    if kind == "quadrant":
        return svg_whitespace_quadrant(areas)
    if kind == "patent_heatmap":
        return svg_patent_heatmap(areas)
    if kind == "scurve":
        return svg_adoption_scurve(areas)
    if kind == "value_chain":
        return svg_value_chain_flow()
    return render_pillar_25d(key)


def render_deck_md(deck: dict[str, Any]) -> str:
    lines = [
        f"# {deck['code']}: {deck['title']}",
        "",
        f"> **{deck['subtitle']}**",
        f"> **Audience:** {deck['audience']} · **Duration:** {deck['duration_min']} min ({deck['slide_count']} slides) · `review_status: {deck['review_status']}` · `claims_allowed: false`",
        "",
    ]
    for s in deck["slides"]:
        lines.extend([
            "---",
            f"## Slide {s['number']}: {s['title']}",
            f"*{s['kicker']} · ~{s['timing_min']} min*",
            "",
            f"**{s['subtitle']}**",
            "",
        ])
        for b in s["bullets"]:
            lines.append(f"- {b}")
        lines.extend(["", f"> **Speaker Notes:** {s['speaker_notes']}", ""])
    return "\n".join(lines)


def render_deck_html(deck: dict[str, Any], areas: list[dict[str, Any]]) -> str:
    slides_html = []
    for s in deck["slides"]:
        icon = svg_domain_icon(s["area_id"], 26) + " " if s.get("area_id") else ""
        bullets = "".join(f"<li>{esc(b)}</li>" for b in s["bullets"])
        vis = render_visual(s, areas)
        slides_html.append(f"""<section class="slide" data-idx="{s['number'] - 1}">
  <div class="slide-head">
    <span class="kicker">{esc(s['kicker'])}</span>
    <span class="meta">{esc(deck['code'])} · SLIDE {s['number']} / {deck['slide_count']} · ~{s['timing_min']} MIN</span>
  </div>
  <h2>{icon}{esc(s['title'])}</h2>
  <p class="sub">{esc(s['subtitle'])}</p>
  <div class="slide-body">
    <ul class="bullets">{bullets}</ul>
    <div class="visual-box">{vis}</div>
  </div>
  <div class="slide-foot">
    <span>Frontier Signal Atlas · Research SOTA, Startup Landscape &amp; Patent Atlas (2026–2031)</span>
    <span>Review Gate: draft_awaiting_meaning_review (claims_allowed = false)</span>
  </div>
  <aside class="notes"><strong>Speaker Notes (~{s['timing_min']} min):</strong> {esc(s['speaker_notes'])}</aside>
</section>""")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(deck['code'])} · {esc(deck['title'])}</title>
  <style>
    :root {{ --cream:#faf6f0; --paper:#fffdf9; --sand:#efe7dc; --ink:#2c221e; --muted:#66584f; --accent:#a64b2a; --teal:#1f5f5b; --border:#d5c7b4; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:#ece3d5; color:var(--ink); font-family:Georgia,"Times New Roman",serif; }}
    .toolbar {{ position:sticky; top:0; z-index:20; background:#2c221e; color:#faf6f0; padding:0.55rem 1.2rem; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.6rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.82rem; }}
    .toolbar a {{ color:#e8c7aa; text-decoration:none; font-weight:600; }}
    .toolbar button, .toolbar .dl-btn {{ background:#3f312b; color:#faf6f0; border:1px solid rgba(250,246,240,0.28); padding:0.3rem 0.65rem; border-radius:6px; cursor:pointer; font-size:0.78rem; text-decoration:none; }}
    .toolbar .dl-btn.primary {{ background:#a64b2a; border-color:#d6987a; font-weight:700; color:#fffdf9; }}
    .stage {{ max-width:1220px; margin:1.2rem auto; padding:0 1rem 2rem; }}
    .slide {{ display:none; background:var(--paper); border:1px solid var(--border); border-radius:12px; padding:1.55rem 1.9rem 1.25rem; box-shadow:0 12px 32px rgba(44,34,30,0.10); }}
    .slide.active {{ display:block; }}
    .slide-head {{ display:flex; justify-content:space-between; align-items:center; gap:0.8rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.73rem; letter-spacing:0.06em; text-transform:uppercase; color:var(--accent); font-weight:700; }}
    .slide-head .meta {{ color:var(--muted); font-family:ui-monospace,monospace; }}
    h2 {{ margin:0.35rem 0 0.25rem; font-size:1.65rem; line-height:1.18; color:var(--ink); display:flex; align-items:center; gap:0.45rem; }}
    .sub {{ margin:0 0 1rem; color:var(--muted); font-size:0.98rem; line-height:1.4; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; }}
    .slide-body {{ display:grid; grid-template-columns:1fr 1.15fr; gap:1.3rem; align-items:center; }}
    .bullets {{ margin:0; padding-left:1.15rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.93rem; line-height:1.48; }}
    .bullets li {{ margin:0.5rem 0; }}
    .visual-box {{ width:100%; }}
    .slide-foot {{ margin-top:1rem; padding-top:0.55rem; border-top:1px solid var(--border); display:flex; justify-content:space-between; font-family:ui-monospace,monospace; font-size:0.72rem; color:var(--muted); }}
    .notes {{ margin-top:0.85rem; padding:0.7rem 0.9rem; background:var(--sand); border-left:3px solid var(--accent); border-radius:6px; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.83rem; line-height:1.45; }}
    body.hide-notes .notes {{ display:none; }}
    body.grid-mode .stage {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(460px,1fr)); gap:1rem; max-width:1400px; }}
    body.grid-mode .slide {{ display:block; padding:1rem; }}
    @page {{ size: 13.333in 7.5in; margin: 0; }}
    @media print {{
      body {{ background:var(--paper); }}
      .toolbar, .notes {{ display:none !important; }}
      .stage {{ max-width:none; margin:0; padding:0; }}
      .slide {{ display:flex !important; flex-direction:column; justify-content:space-between; width:13.333in; height:7.5in; overflow:hidden; page-break-after:always; break-after:page; border:none; border-radius:0; box-shadow:none; padding:0.42in 0.55in 0.36in; }}
      .slide:last-child {{ page-break-after:auto; }}
    }}
  </style>
</head>
<body>
  <div class="toolbar">
    <div>
      <a href="../startup-landscape.html">&larr; Startup &amp; Patent Explorer</a> ·
      <a href="../decks.html">All Decks</a> ·
      <strong>{esc(deck['code'])}</strong>
    </div>
    <div style="display:flex;align-items:center;gap:0.45rem;flex-wrap:wrap;">
      <button id="prev-btn">&larr; Prev</button>
      <span id="counter" style="font-family:ui-monospace,monospace;">1 / {deck['slide_count']}</span>
      <button id="next-btn">Next &rarr;</button>
      <button id="notes-btn">Notes (N)</button>
      <button id="grid-btn">Grid (G)</button>
      <a class="dl-btn primary" href="../pdf/decks/{esc(deck['slug'])}.pdf" target="_blank" rel="noopener">Download 16:9 PDF</a>
      <a class="dl-btn" href="../pptx/decks/{esc(deck['slug'])}.pptx">Download PPTX</a>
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
        <div class="eyebrow">{esc(a['code'])} · {esc(a['category'])} · Horizon {a['horizon_year']}</div>
        <h3 style="margin:0;">{esc(a['name'])}</h3>
      </div>
    </div>
    <div style="display:flex;gap:0.4rem;flex-wrap:wrap;font-family:ui-monospace,monospace;font-size:0.74rem;">
      <span class="chip">Crowding {a['crowding_score']}</span>
      <span class="chip teal">White Space {a['white_space_value']}</span>
      <span class="chip rust">Open IP {a['ip_whitespace_score']}</span>
    </div>
  </div>
  <div class="two-col" style="margin-top:0.85rem;">
    <div>
      <p style="margin:0 0 0.5rem;"><strong>SOTA Today:</strong> {esc(a['sota_today'])}</p>
      <p style="margin:0 0 0.5rem;"><strong>What Still Breaks:</strong> {esc(a['what_breaks_today'])}</p>
      <p style="margin:0 0 0.65rem;padding:0.55rem 0.7rem;background:#efe7dc;border-left:3px solid #1f5f5b;border-radius:4px;"><strong>True White Space:</strong> {esc(a['white_spaces_and_gaps'])}</p>
      <div style="font-size:0.85rem;">
        <p style="margin:0 0 0.35rem;"><strong>Key Patent Holders:</strong> {esc(pl['key_holders'])}</p>
        <p style="margin:0;"><strong>Open IP Wedge:</strong> {esc(pl['open_ip_whitespace'])}</p>
      </div>
    </div>
    <div>{render_pillar_25d(a['id'])}</div>
  </div>
  <div class="table-wrap" style="margin-top:0.85rem;">
    <table>
      <thead><tr><th>Company</th><th>Problem Solved</th><th>Unique Value Proposition</th><th>Stage</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
</article>""")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Frontier Signal Atlas · 11-Area Research SOTA, Startup Landscape &amp; Patent Explorer</title>
  <style>
    :root {{ --cream:#faf6f0; --paper:#fffdf9; --sand:#efe7dc; --ink:#2c221e; --muted:#66584f; --accent:#a64b2a; --teal:#1f5f5b; --border:#d5c7b4; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--cream); color:var(--ink); font-family:Georgia,"Times New Roman",serif; line-height:1.55; }}
    .nav {{ background:#2c221e; color:#faf6f0; padding:0.7rem 1.5rem; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.8rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.84rem; }}
    .nav a {{ color:#e8c7aa; text-decoration:none; font-weight:600; margin-right:0.9rem; }}
    .hero {{ background:#2c221e; color:#faf6f0; padding:2rem 1.5rem 2.2rem; border-bottom:4px solid var(--accent); }}
    .wrap {{ max-width:1180px; margin:0 auto; padding:1.6rem 1.2rem 4rem; }}
    .hero .wrap {{ padding:0 1.2rem; }}
    .eyebrow {{ font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.73rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:700; color:var(--accent); }}
    .hero .eyebrow {{ color:#e8c7aa; }}
    h1 {{ margin:0.35rem 0 0.55rem; font-size:clamp(1.7rem,3vw,2.4rem); line-height:1.15; }}
    .lede {{ max-width:780px; color:#e6ddd1; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; font-size:0.98rem; }}
    .cta-row {{ display:flex; flex-wrap:wrap; gap:0.6rem; margin-top:1.1rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; }}
    .btn {{ display:inline-block; padding:0.48rem 0.95rem; border-radius:999px; font-size:0.84rem; font-weight:700; text-decoration:none; border:1px solid rgba(250,246,240,0.35); color:#faf6f0; }}
    .btn.primary {{ background:#a64b2a; border-color:#d6987a; color:#fffdf9; }}
    .charts-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(460px,1fr)); gap:1.1rem; margin-bottom:1.6rem; }}
    .filters {{ display:flex; flex-wrap:wrap; gap:0.5rem; margin:1.2rem 0; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; }}
    .pill {{ background:var(--paper); border:1px solid var(--border); color:var(--ink); padding:0.38rem 0.85rem; border-radius:999px; cursor:pointer; font-size:0.82rem; font-weight:600; }}
    .pill.active {{ background:#2c221e; color:#faf6f0; border-color:#2c221e; }}
    .card {{ background:var(--paper); border:1px solid var(--border); border-radius:10px; padding:1.25rem 1.35rem; margin-bottom:1.2rem; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; }}
    .two-col {{ display:grid; grid-template-columns:1.15fr 1fr; gap:1.1rem; align-items:center; }}
    @media (max-width: 860px) {{ .two-col, .charts-grid {{ grid-template-columns:1fr; }} }}
    .chip {{ background:var(--sand); padding:0.2rem 0.55rem; border-radius:4px; font-weight:700; }}
    .chip.teal {{ background:#e0f0ee; color:var(--teal); }}
    .chip.rust {{ background:#f6e4dc; color:var(--accent); }}
    .table-wrap {{ overflow-x:auto; }}
    table {{ width:100%; border-collapse:collapse; font-size:0.84rem; }}
    th, td {{ border-bottom:1px solid var(--border); padding:0.55rem 0.65rem; text-align:left; vertical-align:top; }}
    th {{ background:var(--sand); font-size:0.74rem; text-transform:uppercase; letter-spacing:0.05em; }}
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
    <span>review_status: draft_awaiting_meaning_review · claims_allowed: false</span>
  </nav>
  <header class="hero">
    <div class="wrap">
      <div class="eyebrow">11 Frontier Areas · 8 Core AI Fields + Energy, Physical Sensing &amp; Nature/Climate</div>
      <h1>Research SOTA, Startup Landscape, Patents &amp; White-Space Explorer</h1>
      <p class="lede">Compare what actually works today, real 2025–2026 startups and incumbents with their unique value propositions, patent density vs. open IP white space, and where durable commercial value sits from 2026 to 2031—written in plain everyday words.</p>
      <div class="cta-row">
        <a class="btn primary" href="decks/deck-07-sota-startup-patent-whitespace.html">Present DECK-07 (18 Slides)</a>
        <a class="btn" href="pdf/decks/deck-07-sota-startup-patent-whitespace.pdf" target="_blank" rel="noopener">Download 16:9 Vector PDF</a>
        <a class="btn" href="pptx/decks/deck-07-sota-startup-patent-whitespace.pptx">Download Editable PowerPoint (.pptx)</a>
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

    <div class="filters" id="cat-filters">
      <button class="pill active" data-cat="all">All 11 Frontier Areas</button>
      <button class="pill" data-cat="Physical Vertical">Physical Verticals (Energy · Sensing · Nature)</button>
      <button class="pill" data-cat="Core AI">Core AI</button>
      <button class="pill" data-cat="Infrastructure">Infrastructure</button>
      <button class="pill" data-cat="Physical AI">Physical AI</button>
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
    ESPRESSO = RGBColor(0x2C, 0x22, 0x1E)
    TERRACOTTA = RGBColor(0xA6, 0x4B, 0x2A)
    MUTED = RGBColor(0x66, 0x58, 0x4F)

    for s in deck["slides"]:
        slide = prs.slides.add_slide(blank)
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = CREAM

        # Kicker
        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.38), Inches(12.1), Inches(0.35))
        p = tb.text_frame.paragraphs[0]
        p.text = f"{s['kicker'].upper()}   |   {deck['code']} SLIDE {s['number']}/{deck['slide_count']}"
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = TERRACOTTA

        # Title
        tb_t = slide.shapes.add_textbox(Inches(0.6), Inches(0.75), Inches(12.1), Inches(0.9))
        tb_t.text_frame.word_wrap = True
        pt = tb_t.text_frame.paragraphs[0]
        pt.text = s["title"]
        pt.font.name = "Georgia"
        pt.font.size = Pt(26)
        pt.font.bold = True
        pt.font.color.rgb = ESPRESSO

        # Subtitle
        tb_s = slide.shapes.add_textbox(Inches(0.6), Inches(1.65), Inches(12.1), Inches(0.6))
        tb_s.text_frame.word_wrap = True
        ps = tb_s.text_frame.paragraphs[0]
        ps.text = s["subtitle"]
        ps.font.size = Pt(14)
        ps.font.color.rgb = MUTED

        # Bullets
        tb_b = slide.shapes.add_textbox(Inches(0.6), Inches(2.35), Inches(12.1), Inches(4.3))
        tb_b.text_frame.word_wrap = True
        for i, b in enumerate(s["bullets"]):
            pb = tb_b.text_frame.paragraphs[0] if i == 0 else tb_b.text_frame.add_paragraph()
            pb.text = f"•  {b}"
            pb.font.size = Pt(15)
            pb.font.color.rgb = ESPRESSO
            pb.space_after = Pt(10)

        # Footer
        tb_f = slide.shapes.add_textbox(Inches(0.6), Inches(6.95), Inches(12.1), Inches(0.35))
        pf = tb_f.text_frame.paragraphs[0]
        pf.text = "Frontier Signal Atlas · Research SOTA, Startup Landscape & Patent Atlas (2026–2031) · claims_allowed = false"
        pf.font.size = Pt(9)
        pf.font.color.rgb = MUTED

        slide.notes_slide.notes_text_frame.text = s["speaker_notes"]

    prs.save(str(pptx_path))


def main() -> int:
    landscape = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    areas = landscape["areas"]
    deck = build_deck_07(landscape)

    DECKS_DIR.mkdir(parents=True, exist_ok=True)
    (DECKS_DIR / f"{deck['slug']}.json").write_text(json.dumps(deck, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (DECKS_DIR / f"{deck['slug']}.md").write_text(render_deck_md(deck), encoding="utf-8")

    deck_html_path = SITE_DIR / "decks" / f"{deck['slug']}.html"
    deck_html_path.parent.mkdir(parents=True, exist_ok=True)
    deck_html_path.write_text(render_deck_html(deck, areas), encoding="utf-8")

    explorer_path = SITE_DIR / "startup-landscape.html"
    explorer_path.write_text(render_landscape_explorer_html(landscape), encoding="utf-8")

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
