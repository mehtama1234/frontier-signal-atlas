#!/usr/bin/env python3
"""Single-Source-of-Truth Sense-to-Silicon Publisher: content/canonical/0*.md -> Whitepapers, 16:9 Slide Decks & Landing Hubs.

Reads all 10 handcrafted canonical Markdown files (00 through 09) and renders:
  1. 10 Sense-to-Silicon Whitepapers  (site/whitepapers/wp-00..wp-09-*.html)
  2. 10 Sense-to-Silicon 16:9 Decks   (site/decks/deck-00..deck-09-*.html + legacy slug mirrors)
  3. Sense-to-Silicon Landing Hubs    (site/whitepapers.html & site/decks.html)

Visual system matches prompt-to-silicon-os/frontend/src/app/s2s.css:
  - Self-hosted Fraunces (400 & 400i), Inter Tight (400 & 500), JetBrains Mono (400 & 500)
  - Cream & Coffee palette: #f4ede1 page, #fbf8f2 paper, #ece4d5 sand, #dccfba line,
    #211a16 espresso ink, #3a2e26 coffee, #5e5045 soft coffee, #9b4019 occasional rust, #e3b98f peach.
  - 20 handcrafted Sense-to-Silicon SVG diagrams & charts (2 per topic) from s2s_canonical_visuals.py.
  - Standalone assertion headlines & subheadings pulled 100% from the .md files. Zero internal counts, zero jargon.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from s2s_canonical_visuals import get_visuals  # noqa: E402

CANON_DIR = ROOT / "content" / "canonical"
SITE_DIR = ROOT / "site"
WP_OUT = SITE_DIR / "whitepapers"
DECK_OUT = SITE_DIR / "decks"

# Canonical mapping: every single .md file gets a Whitepaper + a 16:9 Slide Deck
CANON_MAP: list[dict[str, Any]] = [
    {
        "file": "11-state-of-the-field-trends-and-2031-keynote.md",
        "code": "WP-11",
        "topic_tag": "CONFERENCE KEYNOTE · STATE OF THE FIELD",
        "wp_slug": "wp-11-state-of-the-field-trends-and-2031-keynote",
        "deck_slug": "deck-11-state-of-the-field-trends-and-2031-keynote",
        "extra_deck_slugs": [],
    },
    {
        "file": "10-platform-system-design-and-reusable-blocks.md",
        "code": "WP-10",
        "topic_tag": "PLATFORM SYSTEM DESIGN · MODULAR BLOCKS",
        "wp_slug": "wp-10-platform-system-design-and-reusable-blocks",
        "deck_slug": "deck-10-platform-system-design-and-reusable-blocks",
        "extra_deck_slugs": [],
    },
    {
        "file": "00-master-six-walls.md",
        "code": "WP-00",
        "topic_tag": "THE BIG PICTURE",
        "wp_slug": "wp-00-the-six-walls-of-modern-ai",
        "deck_slug": "deck-00-frontier-ai-big-picture-keynote",
        "extra_deck_slugs": ["deck-00-master-six-walls"],
    },
    {
        "file": "01-verifiable-reasoning-and-data-flywheels.md",
        "code": "WP-01",
        "topic_tag": "REASONING & CHECKS",
        "wp_slug": "wp-01-verifiable-reasoning-and-data-flywheels",
        "deck_slug": "deck-01-atlas-os-evidence-and-reasoning",
        "extra_deck_slugs": ["deck-01-verifiable-reasoning"],
    },
    {
        "file": "02-memory-bandwidth-serving-and-hardware-codesign.md",
        "code": "WP-02",
        "topic_tag": "CHIPS & SPEED",
        "wp_slug": "wp-02-memory-bandwidth-serving-and-hardware-codesign",
        "deck_slug": "deck-02-fabric-os-memory-and-hardware",
        "extra_deck_slugs": ["deck-02-memory-and-hardware"],
    },
    {
        "file": "03-world-models-and-embodied-physical-control.md",
        "code": "WP-03",
        "topic_tag": "ROBOTS & PHYSICS",
        "wp_slug": "wp-03-world-models-and-embodied-physical-control",
        "deck_slug": "deck-04-world-action-os-spatial-control",
        "extra_deck_slugs": ["deck-03-world-models-and-control"],
    },
    {
        "file": "04-ai-native-software-factories-and-vericoding.md",
        "code": "WP-04",
        "topic_tag": "SOFTWARE & CODE CHECKS",
        "wp_slug": "wp-04-ai-native-software-factories-and-vericoding",
        "deck_slug": "deck-03-agent-os-vericoding-and-safety",
        "extra_deck_slugs": ["deck-04-software-and-code-checks"],
    },
    {
        "file": "05-alignment-interpretability-and-tool-safety.md",
        "code": "WP-05",
        "topic_tag": "SECURITY & TOOL LOCKS",
        "wp_slug": "wp-05-alignment-interpretability-and-tool-safety",
        "deck_slug": "deck-05-tool-safety-and-permission-locks",
        "extra_deck_slugs": [],
    },
    {
        "file": "06-geometry-invariants-and-scientific-discovery.md",
        "code": "WP-06",
        "topic_tag": "SCIENCE & LABS",
        "wp_slug": "wp-06-geometry-invariants-and-scientific-discovery",
        "deck_slug": "deck-05-autonomous-science-os-geometry-physics",
        "extra_deck_slugs": ["deck-06-physical-laws-and-science"],
    },
    {
        "file": "07-strategic-agents-markets-and-collective-cascades.md",
        "code": "WP-07",
        "topic_tag": "MARKETS & SWINGS",
        "wp_slug": "wp-07-strategic-agents-markets-and-collective-cascades",
        "deck_slug": "deck-07-strategic-agents-and-market-swings",
        "extra_deck_slugs": [],
    },
    {
        "file": "08-information-convexity-causality-and-quorum-ops.md",
        "code": "WP-08",
        "topic_tag": "DATA TRUTH & MAJORITY LOGS",
        "wp_slug": "wp-08-information-convexity-causality-and-quorum-ops",
        "deck_slug": "deck-08-slice-checks-and-majority-logs",
        "extra_deck_slugs": [],
    },
    {
        "file": "09-startup-sota-and-patents.md",
        "code": "WP-09",
        "topic_tag": "STARTUPS & PATENTS",
        "wp_slug": "wp-09-startup-sota-and-patents",
        "deck_slug": "deck-07-research-frontier-startup-landscape-and-whitespace",
        "extra_deck_slugs": [
            "deck-09-startup-margins-and-patents",
            "deck-07-sota-startup-patent-whitespace",
            "deck-07-startup-sota-and-patent-landscape",
        ],
    },
]


def _inline_md(text: str) -> str:
    """Convert inline markdown (**bold**, *italic*, `code`) safely to HTML."""
    s = html.escape(text.strip())
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s


def parse_canonical_md(path: Path) -> dict[str, Any]:
    raw = path.read_text(encoding="utf-8")
    body = raw
    meta: dict[str, str] = {}
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            for ln in parts[1].splitlines():
                if ":" in ln:
                    k, v = ln.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = parts[2].strip()

    h1_m = re.search(r"^# (.+)$", body, re.M)
    title = h1_m.group(1).strip() if h1_m else path.stem
    lede_m = re.search(r"^> (.+)$", body, re.M)
    lede = lede_m.group(1).strip() if lede_m else ""

    raw_secs = re.split(r"\n## ", "\n" + body)
    sections: list[dict[str, Any]] = []
    question = ""
    worked_example = ""
    careful = ""

    for chunk in raw_secs[1:]:
        lines = chunk.splitlines()
        heading = lines[0].strip()
        sec_kind = ""
        subheading = ""
        bullets: list[tuple[str, str]] = []
        numbered: list[tuple[str, str]] = []
        paragraphs: list[str] = []

        i = 1
        while i < len(lines):
            ln = lines[i].strip()
            i += 1
            if not ln or ln == "*Draft under human review.*":
                continue
            km = re.match(r"^<!--\s*section:([a-zA-Z0-9_-]+)\s*-->$", ln)
            if km:
                sec_kind = km.group(1)
                continue
            if not subheading and ln.startswith("*") and ln.endswith("*") and not ln.startswith("**"):
                subheading = ln.strip("*").strip()
                continue
            qm = re.match(r"^\*\*The Question:\*\*\s*(.+)$", ln)
            if qm:
                question = qm.group(1).strip()
                continue
            wm = re.match(r"^\*\*Worked Example:\*\*\s*(.+)$", ln)
            if wm:
                worked_example = wm.group(1).strip()
                continue
            cm = re.match(r"^\*\*Careful:\*\*\s*(.+)$", ln)
            if cm:
                careful = cm.group(1).strip()
                continue
            bm = re.match(r"^- \*\*([^:*]+):\*\*\s*(.+)$", ln)
            if bm:
                bullets.append((bm.group(1).strip(), bm.group(2).strip()))
                continue
            if ln.startswith("- "):
                bullets.append(("", ln[2:].strip()))
                continue
            nm = re.match(r"^(\d+)\.\s+\*\*(.+?)\*\*\s*(.*)$", ln)
            if nm:
                q_text = nm.group(2).strip()
                a_text = nm.group(3).strip()
                # Check next line for indented answer
                while i < len(lines) and lines[i].startswith("   ") and lines[i].strip():
                    a_text = (a_text + " " + lines[i].strip()).strip()
                    i += 1
                numbered.append((q_text, a_text))
                continue
            paragraphs.append(ln)

        sections.append({
            "heading": heading,
            "kind": sec_kind,
            "subheading": subheading,
            "paragraphs": paragraphs,
            "bullets": bullets,
            "numbered": numbered,
        })

    return {
        "meta": meta,
        "title": title,
        "lede": lede,
        "question": question,
        "worked_example": worked_example,
        "careful": careful,
        "sections": sections,
    }


def s2s_font_css(font_prefix: str) -> str:
    return f"""
@font-face {{ font-family:'Fraunces'; src:url('{font_prefix}fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }}
@font-face {{ font-family:'Fraunces'; src:url('{font_prefix}fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }}
@font-face {{ font-family:'Inter Tight'; src:url('{font_prefix}inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
@font-face {{ font-family:'Inter Tight'; src:url('{font_prefix}inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}
@font-face {{ font-family:'JetBrains Mono'; src:url('{font_prefix}jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
@font-face {{ font-family:'JetBrains Mono'; src:url('{font_prefix}jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}
"""


S2S_BASE_CSS = """
:root {
  --page: #f4ede1;
  --paper: #fbf8f2;
  --sand: #ece4d5;
  --line: #dccfba;
  --ink: #211a16;
  --espresso: #3a2e26;
  --ink-soft: #5e5045;
  --rust: #9b4019;
  --rust-bg: #f7ebe3;
  --peach: #e3b98f;
  --serif: 'Fraunces', Georgia, serif;
  --sans: 'Inter Tight', -apple-system, BlinkMacSystemFont, sans-serif;
  --mono: 'JetBrains Mono', ui-monospace, monospace;
}
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: var(--page); color: var(--ink); font-family: var(--sans); font-size: 16px; line-height: 1.62; -webkit-font-smoothing: antialiased; }
a { color: var(--rust); text-decoration: none; }
a:hover { text-decoration: underline; }
.topbar { background: var(--ink); color: var(--paper); border-bottom: 1px solid #3a2e26; position: sticky; top: 0; z-index: 40; }
.topbar__inner { max-width: 1120px; margin: 0 auto; padding: 12px 24px; display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.brand { font-family: var(--serif); font-size: 18px; color: var(--paper); letter-spacing: -0.01em; }
.brand:hover { text-decoration: none; color: var(--peach); }
.nav { display: flex; gap: 18px; align-items: center; flex-wrap: wrap; }
.nav a { color: #d8cbba; font-size: 13.5px; font-weight: 500; }
.nav a:hover, .nav a.active { color: var(--paper); text-decoration: none; }
.nav a.active { border-bottom: 2px solid var(--peach); padding-bottom: 2px; }
.eyebrow { font-family: var(--mono); font-size: 11px; letter-spacing: 0.11em; text-transform: uppercase; color: var(--rust); margin: 0 0 8px; }
.wrap { max-width: 960px; margin: 0 auto; padding: 36px 24px 72px; }
.wrap--wide { max-width: 1120px; }
.sheet { background: var(--paper); border: 1px solid var(--line); border-radius: 6px; padding: 32px 36px; margin-bottom: 24px; }
.sheet--espresso { background: var(--ink); color: var(--paper); border-color: var(--espresso); }
.sheet--espresso .eyebrow { color: var(--peach); }
.sheet--espresso h1, .sheet--espresso h2 { color: var(--paper); }
.sheet--espresso p { color: #dfd4c5; }
h1 { font-family: var(--serif); font-weight: 400; font-size: clamp(28px, 3.6vw, 42px); line-height: 1.16; letter-spacing: -0.018em; margin: 0 0 14px; color: var(--ink); }
h2 { font-family: var(--serif); font-weight: 400; font-size: clamp(21px, 2.3vw, 27px); line-height: 1.24; letter-spacing: -0.01em; margin: 0 0 8px; color: var(--ink); }
.lede { font-size: 18px; line-height: 1.55; color: var(--ink-soft); margin: 0 0 18px; max-width: 72ch; }
.subhead { font-family: var(--serif); font-style: italic; font-size: 16.5px; color: var(--ink-soft); margin: 0 0 18px; }
.actions { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 18px; }
.btn { display: inline-flex; align-items: center; gap: 7px; padding: 9px 16px; border-radius: 4px; font-size: 13.5px; font-weight: 500; border: 1px solid var(--line); background: var(--paper); color: var(--ink); }
.btn:hover { background: var(--sand); text-decoration: none; }
.btn--primary { background: var(--rust); border-color: var(--rust); color: var(--paper); }
.btn--primary:hover { background: #7f3212; color: var(--paper); }
.btn--dark { background: var(--espresso); border-color: var(--espresso); color: var(--paper); }
.btn--dark:hover { background: #211a16; color: var(--paper); }
.callout { background: var(--sand); border: 1px solid var(--line); border-left: 3.5px solid var(--rust); border-radius: 4px; padding: 16px 20px; margin: 18px 0; }
.callout--careful { background: var(--rust-bg); border-color: #e4c6b5; border-left-color: var(--espresso); }
.callout__label { font-family: var(--mono); font-size: 10.5px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--rust); margin: 0 0 6px; font-weight: 500; }
.callout--careful .callout__label { color: var(--espresso); }
.callout p { margin: 0; font-size: 15px; line-height: 1.58; }
.s2s-fig { margin: 22px 0; }
.s2s-figcap { font-size: 13px; color: var(--ink-soft); margin-top: 8px; line-height: 1.48; font-family: var(--sans); }
.kv-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; margin-top: 14px; }
.kv-card { background: var(--sand); border: 1px solid var(--line); border-radius: 4px; padding: 14px 16px; }
.kv-card__k { font-family: var(--mono); font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--rust); margin: 0 0 6px; font-weight: 500; }
.kv-card__v { margin: 0; font-size: 14.5px; line-height: 1.52; color: var(--ink); }
.why-list { display: flex; flex-direction: column; gap: 12px; margin-top: 14px; }
.why-item { display: grid; grid-template-columns: 36px 1fr; gap: 14px; background: var(--sand); border: 1px solid var(--line); border-radius: 4px; padding: 14px 16px; }
.why-num { font-family: var(--mono); font-size: 12px; font-weight: 500; width: 32px; height: 32px; border-radius: 4px; background: var(--espresso); color: var(--paper); display: flex; align-items: center; justify-content: center; }
.why-q { font-weight: 600; color: var(--ink); margin: 0 0 4px; font-size: 15px; }
.why-a { margin: 0; color: var(--ink-soft); font-size: 14.5px; line-height: 1.54; }
code { font-family: var(--mono); font-size: 0.88em; background: var(--sand); padding: 1px 5px; border-radius: 3px; }
.footer { border-top: 1px solid var(--line); margin-top: 40px; padding-top: 18px; font-size: 13px; color: var(--ink-soft); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 10px; }
@media print {
  .topbar, .actions, .deck-controls { display: none !important; }
  body { background: #fbf8f2; }
  .sheet { break-inside: avoid; border: 1px solid #dccfba; }
}
"""


def _topbar(prefix: str, active: str) -> str:
    links = [
        ("index", f"{prefix}index.html", "Topics"),
        ("whitepapers", f"{prefix}whitepapers.html", "Whitepapers"),
        ("decks", f"{prefix}decks.html", "Decks"),
        ("press-kit", f"{prefix}press-kit.html", "Press Kit"),
    ]
    nav_html = "".join(
        f'<a href="{href}" class="{"active" if k == active else ""}">{label}</a>'
        for k, href, label in links
    )
    return (
        f'<header class="topbar"><div class="topbar__inner">'
        f'<a class="brand" href="{prefix}index.html">Frontier Signal Atlas</a>'
        f'<nav class="nav" aria-label="Primary">{nav_html}</nav>'
        f'</div></header>'
    )


def render_whitepaper_html(entry: dict[str, Any], doc: dict[str, Any]) -> str:
    fig_a, fig_b = get_visuals(entry["code"])
    sections_html: list[str] = []

    for idx, sec in enumerate(doc["sections"]):
        sub_html = f'<p class="subhead">{_inline_md(sec["subheading"])}</p>' if sec["subheading"] else ""
        parts = [f'<section class="sheet"><h2>{_inline_md(sec["heading"])}</h2>{sub_html}']

        if sec["kind"] == "core" and doc["question"]:
            parts.append(
                f'<div class="callout"><div class="callout__label">The Core Question</div>'
                f'<p><strong>{_inline_md(doc["question"])}</strong></p></div>'
            )

        for p in sec["paragraphs"]:
            parts.append(f"<p>{_inline_md(p)}</p>")

        if sec["kind"] == "core":
            # Embed Concept Diagram right after core explanation
            parts.append(fig_a)
            if doc["worked_example"]:
                parts.append(
                    f'<div class="callout"><div class="callout__label">Worked Example · By the Numbers</div>'
                    f'<p>{_inline_md(doc["worked_example"])}</p></div>'
                )
            # Embed Quantitative Chart right after worked example
            parts.append(fig_b)
            if doc["careful"]:
                parts.append(
                    f'<div class="callout callout--careful"><div class="callout__label">Careful · Where This Breaks</div>'
                    f'<p>{_inline_md(doc["careful"])}</p></div>'
                )

        if sec["bullets"]:
            cards = []
            for k, v in sec["bullets"]:
                if k:
                    cards.append(
                        f'<div class="kv-card"><div class="kv-card__k">{html.escape(k)}</div>'
                        f'<p class="kv-card__v">{_inline_md(v)}</p></div>'
                    )
                else:
                    cards.append(f'<div class="kv-card"><p class="kv-card__v">{_inline_md(v)}</p></div>')
            parts.append(f'<div class="kv-grid">{"".join(cards)}</div>')

        if sec["numbered"]:
            items = []
            for n_idx, (q, a) in enumerate(sec["numbered"], 1):
                items.append(
                    f'<div class="why-item"><div class="why-num">0{n_idx}</div>'
                    f'<div><p class="why-q">{_inline_md(q)}</p><p class="why-a">{_inline_md(a)}</p></div></div>'
                )
            parts.append(f'<div class="why-list">{"".join(items)}</div>')

        parts.append("</section>")
        sections_html.append("".join(parts))

    deck_href = f'../decks/{entry["deck_slug"]}.html'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{html.escape(doc["title"])} — Frontier Signal Atlas</title>
<style>{s2s_font_css("../s2s/fonts/")}{S2S_BASE_CSS}</style>
</head>
<body>
{_topbar("../", "whitepapers")}
<main class="wrap">
  <article class="sheet sheet--espresso">
    <p class="eyebrow">{html.escape(entry["topic_tag"])} · PLAIN-ENGLISH WHITEPAPER</p>
    <h1>{html.escape(doc["title"])}</h1>
    <p class="lede" style="color:#e7dccb;">{_inline_md(doc["lede"])}</p>
    <div class="actions">
      <a class="btn btn--primary" href="{deck_href}">Open Matching Slide Deck &#8594;</a>
      <a class="btn" href="../whitepapers.html">All Whitepapers</a>
      <a class="btn" href="../decks.html">All Slide Decks</a>
    </div>
  </article>
  {"".join(sections_html)}
  <footer class="footer">
    <span>Source: content/canonical/{html.escape(entry["file"])}</span>
    <span>Draft under human review · Plain-English First-Principles Edition</span>
  </footer>
</main>
</body>
</html>
"""


DECK_EXTRA_CSS = """
.deck-shell { max-width: 1120px; margin: 0 auto; padding: 24px 24px 64px; }
.deck-controls { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 18px; padding: 12px 16px; background: var(--paper); border: 1px solid var(--line); border-radius: 6px; }
.deck-controls__meta { font-family: var(--mono); font-size: 11.5px; color: var(--ink-soft); }
.slide { width: 100%; aspect-ratio: 16 / 9; min-height: 560px; background: var(--paper); border: 1px solid var(--line); border-radius: 6px; padding: 38px 44px; margin-bottom: 28px; display: flex; flex-direction: column; justify-content: space-between; position: relative; overflow: hidden; }
.slide--cover { background: var(--ink); color: var(--paper); border-color: var(--espresso); justify-content: center; }
.slide--cover .eyebrow { color: var(--peach); }
.slide--cover h1 { color: var(--paper); font-size: clamp(32px, 3.8vw, 46px); max-width: 24ch; }
.slide--cover .lede { color: #dfd4c5; font-size: 18px; max-width: 60ch; }
.slide__rule { width: 64px; height: 3px; background: var(--peach); margin: 18px 0; }
.slide__head { border-bottom: 1px solid var(--line); padding-bottom: 12px; margin-bottom: 18px; }
.slide__head h2 { font-size: clamp(22px, 2.3vw, 28px); margin: 0 0 4px; }
.slide__head .subhead { margin: 0; font-size: 15px; }
.slide__body { flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 14px; }
.slide__split { display: grid; grid-template-columns: 1fr 1.15fr; gap: 26px; align-items: center; }
.slide__grid3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.slide__grid2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px; }
.slide__foot { display: flex; justify-content: space-between; align-items: center; padding-top: 12px; border-top: 1px solid var(--line); font-family: var(--mono); font-size: 10.5px; color: var(--ink-soft); margin-top: 14px; }
.slide--cover .slide__foot { border-top-color: #3a2e26; color: #b8a895; position: absolute; left: 44px; right: 44px; bottom: 26px; }
.slide .s2s-fig { margin: 0; }
.slide .why-list { gap: 8px; margin-top: 0; }
.slide .why-item { padding: 9px 12px; }
.slide .why-q { font-size: 13.5px; }
.slide .why-a { font-size: 13px; line-height: 1.42; }
.slide .kv-card { padding: 12px 14px; }
.slide .kv-card__v { font-size: 13.5px; line-height: 1.45; }
@media (max-width: 860px) {
  .slide { aspect-ratio: auto; padding: 24px; }
  .slide__split, .slide__grid3, .slide__grid2 { grid-template-columns: 1fr; }
}
@media print {
  .slide { page-break-after: always; break-after: page; margin-bottom: 0; }
}
"""


def render_deck_html(entry: dict[str, Any], doc: dict[str, Any]) -> str:
    fig_a, fig_b = get_visuals(entry["code"])
    slides: list[str] = []

    def _slide_foot(num: int, total: int, tag: str) -> str:
        return (
            f'<div class="slide__foot">'
            f'<span>{html.escape(entry["topic_tag"])} · {html.escape(tag)}</span>'
            f'<span>SLIDE {num:02d} / {total:02d}</span>'
            f'</div>'
        )

    # Build slide list dynamically from the canonical .md sections
    raw_slides: list[tuple[str, str, str]] = []  # (classes, tag, inner_html)

    # Slide 1: Espresso Cover
    q_box = (
        f'<div style="margin-top:20px;padding:14px 18px;background:#2b221c;border-left:3px solid #e3b98f;border-radius:4px;max-width:62ch;">'
        f'<div style="font-family:var(--mono);font-size:10px;letter-spacing:0.1em;color:#e3b98f;text-transform:uppercase;margin-bottom:4px;">Core Question</div>'
        f'<div style="font-size:15.5px;color:#fbf8f2;">{_inline_md(doc["question"])}</div></div>'
        if doc["question"] else ""
    )
    raw_slides.append((
        "slide slide--cover",
        "COVER",
        f'<p class="eyebrow">{html.escape(entry["topic_tag"])} · FIRST-PRINCIPLES SLIDE DECK</p>'
        f'<h1>{html.escape(doc["title"])}</h1>'
        f'<div class="slide__rule"></div>'
        f'<p class="lede">{_inline_md(doc["lede"])}</p>'
        f'{q_box}'
    ))

    # Iterate over all sections in the .md file
    for sec in doc["sections"]:
        head_html = (
            f'<div class="slide__head">'
            f'<h2>{_inline_md(sec["heading"])}</h2>'
            + (f'<p class="subhead">{_inline_md(sec["subheading"])}</p>' if sec["subheading"] else "")
            + f'</div>'
        )

        if sec["kind"] == "core":
            # Slide 2: Core Mechanism + Handcrafted Diagram (FIG. XA)
            paras = "".join(f'<p style="margin:0 0 10px;font-size:15px;line-height:1.56;">{_inline_md(p)}</p>' for p in sec["paragraphs"])
            raw_slides.append((
                "slide",
                "MECHANISM & DIAGRAM",
                f'{head_html}<div class="slide__body"><div class="slide__split">'
                f'<div>{paras}</div>'
                f'<div>{fig_a}</div>'
                f'</div></div>'
            ))
            # Slide 3: Worked Example + Careful + Quantitative Chart (FIG. XB)
            we_html = (
                f'<div class="callout" style="margin:0 0 12px;"><div class="callout__label">Worked Example · By the Numbers</div>'
                f'<p style="font-size:14px;">{_inline_md(doc["worked_example"])}</p></div>'
                if doc["worked_example"] else ""
            )
            cf_html = (
                f'<div class="callout callout--careful" style="margin:0;"><div class="callout__label">Careful · Where This Breaks</div>'
                f'<p style="font-size:14px;">{_inline_md(doc["careful"])}</p></div>'
                if doc["careful"] else ""
            )
            raw_slides.append((
                "slide",
                "WORKED EXAMPLE & CHART",
                f'<div class="slide__head"><h2>By the Numbers: Concrete Proof and Where the Rule Stops</h2>'
                f'<p class="subhead">One concrete example that makes the physical limit visible immediately.</p></div>'
                f'<div class="slide__body"><div class="slide__split">'
                f'<div>{we_html}{cf_html}</div>'
                f'<div>{fig_b}</div>'
                f'</div></div>'
            ))
        elif sec["numbered"]:
            items = "".join(
                f'<div class="why-item"><div class="why-num">0{n}</div>'
                f'<div><p class="why-q">{_inline_md(q)}</p><p class="why-a">{_inline_md(a)}</p></div></div>'
                for n, (q, a) in enumerate(sec["numbered"], 1)
            )
            raw_slides.append((
                "slide",
                "FIVE DEEP WHY QUESTIONS",
                f'{head_html}<div class="slide__body"><div class="why-list">{items}</div></div>'
            ))
        elif sec["bullets"]:
            grid_cls = "slide__grid3" if len(sec["bullets"]) in (3, 6) else "slide__grid2"
            cards = "".join(
                f'<div class="kv-card">'
                + (f'<div class="kv-card__k">{html.escape(k)}</div>' if k else "")
                + f'<p class="kv-card__v">{_inline_md(v)}</p></div>'
                for k, v in sec["bullets"]
            )
            tag_name = (sec["kind"] or "KEY INSIGHT").upper().replace("_", " ")
            raw_slides.append((
                "slide",
                tag_name,
                f'{head_html}<div class="slide__body"><div class="{grid_cls}">{cards}</div></div>'
            ))

    total = len(raw_slides)
    for idx, (cls, tag, inner) in enumerate(raw_slides, 1):
        slides.append(f'<section class="{cls}" id="slide-{idx}">{inner}{_slide_foot(idx, total, tag)}</section>')

    wp_href = f'../whitepapers/{entry["wp_slug"]}.html'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{html.escape(doc["title"])} — Slide Deck</title>
<style>{s2s_font_css("../s2s/fonts/")}{S2S_BASE_CSS}{DECK_EXTRA_CSS}</style>
</head>
<body>
{_topbar("../", "decks")}
<main class="deck-shell">
  <div class="deck-controls">
    <div class="deck-controls__meta">{html.escape(entry["topic_tag"])} · Use &#8592; / &#8594; keys to step through slides</div>
    <div class="actions" style="margin:0;">
      <a class="btn btn--primary" href="{wp_href}">Read Full Whitepaper &#8594;</a>
      <a class="btn" href="../decks.html">All Slide Decks</a>
      <button class="btn btn--dark" type="button" onclick="window.print()">Print / Save 16:9 PDF</button>
    </div>
  </div>
  {"".join(slides)}
</main>
<script>
(function(){{
  const slides = Array.from(document.querySelectorAll('.slide'));
  let cur = 0;
  function go(i){{ cur = Math.max(0, Math.min(slides.length - 1, i)); slides[cur].scrollIntoView({{behavior:'smooth', block:'center'}}); }}
  window.addEventListener('keydown', function(e){{
    if (e.key === 'ArrowRight' || e.key === 'PageDown') {{ e.preventDefault(); go(cur + 1); }}
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); go(cur - 1); }}
  }});
}})();
</script>
</body>
</html>
"""


HUB_EXTRA_CSS = """
.hub-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(460px, 1fr)); gap: 20px; margin-top: 24px; }
.hub-card { background: var(--paper); border: 1px solid var(--line); border-radius: 6px; padding: 24px 26px; display: flex; flex-direction: column; justify-content: space-between; gap: 14px; }
.hub-card:hover { border-color: var(--rust); }
.hub-card h2 { font-size: 21px; line-height: 1.26; margin: 0 0 8px; }
.hub-card p { margin: 0; font-size: 14.5px; color: var(--ink-soft); line-height: 1.54; }
.hub-card__q { background: var(--sand); border-left: 3px solid var(--rust); padding: 10px 13px; border-radius: 3px; font-size: 13.5px; color: var(--ink); }
.hub-card__links { display: flex; gap: 10px; flex-wrap: wrap; padding-top: 10px; border-top: 1px solid var(--line); }
@media (max-width: 560px) { .hub-grid { grid-template-columns: 1fr; } }
"""


def render_hub_html(kind: str, entries: list[tuple[dict[str, Any], dict[str, Any]]]) -> str:
    is_wp = kind == "whitepapers"
    eyebrow = "PLAIN-ENGLISH WHITEPAPERS · FIRST PRINCIPLES" if is_wp else "PRESENTATION SLIDE DECKS · 16:9 ARCHITECTURAL SHEETS"
    title = (
        "Why Modern AI Works — and Where Hard Physical Limits Stop It"
        if is_wp else
        "Visual Slide Decks Built Directly From First-Principles Research"
    )
    lede = (
        "Every whitepaper below starts with one everyday puzzle, walks through a concrete worked example with real numbers, pairs two handcrafted diagrams, and states the exact test that would prove the claim wrong."
        if is_wp else
        "Every slide deck below pulls its headlines, worked examples, five deep Why? questions, and handcrafted charts directly from the matching canonical guide — ready to present or print to 16:9 PDF."
    )

    cards = []
    for entry, doc in entries:
        wp_href = f'whitepapers/{entry["wp_slug"]}.html'
        dk_href = f'decks/{entry["deck_slug"]}.html'
        primary_href = wp_href if is_wp else dk_href
        primary_lbl = "Read Whitepaper →" if is_wp else "Open Slide Deck →"
        sec_href = dk_href if is_wp else wp_href
        sec_lbl = "Matching Slide Deck" if is_wp else "Matching Whitepaper"
        q_block = f'<div class="hub-card__q"><strong>Core Question:</strong> {_inline_md(doc["question"])}</div>' if doc["question"] else ""
        cards.append(
            f'<article class="hub-card">'
            f'<div>'
            f'<p class="eyebrow">{html.escape(entry["topic_tag"])}</p>'
            f'<h2><a href="{primary_href}" style="color:var(--ink);">{html.escape(doc["title"])}</a></h2>'
            f'<p>{_inline_md(doc["lede"])}</p>'
            f'</div>'
            f'{q_block}'
            f'<div class="hub-card__links">'
            f'<a class="btn btn--primary" href="{primary_href}">{primary_lbl}</a>'
            f'<a class="btn" href="{sec_href}">{sec_lbl}</a>'
            f'</div>'
            f'</article>'
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{html.escape(title)} — Frontier Signal Atlas</title>
<style>{s2s_font_css("s2s/fonts/")}{S2S_BASE_CSS}{HUB_EXTRA_CSS}</style>
</head>
<body>
{_topbar("", kind)}
<main class="wrap wrap--wide">
  <section class="sheet sheet--espresso">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{html.escape(title)}</h1>
    <p class="lede" style="color:#e7dccb;">{html.escape(lede)}</p>
    <div class="actions">
      <a class="btn btn--primary" href="{"decks.html" if is_wp else "whitepapers.html"}">{"Browse Matching Slide Decks →" if is_wp else "Read Matching Whitepapers →"}</a>
      <a class="btn" href="index.html">Back to Topics</a>
    </div>
  </section>
  <section class="hub-grid">
    {"".join(cards)}
  </section>
  <footer class="footer">
    <span>Built directly from content/canonical/*.md · Sense-to-Silicon Editorial Edition</span>
    <span>Draft under human review</span>
  </footer>
</main>
</body>
</html>
"""


def main() -> int:
    WP_OUT.mkdir(parents=True, exist_ok=True)
    DECK_OUT.mkdir(parents=True, exist_ok=True)

    loaded: list[tuple[dict[str, Any], dict[str, Any]]] = []
    wp_count = 0
    deck_count = 0

    for entry in CANON_MAP:
        md_path = CANON_DIR / entry["file"]
        if not md_path.exists():
            raise FileNotFoundError(f"Missing canonical markdown file: {md_path}")
        doc = parse_canonical_md(md_path)
        loaded.append((entry, doc))

        # Write Whitepaper HTML
        wp_html = render_whitepaper_html(entry, doc)
        (WP_OUT / f'{entry["wp_slug"]}.html').write_text(wp_html, encoding="utf-8")
        wp_count += 1

        # Write Slide Deck HTML (primary slug + any legacy mirror slugs)
        deck_html = render_deck_html(entry, doc)
        (DECK_OUT / f'{entry["deck_slug"]}.html').write_text(deck_html, encoding="utf-8")
        deck_count += 1
        for extra in entry["extra_deck_slugs"]:
            (DECK_OUT / f"{extra}.html").write_text(deck_html, encoding="utf-8")

    # Write Sense-to-Silicon Hubs
    (SITE_DIR / "whitepapers.html").write_text(render_hub_html("whitepapers", loaded), encoding="utf-8")
    (SITE_DIR / "decks.html").write_text(render_hub_html("decks", loaded), encoding="utf-8")

    print(f"build_canonical_editions: rendered {wp_count} S2S whitepapers + {deck_count} S2S 16:9 slide decks + 2 hubs directly from content/canonical/0*.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
