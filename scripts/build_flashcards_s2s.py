"""Build the Sense-to-Silicon 153-Card First-Principles Flashcard Trainer & Anki CSV.

Parses content/first-principles-canonical.md across all 14 live repositories
under C:\\Users\\mehta\\.gemini\\antigravity\\scratch\\ (reusing the exact 6
plain-English root walls from build_wall_map_s2s.py) and generates:
  - frontier-signal-atlas/site/downloads/constellation-113-flashcards.csv (compat alias)
  - frontier-signal-atlas/site/downloads/constellation-123-flashcards.csv (compat alias)
  - frontier-signal-atlas/site/downloads/constellation-133-flashcards.csv (compat alias)
  - frontier-signal-atlas/site/downloads/constellation-143-flashcards.csv (compat alias)
  - frontier-signal-atlas/site/downloads/constellation-153-flashcards.csv
  - frontier-signal-atlas/site/flashcards.html
"""
from __future__ import annotations

import csv
import html
import json
import sys
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_wall_map_s2s import (  # noqa: E402
    ROOT,
    ROOT_WALLS,
    SITES,
    WALL_DESCRIPTIONS,
    parse_canonical_md,
)

SITE_DIR = ROOT / "frontier-signal-atlas" / "site"
HTML_OUT = SITE_DIR / "flashcards.html"
CSV_OUT_COMPAT_113 = SITE_DIR / "downloads" / "constellation-113-flashcards.csv"
CSV_OUT_COMPAT_123 = SITE_DIR / "downloads" / "constellation-123-flashcards.csv"
CSV_OUT_COMPAT_133 = SITE_DIR / "downloads" / "constellation-133-flashcards.csv"
CSV_OUT_COMPAT_143 = SITE_DIR / "downloads" / "constellation-143-flashcards.csv"
CSV_OUT = SITE_DIR / "downloads" / "constellation-153-flashcards.csv"


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def collect_cards() -> tuple[list[dict], list[dict]]:
    sites_meta: list[dict] = []
    cards: list[dict] = []

    for site in SITES:
        repo = site["repo"]
        md_path = ROOT / repo / "content" / "first-principles-canonical.md"
        if not md_path.exists():
            raise FileNotFoundError(f"Missing canonical markdown: {md_path}")
        sections = parse_canonical_md(md_path)
        sites_meta.append({**site, "count": len(sections)})

        lab_file = "labs.html" if repo == "frontier-signal-atlas" else "playground.html"
        for sec in sections:
            chapter_url = f"{site['live_base']}{site['wp']}#sec-{sec['num']}"
            lab_url = f"{site['live_base']}{lab_file}"
            front = sec["why_q"] or sec["head"]
            cards.append(
                {
                    "id": f"{repo}::{sec['num']}",
                    "repo": repo,
                    "domain": site["label"],
                    "num": sec["num"],
                    "head": sec["head"],
                    "sub": sec["sub"],
                    "wall": sec["wall"],
                    "front": front,
                    "what_happens": sec["what_happens"],
                    "why_breaks": sec["why_breaks"],
                    "how_disprove": sec["how_disprove"],
                    "takeaway": sec["takeaway"] or sec["what_happens"],
                    "chapter_url": chapter_url,
                    "lab_url": lab_url,
                }
            )
    return sites_meta, cards


def write_anki_csv(cards: list[dict], out_path: Path) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["Front", "Back", "Domain", "Root_Wall", "Chapter_URL"])
        for c in cards:
            back_parts = [
                f"What happens: {c['what_happens']}",
                f"Why it breaks: {c['why_breaks']}",
                f"How to prove it wrong: {c['how_disprove']}",
                f"Takeaway: {c['takeaway']}",
            ]
            writer.writerow(
                [
                    c["front"],
                    "\n".join(back_parts),
                    c["domain"],
                    c["wall"],
                    c["chapter_url"],
                ]
            )
    return len(cards)


def build_html(sites_meta: list[dict], cards: list[dict]) -> str:
    total = len(cards)
    wall_counts = Counter(c["wall"] for c in cards)

    domain_options = "\n".join(
        f'          <option value="{esc(s["repo"])}">{esc(s["label"])} ({s["count"]})</option>'
        for s in sites_meta
    )
    wall_options = "\n".join(
        f'          <option value="{esc(w)}">{esc(w)} ({wall_counts[w]})</option>'
        for w in ROOT_WALLS
    )

    first = cards[0]
    cards_json = json.dumps(cards, ensure_ascii=False).replace("</", "<\\/")
    wall_desc_json = json.dumps(WALL_DESCRIPTIONS, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{total}-Card First-Principles Flashcard Trainer · Sense-to-Silicon Research Atlas</title>
  <link rel="icon" type="image/svg+xml" href="favicon.svg">
  <link rel="manifest" href="manifest.webmanifest">
  <link rel="stylesheet" href="s2s/kit/s2s-tokens.css">
  <script defer src="s2s/kit/s2s-jump.js"></script>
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
      --crema-tint:rgba(227,185,143,0.28);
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
      align-items:center;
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
      max-width:1080px;
      margin:0 auto;
      padding:24px 20px 64px;
    }}

    /* Hero + Mastery Strip */
    .hero {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:5px solid var(--rust);
      border-radius:10px;
      padding:22px 26px;
      margin-bottom:18px;
    }}
    .hero__top {{
      display:flex;
      flex-wrap:wrap;
      align-items:flex-start;
      justify-content:space-between;
      gap:14px 20px;
      margin-bottom:16px;
    }}
    .eyebrow {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.73rem;
      letter-spacing:0.09em;
      text-transform:uppercase;
      color:var(--rust);
      font-weight:600;
      margin:0 0 6px;
    }}
    h1 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:clamp(1.55rem,3vw,2.2rem);
      line-height:1.15;
      margin:0 0 8px;
      color:var(--ink);
    }}
    .hero__lede {{
      font-size:0.98rem;
      color:var(--muted);
      max-width:66ch;
      margin:0;
    }}
    .hero__actions {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
      align-items:center;
    }}

    /* Buttons */
    .btn {{
      display:inline-flex;
      align-items:center;
      justify-content:center;
      gap:6px;
      min-height:40px;
      padding:8px 14px;
      border-radius:7px;
      border:1.5px solid var(--line);
      background:var(--paper);
      color:var(--ink);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      font-weight:500;
      text-decoration:none;
      cursor:pointer;
      transition:background 140ms ease, border-color 140ms ease, color 140ms ease;
      white-space:nowrap;
    }}
    .btn:hover {{
      border-color:var(--rust);
      background:var(--sand);
      color:var(--rust);
    }}
    .btn:focus-visible {{
      outline:2px solid var(--rust);
      outline-offset:2px;
    }}
    .btn--espresso {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--paper);
    }}
    .btn--espresso:hover {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
    }}
    .btn--crema {{
      background:var(--crema);
      border-color:var(--espresso);
      color:var(--ink);
      font-weight:600;
    }}
    .btn--crema:hover {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--crema);
    }}
    .btn--rust {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
      font-weight:600;
    }}
    .btn--rust:hover {{
      background:#7e3212;
      border-color:#7e3212;
      color:var(--paper);
    }}
    .btn--sand {{
      background:var(--sand);
      border-color:var(--line);
      color:var(--espresso);
    }}
    .btn--sand:hover {{
      border-color:var(--rust);
      color:var(--rust);
    }}
    .btn[aria-pressed="true"] {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--crema);
    }}

    /* Mastery progress box */
    .mastery-bar-wrap {{
      background:var(--page);
      border:1px solid var(--line);
      border-radius:8px;
      padding:12px 16px;
    }}
    .mastery-meta {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px 16px;
      margin-bottom:8px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
    }}
    .mastery-meta strong {{
      color:var(--ink);
      font-weight:600;
    }}
    .mastery-pills {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
    }}
    .mini-stat {{
      background:var(--paper);
      border:1px solid var(--line);
      border-radius:999px;
      padding:2px 10px;
      font-size:0.73rem;
      color:var(--muted);
    }}
    .mini-stat--rust {{
      border-color:var(--rust);
      color:var(--rust);
      background:var(--rust-tint);
    }}
    .mini-stat--espresso {{
      border-color:var(--espresso);
      color:var(--paper);
      background:var(--espresso);
    }}
    .progress-track {{
      width:100%;
      height:12px;
      background:var(--sand);
      border:1px solid var(--line);
      border-radius:999px;
      overflow:hidden;
    }}
    .progress-fill {{
      height:100%;
      width:0%;
      background:linear-gradient(90deg, var(--espresso) 0%, var(--rust) 100%);
      border-radius:999px;
      transition:width 220ms ease;
    }}

    /* Filter bar */
    .controls-panel {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:10px;
      padding:14px 18px;
      margin-bottom:18px;
      display:grid;
      grid-template-columns:repeat(auto-fit, minmax(200px, 1fr));
      gap:12px 14px;
      align-items:end;
    }}
    .field-group {{
      display:flex;
      flex-direction:column;
      gap:5px;
      min-width:0;
    }}
    .field-label {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      text-transform:uppercase;
      letter-spacing:0.07em;
      color:var(--muted);
      font-weight:500;
    }}
    .select-input {{
      width:100%;
      min-height:40px;
      padding:7px 10px;
      border-radius:7px;
      border:1.5px solid var(--line);
      background:var(--page);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      font-size:0.9rem;
      cursor:pointer;
    }}
    .select-input:focus {{
      outline:none;
      border-color:var(--rust);
    }}
    .queue-toggle {{
      display:flex;
      gap:6px;
    }}
    .queue-toggle .btn {{
      flex:1 1 0;
      padding:8px 10px;
    }}
    .shuffle-wrap {{
      display:flex;
      gap:8px;
      align-items:center;
    }}
    .shuffle-wrap .btn {{
      width:100%;
    }}

    /* Stage header */
    .stage-bar {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px 14px;
      margin-bottom:10px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.77rem;
      color:var(--muted);
    }}
    .stage-bar__left {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:10px;
    }}
    .card-counter {{
      color:var(--ink);
      font-weight:600;
    }}
    .rating-pill {{
      padding:3px 10px;
      border-radius:999px;
      font-size:0.72rem;
      border:1px solid var(--line);
      background:var(--sand);
      color:var(--espresso);
    }}
    .rating-pill--mastered {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--crema);
    }}
    .rating-pill--review {{
      background:var(--rust-tint);
      border-color:var(--rust);
      color:var(--rust);
      font-weight:600;
    }}
    .kbd-hint {{
      color:var(--muted);
    }}
    .kbd-hint kbd {{
      font-family:inherit;
      font-size:0.71rem;
      padding:1px 6px;
      border-radius:4px;
      background:var(--paper);
      border:1px solid var(--line);
      color:var(--espresso);
    }}

    /* Flashcard Surface */
    .flashcard {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:12px;
      box-shadow:0 8px 24px rgba(58,46,38,0.08);
      min-height:360px;
      cursor:pointer;
      transition:border-color 160ms ease, box-shadow 160ms ease, transform 140ms ease;
      position:relative;
      overflow:hidden;
    }}
    .flashcard:hover {{
      border-color:var(--rust);
      box-shadow:0 10px 28px rgba(58,46,38,0.12);
    }}
    .flashcard:focus-visible {{
      outline:3px solid var(--rust);
      outline-offset:3px;
    }}
    .flashcard.is-flipped {{
      border-color:var(--espresso);
    }}

    .card-face {{
      padding:26px 28px 24px;
      animation:cardFade 180ms ease;
    }}
    .card-face[hidden] {{
      display:none !important;
    }}
    @keyframes cardFade {{
      from {{ opacity:0.35; transform:translateY(4px); }}
      to {{ opacity:1; transform:none; }}
    }}

    .face-top {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px 12px;
      margin-bottom:20px;
      padding-bottom:14px;
      border-bottom:1px solid var(--line);
    }}
    .badge-row {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:8px;
    }}
    .domain-badge {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      font-weight:600;
      padding:4px 10px;
      border-radius:5px;
      background:var(--espresso);
      color:var(--paper);
    }}
    .chapter-badge {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      padding:4px 9px;
      border-radius:5px;
      background:var(--sand);
      border:1px solid var(--line);
      color:var(--espresso);
    }}
    .wall-badge {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      font-weight:500;
      padding:4px 10px;
      border-radius:999px;
      background:var(--rust-tint);
      border:1px solid var(--rust);
      color:var(--rust);
    }}
    .side-tag {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      letter-spacing:0.08em;
      text-transform:uppercase;
      color:var(--muted);
    }}

    /* Front body */
    .front-body {{
      padding:22px 6px 26px;
      max-width:70ch;
    }}
    .front-kicker {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      text-transform:uppercase;
      letter-spacing:0.09em;
      color:var(--rust);
      margin:0 0 10px;
    }}
    .front-question {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:clamp(1.45rem,2.8vw,2.05rem);
      line-height:1.26;
      color:var(--ink);
      margin:0 0 14px;
    }}
    .front-topic {{
      font-size:0.95rem;
      color:var(--muted);
      margin:0;
    }}
    .front-foot {{
      margin-top:26px;
      padding-top:14px;
      border-top:1px dashed var(--line);
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      color:var(--muted);
    }}

    /* Back body */
    .back-question {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.15rem;
      font-weight:400;
      color:var(--espresso);
      margin:0 0 16px;
      line-height:1.32;
    }}
    .back-grid {{
      display:grid;
      grid-template-columns:repeat(2, minmax(0, 1fr));
      gap:12px;
      margin-bottom:18px;
    }}
    .answer-box {{
      background:var(--page);
      border:1px solid var(--line);
      border-radius:8px;
      padding:13px 15px;
    }}
    .answer-box--break {{
      background:var(--rust-tint);
      border-color:rgba(155,64,25,0.38);
    }}
    .answer-box--takeaway {{
      background:var(--sand);
      border-left:4px solid var(--espresso);
    }}
    .answer-box__lbl {{
      display:block;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      letter-spacing:0.08em;
      text-transform:uppercase;
      color:var(--espresso);
      font-weight:600;
      margin-bottom:6px;
    }}
    .answer-box--break .answer-box__lbl {{
      color:var(--rust);
    }}
    .answer-box p {{
      margin:0;
      font-size:0.94rem;
      color:var(--ink);
      line-height:1.5;
    }}
    .back-links {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 14px;
      padding-top:14px;
      border-top:1px solid var(--line);
    }}
    .back-links__group {{
      display:flex;
      flex-wrap:wrap;
      gap:10px;
    }}
    .deep-link {{
      display:inline-flex;
      align-items:center;
      gap:5px;
      padding:7px 12px;
      border-radius:6px;
      border:1px solid var(--line);
      background:var(--page);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      font-weight:500;
      color:var(--rust);
      text-decoration:none;
    }}
    .deep-link:hover {{
      border-color:var(--rust);
      background:var(--sand);
    }}
    .deep-link--espresso {{
      color:var(--espresso);
    }}
    .wall-note {{
      font-size:0.82rem;
      color:var(--muted);
      margin:0;
    }}

    /* Action Bar below card */
    .action-bar {{
      margin-top:16px;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 12px;
    }}
    .nav-group, .rate-group {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
      align-items:center;
    }}

    /* Empty state */
    .empty-state {{
      background:var(--paper);
      border:1.5px dashed var(--line);
      border-radius:12px;
      padding:42px 24px;
      text-align:center;
    }}
    .empty-state[hidden] {{
      display:none !important;
    }}
    .empty-state h2 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.4rem;
      margin:0 0 8px;
      color:var(--ink);
    }}
    .empty-state p {{
      color:var(--muted);
      max-width:48ch;
      margin:0 auto 18px;
    }}

    /* Footer */
    .site-footer {{
      background:var(--espresso);
      color:var(--crema);
      padding:18px 24px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px 16px;
    }}

    @media (max-width:740px) {{
      .back-grid {{ grid-template-columns:1fr; }}
      .action-bar {{ flex-direction:column; align-items:stretch; }}
      .nav-group, .rate-group {{ justify-content:space-between; }}
      .nav-group .btn, .rate-group .btn {{ flex:1 1 auto; }}
    }}
    @media (max-width:560px) {{
      .wrap {{ padding:14px 12px 48px; }}
      .hero {{ padding:16px 14px; }}
      .controls-panel {{ padding:12px 12px; grid-template-columns:1fr; }}
      .card-face {{ padding:18px 16px 16px; }}
      .front-body {{ padding:10px 0 14px; }}
      .kbd-hint {{ display:none; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · Research Atlas</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html">14-Site Explorer</a>
      <a href="wall-map.html">Wall Map</a>
      <a href="compare.html">Compare</a>
      <a href="flashcards.html" class="active">Flashcards</a>
      <a href="glossary.html">Glossary</a>
      <a href="master-whitepaper.html">Whitepaper</a>
      <a href="conference-kit.html">Print Kit</a>
      <a href="status.html">Status</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="hero">
      <div class="hero__top">
        <div>
          <p class="eyebrow">Active Recall Trainer · All {len(sites_meta)} Fields · 6 Shared Root Walls</p>
          <h1>{total}-Card First-Principles Flashcard Trainer</h1>
          <p class="hero__lede">Test your grasp of every chapter across all fourteen guides. Read the why-question on the front, flip to check what happens, why it breaks, and how to prove it wrong, then mark each card as Got It or Needs Review.</p>
        </div>
        <div class="hero__actions">
          <a class="btn btn--crema" href="downloads/constellation-153-flashcards.csv" download="constellation-153-flashcards.csv">Download Anki CSV ({total} Cards)</a>
          <button type="button" id="resetProgressBtn" class="btn btn--sand">Reset Progress</button>
        </div>
      </div>

      <div class="mastery-bar-wrap" aria-label="Study mastery progress">
        <div class="mastery-meta">
          <span id="masteryLabel" class="s2s-num"><strong>0 / {total} cards mastered</strong> (0%)</span>
          <div class="mastery-pills s2s-num">
            <span id="masteredCountPill" class="mini-stat mini-stat--espresso">Got It: 0</span>
            <span id="reviewCountPill" class="mini-stat mini-stat--rust">Needs Review: 0</span>
            <span id="unseenCountPill" class="mini-stat">Unrated: {total}</span>
          </div>
        </div>
        <div class="progress-track" role="progressbar" aria-label="Cards mastered" aria-valuemin="0" aria-valuemax="{total}" aria-valuenow="0" id="masteryBarTrack">
          <div class="progress-fill" id="masteryBarFill"></div>
        </div>
      </div>
    </section>

    <section class="controls-panel" aria-label="Deck filters">
      <div class="field-group">
        <label class="field-label" for="domainFilter">Field (Domain)</label>
        <select id="domainFilter" class="select-input">
          <option value="all">All {len(sites_meta)} Fields ({total})</option>
{domain_options}
        </select>
      </div>

      <div class="field-group">
        <label class="field-label" for="wallFilter">Root Wall</label>
        <select id="wallFilter" class="select-input">
          <option value="all">All 6 Walls ({total})</option>
{wall_options}
        </select>
      </div>

      <div class="field-group">
        <span class="field-label">Study Queue</span>
        <div class="queue-toggle" role="group" aria-label="Study queue">
          <button type="button" id="queueAllBtn" class="btn" aria-pressed="true">All Cards</button>
          <button type="button" id="queueReviewBtn" class="btn" aria-pressed="false">Needs Review Only</button>
        </div>
      </div>

      <div class="field-group">
        <span class="field-label">Order</span>
        <div class="shuffle-wrap">
          <button type="button" id="shuffleBtn" class="btn btn--espresso">Shuffle Deck</button>
        </div>
      </div>
    </section>

    <section aria-label="Flashcard study stage">
      <div class="stage-bar">
        <div class="stage-bar__left">
          <span id="cardCounter" class="card-counter s2s-num">Card 1 of {total}</span>
          <span id="cardRatingBadge" class="rating-pill">Unrated</span>
        </div>
        <span class="kbd-hint"><kbd>Space</kbd> Flip &middot; <kbd>&larr;</kbd> <kbd>&rarr;</kbd> Prev / Next</span>
      </div>

      <div id="emptyState" class="empty-state" hidden>
        <h2>No cards match this queue right now</h2>
        <p id="emptyStateText">You have zero cards marked Needs Review under the current filter. Switch back to All Cards or clear a filter to keep studying.</p>
        <button type="button" id="showAllCardsBtn" class="btn btn--espresso">Show All Cards</button>
      </div>

      <article id="flashcardEl" class="flashcard" tabindex="0" role="region" aria-label="Active flashcard — click or press Space to flip">
        <!-- FRONT FACE -->
        <div id="cardFront" class="card-face card-face--front">
          <div class="face-top">
            <div class="badge-row">
              <span id="frontDomain" class="domain-badge">{esc(first['domain'])}</span>
              <span id="frontChapter" class="chapter-badge s2s-num">Ch. {esc(first['num'])}</span>
              <span id="frontWall" class="wall-badge">{esc(first['wall'])}</span>
            </div>
            <span class="side-tag">Front &middot; Question</span>
          </div>

          <div class="front-body">
            <p class="front-kicker">Why-Question</p>
            <h2 id="frontQuestion" class="front-question">{esc(first['front'])}</h2>
            <p id="frontTopic" class="front-topic">Chapter topic: {esc(first['head'])}</p>
          </div>

          <div class="front-foot">
            <span>Click anywhere on this card or press Space to reveal the full breakdown.</span>
            <span class="s2s-num" id="frontCardId">{esc(first['num'])}</span>
          </div>
        </div>

        <!-- BACK FACE -->
        <div id="cardBack" class="card-face card-face--back" hidden>
          <div class="face-top">
            <div class="badge-row">
              <span id="backDomain" class="domain-badge">{esc(first['domain'])}</span>
              <span id="backChapter" class="chapter-badge s2s-num">Ch. {esc(first['num'])}</span>
              <span id="backWall" class="wall-badge">{esc(first['wall'])}</span>
            </div>
            <span class="side-tag">Back &middot; Answer</span>
          </div>

          <h2 id="backQuestion" class="back-question">{esc(first['front'])}</h2>

          <div class="back-grid">
            <div class="answer-box">
              <span class="answer-box__lbl">What happens</span>
              <p id="backWhatHappens">{esc(first['what_happens'])}</p>
            </div>
            <div class="answer-box answer-box--break">
              <span class="answer-box__lbl">Why it breaks</span>
              <p id="backWhyBreaks">{esc(first['why_breaks'])}</p>
            </div>
            <div class="answer-box">
              <span class="answer-box__lbl">How to prove it wrong</span>
              <p id="backHowDisprove">{esc(first['how_disprove'])}</p>
            </div>
            <div class="answer-box answer-box--takeaway">
              <span class="answer-box__lbl">Takeaway</span>
              <p id="backTakeaway">{esc(first['takeaway'])}</p>
            </div>
          </div>

          <div class="back-links">
            <div class="back-links__group">
              <a id="readChapterLink" class="deep-link" href="{esc(first['chapter_url'])}" target="_blank" rel="noopener">Read Chapter &rarr;</a>
              <a id="openLabLink" class="deep-link deep-link--espresso" href="{esc(first['lab_url'])}" target="_blank" rel="noopener">Open Lab &rarr;</a>
            </div>
            <p id="backWallNote" class="wall-note">{esc(WALL_DESCRIPTIONS[first['wall']])}</p>
          </div>
        </div>
      </article>

      <div class="action-bar" id="actionBar">
        <div class="nav-group">
          <button type="button" id="prevBtn" class="btn">&larr; Previous</button>
          <button type="button" id="flipBtn" class="btn btn--sand">Flip Card (Space)</button>
          <button type="button" id="nextBtn" class="btn">Next &rarr;</button>
        </div>
        <div class="rate-group">
          <button type="button" id="needsReviewBtn" class="btn btn--rust">Needs Review</button>
          <button type="button" id="gotItBtn" class="btn btn--crema">Got It</button>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <span>Source: {len(sites_meta)} canonical first-principles markdown files · Sense-to-Silicon Research Atlas</span>
    <span>review_status: "draft_awaiting_meaning_review" · claims_allowed: false</span>
  </footer>

  <script>
  (function () {{
    "use strict";

    var ALL_CARDS = {cards_json};
    var WALL_DESC = {wall_desc_json};
    var STORAGE_KEY = "s2s_flashcards_progress_v1";

    var ratings = {{}};
    try {{
      var saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {{
        var parsed = JSON.parse(saved);
        if (parsed && typeof parsed === "object") ratings = parsed;
      }}
    }} catch (e) {{
      ratings = {{}};
    }}

    var state = {{
      domain: "all",
      wall: "all",
      queue: "all", // "all" | "review"
      deck: ALL_CARDS.slice(),
      index: 0,
      flipped: false
    }};

    var el = {{
      domainFilter: document.getElementById("domainFilter"),
      wallFilter: document.getElementById("wallFilter"),
      queueAllBtn: document.getElementById("queueAllBtn"),
      queueReviewBtn: document.getElementById("queueReviewBtn"),
      shuffleBtn: document.getElementById("shuffleBtn"),
      resetProgressBtn: document.getElementById("resetProgressBtn"),
      masteryLabel: document.getElementById("masteryLabel"),
      masteredCountPill: document.getElementById("masteredCountPill"),
      reviewCountPill: document.getElementById("reviewCountPill"),
      unseenCountPill: document.getElementById("unseenCountPill"),
      masteryBarTrack: document.getElementById("masteryBarTrack"),
      masteryBarFill: document.getElementById("masteryBarFill"),
      cardCounter: document.getElementById("cardCounter"),
      cardRatingBadge: document.getElementById("cardRatingBadge"),
      emptyState: document.getElementById("emptyState"),
      emptyStateText: document.getElementById("emptyStateText"),
      showAllCardsBtn: document.getElementById("showAllCardsBtn"),
      flashcardEl: document.getElementById("flashcardEl"),
      actionBar: document.getElementById("actionBar"),
      cardFront: document.getElementById("cardFront"),
      cardBack: document.getElementById("cardBack"),
      frontDomain: document.getElementById("frontDomain"),
      frontChapter: document.getElementById("frontChapter"),
      frontWall: document.getElementById("frontWall"),
      frontQuestion: document.getElementById("frontQuestion"),
      frontTopic: document.getElementById("frontTopic"),
      frontCardId: document.getElementById("frontCardId"),
      backDomain: document.getElementById("backDomain"),
      backChapter: document.getElementById("backChapter"),
      backWall: document.getElementById("backWall"),
      backQuestion: document.getElementById("backQuestion"),
      backWhatHappens: document.getElementById("backWhatHappens"),
      backWhyBreaks: document.getElementById("backWhyBreaks"),
      backHowDisprove: document.getElementById("backHowDisprove"),
      backTakeaway: document.getElementById("backTakeaway"),
      readChapterLink: document.getElementById("readChapterLink"),
      openLabLink: document.getElementById("openLabLink"),
      backWallNote: document.getElementById("backWallNote"),
      prevBtn: document.getElementById("prevBtn"),
      flipBtn: document.getElementById("flipBtn"),
      nextBtn: document.getElementById("nextBtn"),
      needsReviewBtn: document.getElementById("needsReviewBtn"),
      gotItBtn: document.getElementById("gotItBtn")
    }};

    function saveRatings() {{
      try {{
        localStorage.setItem(STORAGE_KEY, JSON.stringify(ratings));
      }} catch (e) {{}}
    }}

    function updateProgress() {{
      var total = ALL_CARDS.length;
      var mastered = 0;
      var review = 0;
      for (var i = 0; i < total; i++) {{
        var r = ratings[ALL_CARDS[i].id];
        if (r === "got_it") mastered++;
        else if (r === "review") review++;
      }}
      var unrated = total - mastered - review;
      var pct = total > 0 ? Math.round((mastered / total) * 100) : 0;

      el.masteryLabel.innerHTML = "<strong>" + mastered + " / " + total + " cards mastered</strong> (" + pct + "%)";
      el.masteredCountPill.textContent = "Got It: " + mastered;
      el.reviewCountPill.textContent = "Needs Review: " + review;
      el.unseenCountPill.textContent = "Unrated: " + unrated;
      el.masteryBarTrack.setAttribute("aria-valuenow", String(mastered));
      el.masteryBarFill.style.width = pct + "%";
    }}

    function rebuildDeck(keepCardId) {{
      var filtered = ALL_CARDS.filter(function (c) {{
        if (state.domain !== "all" && c.repo !== state.domain) return false;
        if (state.wall !== "all" && c.wall !== state.wall) return false;
        if (state.queue === "review" && ratings[c.id] !== "review") return false;
        return true;
      }});
      state.deck = filtered;
      if (keepCardId) {{
        var found = -1;
        for (var i = 0; i < filtered.length; i++) {{
          if (filtered[i].id === keepCardId) {{ found = i; break; }}
        }}
        state.index = found >= 0 ? found : Math.min(state.index, Math.max(0, filtered.length - 1));
      }} else {{
        state.index = 0;
      }}
      state.flipped = false;
      renderCard();
    }}

    function renderCard() {{
      updateProgress();

      el.queueAllBtn.setAttribute("aria-pressed", state.queue === "all" ? "true" : "false");
      el.queueReviewBtn.setAttribute("aria-pressed", state.queue === "review" ? "true" : "false");

      if (state.deck.length === 0) {{
        el.cardCounter.textContent = "0 cards in view";
        el.cardRatingBadge.textContent = "Empty";
        el.cardRatingBadge.className = "rating-pill";
        el.flashcardEl.hidden = true;
        el.actionBar.hidden = true;
        el.emptyState.hidden = false;
        if (state.queue === "review") {{
          el.emptyStateText.textContent = "No cards are currently marked Needs Review under this filter. Mark a card Needs Review while studying, or switch back to All Cards.";
        }} else {{
          el.emptyStateText.textContent = "No cards match this exact Field + Root Wall combination. Reset one of the filters to keep studying.";
        }}
        return;
      }}

      el.emptyState.hidden = true;
      el.flashcardEl.hidden = false;
      el.actionBar.hidden = false;

      if (state.index >= state.deck.length) state.index = 0;
      if (state.index < 0) state.index = state.deck.length - 1;

      var c = state.deck[state.index];
      el.cardCounter.textContent = "Card " + (state.index + 1) + " of " + state.deck.length;

      var r = ratings[c.id];
      if (r === "got_it") {{
        el.cardRatingBadge.textContent = "Got It";
        el.cardRatingBadge.className = "rating-pill rating-pill--mastered";
      }} else if (r === "review") {{
        el.cardRatingBadge.textContent = "Needs Review";
        el.cardRatingBadge.className = "rating-pill rating-pill--review";
      }} else {{
        el.cardRatingBadge.textContent = "Unrated";
        el.cardRatingBadge.className = "rating-pill";
      }}

      el.frontDomain.textContent = c.domain;
      el.frontChapter.textContent = "Ch. " + c.num;
      el.frontWall.textContent = c.wall;
      el.frontQuestion.textContent = c.front;
      el.frontTopic.textContent = "Chapter topic: " + c.head;
      el.frontCardId.textContent = c.domain + " · #" + c.num;

      el.backDomain.textContent = c.domain;
      el.backChapter.textContent = "Ch. " + c.num;
      el.backWall.textContent = c.wall;
      el.backQuestion.textContent = c.front;
      el.backWhatHappens.textContent = c.what_happens;
      el.backWhyBreaks.textContent = c.why_breaks;
      el.backHowDisprove.textContent = c.how_disprove;
      el.backTakeaway.textContent = c.takeaway;
      el.readChapterLink.href = c.chapter_url;
      el.openLabLink.href = c.lab_url;
      el.backWallNote.textContent = WALL_DESC[c.wall] || "";

      el.cardFront.hidden = state.flipped;
      el.cardBack.hidden = !state.flipped;
      el.flashcardEl.classList.toggle("is-flipped", state.flipped);
    }}

    function toggleFlip() {{
      if (state.deck.length === 0) return;
      state.flipped = !state.flipped;
      el.cardFront.hidden = state.flipped;
      el.cardBack.hidden = !state.flipped;
      el.flashcardEl.classList.toggle("is-flipped", state.flipped);
    }}

    function moveCard(delta) {{
      if (state.deck.length === 0) return;
      state.index = (state.index + delta + state.deck.length) % state.deck.length;
      state.flipped = false;
      renderCard();
    }}

    function rateCurrent(status) {{
      if (state.deck.length === 0) return;
      var c = state.deck[state.index];
      ratings[c.id] = status;
      saveRatings();

      if (state.queue === "review" && status === "got_it") {{
        rebuildDeck();
        return;
      }}
      if (state.deck.length > 1) {{
        state.index = (state.index + 1) % state.deck.length;
        state.flipped = false;
      }}
      renderCard();
    }}

    function shuffleDeck() {{
      for (var i = state.deck.length - 1; i > 0; i--) {{
        var j = Math.floor(Math.random() * (i + 1));
        var tmp = state.deck[i];
        state.deck[i] = state.deck[j];
        state.deck[j] = tmp;
      }}
      state.index = 0;
      state.flipped = false;
      renderCard();
    }}

    el.domainFilter.addEventListener("change", function () {{
      state.domain = el.domainFilter.value;
      rebuildDeck();
    }});
    el.wallFilter.addEventListener("change", function () {{
      state.wall = el.wallFilter.value;
      rebuildDeck();
    }});
    el.queueAllBtn.addEventListener("click", function () {{
      state.queue = "all";
      rebuildDeck();
    }});
    el.queueReviewBtn.addEventListener("click", function () {{
      state.queue = "review";
      rebuildDeck();
    }});
    el.showAllCardsBtn.addEventListener("click", function () {{
      state.queue = "all";
      state.domain = "all";
      state.wall = "all";
      el.domainFilter.value = "all";
      el.wallFilter.value = "all";
      rebuildDeck();
    }});
    el.shuffleBtn.addEventListener("click", shuffleDeck);

    el.resetProgressBtn.addEventListener("click", function () {{
      ratings = {{}};
      saveRatings();
      if (state.queue === "review") {{
        state.queue = "all";
      }}
      rebuildDeck();
    }});

    el.flashcardEl.addEventListener("click", function (e) {{
      if (e.target.closest && e.target.closest("a, button")) return;
      toggleFlip();
    }});
    el.flipBtn.addEventListener("click", toggleFlip);
    el.prevBtn.addEventListener("click", function () {{ moveCard(-1); }});
    el.nextBtn.addEventListener("click", function () {{ moveCard(1); }});
    el.needsReviewBtn.addEventListener("click", function () {{ rateCurrent("review"); }});
    el.gotItBtn.addEventListener("click", function () {{ rateCurrent("got_it"); }});

    document.addEventListener("keydown", function (e) {{
      var modal = document.getElementById("s2s-jump-modal");
      if (modal && modal.getAttribute("data-open") === "true") return;

      var tag = (document.activeElement && document.activeElement.tagName) ? document.activeElement.tagName.toLowerCase() : "";
      if (tag === "input" || tag === "textarea" || tag === "select") return;

      if (e.code === "Space" || e.key === " ") {{
        if (tag === "button" || tag === "a") return;
        e.preventDefault();
        toggleFlip();
      }} else if (e.key === "ArrowRight") {{
        e.preventDefault();
        moveCard(1);
      }} else if (e.key === "ArrowLeft") {{
        e.preventDefault();
        moveCard(-1);
      }}
    }});

    renderCard();
  }})();
  </script>
</body>
</html>
"""


def main() -> None:
    sites_meta, cards = collect_cards()
    csv_rows = write_anki_csv(cards, CSV_OUT)
    write_anki_csv(cards, CSV_OUT_COMPAT_143)
    write_anki_csv(cards, CSV_OUT_COMPAT_133)
    write_anki_csv(cards, CSV_OUT_COMPAT_123)
    write_anki_csv(cards, CSV_OUT_COMPAT_113)
    html_out = build_html(sites_meta, cards)
    HTML_OUT.write_text(html_out, encoding="utf-8")
    print(f"Wrote {CSV_OUT}, {CSV_OUT_COMPAT_143}, {CSV_OUT_COMPAT_133}, {CSV_OUT_COMPAT_123}, and {CSV_OUT_COMPAT_113} ({csv_rows} card rows + 1 header row)")
    print(f"Wrote {HTML_OUT} ({len(html_out):,} bytes, {len(cards)} cards across {len(sites_meta)} fields)")


if __name__ == "__main__":
    main()
