#!/usr/bin/env python3
"""Pull directly from `content/canonical/10-platform-architecture-and-field-keynote.md` to build:
  1. Two bespoke Sense-to-Silicon 2.5D architectural drawing-sheet SVGs:
     - `site/assets/diagrams/diag_s2s_platform_blueprint.svg` (DWG PL-01: 4 Reusable Modular Building Blocks)
     - `site/assets/diagrams/diag_s2s_field_horizon.svg`      (DWG PL-02: 2026-2031 Field Trends & Value Shift)
  2. `site/platform-architecture-keynote.html`    (8-slide premium conference keynote deck)
  3. `site/platform-architecture-whitepaper.html` (companion long-form Sense-to-Silicon whitepaper)
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DIAG = SITE / "assets" / "diagrams"
SRC = ROOT / "content" / "canonical" / "10-platform-architecture-and-field-keynote.md"

PAPER = "#f4ede1"
SHEET = "#fbf8f2"
SAND = "#ece4d5"
RULE = "#dccfba"
INK = "#211a16"
ESPRESSO = "#3a2e26"
MUTED = "#54493f"
RUST = "#9b4019"
RUST_TINT = "#f3e2d8"
BAR_BASE = "#8c7d6e"


def svg_platform_blueprint() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 430" width="100%" height="auto" role="img" aria-label="Sense-to-Silicon 2.5D Modular Platform System Blueprint">
  <defs>
    <pattern id="hatch_pl01" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="8" stroke="{RULE}" stroke-width="1.4"/>
    </pattern>
  </defs>
  <rect x="0" y="0" width="920" height="430" fill="{PAPER}"/>
  <rect x="14" y="14" width="892" height="402" rx="4" fill="{SHEET}" stroke="{RULE}" stroke-width="1.2"/>

  <text x="34" y="42" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="500" fill="{MUTED}" letter-spacing="0.1em">DWG PL-01 · SENSE-TO-SILICON MODULAR PLATFORM BLUEPRINT</text>
  <text x="34" y="70" font-family="'Fraunces',Georgia,serif" font-size="22" font-weight="500" fill="{INK}">Four Reusable Building Blocks Replace One Brittle All-in-One App</text>
  <line x1="34" y1="84" x2="886" y2="84" stroke="{RULE}" stroke-width="1"/>

  <!-- L0: Brittle Monolith Ghost (45° Hatched) -->
  <polygon points="235,260 385,325 235,390 85,325" fill="url(#hatch_pl01)" stroke="#b8ab96" stroke-width="1.2"/>
  <polygon points="85,325 235,390 235,404 85,339" fill="{SAND}" stroke="#b8ab96" stroke-width="1"/>
  <polygon points="385,325 235,390 235,404 385,339" fill="#e2d7c5" stroke="#b8ab96" stroke-width="1"/>

  <!-- L1: Block 4 Short-Lookahead Control & Failure Log -->
  <polygon points="235,208 373,268 235,328 97,268" fill="{SHEET}" stroke="{ESPRESSO}" stroke-width="1.3"/>
  <polygon points="97,268 235,328 235,342 97,282" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1.1"/>
  <polygon points="373,268 235,328 235,342 373,282" fill="{RULE}" stroke="{ESPRESSO}" stroke-width="1.1"/>

  <!-- L2: SOLE FOCAL RUST LAYER: Block 3 Locked Tool Room & Contract Bus -->
  <polygon points="235,148 361,204 235,260 109,204" fill="{RUST_TINT}" stroke="{RUST}" stroke-width="2"/>
  <polygon points="109,204 235,260 235,276 109,220" fill="#e6c7b5" stroke="{RUST}" stroke-width="1.3"/>
  <polygon points="361,204 235,260 235,276 361,220" fill="#d5a68c" stroke="{RUST}" stroke-width="1.3"/>

  <!-- L3: Block 1 & 2 Evidence + Memory-First Speed Core (Deep Espresso) -->
  <polygon points="235,104 320,140 235,176 150,140" fill="{ESPRESSO}" stroke="{INK}" stroke-width="1.3"/>
  <polygon points="150,140 235,176 235,192 150,156" fill="{INK}" stroke="{INK}" stroke-width="1.1"/>
  <polygon points="320,140 235,176 235,192 320,156" fill="#4f4036" stroke="{INK}" stroke-width="1.1"/>
  <text x="235" y="144" text-anchor="middle" font-family="'JetBrains Mono',monospace" font-size="9.5" font-weight="500" fill="{PAPER}">MODULAR CORE</text>

  <!-- Right-Side Leader Callouts -->
  <line x1="320" y1="140" x2="444" y2="140" stroke="{INK}" stroke-width="1.1"/>
  <circle cx="320" cy="140" r="3" fill="{INK}"/>
  <text x="456" y="135" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="500" fill="{INK}">Block 1 &amp; 2 · Evidence Gate + 4-Bit Speed Planner</text>
  <text x="456" y="152" font-family="'Inter Tight',system-ui,sans-serif" font-size="12" fill="{MUTED}">Pins sources, holds human review, and cuts wire wait 3.8x.</text>

  <line x1="361" y1="204" x2="444" y2="204" stroke="{RUST}" stroke-width="1.4"/>
  <circle cx="361" cy="204" r="3.2" fill="{RUST}"/>
  <text x="456" y="199" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="500" fill="{RUST}">Block 3 · Locked Tool Room &amp; Safe-Retry Book</text>
  <text x="456" y="216" font-family="'Inter Tight',system-ui,sans-serif" font-size="12" fill="{INK}">Enforces dollar caps, narrow badges, and once-only commits.</text>

  <line x1="373" y1="268" x2="444" y2="268" stroke="{ESPRESSO}" stroke-width="1.1"/>
  <circle cx="373" cy="268" r="3" fill="{ESPRESSO}"/>
  <text x="456" y="263" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="500" fill="{INK}">Block 4 · Short-Lookahead Control &amp; Failure Log</text>
  <text x="456" y="280" font-family="'Inter Tight',system-ui,sans-serif" font-size="12" fill="{MUTED}">Caps robot force 8x lower and lifts real lab hits 4x.</text>

  <line x1="385" y1="325" x2="444" y2="325" stroke="#8a7c6c" stroke-width="1.1" stroke-dasharray="3,3"/>
  <circle cx="385" cy="325" r="2.8" fill="#8a7c6c"/>
  <text x="456" y="320" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="500" fill="{MUTED}">Replaced · Unguarded All-in-One Chat App</text>
  <text x="456" y="337" font-family="'Inter Tight',system-ui,sans-serif" font-size="12" fill="{MUTED}">Stalls on wires, gets tricked by outside text, leaks bugs.</text>

  <rect x="34" y="356" width="320" height="44" rx="3" fill="{SHEET}" stroke="{ESPRESSO}" stroke-width="1.1"/>
  <text x="46" y="374" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="500" fill="{INK}">FIG. PL-01 · REUSABLE FOUR-BLOCK STACK</text>
  <text x="46" y="390" font-family="'JetBrains Mono',monospace" font-size="9.2" fill="{MUTED}">SCALE: 2.5D · SWAP ANY BASE MODEL IN HOURS</text>

  <rect x="456" y="352" width="430" height="52" rx="4" fill="{SAND}" stroke="{RULE}" stroke-width="1"/>
  <text x="470" y="368" font-family="'JetBrains Mono',monospace" font-size="9.5" font-weight="500" fill="{MUTED}">UNAUTHORIZED ACTIONS &amp; DOUBLE WRITES UNDER STRESS</text>
  <text x="470" y="384" font-family="'Inter Tight',system-ui,sans-serif" font-size="10.5" fill="{MUTED}">Unguarded app</text>
  <rect x="596" y="375" width="144" height="10" rx="2" fill="{BAR_BASE}"/>
  <text x="748" y="384" font-family="'JetBrains Mono',monospace" font-size="10" fill="{INK}">32 failures</text>
  <text x="470" y="399" font-family="'Inter Tight',system-ui,sans-serif" font-size="10.5" font-weight="600" fill="{INK}">Modular 4-block</text>
  <rect x="596" y="390" width="10" height="10" rx="2" fill="{RUST}"/>
  <text x="614" y="399" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="600" fill="{RUST}">0 leaks / 0 doubles</text>
</svg>
"""


def svg_field_horizon() -> str:
    rows = [
        ("Checked Reasoning", "Single-pass chat drops toward zero", "Exact pass-fail suites + early-stop routers", 90),
        ("Chips & Live Serving", "Raw server rental turns commodity", "4-bit spike packing + split reading/writing", 96),
        ("Software Factories", "Code autocomplete becomes free", "Ownership fences + locked replay test rooms", 86),
        ("Tool & Agent Safety", "Polite prompt rules get bypassed", "External badges, dollar caps & safe-retry logs", 92),
        ("Robots, Grids & Edge", "Glossy video clips jam in factories", "Soft force caps, 3D maps & change-only sensors", 88),
        ("Materials & Wet Labs", "Public-paper models fail 75% in labs", "3D symmetry checks + private failure logs", 94),
    ]
    row_svg = []
    for i, (field, comm, moat, pct) in enumerate(rows):
        y = 108 + i * 48
        bw = int(pct * 1.45)
        bar_col = RUST if i in (1, 3) else ESPRESSO
        row_svg.append(f"""
  <rect x="34" y="{y}" width="852" height="38" rx="4" fill="{PAPER if i % 2 == 0 else SHEET}" stroke="{RULE}" stroke-width="0.9"/>
  <text x="48" y="{y + 23}" font-family="'Fraunces',Georgia,serif" font-size="13" font-weight="500" fill="{INK}">{html.escape(field)}</text>
  <text x="218" y="{y + 23}" font-family="'Inter Tight',system-ui,sans-serif" font-size="11.5" fill="{MUTED}">{html.escape(comm)}</text>
  <text x="462" y="{y + 23}" font-family="'Inter Tight',system-ui,sans-serif" font-size="11.5" font-weight="600" fill="{INK}">{html.escape(moat)}</text>
  <rect x="732" y="{y + 14}" width="{bw}" height="10" rx="2" fill="{bar_col}"/>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 420" width="100%" height="auto" role="img" aria-label="2026 to 2031 Field Trends and Value Shift">
  <rect x="0" y="0" width="920" height="420" fill="{PAPER}"/>
  <rect x="14" y="14" width="892" height="392" rx="4" fill="{SHEET}" stroke="{RULE}" stroke-width="1.2"/>
  <text x="34" y="42" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="500" fill="{MUTED}" letter-spacing="0.1em">DWG PL-02 · 2026–2031 BROAD FIELD TRENDS &amp; WHERE VALUE MOVES</text>
  <text x="34" y="68" font-family="'Fraunces',Georgia,serif" font-size="21" font-weight="500" fill="{INK}">What Drops Toward Zero Margin vs. What Compounds Through 2031</text>
  <line x1="34" y1="80" x2="886" y2="80" stroke="{RULE}" stroke-width="1"/>
  <text x="48" y="98" font-family="'JetBrains Mono',monospace" font-size="9.5" fill="{MUTED}">FIELD</text>
  <text x="218" y="98" font-family="'JetBrains Mono',monospace" font-size="9.5" fill="{MUTED}">DROPS TOWARD ZERO</text>
  <text x="462" y="98" font-family="'JetBrains Mono',monospace" font-size="9.5" fill="{RUST}">COMPOUNDS VALUE (2026–2031)</text>
  <text x="732" y="98" font-family="'JetBrains Mono',monospace" font-size="9.5" fill="{MUTED}">DURABILITY</text>
  {"".join(row_svg)}
</svg>
"""


def parse_canonical_md(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    body = re.sub(r"^---.*?---\s*", "", raw, count=1, flags=re.S)
    title = re.search(r"^#\s+(.+)$", body, re.M).group(1).strip()
    subtitle = re.search(r"^>\s+(.+)$", body, re.M).group(1).strip()
    sections = []
    for chunk in re.split(r"(?=^##\s+)", body, flags=re.M):
        if not chunk.startswith("## "):
            continue
        lines = chunk.splitlines()
        h2 = lines[0][3:].strip()
        rest = "\n".join(lines[1:])
        m_sec = re.search(r"<!--\s*section:([a-z0-9_]+)\s*-->", rest)
        key = m_sec.group(1) if m_sec else h2.lower()
        rest = re.sub(r"<!--\s*section:[a-z0-9_]+\s*-->\s*", "", rest).strip()
        sub = ""
        rest_lines = rest.splitlines()
        if rest_lines and rest_lines[0].startswith("*") and rest_lines[0].endswith("*"):
            sub = rest_lines[0].strip("*")
            rest = "\n".join(rest_lines[1:]).strip()
        sections.append({"key": key, "heading": h2, "sub": sub, "body": rest})
    return {"title": title, "subtitle": subtitle, "sections": sections}


def md_block_to_html(text: str) -> str:
    out = []
    in_ul = False
    in_ol = False
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s == "*Draft under human review.*":
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if in_ol:
                out.append("</ol>")
                in_ol = False
            continue
        s_esc = html.escape(s)
        s_esc = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s_esc)
        if s.startswith("- "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{s_esc[2:]}</li>")
        elif re.match(r"^\d+\.\s+", s):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            item = re.sub(r"^\d+\.\s+", "", s_esc)
            out.append(f"<li>{item}</li>")
        else:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if in_ol:
                out.append("</ol>")
                in_ol = False
            out.append(f"<p>{s_esc}</p>")
    if in_ul:
        out.append("</ul>")
    if in_ol:
        out.append("</ol>")
    return "\n".join(out)


def build_whitepaper_html(doc: dict) -> str:
    sec_html = []
    for sec in doc["sections"]:
        extra_fig = ""
        if sec["key"] == "trends":
            extra_fig = (
                '<figure class="s2s-plate" id="s2s-pl02">'
                '<img src="assets/diagrams/diag_s2s_field_horizon.svg" alt="2026 to 2031 broad field trends and value shift" />'
                '<figcaption><strong>FIG. PL-02 · Field Horizon:</strong> Thin interfaces and single-pass chat drop toward zero margin while exact checks, 4-bit wire speed, locked tool rooms, and failure logs compound value.</figcaption>'
                '</figure>'
            )
        elif sec["key"] == "modules":
            extra_fig = (
                '<figure class="s2s-plate" id="s2s-pl01">'
                '<img src="assets/diagrams/diag_s2s_platform_blueprint.svg" alt="Sense-to-Silicon 2.5D Modular Platform Blueprint" />'
                '<figcaption><strong>FIG. PL-01 · Modular Four-Block Platform:</strong> Separating evidence checks, 4-bit speed planning, locked tool rooms, and short-lookahead control lets teams swap any base model in hours with zero leaks.</figcaption>'
                '</figure>'
            )
        sec_html.append(
            f'<section class="panel" style="margin-top:1.5rem;">'
            f'<h2 style="margin-top:0;">{html.escape(sec["heading"])}</h2>'
            f'<p style="color:var(--muted);margin-top:-4px;margin-bottom:14px;"><em>{html.escape(sec["sub"])}</em></p>'
            f'{md_block_to_html(sec["body"])}'
            f'{extra_fig}'
            f'</section>'
        )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(doc['title'])} · Frontier Signal Atlas</title>
  <link rel="stylesheet" href="style.css" />
  <link rel="stylesheet" href="signal-desk-theme.css" />
  <link rel="stylesheet" href="assets/s2s-editorial.css" />
</head>
<body>
  <header class="topbar">
    <a class="brand" href="index.html">Frontier Signal Atlas</a>
    <nav class="nav">
      <a href="index.html">Home</a>
      <a href="whitepapers.html" class="active">Whitepapers</a>
      <a href="decks.html">Conference Decks</a>
      <a href="platform-architecture-keynote.html">Platform Keynote</a>
      <a href="startup-landscape-deck.html">Startup SOTA Deck</a>
    </nav>
  </header>
  <section class="hero">
    <div class="hero-inner">
      <p class="eyebrow">Platform System Design &amp; Field Horizon Whitepaper</p>
      <h1>{html.escape(doc['title'])}</h1>
      <p class="lede">{html.escape(doc['subtitle'])}</p>
      <div style="display:flex;flex-wrap:wrap;gap:0.6rem;margin-top:0.9rem;">
        <a class="pill" style="background:#9b4019;color:#fbf8f2;border-color:#9b4019;font-weight:700;" href="platform-architecture-keynote.html">Open Conference Keynote Deck &rarr;</a>
        <button class="pill" style="background:transparent;color:#211a16;border:1px solid #dccfba;cursor:pointer;" onclick="window.print()">Print / Save PDF</button>
        <a class="pill" href="whitepapers.html">&larr; All Whitepapers</a>
      </div>
    </div>
  </section>
  <main class="wrap">
    {"".join(sec_html)}
    <p style="margin-top:2rem;font-size:0.85rem;color:var(--muted);">Working draft under human review · Pulled directly from <code>content/canonical/10-platform-architecture-and-field-keynote.md</code>.</p>
  </main>
</body>
</html>
"""


def build_keynote_html(doc: dict) -> str:
    slides = [
        {
            "kicker": "CONFERENCE KEYNOTE · 2026–2031",
            "h": doc["title"],
            "sub": doc["subtitle"],
            "body": '<figure class="s2s-plate" style="margin:14px 0 0;"><img src="assets/diagrams/diag_s2s_platform_blueprint.svg" alt="Modular Platform Blueprint" /></figure>',
        },
        {
            "kicker": "BROAD FIELD HORIZON · 2026–2031",
            "h": "What Drops Toward Zero Margin vs. What Compounds Value",
            "sub": "Base models keep getting cheaper every quarter; lasting value concentrates in checks, wire speed, tool locks, and private failure logs.",
            "body": '<figure class="s2s-plate" style="margin:14px 0 0;"><img src="assets/diagrams/diag_s2s_field_horizon.svg" alt="2026-2031 Field Trends and Value Shift" /></figure>',
        },
    ]
    for sec in doc["sections"]:
        slides.append({
            "kicker": "FIRST-PRINCIPLES DESIGN",
            "h": sec["heading"],
            "sub": sec["sub"],
            "body": md_block_to_html(sec["body"]),
        })

    slide_blocks = []
    tot = len(slides)
    for i, sl in enumerate(slides, 1):
        act = " active" if i == 1 else ""
        slide_blocks.append(
            f'<section class="slide{act}" data-idx="{i}">'
            f'<div class="slide-top"><span class="kicker">{html.escape(sl["kicker"])}</span><span class="num">Slide {i} of {tot}</span></div>'
            f'<h1>{html.escape(sl["h"])}</h1>'
            f'<p class="sub">{html.escape(sl["sub"])}</p>'
            f'<div class="content">{sl["body"]}</div>'
            f'<div class="slide-foot"><span>Frontier Signal Atlas · Conference Keynote</span><span>Keys: &larr;/&rarr; navigate · G grid</span></div>'
            f'</section>'
        )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(doc['title'])} · Conference Keynote</title>
  <link rel="stylesheet" href="assets/s2s-editorial.css" />
  <style>
    body {{ margin:0; background:#f4ede1; color:#211a16; }}
    .bar {{ background:#3a2e26; color:#f4ede1; padding:11px 22px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; position:sticky; top:0; z-index:20; }}
    .bar a {{ color:#e8d8c4; text-decoration:none; font-size:0.86rem; font-weight:500; margin-right:14px; }}
    .bar a:hover {{ color:#fff; }}
    .ctl {{ display:flex; align-items:center; gap:8px; }}
    .btn {{ background:transparent; color:#f4ede1; border:1px solid rgba(244,237,225,0.3); border-radius:5px; padding:5px 11px; cursor:pointer; font-size:0.82rem; }}
    .btn.rust {{ background:#9b4019; border-color:#9b4019; color:#fff; font-weight:600; }}
    .stage {{ max-width:1160px; margin:22px auto 48px; padding:0 18px; }}
    .slide {{ display:none; background:#fbf8f2; border:1px solid #dccfba; border-radius:6px; box-shadow:6px 6px 0 rgba(58,46,38,.08); padding:34px 40px 26px; min-height:660px; flex-direction:column; justify-content:space-between; }}
    .slide.active {{ display:flex; }}
    body.grid-mode .slide {{ display:flex; margin-bottom:24px; min-height:auto; }}
    .slide-top {{ display:flex; justify-content:space-between; align-items:center; font-family:'JetBrains Mono',monospace; font-size:0.75rem; color:#9b4019; letter-spacing:0.08em; margin-bottom:10px; }}
    .slide-top .num {{ color:#54493f; }}
    h1 {{ font-family:'Fraunces',Georgia,serif; font-size:clamp(1.7rem,2.7vw,2.35rem); line-height:1.14; margin:0 0 8px; color:#211a16; }}
    .sub {{ color:#54493f; font-size:1.02rem; margin:0 0 18px; max-width:82ch; }}
    .content {{ flex:1; font-size:0.98rem; line-height:1.6; }}
    .content ul, .content ol {{ padding-left:1.3rem; }}
    .content li {{ margin-bottom:9px; }}
    .slide-foot {{ margin-top:20px; padding-top:10px; border-top:1px solid #dccfba; display:flex; justify-content:space-between; font-family:'JetBrains Mono',monospace; font-size:0.74rem; color:#54493f; }}
    @media print {{ .bar {{ display:none; }} .slide {{ display:flex !important; page-break-after:always; box-shadow:none; }} }}
  </style>
</head>
<body>
  <header class="bar">
    <div>
      <a href="index.html">&larr; Atlas Home</a>
      <a href="platform-architecture-whitepaper.html">Companion Whitepaper</a>
      <a href="decks.html">All Decks</a>
      <strong style="font-family:'Fraunces',Georgia,serif;font-weight:500;">Platform Architecture &amp; Field Keynote</strong>
    </div>
    <div class="ctl">
      <button class="btn" id="prevBtn">&larr; Prev</button>
      <span id="counter" style="font-family:'JetBrains Mono',monospace;font-size:0.82rem;">1 / {tot}</span>
      <button class="btn" id="nextBtn">Next &rarr;</button>
      <button class="btn" id="gridBtn">Grid (G)</button>
      <button class="btn rust" onclick="window.print()">Print / Save PDF</button>
    </div>
  </header>
  <main class="stage">{"".join(slide_blocks)}</main>
  <script>
    (function() {{
      const slides = Array.from(document.querySelectorAll('.slide'));
      let cur = 0;
      const counter = document.getElementById('counter');
      function show(i) {{
        cur = Math.max(0, Math.min(slides.length - 1, i));
        slides.forEach((s, idx) => s.classList.toggle('active', idx === cur));
        counter.textContent = (cur + 1) + ' / ' + slides.length;
      }}
      document.getElementById('prevBtn').onclick = () => show(cur - 1);
      document.getElementById('nextBtn').onclick = () => show(cur + 1);
      document.getElementById('gridBtn').onclick = () => document.body.classList.toggle('grid-mode');
      document.addEventListener('keydown', e => {{
        if (e.key === 'ArrowRight' || e.key === ' ') {{ e.preventDefault(); show(cur + 1); }}
        if (e.key === 'ArrowLeft') {{ e.preventDefault(); show(cur - 1); }}
        if (e.key.toLowerCase() === 'g') document.body.classList.toggle('grid-mode');
      }});
    }})();
  </script>
</body>
</html>
"""


def main() -> int:
    DIAG.mkdir(parents=True, exist_ok=True)
    (DIAG / "diag_s2s_platform_blueprint.svg").write_text(svg_platform_blueprint(), encoding="utf-8")
    (DIAG / "diag_s2s_field_horizon.svg").write_text(svg_field_horizon(), encoding="utf-8")

    doc = parse_canonical_md(SRC)
    (SITE / "platform-architecture-whitepaper.html").write_text(build_whitepaper_html(doc), encoding="utf-8")
    (SITE / "platform-architecture-keynote.html").write_text(build_keynote_html(doc), encoding="utf-8")
    print("Built Platform Architecture & Field Horizon Keynote Deck + Whitepaper + 2 bespoke S2S 2.5D SVGs directly from content/canonical/10-platform-architecture-and-field-keynote.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
