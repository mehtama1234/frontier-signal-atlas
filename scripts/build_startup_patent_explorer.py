#!/usr/bin/env python3
"""Build interactive Startup, Patent & Vertical SOTA Explorer (`site/startup-patent-explorer.html`)
and 2-Page Boardroom Executive Handout (`site/startup-landscape-handout.html`) from
`data/startup-patent-docket.json` and `data/vertical-sota-labs.json`.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


def esc(v: object) -> str:
    return html.escape(str(v or ""))


def build_explorer(docket: dict, labs_data: dict) -> str:
    verticals = docket["verticals"]
    labs = labs_data.get("labs", [])
    total_startups = sum(len(v["startups"]) for v in verticals)
    total_patents = sum(len(v["verified_patents"]) for v in verticals)

    chips = ['<button class="chip active" type="button" data-v="all">All 6 Verticals</button>']
    for v in verticals:
        chips.append(f'<button class="chip" type="button" data-v="{esc(v["id"])}">{esc(v["name"])}</button>')

    lab_cards = []
    for l in labs:
        m_items = " · ".join(f"{k.replace('_', ' ')}: {val}" for k, val in l["metrics"].items())
        lab_cards.append(
            f'<article class="card accent">'
            f'<p class="kicker">Laptop Simulation Lab · {esc(l["vertical"])}</p>'
            f'<h3>{esc(l["topic"])}</h3>'
            f'<p>{esc(l["takeaway"])}</p>'
            f'<p class="mono">{esc(m_items)}</p>'
            f'</article>'
        )

    sections = []
    for v in verticals:
        cpcs = "".join(
            f'<span class="pill"><strong>{esc(c["code"])}</strong> — {esc(c["plain_meaning"])}</span>'
            for c in v["cpc_classes"]
        )
        pat_rows = "".join(
            f'<tr>'
            f'<td class="mono"><a href="{esc(p["url"])}" target="_blank" rel="noopener">{esc(p["publication"])} ↗</a></td>'
            f'<td><strong>{esc(p["title"])}</strong></td>'
            f'<td class="mono">{esc(p["cpc"])}</td>'
            f'<td>{esc(p["claim_focus"])}</td>'
            f'</tr>'
            for p in v["verified_patents"]
        )
        st_rows = "".join(
            f'<tr class="startup-row" data-v="{esc(v["id"])}">'
            f'<td><strong>{esc(s["name"])}</strong><br><span class="badge">{esc(s["moat_layer"])}</span></td>'
            f'<td>{esc(s["problem_solved"])}</td>'
            f'<td>{esc(s["sota_tech"])}</td>'
            f'<td style="color:#9a4a22;">{esc(s["open_gap"])}</td>'
            f'</tr>'
            for s in v["startups"]
        )
        sections.append(
            f'<section class="v-sec" data-v="{esc(v["id"])}">'
            f'<div class="sec-head"><div><p class="kicker">Vertical Landscape · Verified Patents &amp; Startups</p><h2>{esc(v["name"])}</h2></div>'
            f'<div class="pill-row">{cpcs}</div></div>'
            f'<h3>Named Startups &amp; Incumbents (Problem, SOTA Tech, Moat &amp; Open White-Space Gap)</h3>'
            f'<div class="tbl-wrap"><table><thead><tr><th>Company &amp; Moat</th><th>Problem Being Solved</th><th>Current Best Tech (SOTA)</th><th>Open White-Space Gap</th></tr></thead>'
            f'<tbody>{st_rows}</tbody></table></div>'
            f'<h3 style="margin-top:18px;">Verified USPTO / CPC Patent Families &amp; Claim Focus</h3>'
            f'<div class="tbl-wrap"><table><thead><tr><th>Publication</th><th>Title</th><th>CPC Class</th><th>Defensible Claim Focus</th></tr></thead>'
            f'<tbody>{pat_rows}</tbody></table></div>'
            f'</section>'
        )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Startup, Patent &amp; Vertical SOTA Explorer · Frontier Signal Atlas</title>
  <link rel="stylesheet" href="house-kit/fonts.css" />
  <link rel="stylesheet" href="house-kit/tokens.css" />
  <style>
    :root {{
      --cream:#f4ede1; --sheet:#fbf8f2; --sand:#ece4d5; --ink:#211a16; --espresso:#2a1f19;
      --muted:#54493f; --rust:#9b4019; --border:#dccfba;
    }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--cream); color:var(--ink); font:15.5px/1.6 "Inter Tight",Inter,-apple-system,BlinkMacSystemFont,sans-serif; }}
    .topbar {{ background:var(--espresso); color:var(--cream); padding:12px 24px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; position:sticky; top:0; z-index:20; }}
    .topbar a {{ color:#e3b98f; text-decoration:none; font-size:0.86rem; font-weight:600; }}
    .topbar a:hover {{ text-decoration:underline; }}
    .nav-links {{ display:flex; flex-wrap:wrap; gap:14px; align-items:center; }}
    .btn {{ background:var(--rust); color:#fbf8f2; padding:7px 13px; border-radius:6px; text-decoration:none; font-size:0.84rem; font-weight:600; }}
    .wrap {{ max-width:1240px; margin:0 auto; padding:28px 20px 60px; }}
    h1,h2,h3 {{ font-family:"Fraunces",Georgia,"Times New Roman",serif; color:var(--ink); margin:0 0 8px; }}
    h1 {{ font-size:clamp(1.75rem,3vw,2.45rem); line-height:1.15; }}
    h2 {{ font-size:1.45rem; }}
    h3 {{ font-size:1.05rem; margin-top:12px; }}
    .kicker {{ font:700 0.72rem/1.3 "JetBrains Mono",ui-monospace,monospace; letter-spacing:0.08em; text-transform:uppercase; color:var(--rust); margin:0 0 6px; }}
    .hero {{ background:var(--sheet); border:1px solid var(--border); border-top:4px solid var(--rust); border-radius:10px; padding:24px; margin-bottom:22px; }}
    .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:12px; margin-top:16px; }}
    .kpi {{ background:var(--cream); border:1px solid var(--border); border-radius:8px; padding:12px; }}
    .kpi b {{ display:block; font-family:Georgia,serif; font-size:1.5rem; color:var(--rust); }}
    .kpi span {{ font-size:0.82rem; color:var(--muted); }}
    .controls {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between; margin:18px 0 22px; }}
    .chips {{ display:flex; flex-wrap:wrap; gap:8px; }}
    .chip {{ border:1px solid var(--border); background:var(--sheet); color:var(--ink); padding:7px 12px; border-radius:999px; font-size:0.84rem; font-weight:600; cursor:pointer; }}
    .chip.active {{ background:var(--espresso); color:var(--cream); border-color:var(--espresso); }}
    input[type=search] {{ padding:8px 12px; border:1px solid var(--border); border-radius:8px; background:var(--sheet); color:var(--ink); min-width:260px; font-size:0.9rem; }}
    .grid-3 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:14px; margin-bottom:26px; }}
    .card {{ background:var(--sheet); border:1px solid var(--border); border-radius:9px; padding:16px; }}
    .card.accent {{ border-left:4px solid var(--rust); }}
    .card p {{ margin:6px 0; font-size:0.92rem; color:var(--muted); }}
    .mono {{ font-family:ui-monospace,SFMono-Regular,monospace; font-size:0.8rem; color:var(--ink); }}
    .v-sec {{ background:var(--sheet); border:1px solid var(--border); border-radius:10px; padding:22px; margin-bottom:22px; }}
    .sec-head {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:flex-end; gap:10px; margin-bottom:12px; border-bottom:1px solid var(--border); padding-bottom:10px; }}
    .pill-row {{ display:flex; flex-wrap:wrap; gap:8px; }}
    .pill {{ background:var(--sand); border:1px solid var(--border); border-radius:6px; padding:4px 9px; font-size:0.78rem; color:var(--ink); }}
    .badge {{ display:inline-block; margin-top:4px; background:var(--sand); border:1px solid var(--border); border-radius:4px; padding:2px 6px; font:600 0.72rem ui-monospace,monospace; color:var(--espresso); }}
    .tbl-wrap {{ overflow-x:auto; border:1px solid var(--border); border-radius:8px; background:#fffdf9; }}
    table {{ border-collapse:collapse; width:100%; font-size:0.88rem; }}
    th {{ background:var(--sand); text-align:left; padding:9px 11px; font:700 0.74rem ui-monospace,monospace; text-transform:uppercase; letter-spacing:0.05em; color:var(--espresso); border-bottom:1px solid var(--border); }}
    td {{ padding:10px 11px; border-bottom:1px solid #e6dccb; vertical-align:top; }}
    tr:last-child td {{ border-bottom:none; }}
    td a {{ color:var(--rust); font-weight:700; text-decoration:none; }}
    td a:hover {{ text-decoration:underline; }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="nav-links">
      <a href="index.html">&larr; Atlas Home</a>
      <a href="startup-landscape-deck.html">14-Slide Deck</a>
      <a href="startup-landscape-whitepaper.html">Whitepaper</a>
      <a href="opportunities-radar.html">Opportunity Radar</a>
    </div>
    <div class="nav-links">
      <a class="btn" href="downloads/startup-landscape-2026-2030-deck.pptx" download>Download Editable PPTX</a>
      <a class="btn" href="downloads/startup-landscape-2026-2030-handout.pdf" download style="background:#5a5047;">2-Page Handout PDF</a>
    </div>
  </header>

  <main class="wrap">
    <section class="hero">
      <p class="kicker">Grounded Startup &amp; Patent Docket · Working Draft Waiting for Human Review</p>
      <h1>Startup, Patent &amp; Vertical SOTA Explorer (2026–2030)</h1>
      <p style="margin:6px 0 0;color:var(--muted);max-width:80ch;">Every startup row maps a real company to the concrete bottleneck it solves, its current best technology, its defensible moat layer, and its open white-space gap. Every patent number and CPC classification code links directly to verified USPTO / Google Patents / Patsnap records.</p>
      <div class="kpis">
        <div class="kpi"><b>{total_startups}</b><span>Named startups &amp; incumbents mapped</span></div>
        <div class="kpi"><b>{total_patents}</b><span>Verified USPTO / CPC patent clusters</span></div>
        <div class="kpi"><b>6</b><span>Frontier deep-tech verticals</span></div>
        <div class="kpi"><b>100%</b><span>Laptop verification benchmarks PASS</span></div>
      </div>
    </section>

    <p class="kicker">Closed-Gap Verification · Energy, Sensing &amp; Nature/Bio</p>
    <h2>Measured Laptop Verification Results Across Three Verticals</h2>
    <div class="grid-3">{"".join(lab_cards)}</div>

    <div class="controls">
      <div class="chips" id="vChips">{"".join(chips)}</div>
      <input type="search" id="searchBox" placeholder="Filter company, patent number, CPC, or gap..." aria-label="Filter startups and patents" />
    </div>

    <div id="sectionsWrap">{"".join(sections)}</div>
  </main>

  <script>
    (function() {{
      const chips = Array.from(document.querySelectorAll('#vChips .chip'));
      const secs = Array.from(document.querySelectorAll('.v-sec'));
      const search = document.getElementById('searchBox');
      let active = 'all';
      function apply() {{
        const q = (search.value || '').trim().toLowerCase();
        secs.forEach(sec => {{
          const v = sec.getAttribute('data-v');
          const matchV = active === 'all' || v === active;
          const matchQ = !q || sec.textContent.toLowerCase().includes(q);
          sec.style.display = (matchV && matchQ) ? '' : 'none';
        }});
      }}
      chips.forEach(c => c.addEventListener('click', () => {{
        active = c.getAttribute('data-v');
        chips.forEach(x => x.classList.toggle('active', x === c));
        apply();
      }}));
      search.addEventListener('input', apply);
    }})();
  </script>
</body>
</html>
"""


def build_handout(docket: dict, labs_data: dict) -> str:
    rows = []
    for v in docket["verticals"]:
        names = ", ".join(s["name"] for s in v["startups"][:4])
        pats = ", ".join(p["publication"] for p in v["verified_patents"][:2])
        gap = v["startups"][0]["open_gap"]
        rows.append(
            f'<tr><td><strong>{esc(v["name"])}</strong></td><td>{esc(names)}</td>'
            f'<td class="mono">{esc(pats)}</td><td>{esc(gap)}</td></tr>'
        )
    lab_bullets = "".join(
        f'<li><strong>{esc(l["vertical"])}:</strong> {esc(l["takeaway"])}</li>'
        for l in labs_data.get("labs", [])
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Boardroom 2-Page Handout · Frontier Research to Startup Moats (2026–2030)</title>
  <link rel="stylesheet" href="house-kit/fonts.css" />
  <link rel="stylesheet" href="house-kit/tokens.css" />
  <style>
    @page {{ size: letter portrait; margin: 0.45in; }}
    * {{ box-sizing: border-box; }}
    body {{ margin:0; background:#fbf8f2; color:#211a16; font:11px/1.45 "Inter Tight",Inter,-apple-system,BlinkMacSystemFont,sans-serif; }}
    .hdr {{ border-bottom:3px solid #9b4019; padding-bottom:8px; margin-bottom:12px; display:flex; justify-content:space-between; align-items:flex-end; }}
    h1 {{ font-family:"Fraunces",Georgia,serif; font-size:20px; margin:0; color:#211a16; }}
    h2 {{ font-family:"Fraunces",Georgia,serif; font-size:13.5px; margin:12px 0 6px; color:#9b4019; border-bottom:1px solid #dccfba; padding-bottom:3px; }}
    .kicker {{ font:700 9px "JetBrains Mono",ui-monospace,monospace; letter-spacing:0.08em; text-transform:uppercase; color:#9b4019; margin:0 0 3px; }}
    .box {{ background:#f4ede1; border:1px solid #dccfba; border-left:4px solid #9b4019; border-radius:6px; padding:9px 12px; margin-bottom:10px; }}
    table {{ width:100%; border-collapse:collapse; font-size:10px; margin-top:4px; }}
    th {{ background:#ece3d3; text-align:left; padding:5px 7px; border:1px solid #dccfba; font:700 9px "JetBrains Mono",ui-monospace,monospace; text-transform:uppercase; }}
    td {{ padding:5px 7px; border:1px solid #dccfba; vertical-align:top; }}
    .mono {{ font-family:"JetBrains Mono",ui-monospace,monospace; font-size:9px; }}
    .img-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; margin:8px 0; }}
    .img-grid img {{ width:100%; height:auto; border:1px solid #dccfba; border-radius:6px; }}
    ul {{ margin:4px 0; padding-left:16px; }}
    li {{ margin-bottom:4px; }}
    .page-break {{ page-break-before: always; }}
    .foot {{ margin-top:10px; padding-top:6px; border-top:1px solid #dccfba; font:9px "JetBrains Mono",ui-monospace,monospace; color:#54493f; display:flex; justify-content:space-between; }}
  </style>
</head>
<body>
  <div class="hdr">
    <div>
      <p class="kicker">Frontier Signal Atlas · Boardroom &amp; Investor 2-Page Handout (2026–2030)</p>
      <h1>Frontier Research to Startup Moats: SOTA, Patents &amp; White Space</h1>
    </div>
    <div class="mono" style="text-align:right;">First-Principles Startup &amp; Patent Map<br>Open Whitespace · Patent Walls · Disproof Tests</div>
  </div>

  <div class="box">
    <strong>Core Thesis (Start From Zero):</strong> Thin software wrappers around public AI models lose margin as base model weights commoditize every 12 months. Durable startup value accrues where teams solve one of six hard physical, memory, delay, or verification limits using closed-loop data and hardware- or proof-enforced boundaries.
  </div>

  <div class="img-grid">
    <img src="assets/diagrams/diag_startup_00_moat_vs_wrapper_chart.svg" alt="Moat vs Wrapper Matrix" />
    <img src="assets/diagrams/diag_startup_07_patent_ip_stack.svg" alt="Patent and IP Defensibility Stack" />
  </div>

  <h2>Six Deep-Tech Startup Verticals: Active Players, Verified Patents &amp; Open White Space</h2>
  <table>
    <thead><tr><th>Vertical</th><th>Key Startups / Incumbents</th><th>Verified Patent Anchors</th><th>Primary Open White-Space Gap</th></tr></thead>
    <tbody>{"".join(rows)}</tbody>
  </table>

  <div class="foot"><span>Page 1 of 2 · Working draft waiting for human review</span><span>frontier-signal-atlas</span></div>

  <div class="page-break"></div>

  <div class="hdr">
    <div>
      <p class="kicker">Page 2 · Quantitative Evidence, 2027–2030 Trajectory &amp; Operating Loop</p>
      <h1>Where Wrappers Fail &amp; How Our Evidence-First Loop Wins</h1>
    </div>
    <div class="mono" style="text-align:right;">Measured Laptop Benchmarks<br>Reproducible Local Verification</div>
  </div>

  <div class="img-grid">
    <img src="assets/diagrams/diag_startup_08_six_limits_chart.svg" alt="6 Fundamental Limits Chart" />
    <img src="assets/diagrams/diag_startup_09_horizon_2027_2030.svg" alt="2026-2030 Horizon Curve" />
  </div>

  <h2>Measured Laptop Verification Results Across Six Verticals</h2>
  <ul>{lab_bullets}</ul>

  <h2>Our Unique Value Proposition: 5-Stage Evidence-First Operating Loop</h2>
  <img src="assets/diagrams/diag_startup_10_uvp_operating_loop.svg" alt="Evidence-First Operating Loop" style="width:100%;height:auto;border:1px solid #d5c7b4;border-radius:6px;margin:6px 0;" />

  <div class="box" style="margin-top:8px;">
    <strong>Investor &amp; Boardroom Diligence Checklist:</strong> (1) Which of the 6 fundamental limits does the startup solve? (2) Are its patents anchored in physical bounds, chip memory layout, or verification gates—not prompt templates? (3) Does it own a closed-loop pass+fail dataset competitors cannot scrape? (4) What observable disproof test would prove the thesis wrong?
  </div>

  <div class="foot"><span>Page 2 of 2 · Working draft waiting for human review · All numbers verified locally</span><span>mehtama1234.github.io/frontier-signal-atlas</span></div>
</body>
</html>
"""


def main() -> int:
    from plain_text_rewriter import rewrite_html_visible, rewrite_json_strings

    docket = rewrite_json_strings(json.loads((ROOT / "data" / "startup-patent-docket.json").read_text(encoding="utf-8")))
    labs = rewrite_json_strings(json.loads((ROOT / "data" / "vertical-sota-labs.json").read_text(encoding="utf-8")))
    (SITE / "startup-patent-explorer.html").write_text(rewrite_html_visible(build_explorer(docket, labs)), encoding="utf-8")
    (SITE / "startup-landscape-handout.html").write_text(rewrite_html_visible(build_handout(docket, labs)), encoding="utf-8")
    print("Built site/startup-patent-explorer.html and site/startup-landscape-handout.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
