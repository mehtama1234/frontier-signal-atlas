"""Build the Sense-to-Silicon Interactive Side-by-Side Domain Comparator.

Parses content/first-principles-canonical.md across all 14 live repositories
under C:\\Users\\mehta\\.gemini\\antigravity\\scratch\\ using the exact 6 plain-English
root walls from build_wall_map_s2s.py and generates a pure static, zero-backend
comparator at:
    frontier-signal-atlas/site/compare.html
"""
from __future__ import annotations

import html
import json
import sys
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_wall_map_s2s import (
    ROOT,
    ROOT_WALLS,
    SITES,
    WALL_DESCRIPTIONS,
    parse_canonical_md,
)

OUT_PATH = ROOT / "frontier-signal-atlas" / "site" / "compare.html"
HUB_BASE = "https://mehtama1234.github.io/frontier-signal-atlas/"

PRESETS = [
    {
        "id": "chips-vs-agents",
        "label": "Chips vs. Agents",
        "a": "mit-65940-efficient-ai-concepts-research",
        "b": "agentic-engineering-and-harness-verification-concepts-research",
    },
    {
        "id": "rl-vs-biology",
        "label": "RL vs. Biology",
        "a": "rl-first-principles",
        "b": "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research",
    },
    {
        "id": "world-vs-startups",
        "label": "World Models vs. 40 Startups",
        "a": "upenn-cis6280-world-models-concepts-research",
        "b": "ai-for-rd-40-startups",
    },
    {
        "id": "systems-vs-cognition",
        "label": "Systems vs. Human Cognition",
        "a": "ai-for-systems-unified-concepts-research",
        "b": "oxford-aics-ai-cognition-society-concepts-research",
    },
    {
        "id": "robotics-vs-world-models",
        "label": "Robotics vs. World Models",
        "a": "robotics-manipulation-and-sim2real-concepts-research",
        "b": "upenn-cis6280-world-models-concepts-research",
    },
    {
        "id": "chips-vs-grid-power",
        "label": "Chips vs. Grid Power",
        "a": "mit-65940-efficient-ai-concepts-research",
        "b": "ai-energy-cooling-and-grid-physics-concepts-research",
    },
    {
        "id": "photonics-vs-grid-power",
        "label": "Photonics vs. Grid Power",
        "a": "silicon-photonics-chiplets-and-ai-interconnects-concepts-research",
        "b": "ai-energy-cooling-and-grid-physics-concepts-research",
    },
    {
        "id": "quantum-vs-chips",
        "label": "Quantum vs. Chips",
        "a": "quantum-error-correction-and-fault-tolerant-computing-concepts-research",
        "b": "mit-65940-efficient-ai-concepts-research",
    },
]

DEFAULT_A = "rl-first-principles"
DEFAULT_B = "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research"


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def build_site_links(site: dict) -> dict[str, str]:
    """Return 1-click links for Overview, Whitepaper, Interactive Lab, Mastery Check, Audio Brief, Cheat Sheet."""
    repo = site["repo"]
    base = site["live_base"]
    site_dir = ROOT / repo / "site"

    if repo == "frontier-signal-atlas":
        return {
            "overview": "index.html",
            "whitepaper": "master-whitepaper.html",
            "lab": "labs.html",
            "quiz": "paths.html",
            "briefing": "conference-kit.html",
            "cheatsheet": "handout.html",
        }

    has_handout = (site_dir / "handout.html").exists()
    return {
        "overview": f"{base}index.html",
        "whitepaper": f"{base}{site['wp']}",
        "lab": f"{base}playground.html",
        "quiz": f"{base}quiz.html",
        "briefing": f"{base}briefing.html",
        "cheatsheet": f"{base}handout.html" if has_handout else f"{HUB_BASE}handout.html",
    }


def collect_data() -> dict:
    """Parse all 14 repositories' canonical markdown files and build comparator payload."""
    fields: list[dict] = []
    total_chapters = 0

    for site in SITES:
        repo = site["repo"]
        md_path = ROOT / repo / "content" / "first-principles-canonical.md"
        if not md_path.exists():
            raise FileNotFoundError(f"Missing canonical markdown: {md_path}")
        sections = parse_canonical_md(md_path)
        total_chapters += len(sections)

        wall_counts = Counter(s["wall"] for s in sections)
        links = build_site_links(site)

        chapters_clean = []
        for s in sections:
            wp_url = (
                f"{site['wp']}#sec-{s['num']}"
                if repo == "frontier-signal-atlas"
                else f"{site['live_base']}{site['wp']}#sec-{s['num']}"
            )
            chapters_clean.append(
                {
                    "num": s["num"],
                    "head": s["head"],
                    "sub": s["sub"],
                    "why_q": s["why_q"],
                    "why_breaks": s["why_breaks"],
                    "takeaway": s["takeaway"] or s["what_happens"],
                    "wall": s["wall"],
                    "wp_url": wp_url,
                }
            )

        fields.append(
            {
                "repo": repo,
                "label": site["label"],
                "blurb": site["blurb"],
                "count": len(sections),
                "walls": {w: wall_counts[w] for w in ROOT_WALLS if wall_counts[w] > 0},
                "links": links,
                "chapters": chapters_clean,
            }
        )

    return {
        "totalFields": len(fields),
        "totalChapters": total_chapters,
        "rootWalls": ROOT_WALLS,
        "wallDescriptions": WALL_DESCRIPTIONS,
        "presets": PRESETS,
        "defaultA": DEFAULT_A,
        "defaultB": DEFAULT_B,
        "fields": fields,
    }


def build_html(payload: dict) -> str:
    fields = payload["fields"]
    options_a = "\n".join(
        f'              <option value="{esc(f["repo"])}"{" selected" if f["repo"] == DEFAULT_A else ""}>'
        f'{esc(f["label"])} ({f["count"]} ch.)</option>'
        for f in fields
    )
    options_b = "\n".join(
        f'              <option value="{esc(f["repo"])}"{" selected" if f["repo"] == DEFAULT_B else ""}>'
        f'{esc(f["label"])} ({f["count"]} ch.)</option>'
        for f in fields
    )
    preset_btns = "\n".join(
        f'          <button type="button" class="preset-btn" data-preset-a="{esc(p["a"])}" '
        f'data-preset-b="{esc(p["b"])}" aria-pressed="{"true" if p["a"] == DEFAULT_A and p["b"] == DEFAULT_B else "false"}">'
        f'{esc(p["label"])}</button>'
        for p in PRESETS
    )

    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Side-by-Side Domain Comparator · Sense-to-Silicon Research Atlas</title>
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
      max-width:1220px;
      margin:0 auto;
      padding:24px 20px 64px;
    }}

    /* Hero */
    .hero {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:5px solid var(--rust);
      border-radius:8px;
      padding:24px 28px;
      margin-bottom:20px;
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
      font-size:clamp(1.62rem,3.1vw,2.35rem);
      line-height:1.16;
      margin:0 0 10px;
      color:var(--ink);
    }}
    .hero__lede {{
      font-size:1rem;
      color:var(--muted);
      max-width:78ch;
      margin:0;
    }}

    /* Selector & Preset Control Bar */
    .controls-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 20px;
      margin-bottom:20px;
    }}
    .selector-row {{
      display:grid;
      grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);
      gap:12px 16px;
      align-items:end;
      margin-bottom:14px;
    }}
    .select-group {{
      display:flex;
      flex-direction:column;
      gap:5px;
      min-width:0;
    }}
    .select-group label {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      text-transform:uppercase;
      letter-spacing:0.07em;
      color:var(--rust);
      font-weight:600;
    }}
    .field-select {{
      width:100%;
      min-height:44px;
      padding:9px 12px;
      border-radius:6px;
      border:1.5px solid var(--line);
      background:var(--page);
      color:var(--ink);
      font-family:'Fraunces',Georgia,serif;
      font-size:1rem;
      cursor:pointer;
      transition:border-color 140ms ease, background 140ms ease;
    }}
    .field-select:hover,
    .field-select:focus {{
      border-color:var(--rust);
      background:var(--paper);
      outline:none;
    }}
    .swap-btn {{
      min-height:44px;
      padding:8px 16px;
      border-radius:6px;
      border:1.5px solid var(--espresso);
      background:var(--espresso);
      color:var(--paper);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      font-weight:500;
      cursor:pointer;
      white-space:nowrap;
      transition:background 140ms ease, border-color 140ms ease;
    }}
    .swap-btn:hover,
    .swap-btn:focus-visible {{
      background:var(--rust);
      border-color:var(--rust);
      outline:none;
    }}

    .preset-bar {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:8px;
      padding-top:12px;
      border-top:1px solid var(--line);
    }}
    .preset-bar__label {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--muted);
      margin-right:4px;
    }}
    .preset-btn {{
      padding:6px 12px;
      border-radius:999px;
      border:1px solid var(--line);
      background:var(--sand);
      color:var(--espresso);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      cursor:pointer;
      transition:background 140ms ease, color 140ms ease, border-color 140ms ease;
    }}
    .preset-btn:hover {{
      border-color:var(--rust);
      color:var(--rust);
      background:var(--paper);
    }}
    .preset-btn[aria-pressed="true"] {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
      font-weight:500;
    }}

    /* Shared Root-Wall Overlap Band (Dark Espresso Card) */
    .overlap-band {{
      background:var(--espresso);
      color:var(--paper);
      border:1.5px solid var(--espresso);
      border-left:5px solid var(--rust);
      border-radius:8px;
      padding:20px 22px;
      margin-bottom:22px;
    }}
    .overlap-head {{
      display:flex;
      flex-wrap:wrap;
      align-items:baseline;
      justify-content:space-between;
      gap:8px 16px;
      margin-bottom:14px;
    }}
    .overlap-head h2 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.35rem;
      margin:0;
      color:var(--paper);
    }}
    .overlap-summary {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      color:var(--crema);
    }}
    .overlap-grid {{
      display:grid;
      grid-template-columns:1.4fr 1fr 1fr;
      gap:14px;
    }}
    .overlap-col {{
      background:rgba(251,248,242,0.06);
      border:1px solid rgba(227,185,143,0.28);
      border-radius:6px;
      padding:13px 14px;
    }}
    .overlap-col--shared {{
      background:rgba(155,64,25,0.20);
      border-color:rgba(227,185,143,0.52);
    }}
    .overlap-col__title {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      text-transform:uppercase;
      letter-spacing:0.07em;
      color:var(--crema);
      margin:0 0 10px;
      font-weight:600;
    }}
    .wall-pill-list {{
      display:flex;
      flex-wrap:wrap;
      gap:7px;
    }}
    .wall-filter-btn {{
      display:inline-flex;
      align-items:center;
      gap:6px;
      padding:5px 10px;
      border-radius:5px;
      border:1px solid rgba(227,185,143,0.45);
      background:rgba(33,26,22,0.45);
      color:var(--paper);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.73rem;
      cursor:pointer;
      text-align:left;
      transition:background 130ms ease, border-color 130ms ease;
    }}
    .wall-filter-btn:hover {{
      border-color:var(--crema);
      background:rgba(155,64,25,0.55);
    }}
    .wall-filter-btn[aria-pressed="true"] {{
      background:var(--rust);
      border-color:var(--crema);
      color:var(--paper);
    }}
    .wall-filter-btn__counts {{
      color:var(--crema);
      font-size:0.69rem;
    }}
    .wall-empty {{
      font-size:0.84rem;
      color:var(--crema);
      opacity:0.8;
      margin:0;
    }}
    .overlap-filter-note {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px;
      margin-top:12px;
      padding-top:10px;
      border-top:1px solid rgba(227,185,143,0.24);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.73rem;
      color:var(--crema);
    }}
    .clear-wall-btn {{
      padding:4px 10px;
      border-radius:4px;
      border:1px solid var(--crema);
      background:transparent;
      color:var(--paper);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      cursor:pointer;
    }}
    .clear-wall-btn:hover {{
      background:var(--rust);
      border-color:var(--rust);
    }}
    .clear-wall-btn[hidden] {{
      display:none;
    }}

    /* Side-by-Side 2-Column Comparison Grid */
    .compare-grid {{
      display:grid;
      grid-template-columns:repeat(2,minmax(0,1fr));
      gap:20px;
      align-items:start;
    }}
    .field-col {{
      display:flex;
      flex-direction:column;
      gap:14px;
      min-width:0;
    }}
    .field-banner {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:4px solid var(--espresso);
      border-radius:8px;
      padding:18px 18px 16px;
    }}
    .field-banner--a {{
      border-top-color:var(--rust);
    }}
    .field-banner__top {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:6px 10px;
      margin-bottom:6px;
    }}
    .slot-badge {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      text-transform:uppercase;
      letter-spacing:0.08em;
      padding:2px 8px;
      border-radius:4px;
      background:var(--espresso);
      color:var(--crema);
    }}
    .field-banner--a .slot-badge {{
      background:var(--rust);
      color:var(--paper);
    }}
    .field-stats {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.73rem;
      color:var(--muted);
    }}
    .field-banner h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.35rem;
      line-height:1.2;
      margin:0 0 6px;
      color:var(--ink);
    }}
    .field-banner__blurb {{
      margin:0 0 12px;
      font-size:0.9rem;
      color:var(--muted);
    }}
    .link-strip {{
      display:flex;
      flex-wrap:wrap;
      gap:6px;
    }}
    .site-btn {{
      display:inline-flex;
      align-items:center;
      padding:5px 10px;
      border-radius:5px;
      border:1px solid var(--line);
      background:var(--sand);
      color:var(--espresso);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      text-decoration:none;
      transition:border-color 130ms ease, background 130ms ease, color 130ms ease;
    }}
    .site-btn:hover {{
      border-color:var(--rust);
      background:var(--paper);
      color:var(--rust);
    }}
    .site-btn--primary {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--paper);
    }}
    .site-btn--primary:hover {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
    }}

    /* Chapter cards */
    .chapter-list {{
      display:flex;
      flex-direction:column;
      gap:12px;
    }}
    .ch-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:15px 16px;
      display:flex;
      flex-direction:column;
      gap:9px;
    }}
    .ch-card--shared {{
      border-left:4px solid var(--rust);
    }}
    .ch-meta {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:6px;
    }}
    .ch-num {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.73rem;
      color:var(--muted);
      font-weight:500;
    }}
    .wall-tag {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.7rem;
      padding:2px 9px;
      border-radius:999px;
      background:var(--sand);
      color:var(--espresso);
      border:1px solid var(--line);
    }}
    .wall-tag--shared {{
      background:var(--rust-tint);
      color:var(--rust);
      border-color:rgba(155,64,25,0.32);
      font-weight:500;
    }}
    .ch-head {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.08rem;
      line-height:1.26;
      margin:0;
      color:var(--ink);
    }}
    .why-q {{
      background:var(--sand);
      border-left:3px solid var(--espresso);
      border-radius:4px;
      padding:7px 10px;
      font-size:0.86rem;
      margin:0;
    }}
    .why-q strong {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.68rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--espresso);
      display:block;
      margin-bottom:2px;
    }}
    .ch-box {{
      background:var(--page);
      border:1px solid var(--line);
      border-radius:6px;
      padding:8px 10px;
      font-size:0.85rem;
    }}
    .ch-box strong {{
      display:block;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.68rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--espresso);
      margin-bottom:3px;
    }}
    .ch-box--break strong {{
      color:var(--rust);
    }}
    .ch-box p {{
      margin:0;
    }}
    .ch-foot {{
      display:flex;
      justify-content:space-between;
      align-items:center;
      gap:8px;
      padding-top:6px;
      border-top:1px solid var(--line);
    }}
    .deep-link {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.73rem;
      color:var(--rust);
      text-decoration:none;
      font-weight:500;
    }}
    .deep-link:hover {{
      text-decoration:underline;
      text-underline-offset:3px;
    }}
    .empty-col-note {{
      background:var(--sand);
      border:1px dashed var(--line);
      border-radius:8px;
      padding:16px;
      font-size:0.88rem;
      color:var(--muted);
      text-align:center;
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
    .site-footer a {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:3px;
    }}

    @media (max-width:920px) {{
      .overlap-grid {{ grid-template-columns:1fr; }}
      .compare-grid {{ grid-template-columns:1fr; }}
    }}
    @media (max-width:680px) {{
      .wrap {{ padding:16px 12px 48px; }}
      .hero {{ padding:18px 16px; }}
      .controls-card {{ padding:14px 12px; }}
      .selector-row {{ grid-template-columns:1fr; }}
      .swap-btn {{ width:100%; }}
      .overlap-band {{ padding:16px 14px; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · Domain Comparator</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html">14-Site Explorer</a>
      <a href="paths.html">Tracks</a>
      <a href="wall-map.html">Wall Map</a>
      <a href="compare.html" class="active">Compare</a>
      <a href="glossary.html">Glossary</a>
      <a href="handout.html">Handout</a>
      <a href="conference-kit.html">Print Kit</a>
      <a href="review-gate.html">Review Gate</a>
      <a href="status.html">Status</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="hero">
      <p class="eyebrow">Side-by-Side Domain Comparator · {payload["totalFields"]} Fields · 6 Shared Root Walls</p>
      <h1>Compare Any Two Fields Side by Side</h1>
      <p class="hero__lede">Pick any two of the {payload["totalFields"]} Sense-to-Silicon research guides below to see which of the 6 plain-English root walls both fields hit, where their limits differ, and how their core chapters line up mechanism by mechanism.</p>
    </section>

    <section class="controls-card" aria-label="Field comparison controls">
      <div class="selector-row">
        <div class="select-group">
          <label for="selectFieldA">Field A</label>
          <select id="selectFieldA" class="field-select" aria-label="Select Field A">
{options_a}
          </select>
        </div>
        <button type="button" id="swapFieldsBtn" class="swap-btn" aria-label="Swap Field A and Field B">&#8646; Swap Fields</button>
        <div class="select-group">
          <label for="selectFieldB">Field B</label>
          <select id="selectFieldB" class="field-select" aria-label="Select Field B">
{options_b}
          </select>
        </div>
      </div>

      <div class="preset-bar" role="group" aria-label="Quick preset comparisons">
        <span class="preset-bar__label">Quick Presets:</span>
{preset_btns}
      </div>
    </section>

    <section class="overlap-band" aria-labelledby="overlap-heading">
      <div class="overlap-head">
        <h2 id="overlap-heading">Shared Root-Wall Overlap</h2>
        <span id="overlapSummary" class="overlap-summary s2s-num" aria-live="polite"></span>
      </div>
      <div class="overlap-grid">
        <div class="overlap-col overlap-col--shared">
          <p class="overlap-col__title">Shared Walls (Both Fields Hit)</p>
          <div id="sharedWallsList" class="wall-pill-list"></div>
        </div>
        <div class="overlap-col">
          <p id="uniqueATitle" class="overlap-col__title">Only in Field A</p>
          <div id="uniqueAWallsList" class="wall-pill-list"></div>
        </div>
        <div class="overlap-col">
          <p id="uniqueBTitle" class="overlap-col__title">Only in Field B</p>
          <div id="uniqueBWallsList" class="wall-pill-list"></div>
        </div>
      </div>
      <div class="overlap-filter-note">
        <span id="wallFilterStatus">Click any root wall above to filter both columns to chapters hitting that wall.</span>
        <button type="button" id="clearWallFilterBtn" class="clear-wall-btn" hidden>Show All Chapters</button>
      </div>
    </section>

    <section class="compare-grid" aria-label="Side-by-side chapter and mechanism comparison">
      <div id="colFieldA" class="field-col" aria-live="polite"></div>
      <div id="colFieldB" class="field-col" aria-live="polite"></div>
    </section>
  </main>

  <footer class="site-footer">
    <span>Quiet Source Tracking · {payload["totalFields"]} canonical first-principles markdown files ({payload["totalChapters"]} chapters) · <a href="wall-map.html">Wall Map</a> · <a href="status.html">Status</a></span>
    <span>review_status: "draft_awaiting_meaning_review" · claims_allowed: false</span>
  </footer>

  <script>
  (function () {{
    "use strict";
    var DATA = {data_json};
    var byRepo = {{}};
    DATA.fields.forEach(function (f) {{ byRepo[f.repo] = f; }});

    var selectA = document.getElementById("selectFieldA");
    var selectB = document.getElementById("selectFieldB");
    var swapBtn = document.getElementById("swapFieldsBtn");
    var presetBtns = Array.prototype.slice.call(document.querySelectorAll(".preset-btn"));

    var overlapSummary = document.getElementById("overlapSummary");
    var sharedList = document.getElementById("sharedWallsList");
    var uniqueATitle = document.getElementById("uniqueATitle");
    var uniqueAList = document.getElementById("uniqueAWallsList");
    var uniqueBTitle = document.getElementById("uniqueBTitle");
    var uniqueBList = document.getElementById("uniqueBWallsList");
    var wallFilterStatus = document.getElementById("wallFilterStatus");
    var clearWallBtn = document.getElementById("clearWallFilterBtn");

    var colA = document.getElementById("colFieldA");
    var colB = document.getElementById("colFieldB");

    var activeWall = null;

    function escHtml(str) {{
      return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    function makeWallBtn(wallName, countText) {{
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "wall-filter-btn";
      btn.setAttribute("data-wall", wallName);
      btn.setAttribute("aria-pressed", activeWall === wallName ? "true" : "false");
      btn.title = DATA.wallDescriptions[wallName] || wallName;
      btn.innerHTML =
        '<span>' + escHtml(wallName) + '</span>' +
        '<span class="wall-filter-btn__counts s2s-num">' + escHtml(countText) + '</span>';
      btn.addEventListener("click", function () {{
        activeWall = (activeWall === wallName) ? null : wallName;
        render();
      }});
      return btn;
    }}

    function renderColumn(container, field, slotLabel, isSlotA, sharedSet) {{
      var wallCount = Object.keys(field.walls).length;
      var filtered = activeWall
        ? field.chapters.filter(function (c) {{ return c.wall === activeWall; }})
        : field.chapters;

      var isExternal = field.repo !== "frontier-signal-atlas";
      var targetAttr = isExternal ? ' target="_blank" rel="noopener"' : "";

      var linksHtml = [
        '<a class="site-btn site-btn--primary" href="' + escHtml(field.links.overview) + '"' + targetAttr + '>Overview</a>',
        '<a class="site-btn" href="' + escHtml(field.links.whitepaper) + '"' + targetAttr + '>Whitepaper</a>',
        '<a class="site-btn" href="' + escHtml(field.links.lab) + '"' + targetAttr + '>Interactive Lab</a>',
        '<a class="site-btn" href="' + escHtml(field.links.quiz) + '"' + targetAttr + '>Mastery Check</a>',
        '<a class="site-btn" href="' + escHtml(field.links.briefing) + '"' + targetAttr + '>Audio Brief</a>',
        '<a class="site-btn" href="' + escHtml(field.links.cheatsheet) + '" target="_blank" rel="noopener">Cheat Sheet</a>'
      ].join("");

      var cardsHtml = "";
      if (filtered.length === 0) {{
        cardsHtml = '<div class="empty-col-note">No chapters in ' + escHtml(field.label) + ' hit <strong>' + escHtml(activeWall) + '</strong>. Click "Show All Chapters" above to reset.</div>';
      }} else {{
        cardsHtml = filtered.map(function (ch) {{
          var isShared = !!sharedSet[ch.wall];
          var cardCls = isShared ? "ch-card ch-card--shared" : "ch-card";
          var tagCls = isShared ? "wall-tag wall-tag--shared" : "wall-tag";
          var whyQHtml = ch.why_q
            ? '<p class="why-q"><strong>Why-Question</strong>' + escHtml(ch.why_q) + '</p>'
            : "";
          return (
            '<article class="' + cardCls + '">' +
              '<div class="ch-meta">' +
                '<span class="ch-num s2s-num">Ch. ' + escHtml(ch.num) + '</span>' +
                '<span class="' + tagCls + '">' + escHtml(ch.wall) + (isShared ? ' · Shared' : '') + '</span>' +
              '</div>' +
              '<h4 class="ch-head">' + escHtml(ch.head) + '</h4>' +
              whyQHtml +
              '<div class="ch-box ch-box--break">' +
                '<strong>Why it breaks</strong>' +
                '<p>' + escHtml(ch.why_breaks) + '</p>' +
              '</div>' +
              '<div class="ch-box">' +
                '<strong>Takeaway</strong>' +
                '<p>' + escHtml(ch.takeaway) + '</p>' +
              '</div>' +
              '<div class="ch-foot">' +
                '<a class="deep-link" href="' + escHtml(ch.wp_url) + '"' + targetAttr + '>Read Whitepaper Ch. ' + escHtml(ch.num) + ' &rarr;</a>' +
              '</div>' +
            '</article>'
          );
        }}).join("");
      }}

      var shownText = activeWall
        ? (filtered.length + " of " + field.count + " ch. shown")
        : (field.count + " chapters · " + wallCount + " walls");

      container.innerHTML =
        '<div class="field-banner ' + (isSlotA ? "field-banner--a" : "field-banner--b") + '">' +
          '<div class="field-banner__top">' +
            '<span class="slot-badge">' + escHtml(slotLabel) + '</span>' +
            '<span class="field-stats s2s-num">' + escHtml(shownText) + '</span>' +
          '</div>' +
          '<h3>' + escHtml(field.label) + '</h3>' +
          '<p class="field-banner__blurb">' + escHtml(field.blurb) + '</p>' +
          '<div class="link-strip">' + linksHtml + '</div>' +
        '</div>' +
        '<div class="chapter-list">' + cardsHtml + '</div>';
    }}

    function syncPresetButtons(repoA, repoB) {{
      presetBtns.forEach(function (btn) {{
        var pa = btn.getAttribute("data-preset-a");
        var pb = btn.getAttribute("data-preset-b");
        var match = (pa === repoA && pb === repoB);
        btn.setAttribute("aria-pressed", match ? "true" : "false");
      }});
    }}

    function render() {{
      var fieldA = byRepo[selectA.value] || DATA.fields[0];
      var fieldB = byRepo[selectB.value] || DATA.fields[1];

      var shared = [];
      var onlyA = [];
      var onlyB = [];
      var sharedSet = {{}};

      DATA.rootWalls.forEach(function (w) {{
        var cA = fieldA.walls[w] || 0;
        var cB = fieldB.walls[w] || 0;
        if (cA > 0 && cB > 0) {{
          shared.push({{ wall: w, a: cA, b: cB }});
          sharedSet[w] = true;
        }} else if (cA > 0) {{
          onlyA.push({{ wall: w, a: cA }});
        }} else if (cB > 0) {{
          onlyB.push({{ wall: w, b: cB }});
        }}
      }});

      overlapSummary.textContent =
        shared.length + " shared wall" + (shared.length === 1 ? "" : "s") +
        " · " + onlyA.length + " only in A · " + onlyB.length + " only in B";

      uniqueATitle.textContent = "Only in " + fieldA.label;
      uniqueBTitle.textContent = "Only in " + fieldB.label;

      sharedList.innerHTML = "";
      if (shared.length === 0) {{
        sharedList.innerHTML = '<p class="wall-empty">No shared root walls between these two fields.</p>';
      }} else {{
        shared.forEach(function (item) {{
          sharedList.appendChild(makeWallBtn(item.wall, "A:" + item.a + " / B:" + item.b));
        }});
      }}

      uniqueAList.innerHTML = "";
      if (onlyA.length === 0) {{
        uniqueAList.innerHTML = '<p class="wall-empty">None — all of Field A&apos;s walls are shared with Field B.</p>';
      }} else {{
        onlyA.forEach(function (item) {{
          uniqueAList.appendChild(makeWallBtn(item.wall, item.a + " ch."));
        }});
      }}

      uniqueBList.innerHTML = "";
      if (onlyB.length === 0) {{
        uniqueBList.innerHTML = '<p class="wall-empty">None — all of Field B&apos;s walls are shared with Field A.</p>';
      }} else {{
        onlyB.forEach(function (item) {{
          uniqueBList.appendChild(makeWallBtn(item.wall, item.b + " ch."));
        }});
      }}

      if (activeWall) {{
        wallFilterStatus.textContent = "Filtering both columns to root wall: " + activeWall + " — " + (DATA.wallDescriptions[activeWall] || "");
        clearWallBtn.hidden = false;
      }} else {{
        wallFilterStatus.textContent = "Click any root wall above to filter both columns to chapters hitting that wall.";
        clearWallBtn.hidden = true;
      }}

      syncPresetButtons(fieldA.repo, fieldB.repo);
      renderColumn(colA, fieldA, "Field A", true, sharedSet);
      renderColumn(colB, fieldB, "Field B", false, sharedSet);
    }}

    selectA.addEventListener("change", function () {{
      activeWall = null;
      render();
    }});
    selectB.addEventListener("change", function () {{
      activeWall = null;
      render();
    }});
    swapBtn.addEventListener("click", function () {{
      var tmp = selectA.value;
      selectA.value = selectB.value;
      selectB.value = tmp;
      render();
    }});
    presetBtns.forEach(function (btn) {{
      btn.addEventListener("click", function () {{
        selectA.value = btn.getAttribute("data-preset-a");
        selectB.value = btn.getAttribute("data-preset-b");
        activeWall = null;
        render();
      }});
    }});
    clearWallBtn.addEventListener("click", function () {{
      activeWall = null;
      render();
    }});

    render();
  }})();
  </script>
  <script src="s2s/kit/s2s-jump.js" defer></script>
</body>
</html>
"""


def main() -> None:
    payload = collect_data()
    html_out = build_html(payload)
    OUT_PATH.write_text(html_out, encoding="utf-8")
    print(f"Built {OUT_PATH} ({len(html_out):,} bytes)")
    print(f"Total fields: {payload['totalFields']} | Total chapters: {payload['totalChapters']}")


if __name__ == "__main__":
    main()
