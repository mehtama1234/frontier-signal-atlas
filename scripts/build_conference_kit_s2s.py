"""Build the Sense-to-Silicon Conference & Investor Print Kit page.

Generates a pure-static, zero-backend HTML page at:
    frontier-signal-atlas/site/conference-kit.html

Uses the exact Sense-to-Silicon palette (#f4ede1 cream, #fbf8f2 paper,
#ece4d5 sand, #dccfba borders, #211a16 ink, #3a2e26 espresso, #9b4019 rust,
#e3b98f crema) and self-hosted fonts from s2s/fonts/.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(r"C:\Users\mehta\.gemini\antigravity\scratch")
OUT_PATH = ROOT / "frontier-signal-atlas" / "site" / "conference-kit.html"

SITES = [
    {
        "num": "01",
        "repo": "frontier-signal-atlas",
        "slug": "frontier-signal-atlas-master",
        "label": "Research Atlas Hub",
        "wp": "master-whitepaper.html",
        "deck": "master-keynote.html",
        "blurb": "Master cross-domain guide connecting chips, robots, living biology, and human learning under one shared checking standard.",
    },
    {
        "num": "02",
        "repo": "ai-for-systems-unified-concepts-research",
        "slug": "ai-for-systems-unified",
        "label": "AI for Systems",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "How machine learning works with compilers, chip memory, power racks, and data-center networks.",
    },
    {
        "num": "03",
        "repo": "oxford-aics-ai-cognition-society-concepts-research",
        "slug": "oxford-aics-ai-cognition-society",
        "label": "AI, Cognition & Society",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "How human memory, judgment, classrooms, and public trust respond when people work beside AI tools.",
    },
    {
        "num": "04",
        "repo": "rl-first-principles",
        "slug": "rl-first-principles",
        "label": "Reinforcement Learning",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Trial-and-error learning from delayed outcomes, safe step limits, and exact pass-fail checkers.",
    },
    {
        "num": "05",
        "repo": "llm-architecture-and-reasoning-concepts-research",
        "slug": "llm-architecture-reasoning",
        "label": "Language Models & Reasoning",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "How attention, memory caching, step-by-step reasoning, and verified training work under the hood.",
    },
    {
        "num": "06",
        "repo": "mit-65940-efficient-ai-concepts-research",
        "slug": "mit-65940-efficient-ai",
        "label": "Efficient AI & Chips",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Compact model weights, fast chip memory, pruning, and low-bit arithmetic on real silicon.",
    },
    {
        "num": "07",
        "repo": "agentic-engineering-and-harness-verification-concepts-research",
        "slug": "agentic-engineering-harnesses",
        "label": "Agent Harnesses & Safety",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Bounded work loops, isolated test boxes, strict tool permissions, and active safety checks.",
    },
    {
        "num": "08",
        "repo": "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research",
        "slug": "ai-for-biology-virtual-cells",
        "label": "AI for Biology & Drugs",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Protein folding, water-binding physics, virtual cell models, and real wet-lab validation.",
    },
    {
        "num": "09",
        "repo": "upenn-cis6280-world-models-concepts-research",
        "slug": "upenn-cis6280-world-models",
        "label": "World Models & Video",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "3D spatial geometry, video prediction, physical contact forces, and safe robot planning.",
    },
    {
        "num": "10",
        "repo": "ai-for-rd-40-startups",
        "slug": "ai-for-rd-40-startups",
        "label": "40 Science AI Startups",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Plain-English market map of 40 scientific AI companies and the physical proof gates each group still needs.",
    },
    {
        "num": "11",
        "repo": "robotics-manipulation-and-sim2real-concepts-research",
        "slug": "robotics-manipulation-sim2real",
        "label": "Robotics & Sim-to-Real",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Joint-angle geometry, sharp contact physics, chunked action models, varied practice, and hardware safety stops.",
    },
    {
        "num": "12",
        "repo": "ai-energy-cooling-and-grid-physics-concepts-research",
        "slug": "ai-energy-cooling-grid",
        "label": "AI Energy, Cooling & Grid",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "High-voltage rack power, liquid cold-plate cooling, grid swing buffers, transformer lead times, and water accounting.",
    },
    {
        "num": "13",
        "repo": "silicon-photonics-chiplets-and-ai-interconnects-concepts-research",
        "slug": "silicon-photonics-chiplets",
        "label": "Silicon Photonics & Chiplets",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Reticle yield limits, chiplet silicon bridges, copper skin attenuation, co-packaged optics, multi-color fiber, and optical circuit switches.",
    },
    {
        "num": "14",
        "repo": "quantum-error-correction-and-fault-tolerant-computing-concepts-research",
        "slug": "quantum-error-correction",
        "label": "Quantum Error Correction",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Indirect parity checks, error thresholds, checkerboard surface codes, real-time decoders, movable atoms, magic-state factories, and cryostat heat budgets.",
    },
]

GITHUB_PAGES_BASE = "https://mehtama1234.github.io"


def count_chapters(repo: str) -> int:
    md_path = ROOT / repo / "content" / "first-principles-canonical.md"
    if not md_path.exists():
        return 0
    raw = md_path.read_text(encoding="utf-8")
    matches = re.findall(r"(?m)^##\s+\d{1,2}\s*[·\-–—:]", raw)
    return len(matches)


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def build_html(sites_meta: list[dict]) -> str:
    total_chapters = sum(s["chapters"] for s in sites_meta)

    cards_html = []
    for s in sites_meta:
        base = f"{GITHUB_PAGES_BASE}/{s['repo']}"
        overview_url = f"{base}/"
        wp_url = f"{base}/{s['wp']}"
        deck_url = f"{base}/{s['deck']}"
        wp_pdf_url = f"{base}/downloads/{s['slug']}-whitepaper.pdf"
        deck_pdf_url = f"{base}/downloads/{s['slug']}-keynote.pdf"

        cards_html.append(
            f"""      <article class="kit-card">
        <div class="kit-card__head">
          <div class="kit-card__title-wrap">
            <span class="kit-card__num s2s-num">{esc(s['num'])}</span>
            <h3>{esc(s['label'])}</h3>
          </div>
          <span class="count-pill s2s-num">{s['chapters']} chapters</span>
        </div>
        <p class="kit-card__blurb">{esc(s['blurb'])}</p>
        <div class="kit-card__group">
          <span class="kit-card__group-lbl">Live Web Pages</span>
          <div class="btn-row">
            <a class="btn btn--subtle" href="{esc(overview_url)}" target="_blank" rel="noopener">Overview</a>
            <a class="btn btn--subtle" href="{esc(wp_url)}" target="_blank" rel="noopener">Whitepaper</a>
            <a class="btn btn--subtle" href="{esc(deck_url)}" target="_blank" rel="noopener">Keynote Deck</a>
          </div>
        </div>
        <div class="kit-card__group kit-card__group--print">
          <span class="kit-card__group-lbl">Downloadable Print Copies</span>
          <div class="btn-row">
            <a class="btn btn--rust" href="{esc(wp_pdf_url)}" target="_blank" rel="noopener" download>Whitepaper Print Copy</a>
            <a class="btn btn--espresso" href="{esc(deck_pdf_url)}" target="_blank" rel="noopener" download>Keynote Print Copy</a>
          </div>
        </div>
      </article>"""
        )

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Conference &amp; Investor Print Pack · Sense-to-Silicon Research Atlas</title>
  <link rel="stylesheet" href="s2s/kit/s2s-tokens.css">
  <style>
    @font-face {{ font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }}
    @font-face {{ font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}

    :root {{
      --page:#f4ede1;
      --paper:#fbf8f2;
      --sand:#ece4d5;
      --line:#dccfba;
      --ink:#211a16;
      --muted:#54493f;
      --espresso:#3a2e26;
      --rust:#9b4019;
      --crema:#e3b98f;
      --rust-tint:rgba(155,64,25,0.10);
    }}

    * {{ box-sizing:border-box; }}
    html, body {{
      margin:0;
      padding:0;
      background:var(--page);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      line-height:1.56;
      overflow-x:hidden;
    }}

    /* Top bar */
    .topbar {{
      background:var(--espresso);
      color:var(--page);
      min-height:52px;
      padding:10px 20px;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 18px;
    }}
    .topbar__brand {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.05rem;
      color:var(--paper);
      text-decoration:none;
      white-space:nowrap;
    }}
    .topbar nav {{
      display:flex;
      flex-wrap:wrap;
      gap:8px 16px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
    }}
    .topbar nav a {{
      color:var(--crema);
      text-decoration:none;
      padding:2px 0;
    }}
    .topbar nav a:hover {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:4px;
    }}
    .topbar nav a.active {{
      color:var(--paper);
      border-bottom:2px solid var(--rust);
    }}

    /* Main container */
    .wrap {{
      max-width:1180px;
      margin:0 auto;
      padding:26px 20px 64px;
    }}

    /* Hero */
    .hero {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:5px solid var(--rust);
      border-radius:8px;
      padding:26px 28px;
      margin-bottom:24px;
    }}
    .eyebrow {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      letter-spacing:0.09em;
      text-transform:uppercase;
      color:var(--rust);
      font-weight:600;
      margin:0 0 8px;
    }}
    h1 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:clamp(1.65rem,3.2vw,2.4rem);
      line-height:1.16;
      margin:0 0 12px;
      color:var(--ink);
    }}
    .hero__lede {{
      font-size:1.02rem;
      color:var(--muted);
      max-width:74ch;
      margin:0 0 20px;
    }}
    .stat-strip {{
      display:grid;
      grid-template-columns:repeat(auto-fit,minmax(170px,1fr));
      gap:12px;
    }}
    .stat-box {{
      background:var(--sand);
      border:1px solid var(--line);
      border-radius:6px;
      padding:12px 14px;
    }}
    .stat-box__val {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.55rem;
      line-height:1.1;
      color:var(--ink);
      margin-bottom:2px;
    }}
    .stat-box__lbl {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--muted);
    }}

    /* Master Pack Highlight Card (Espresso Dark Band) */
    .master-band {{
      background:var(--espresso);
      color:var(--paper);
      border:1.5px solid var(--ink);
      border-left:6px solid var(--rust);
      border-radius:8px;
      padding:26px 28px;
      margin-bottom:32px;
    }}
    .master-band__eyebrow {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      letter-spacing:0.09em;
      text-transform:uppercase;
      color:var(--crema);
      font-weight:600;
      margin:0 0 8px;
    }}
    .master-band h2 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:clamp(1.35rem,2.4vw,1.85rem);
      line-height:1.2;
      color:var(--paper);
      margin:0 0 8px;
    }}
    .master-band__sub {{
      color:var(--crema);
      font-size:0.96rem;
      max-width:72ch;
      margin:0 0 20px;
    }}
    .master-grid {{
      display:grid;
      grid-template-columns:repeat(auto-fit,minmax(260px,1fr));
      gap:14px;
    }}
    .master-tile {{
      background:rgba(251,248,242,0.06);
      border:1px solid rgba(227,185,143,0.32);
      border-radius:6px;
      padding:16px 18px;
      display:flex;
      flex-direction:column;
      justify-content:space-between;
      gap:12px;
    }}
    .master-tile__kicker {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      text-transform:uppercase;
      letter-spacing:0.08em;
      color:var(--crema);
      margin:0 0 4px;
    }}
    .master-tile h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.15rem;
      color:var(--paper);
      margin:0 0 6px;
    }}
    .master-tile p {{
      margin:0;
      font-size:0.88rem;
      color:#ece4d5;
    }}
    .master-actions {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
    }}

    /* Section Headings */
    .sec-head {{
      display:flex;
      flex-wrap:wrap;
      align-items:baseline;
      justify-content:space-between;
      gap:8px 16px;
      margin:0 0 14px;
    }}
    .sec-head h2 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.48rem;
      margin:0;
      color:var(--ink);
    }}
    .sec-head__note {{
      font-size:0.9rem;
      color:var(--muted);
      margin:0;
    }}

    /* 10-Site Grid (5 balanced rows of 2 on desktop) */
    .kit-grid {{
      display:grid;
      grid-template-columns:repeat(2,minmax(0,1fr));
      gap:16px;
    }}
    .kit-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 20px;
      display:flex;
      flex-direction:column;
      gap:12px;
    }}
    .kit-card__head {{
      display:flex;
      align-items:flex-start;
      justify-content:space-between;
      gap:10px;
    }}
    .kit-card__title-wrap {{
      display:flex;
      align-items:baseline;
      gap:9px;
      min-width:0;
    }}
    .kit-card__num {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
      font-weight:600;
      color:var(--rust);
      flex-shrink:0;
    }}
    .kit-card h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.15rem;
      line-height:1.22;
      margin:0;
      color:var(--ink);
    }}
    .count-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      padding:3px 9px;
      border-radius:999px;
      background:var(--sand);
      border:1px solid var(--line);
      color:var(--espresso);
      white-space:nowrap;
      flex-shrink:0;
    }}
    .kit-card__blurb {{
      margin:0;
      font-size:0.9rem;
      color:var(--muted);
      flex-grow:1;
    }}
    .kit-card__group {{
      padding-top:10px;
      border-top:1px solid var(--line);
    }}
    .kit-card__group--print {{
      background:var(--sand);
      border:1px solid var(--line);
      border-radius:6px;
      padding:10px 12px;
    }}
    .kit-card__group-lbl {{
      display:block;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      text-transform:uppercase;
      letter-spacing:0.08em;
      color:var(--muted);
      margin-bottom:7px;
    }}
    .btn-row {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
    }}

    /* Buttons */
    .btn {{
      display:inline-flex;
      align-items:center;
      justify-content:center;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      font-weight:500;
      padding:7px 11px;
      border-radius:5px;
      text-decoration:none;
      border:1.5px solid var(--line);
      background:var(--page);
      color:var(--ink);
      transition:background 140ms ease, border-color 140ms ease, color 140ms ease;
    }}
    .btn:hover {{
      border-color:var(--espresso);
      background:var(--sand);
    }}
    .btn--subtle {{
      background:var(--page);
      color:var(--ink);
      border-color:var(--line);
    }}
    .btn--rust {{
      background:var(--rust);
      color:var(--paper);
      border-color:var(--rust);
    }}
    .btn--rust:hover {{
      background:#7e3313;
      border-color:#7e3313;
      color:var(--paper);
    }}
    .btn--espresso {{
      background:var(--espresso);
      color:var(--paper);
      border-color:var(--espresso);
    }}
    .btn--espresso:hover {{
      background:var(--ink);
      border-color:var(--ink);
      color:var(--paper);
    }}
    .btn--crema {{
      background:var(--crema);
      color:var(--ink);
      border-color:var(--crema);
      font-weight:600;
    }}
    .btn--crema:hover {{
      background:var(--paper);
      border-color:var(--paper);
      color:var(--ink);
    }}
    .btn--ghost-light {{
      background:transparent;
      color:var(--paper);
      border-color:rgba(227,185,143,0.55);
    }}
    .btn--ghost-light:hover {{
      background:rgba(251,248,242,0.12);
      border-color:var(--paper);
      color:var(--paper);
    }}

    /* Footer */
    .site-footer {{
      background:var(--espresso);
      color:var(--crema);
      padding:18px 24px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px 16px;
    }}
    .site-footer a {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:3px;
    }}

    @media (max-width:760px) {{
      .kit-grid {{ grid-template-columns:1fr; }}
    }}
    @media (max-width:600px) {{
      .wrap {{ padding:16px 12px 48px; }}
      .hero {{ padding:18px 16px; }}
      .master-band {{ padding:18px 16px; }}
      .master-grid {{ grid-template-columns:1fr; }}
      .kit-card {{ padding:15px 14px; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · Conference &amp; Investor Kit</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html">14-Site Explorer</a>
      <a href="master-whitepaper.html">Whitepaper</a>
      <a href="master-keynote.html">Keynote Deck</a>
      <a href="conference-kit.html" class="active">Print Kit</a>
      <a href="review-gate.html">Review Gate</a>
      <a href="fleet.html">Course Hub</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="hero" aria-labelledby="kit-title">
      <p class="eyebrow">Sense-to-Silicon Print &amp; Briefing Room · {len(sites_meta)} Live Sites · {len(sites_meta) * 2 + 1} Print PDFs</p>
      <h1 id="kit-title">Conference &amp; Investor Print Pack — All {len(sites_meta)} Whitepapers &amp; {len(sites_meta)} Keynote Decks</h1>
      <p class="hero__lede">Every whitepaper and keynote deck across all fourteen Sense-to-Silicon research sites is formatted for instant reading in your browser or clean printing for board meetings, conferences, and technical diligence. Each print file is built directly from the same plain-English source pages, with no paywalls and no missing slides.</p>
      <div class="stat-strip">
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{len(sites_meta)}</div>
          <div class="stat-box__lbl">Live Research Sites</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{len(sites_meta) * 2 + 1}</div>
          <div class="stat-box__lbl">Downloadable Print PDFs</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{total_chapters}</div>
          <div class="stat-box__lbl">First-Principles Chapters</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val">1-Click</div>
          <div class="stat-box__lbl">Web &amp; Print Access</div>
        </div>
      </div>
    </section>

    <section class="master-band" aria-labelledby="master-pack-title">
      <p class="master-band__eyebrow">Start Here · Flagship Executive Pack</p>
      <h2 id="master-pack-title">Master Briefing Pack — Read Online or Download Print Editions</h2>
      <p class="master-band__sub">Open the unified master whitepaper, the 20-slide executive keynote, or the full interactive chapter index across all fourteen sites in one click.</p>
      <div class="master-grid">
        <article class="master-tile">
          <div>
            <p class="master-tile__kicker">Flagship Reading Document</p>
            <h3>Master Whitepaper</h3>
            <p>Full plain-English synthesis across chips, robotics, living biology, human cognition, and 40 scientific AI startups.</p>
          </div>
          <div class="master-actions">
            <a class="btn btn--crema" href="master-whitepaper.html">Live Master Whitepaper</a>
            <a class="btn btn--rust" href="downloads/frontier-signal-atlas-master-whitepaper.pdf" download>Download Print Copy</a>
          </div>
        </article>

        <article class="master-tile">
          <div>
            <p class="master-tile__kicker">20-Slide Executive Briefing</p>
            <h3>Master Keynote Deck</h3>
            <p>Board-ready visual walkthrough of the six physical walls, verified system proofs, and open engineering gaps.</p>
          </div>
          <div class="master-actions">
            <a class="btn btn--crema" href="master-keynote.html">Live Master Keynote</a>
            <a class="btn btn--rust" href="downloads/frontier-signal-atlas-master-keynote.pdf" download>Download Print Copy</a>
          </div>
        </article>

        <article class="master-tile">
          <div>
            <p class="master-tile__kicker">Cross-Site Search &amp; Filter</p>
            <h3>{total_chapters}-Chapter Interactive Explorer</h3>
            <p>Search and filter every single chapter across all fourteen research sites by topic, root physical wall, or keyword.</p>
          </div>
          <div class="master-actions">
            <a class="btn btn--ghost-light" href="constellation.html">Open {total_chapters}-Chapter Explorer</a>
          </div>
        </article>
      </div>
    </section>

    <section aria-labelledby="all-sites-title">
      <div class="sec-head">
        <h2 id="all-sites-title">All {len(sites_meta)} Live Sites &amp; {len(sites_meta) * 2 + 1} Downloadable Print PDFs</h2>
        <p class="sec-head__note">Every site below links directly to its live web pages and its print-ready whitepaper and keynote deck.</p>
      </div>
      <div class="kit-grid">
{chr(10).join(cards_html)}
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <span>Quiet Source Tracking · Built from {len(sites_meta)} canonical plain-English markdown files · Sense-to-Silicon Research Atlas</span>
    <span>review_status: "draft_awaiting_meaning_review" · claims_allowed: false</span>
  </footer>
</body>
</html>
"""


def main() -> None:
    sites_meta = []
    for s in SITES:
        sites_meta.append({**s, "chapters": count_chapters(s["repo"])})
    html_out = build_html(sites_meta)
    OUT_PATH.write_text(html_out, encoding="utf-8")
    total_ch = sum(s["chapters"] for s in sites_meta)
    print(f"Built {OUT_PATH} ({len(html_out):,} bytes)")
    print(f"Sites: {len(sites_meta)} | Total chapters: {total_ch}")


if __name__ == "__main__":
    main()
