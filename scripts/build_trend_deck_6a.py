#!/usr/bin/env python3
"""Build Trend 6A Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-6a-materials-and-energy-chemistry.md

Writes:
  site/trends/trend-6a-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-6a-brief.html  (Executive dossier brief with all 12 figures)

Visual standard:
  - Warm Sense-to-Silicon palette ONLY (#f4ede1, #fbf8f2, #ece4d5, #dccfba, #3a2e26, #9b4019, #e3b98f).
  - ZERO green anywhere.
  - Self-hosted fonts from ../s2s/fonts/ and tokens from ../s2s/kit/s2s-tokens.css.
  - Unique handcrafted 2.5D Sense-to-Silicon SVG diagram on every single slide.
  - Plain English throughout (0 jargon, 0 unexplained acronyms).
"""
from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC_MD = ROOT / "content" / "trends" / "trend-6a-materials-and-energy-chemistry.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-6a-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-6a-brief.html"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def render_inline_md(text: str) -> str:
    """Convert **bold** and `code` safely to HTML."""
    s = esc(text)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def parse_dossier(md_path: Path) -> dict[str, Any]:
    raw = md_path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    doc_title = "Trend 6A · AI-Driven Materials and Energy Chemistry"
    review_gate = ""
    sections: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None
    in_expl = False

    for line in lines:
        s = line.strip()
        if s.startswith("# ") and not s.startswith("## "):
            doc_title = s[2:].strip()
            continue
        if s.startswith("> **Review Gate:**"):
            review_gate = s.lstrip("> ").strip()
            continue
        m_sec = re.match(r"^##\s+(\d{2})\s*[·\-]\s*(.+)$", s)
        if m_sec:
            if cur:
                sections.append(cur)
            cur = {
                "num": m_sec.group(1),
                "idx": int(m_sec.group(1)),
                "title": m_sec.group(2).strip(),
                "subhead": "",
                "why_q": "",
                "paragraphs": [],
                "bullets": {},
                "bullet_order": [],
            }
            in_expl = False
            continue
        if cur is None:
            continue
        if s.startswith("> ") and not cur["subhead"]:
            cur["subhead"] = s[2:].strip()
            continue
        if s.startswith("### Explanation"):
            in_expl = True
            continue
        m_bul = re.match(r"^- \*\*([^:*]+):\*\*\s*(.+)$", s)
        if m_bul:
            in_expl = False
            k = m_bul.group(1).strip()
            v = m_bul.group(2).strip()
            if k == "Why-Question":
                cur["why_q"] = v
            else:
                cur["bullets"][k] = v
                cur["bullet_order"].append(k)
            continue
        if in_expl and s:
            cur["paragraphs"].append(s)

    if cur:
        sections.append(cur)

    assert len(sections) == 12, f"Expected 12 sections, found {len(sections)}"
    return {
        "title": doc_title,
        "review_gate": review_gate,
        "sections": sections,
    }


# ---------------------------------------------------------------------------
# Handcrafted 2.5D Sense-to-Silicon SVG Builders (12 unique diagrams, ZERO green)
# ---------------------------------------------------------------------------

def _svg_wrap(title: str, tag: str, body: str, caption: str) -> str:
    return f"""<svg viewBox="0 0 620 320" width="100%" role="img" aria-label="{esc(title)}" class="s2s-plate" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg-warm" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fbf8f2"/>
      <stop offset="100%" stop-color="#f1e8d9"/>
    </linearGradient>
    <marker id="arr-dark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1,1 L9,5 L1,9 z" fill="#3a2e26"/>
    </marker>
    <marker id="arr-rust" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1,1 L9,5 L1,9 z" fill="#9b4019"/>
    </marker>
  </defs>
  <rect x="0" y="0" width="620" height="320" rx="8" fill="url(#bg-warm)" stroke="#dccfba" stroke-width="1.5"/>
  <rect x="16" y="13" width="194" height="20" rx="10" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>
  <text x="113" y="26.5" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">{esc(tag)}</text>
  <text x="602" y="26.5" text-anchor="end" fill="#54493f" font-family="Fraunces,Georgia,serif" font-size="11.5">{esc(title)}</text>
  <line x1="16" y1="42" x2="604" y2="42" stroke="#dccfba" stroke-width="1"/>
  {body}
  <line x1="16" y1="292" x2="604" y2="292" stroke="#dccfba" stroke-width="1"/>
  <text x="18" y="309" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">{esc(caption)}</text>
</svg>"""


def _iso_box(x: float, y: float, w: float, h: float, d: float,
             top: str = "#fbf8f2", front: str = "#ece4d5", side: str = "#dccfba",
             stroke: str = "#3a2e26") -> str:
    """Clean 2.5D architectural block with top, front, and right-depth faces."""
    dx, dy = d * 0.65, -d * 0.42
    top_pts = f"{x},{y} {x+dx:.1f},{y+dy:.1f} {x+w+dx:.1f},{y+dy:.1f} {x+w},{y}"
    side_pts = f"{x+w},{y} {x+w+dx:.1f},{y+dy:.1f} {x+w+dx:.1f},{y+h+dy:.1f} {x+w},{y+h}"
    return (
        f'<polygon points="{top_pts}" fill="{top}" stroke="{stroke}" stroke-width="1.2" stroke-linejoin="round"/>'
        f'<polygon points="{side_pts}" fill="{side}" stroke="{stroke}" stroke-width="1.2" stroke-linejoin="round"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{front}" stroke="{stroke}" stroke-width="1.2" stroke-linejoin="round"/>'
    )


def build_svg_for_slide(idx: int) -> str:
    if idx == 1:
        # Slide 01: Screen-to-Factory Decade Gap
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Where the Ten-Year Materials Timeline Actually Goes</text>'
            # Row 1: Fast digital search
            + _iso_box(28, 86, 98, 34, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="77" y="107" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Screen Search</text>'
            '<text x="144" y="107" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Days (AI crystal lists)</text>'
            # Row 2: Furnace cooking
            + _iso_box(28, 134, 240, 34, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="148" y="155" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Powder Mixing &amp; Kiln Recipes</text>'
            '<text x="286" y="155" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">2–3 Years</text>'
            # Row 3: Purity & diffraction
            + _iso_box(28, 182, 310, 34, 12, "#fbf8f2", "#e3b98f", "#c99b6d")
            + '<text x="183" y="203" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Diffraction, Purity &amp; Cycle Aging</text>'
            '<text x="356" y="203" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">3–4 Years</text>'
            # Row 4: Factory scale-up
            + _iso_box(28, 230, 412, 34, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="234" y="251" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Ton-Scale Yield, Safety &amp; Battery Factory Line</text>'
            '<text x="458" y="251" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">3–4 Years</text>'
            # Right callout pill
            '<rect x="466" y="84" width="128" height="92" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="530" y="108" text-anchor="middle" fill="#9b4019" font-family="Fraunces,Georgia,serif" font-size="16">~10 Years</text>'
            '<text x="530" y="128" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10">Physical bench</text>'
            '<text x="530" y="144" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10">and kiln work</text>'
            '<text x="530" y="160" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">95% of timeline</text>'
        )
        return _svg_wrap("Screen-to-Factory Decade Gap", "Slide 01 · The Problem", body,
                         "AI speeds up crystal lists to days, yet physical cooking, purity, and factory scale stay slow.")

    if idx == 2:
        # Slide 02: Absolute Zero vs. Real Hot Furnace
        body = (
            # Left card: Computer Vacuum
            '<rect x="24" y="56" width="274" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Computer Check: Absolute Zero</text>'
            + _iso_box(92, 118, 120, 74, 24, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<circle cx="122" cy="144" r="7" fill="#3a2e26"/>'
            '<circle cx="152" cy="144" r="7" fill="#9b4019"/>'
            '<circle cx="182" cy="144" r="7" fill="#3a2e26"/>'
            '<circle cx="137" cy="170" r="7" fill="#9b4019"/>'
            '<circle cx="167" cy="170" r="7" fill="#3a2e26"/>'
            '<text x="160" y="218" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Perfect vacuum · Zero heat</text>'
            '<text x="160" y="236" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Low energy = Pass on screen</text>'
            '<text x="160" y="254" text-anchor="middle" fill="#8f7d69" font-family="Inter Tight,sans-serif" font-size="9.5">No recipe · No impurities</text>'
            # Right card: Real Kiln
            '<rect x="318" y="56" width="278" height="222" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.3"/>'
            '<text x="334" y="78" fill="#9b4019" font-family="Fraunces,Georgia,serif" font-size="12.5">Real Kiln: Heat, Dust &amp; Air</text>'
            + _iso_box(342, 108, 102, 54, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="393" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Side Phase</text>'
            '<text x="393" y="148" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Grows faster</text>'
            + _iso_box(468, 108, 102, 54, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="519" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Trace Dust</text>'
            '<text x="519" y="148" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Blocks ions</text>'
            + _iso_box(342, 184, 228, 42, 14, "#ece4d5", "#e3b98f", "#c99b6d")
            + '<text x="456" y="209" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Humid air &amp; cooling cracks wreck batch</text>'
            '<text x="457" y="254" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Slow diffraction + weeks of cycle tests</text>'
        )
        return _svg_wrap("Absolute Zero vs. Real Furnaces", "Slide 02 · Why It Is Hard", body,
                         "Energy stability in a cold vacuum misses furnace heating paths, side crystals, and humid air.")

    if idx == 3:
        # Slide 03: Generative Crystal Design (DeepMind 2023 + MatterGen 2025)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Property-Guided Crystal Generation (MatterGen 2025)</text>'
            # Left inputs
            + _iso_box(26, 88, 128, 36, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="90" y="110" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Target Stiffness</text>'
            + _iso_box(26, 138, 128, 36, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="90" y="160" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Magnetic Pull</text>'
            + _iso_box(26, 188, 128, 36, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="90" y="210" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Electrical Gap</text>'
            # Arrows to generator
            '<line x1="164" y1="106" x2="196" y2="146" stroke="#9b4019" stroke-width="1.8"/>'
            '<line x1="164" y1="156" x2="196" y2="156" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            '<line x1="164" y1="206" x2="196" y2="166" stroke="#9b4019" stroke-width="1.8"/>'
            # Center generator block
            + _iso_box(204, 108, 126, 102, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="267" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Diffusion</text>'
            '<text x="267" y="160" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Generator</text>'
            '<text x="267" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Shapes atoms</text>'
            '<text x="267" y="197" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">from scratch</text>'
            # Right card: DeepMind 2023 leap
            '<rect x="356" y="64" width="242" height="210" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="372" y="88" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">DeepMind Explorer (2023)</text>'
            '<text x="372" y="114" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Total Predicted Crystals</text>'
            '<rect x="372" y="122" width="206" height="18" rx="3" fill="#3a2e26"/>'
            '<text x="570" y="135" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.8">2.2 Million</text>'
            '<text x="372" y="164" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Flagged Energetically Stable</text>'
            '<rect x="372" y="172" width="150" height="18" rx="3" fill="#9b4019"/>'
            '<text x="514" y="185" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.8">380,000</text>'
            '<text x="372" y="214" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Prior Known Stable Catalog</text>'
            '<rect x="372" y="222" width="38" height="18" rx="3" fill="#8f7d69"/>'
            '<text x="418" y="235" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">~48,000 (~10x jump)</text>'
            '<text x="372" y="260" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Catalog expansion + targeted design</text>'
        )
        return _svg_wrap("Generative Crystal Design", "Slide 03 · Approach 1", body,
                         "DeepMind expanded stable catalogs in 2023; Microsoft MatterGen generated straight from targets in 2025.")

    if idx == 4:
        # Slide 04: Universal Atomic-Force Simulators (1,000x Speedup Funnel)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two-Stage Screening: Fast Force Pre-Filter Before Exact Quantum Checks</text>'
            # Stage 1: Candidate Pool
            + _iso_box(26, 98, 144, 134, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="98" y="124" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Input Pool</text>'
            '<text x="98" y="148" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="14">1,000,000</text>'
            '<text x="98" y="166" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Candidates</text>'
            '<text x="98" y="192" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Electrolytes,</text>'
            '<text x="98" y="208" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">sponges, catalysts</text>'
            '<line x1="180" y1="164" x2="210" y2="164" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            # Stage 2: Universal Atomic-Force Model
            + _iso_box(218, 90, 174, 150, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="305" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">1,000x Faster</text>'
            '<text x="305" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Universal Force</text>'
            '<text x="305" y="156" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Simulator</text>'
            '<text x="305" y="180" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Orb &amp; MatterSim</text>'
            '<text x="305" y="198" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Seconds at real heat</text>'
            '<text x="305" y="222" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Drops 99% cheaply</text>'
            '<line x1="404" y1="164" x2="434" y2="164" stroke="#3a2e26" stroke-width="2.4" marker-end="url(#arr-dark)"/>'
            # Stage 3: Exact Quantum Confirmation
            + _iso_box(442, 108, 144, 114, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="514" y="134" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Finalists Only</text>'
            '<text x="514" y="156" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Exact Quantum</text>'
            '<text x="514" y="174" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Solver</text>'
            '<text x="514" y="198" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Confirms top hits</text>'
            # Bottom note
            '<rect x="26" y="254" width="564" height="24" rx="4" fill="#fbf8f2" stroke="#dccfba" stroke-width="1"/>'
            '<text x="308" y="270" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Watch out: rare element pairs outside training data still require exact quantum checks</text>'
        )
        return _svg_wrap("Universal Atomic-Force Simulators", "Slide 04 · Approach 2", body,
                         "Learned force models run a thousand times faster than raw quantum solvers across the periodic table.")

    if idx == 5:
        # Slide 05: Closed-Loop Automated Furnace Lab & Diffraction Audit
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Closing the Loop: Robots, Furnaces, Strict Diffraction &amp; Failure Logs</text>'
            # 4 stations
            + _iso_box(26, 94, 122, 74, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="87" y="118" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Step 1</text>'
            '<text x="87" y="138" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Robot Mixer</text>'
            '<text x="87" y="154" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Weighs powders</text>'
            '<line x1="156" y1="131" x2="174" y2="131" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            + _iso_box(180, 94, 122, 74, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="241" y="118" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Step 2</text>'
            '<text x="241" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Hot Furnace</text>'
            '<text x="241" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Fires recipe ramp</text>'
            '<line x1="310" y1="131" x2="328" y2="131" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            + _iso_box(334, 94, 122, 74, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="395" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Step 3</text>'
            '<text x="395" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">X-Ray Scan</text>'
            '<text x="395" y="154" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Checks crystal</text>'
            '<line x1="464" y1="131" x2="482" y2="131" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            + _iso_box(488, 94, 106, 74, 12, "#fbf8f2", "#e3b98f", "#c99b6d")
            + '<text x="541" y="118" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9">Step 4</text>'
            '<text x="541" y="138" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Strict Audit</text>'
            '<text x="541" y="154" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="9.5">Logs fails too</text>'
            # Feedback loop arrow underneath
            '<path d="M541,172 L541,196 L87,196 L87,174" fill="none" stroke="#9b4019" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#arr-rust)"/>'
            '<rect x="210" y="184" width="212" height="22" rx="11" fill="#fbf8f2" stroke="#9b4019" stroke-width="1"/>'
            '<text x="316" y="199" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Failed-recipe feedback to AI planner</text>'
            # Audit evidence box
            '<rect x="26" y="218" width="568" height="60" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="240" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12">Primary Evidence: Berkeley Lab (2023) &amp; Cheetham-Seshadri Audit (2024)</text>'
            '<text x="42" y="261" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.2">Automated runs reported 41 of 58 compounds; strict audits later exposed several disordered look-alikes.</text>'
        )
        return _svg_wrap("Automated Labs & Diffraction Audits", "Slide 05 · Approach 3", body,
                         "Robotic kilns need strict diffraction rules and full failed-batch logs to avoid false wins.")

    if idx == 6:
        # Slide 06: Four Walls Between 1 Lab Gram and 1 Factory Ton
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Physical Walls Between One Pure Lab Gram and Factory Scale</text>'
            + _iso_box(26, 94, 128, 124, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="90" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 1</text>'
            '<text x="90" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Cooking Path</text>'
            '<text x="90" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Starting salts,</text>'
            '<text x="90" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">gas &amp; cooling</text>'
            '<text x="90" y="200" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">stay unpredictable</text>'
            + _iso_box(170, 94, 128, 124, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="234" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 2</text>'
            '<text x="234" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Grain Seams</text>'
            '<text x="234" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Tiny cracks &amp;</text>'
            '<text x="234" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">crystal borders</text>'
            '<text x="234" y="200" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">limit ion flow</text>'
            + _iso_box(314, 94, 128, 124, 12, "#fbf8f2", "#e3b98f", "#c99b6d")
            + '<text x="378" y="120" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 3</text>'
            '<text x="378" y="142" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Cycle Wear</text>'
            '<text x="378" y="168" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="9.8">1,000+ charges</text>'
            '<text x="378" y="184" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="9.8">and years of heat</text>'
            '<text x="378" y="200" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="9.8">outpace models</text>'
            + _iso_box(458, 94, 128, 124, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="522" y="120" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 4</text>'
            '<text x="522" y="142" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Factory Cost</text>'
            '<text x="522" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Rare metals &amp;</text>'
            '<text x="522" y="184" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">vacuum ovens fail</text>'
            '<text x="522" y="200" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">ton-scale budgets</text>'
            '<rect x="26" y="236" width="564" height="40" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="308" y="255" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Single-crystal energy scores hide grain cracking, humid aging, and factory yield losses</text>'
            '<text x="308" y="270" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">One pure lab gram is proof of concept, not commercial readiness</text>'
        )
        return _svg_wrap("Where Current Research Breaks", "Slide 06 · Failure Modes", body,
                         "Cooking recipes, crystal grain defects, thousand-cycle wear, and ton-scale cost break lab demos.")

    if idx == 7:
        # Slide 07: Startup & Industry Landscape (3 Pillars)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Distinct Startup Models Across Materials and Energy</text>'
            # Pillar 1
            + _iso_box(28, 90, 168, 178, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="112" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Layer 1</text>'
            '<text x="112" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Atomic Models</text>'
            '<line x1="48" y1="148" x2="176" y2="148" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="112" y="172" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.2" font-weight="500">Orbital Materials</text>'
            '<text x="112" y="189" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.6">Orb forces + cooling rigs</text>'
            '<text x="112" y="218" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.2" font-weight="500">CuspAI</text>'
            '<text x="112" y="235" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.6">Carbon-capture crystals</text>'
            # Pillar 2
            + _iso_box(224, 90, 168, 178, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="308" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Layer 2</text>'
            '<text x="308" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Robotic Labs</text>'
            '<line x1="244" y1="148" x2="372" y2="148" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="308" y="170" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Periodic &amp; Radical AI</text>'
            '<text x="308" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Automated synthesis benches</text>'
            '<text x="308" y="214" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Kebotix &amp; Lila Sciences</text>'
            '<text x="308" y="230" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Closed-loop physical tests</text>'
            # Pillar 3
            + _iso_box(420, 90, 168, 178, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="504" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Layer 3</text>'
            '<text x="504" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Vertical Makers</text>'
            '<line x1="440" y1="148" x2="568" y2="148" stroke="#dccfba"/>'
            '<text x="504" y="172" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.2" font-weight="500">QuantumScape</text>'
            '<text x="504" y="189" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.6">Solid-state battery lines</text>'
            '<text x="504" y="218" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.2" font-weight="500">SolidEnergy Systems</text>'
            '<text x="504" y="235" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.6">AI + live cell cycle labs</text>'
        )
        return _svg_wrap("Materials & Energy Startup Map", "Slide 07 · Market Map", body,
                         "Winners tie fast atomic screening directly to robotic furnaces, test rigs, or real battery lines.")

    if idx == 8:
        # Slide 08: Capital Crowding vs Open Market Gaps
        body = (
            '<rect x="24" y="56" width="572" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="80" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Pricing Power Shift: Dry Crystal Lists vs. Physical Synthesis Tools</text>'
            '<line x1="66" y1="242" x2="564" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="66" y1="100" x2="66" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="315" y="264" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Time &amp; accumulated failed-batch furnace data (2025 to 2030)</text>'
            # Falling dry catalog curve
            '<path d="M74,116 C180,128 320,186 554,226" fill="none" stroke="#8f7d69" stroke-width="2.6" stroke-dasharray="6 4"/>'
            '<circle cx="554" cy="226" r="4.5" fill="#8f7d69"/>'
            '<text x="342" y="218" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.2">Dry crystal catalogs (crowded utility)</text>'
            # Rising synthesis/audit curve
            '<path d="M74,218 C190,196 340,146 554,108" fill="none" stroke="#9b4019" stroke-width="3.2"/>'
            '<circle cx="554" cy="108" r="5" fill="#9b4019"/>'
            '<text x="276" y="114" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Recipe predictors, purity audits &amp; scale checks</text>'
            # Crossover callout
            '<circle cx="246" cy="164" r="6" fill="#3a2e26"/>'
            '<line x1="246" y1="170" x2="246" y2="242" stroke="#3a2e26" stroke-width="1" stroke-dasharray="3 3"/>'
            '<text x="258" y="160" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Budget shift</text>'
        )
        return _svg_wrap("Capital Crowding vs. Open Gaps", "Slide 08 · Market Gaps", body,
                         "Dry crystal catalogs turn cheap fast; real budgets move to cooking recipes and scale-up proof.")

    if idx == 9:
        # Slide 09: Patent & Defensibility Boundaries (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Crystal Models vs. Hardware-Coupled Checking Seams</text>'
            # Open prior art base
            + _iso_box(34, 214, 536, 48, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.2" font-weight="500">Public Prior Art · Crystal Stability Graphs &amp; Basic Force Training</text>'
            '<text x="302" y="252" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Openly published · Not defensible as broad claims</text>'
            # Three defensible rust seams
            + _iso_box(34, 106, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="117" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 1</text>'
            '<text x="117" y="150" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Live Diffraction</text>'
            '<text x="117" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Furnace Routing</text>'
            + _iso_box(218, 106, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="301" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 2</text>'
            '<text x="301" y="150" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Grain-Defect</text>'
            '<text x="301" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Stress Checking</text>'
            + _iso_box(402, 106, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="485" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 3</text>'
            '<text x="485" y="150" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Selective Quantum</text>'
            '<text x="485" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Fallback Gate</text>'
            # Status stamp
            '<rect x="382" y="54" width="212" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="488" y="70" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
        )
        return _svg_wrap("Furnace & Defect Checking Seams", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): narrow physical-to-digital seams beat broad claims.")

    if idx == 10:
        # Slide 10: What We Built & Verified
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">40-Startup Materials Audit, Proof Simulator &amp; Sealed Source Hashes</text>'
            + _iso_box(30, 92, 256, 114, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="158" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Materials Cluster Audit</text>'
            '<text x="158" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">40-Startup Study</text>'
            '<text x="158" y="164" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">630M tracked across 5 leaders</text>'
            '<text x="158" y="182" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Public papers vs. missing rigs</text>'
            + _iso_box(322, 92, 256, 114, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="450" y="118" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Interactive Tools</text>'
            '<text x="450" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Simulators &amp; Seams</text>'
            '<text x="450" y="164" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Capital-vs-proof interactive tool</text>'
            '<text x="450" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Plain-English Patent Explorer</text>'
            # Bottom seal
            '<rect x="30" y="226" width="558" height="44" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="309" y="246" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Every canonical dossier sealed with verifiable cryptographic source hashes</text>'
            '<text x="309" y="262" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.3">Strictly honest record · Zero synthetic vanity scores or unverified claims</text>'
        )
        return _svg_wrap("What We Built and Verified", "Slide 10 · Built Proof", body,
                         "Grounded in our 40-startup materials cluster audit, interactive tools, and sealed source hashes.")

    if idx == 11:
        # Slide 11: 3-5 Year Outlook (2027-2031)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">From Static Crystal Catalogs to Cooking Recipes &amp; Aging Forecasts</text>'
            # Stage 1
            + _iso_box(28, 174, 166, 92, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="111" y="198" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Today · Static</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Crystal Lists</text>'
            '<text x="111" y="242" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Fast force pre-filters</text>'
            '<line x1="206" y1="200" x2="224" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 2
            + _iso_box(224, 132, 166, 134, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">2027–2029 · Kilns</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Recipe Models</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Powder &amp; gas mixes</text>'
            '<text x="307" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Shared failed-run logs</text>'
            '<text x="307" y="244" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">First-try pure batches</text>'
            '<line x1="402" y1="158" x2="420" y2="136" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 3
            + _iso_box(420, 90, 166, 176, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="503" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">2029–2031 · Plant</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Aging Forecast</text>'
            '<text x="503" y="162" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Grain-seam cracking</text>'
            '<text x="503" y="182" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Multi-year battery life</text>'
            '<text x="503" y="202" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Pre-pilot cost check</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Faster factory launch</text>'
        )
        return _svg_wrap("2027–2031 Materials Horizon", "Slide 11 · 5-Year Outlook", body,
                         "Predicting real cooking recipes and multi-year wear before building pilot plants is the real prize.")

    # Slide 12: Industrial Buyer Disproof Test
    body = (
        '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Industrial Buyer Disproof Test: Three Physical Gates</text>'
        + _iso_box(28, 94, 166, 132, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="111" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Gate 1 · Cook It</text>'
        '<text x="111" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">1 New Compound</text>'
        '<text x="111" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Clear target spec</text>'
        '<text x="111" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Ban textbook tweaks</text>'
        '<text x="111" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Synthesized in real kiln</text>'
        '<line x1="204" y1="160" x2="222" y2="160" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(226, 94, 166, 132, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="309" y="120" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Gate 2 · Audit</text>'
        '<text x="309" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Blind X-Ray Lab</text>'
        '<text x="309" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Independent pattern check</text>'
        '<text x="309" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Elemental purity scan</text>'
        '<text x="309" y="202" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Reject disordered mixes</text>'
        '<line x1="402" y1="160" x2="420" y2="160" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(424, 94, 166, 132, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="120" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Gate 3 · Reality</text>'
        '<text x="507" y="142" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Air &amp; Fail Logs</text>'
        '<text x="507" y="166" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Humid-air stability</text>'
        '<text x="507" y="184" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Full failed-batch log</text>'
        '<text x="507" y="202" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Pass all 3 = Buy</text>'
        '<rect x="28" y="242" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="262" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Digital crystal counts are cheap; verified diffraction proof from a real furnace is the truth test.</text>'
    )
    return _svg_wrap("Industrial Buyer Disproof Test", "Slide 12 · Disproof Test", body,
                     "Require one brand-new furnace-cooked compound, blind diffraction proof, and full failed-batch logs.")


FONT_CSS = """
    @font-face { font-family:'Fraunces'; src:url('../s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'Fraunces'; src:url('../s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('../s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('../s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('../s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('../s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
"""


def build_deck_html(data: dict[str, Any]) -> str:
    slides_html: list[str] = []
    options_html: list[str] = []
    total = len(data["sections"])

    for i, sec in enumerate(data["sections"]):
        num = sec["num"]
        idx = sec["idx"]
        active = " active" if i == 0 else ""
        options_html.append(f'<option value="{i}">{num} · {esc(sec["title"][:44])}</option>')

        lead_p = render_inline_md(sec["paragraphs"][0]) if sec["paragraphs"] else ""
        second_p = render_inline_md(sec["paragraphs"][1]) if len(sec["paragraphs"]) > 1 else ""

        fact_items = []
        for k in sec["bullet_order"]:
            if k in ("Takeaway", "Speaker note"):
                continue
            fact_items.append(f'<li><strong>{esc(k)}:</strong> {render_inline_md(sec["bullets"][k])}</li>')
        facts_ul = f'<ul class="fact-list">{"".join(fact_items)}</ul>' if fact_items else ""

        takeaway = render_inline_md(sec["bullets"].get("Takeaway", ""))
        speaker = render_inline_md(sec["bullets"].get("Speaker note", ""))
        svg_plate = build_svg_for_slide(idx)

        slides_html.append(f"""    <section class="slide{active}" data-idx="{i}">
      <div class="s-meta">
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 6A</span>
        <span class="s-tag">Materials &amp; Energy Chemistry</span>
      </div>
      <hr class="double-rule">
      <h1>{esc(sec["title"])}</h1>
      <p class="subhead">{esc(sec["subhead"])}</p>
      <div class="why-q"><strong>Why-Question:</strong> {render_inline_md(sec["why_q"])}</div>
      <div class="slide-grid">
        <div class="slide-copy">
          <p class="lead-p">{lead_p}</p>
          {f'<p class="lead-p">{second_p}</p>' if second_p else ''}
          {facts_ul}
        </div>
        <div class="slide-visual">
          {svg_plate}
        </div>
      </div>
      <div class="exec-strip"><strong>Takeaway:</strong> {takeaway}</div>
      <aside class="notes"><strong>Speaker Note:</strong> {speaker}</aside>
    </section>""")

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Trend 6A · AI-Driven Materials and Energy Chemistry · Keynote Deck</title>
  <link rel="stylesheet" href="../s2s/kit/s2s-tokens.css">
  <script defer src="../s2s/kit/s2s-jump.js"></script>
  <style>
{FONT_CSS}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; min-height:48px; padding:6px 16px; display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; letter-spacing:0.01em; color:#f4ede1; text-decoration:none; }}
    .ctrls {{ display:flex; align-items:center; gap:6px; flex-wrap:wrap; }}
    .ctrls a, .ctrls button, .ctrls select {{ font-family:var(--s2s-mono); color:#f4ede1; background:transparent; border:1px solid #6b5b4f; border-radius:var(--s2s-radius); padding:4px 8px; font-size:0.74rem; text-decoration:none; cursor:pointer; }}
    .ctrls a:hover, .ctrls button:hover {{ border-color:#e3b98f; color:#e3b98f; }}
    .ctrls button.on {{ background:var(--s2s-rust); border-color:var(--s2s-rust); color:#fbf8f2; }}
    .ctrls select {{ background:var(--s2s-espresso); max-width:190px; }}
    .prog-track {{ height:3px; background:#473d35; width:100%; }}
    .prog-fill {{ height:3px; background:var(--s2s-rust); width:8.3%; transition:width 0.2s var(--s2s-ease); }}
    .stage {{ max-width:1180px; margin:18px auto; padding:0 16px 40px; }}
    .slide {{ display:none; background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-top:4px solid var(--s2s-rust); border-radius:var(--s2s-radius); padding:22px 26px; min-height:600px; box-shadow:0 10px 26px -12px var(--s2s-plate-shadow); }}
    .slide.active {{ display:flex; flex-direction:column; justify-content:space-between; }}
    .stage.grid-mode {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:16px; max-width:1360px; }}
    .stage.grid-mode .slide {{ display:flex; flex-direction:column; min-height:auto; cursor:pointer; }}
    .stage.grid-mode .slide-grid {{ grid-template-columns:1fr; }}
    .s2s-eyebrow {{ text-transform:none; }}
    .s-meta {{ display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; color:var(--s2s-muted); }}
    .s-tag {{ font-family:var(--s2s-mono); font-size:0.72rem; background:var(--s2s-sand); color:var(--s2s-ink); padding:2px 9px; border-radius:999px; }}
    .double-rule {{ border:none; border-top:1px solid var(--s2s-line); border-bottom:1px solid var(--s2s-line); height:3px; margin:7px 0 11px; }}
    h1 {{ margin:0 0 6px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.32rem,2.3vw,1.88rem); color:var(--s2s-ink); line-height:1.18; }}
    .subhead {{ margin:0 0 10px; font-family:var(--s2s-serif); font-style:italic; font-size:0.98rem; color:var(--s2s-muted); line-height:1.4; }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:8px 12px; border-radius:4px; font-size:0.88rem; margin-bottom:14px; color:var(--s2s-ink); }}
    .slide-grid {{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.12fr); gap:20px; align-items:start; flex:1; }}
    .slide-copy {{ font-size:0.9rem; line-height:1.5; }}
    .lead-p {{ margin:0 0 10px; color:var(--s2s-ink); }}
    .fact-list {{ margin:8px 0 0; padding-left:18px; display:flex; flex-direction:column; gap:6px; font-size:0.86rem; color:var(--s2s-ink); }}
    .slide-visual {{ width:100%; }}
    .s2s-plate {{ width:100%; height:auto; display:block; border-radius:8px; }}
    .exec-strip {{ margin-top:14px; padding:9px 13px; background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); border-radius:4px; font-size:0.88rem; color:var(--s2s-ink); }}
    .notes {{ display:none; margin-top:10px; padding:10px 12px; background:var(--s2s-page); border:1px dashed var(--s2s-line); border-radius:var(--s2s-radius); font-size:0.82rem; color:var(--s2s-muted); }}
    body.show-notes .notes {{ display:block; }}
    .foot-note {{ max-width:1180px; margin:0 auto 24px; padding:0 16px; font-family:var(--s2s-mono); font-size:0.74rem; color:var(--s2s-muted); display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; }}
    @media (max-width:860px) {{ .slide-grid {{ grid-template-columns:1fr; }} .slide {{ padding:16px; min-height:auto; }} }}
    @media print {{ .topbar, .prog-track, .foot-note {{ display:none; }} .slide {{ display:block !important; page-break-after:always; min-height:auto; box-shadow:none; margin-bottom:16px; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 6A Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-6a-brief.html">Full Brief</a>
      <select id="jumpSel" aria-label="Jump to slide">
        {"".join(options_html)}
      </select>
      <button id="prevBtn" type="button" aria-label="Previous slide">&larr;</button>
      <button id="nextBtn" type="button" aria-label="Next slide">&rarr;</button>
      <button id="notesBtn" type="button">Notes</button>
      <button id="gridBtn" type="button">Grid</button>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <div class="prog-track"><div class="prog-fill" id="progFill"></div></div>
  <main class="stage" id="stage">
{chr(10).join(slides_html)}
  </main>
  <footer class="foot-note">
    <span>Draft awaiting human meaning review · Claims gated</span>
    <span>Keys: Left / Right arrows to move · N for speaker notes · G for grid</span>
  </footer>
  <script>
    (function () {{
      var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
      var sel = document.getElementById('jumpSel');
      var fill = document.getElementById('progFill');
      var stage = document.getElementById('stage');
      var notesBtn = document.getElementById('notesBtn');
      var gridBtn = document.getElementById('gridBtn');
      var cur = 0;

      function show(idx) {{
        cur = Math.max(0, Math.min(slides.length - 1, idx));
        slides.forEach(function (s, i) {{ s.classList.toggle('active', i === cur); }});
        sel.value = String(cur);
        fill.style.width = (((cur + 1) / slides.length) * 100).toFixed(1) + '%';
        if (window.history && window.history.replaceState) {{
          window.history.replaceState(null, '', '#slide-' + (cur + 1));
        }}
      }}

      var m = (window.location.hash || '').match(/slide-(\\d+)/);
      if (m) show(parseInt(m[1], 10) - 1); else show(0);

      document.getElementById('prevBtn').addEventListener('click', function () {{ show(cur - 1); }});
      document.getElementById('nextBtn').addEventListener('click', function () {{ show(cur + 1); }});
      sel.addEventListener('change', function () {{ show(parseInt(sel.value, 10)); }});
      notesBtn.addEventListener('click', function () {{
        document.body.classList.toggle('show-notes');
        notesBtn.classList.toggle('on', document.body.classList.contains('show-notes'));
      }});
      gridBtn.addEventListener('click', function () {{
        stage.classList.toggle('grid-mode');
        gridBtn.classList.toggle('on', stage.classList.contains('grid-mode'));
      }});
      slides.forEach(function (s, i) {{
        s.addEventListener('click', function () {{
          if (stage.classList.contains('grid-mode')) {{
            stage.classList.remove('grid-mode');
            gridBtn.classList.remove('on');
            show(i);
          }}
        }});
      }});
      document.addEventListener('keydown', function (e) {{
        if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT' || e.target.tagName === 'TEXTAREA')) return;
        if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {{ e.preventDefault(); show(cur + 1); }}
        else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); show(cur - 1); }}
        else if (e.key === 'Home') {{ e.preventDefault(); show(0); }}
        else if (e.key === 'End') {{ e.preventDefault(); show(slides.length - 1); }}
        else if (e.key.toLowerCase() === 'n') {{ notesBtn.click(); }}
        else if (e.key.toLowerCase() === 'g') {{ gridBtn.click(); }}
      }});
    }})();
  </script>
</body>
</html>
"""


def build_brief_html(data: dict[str, Any]) -> str:
    toc_links: list[str] = []
    sec_cards: list[str] = []

    for sec in data["sections"]:
        num = sec["num"]
        idx = sec["idx"]
        anchor = f"sec-{num}"
        toc_links.append(f'<a href="#{anchor}"><span>{num}</span> {esc(sec["title"])}</a>')

        paras_html = "".join(f'<p>{render_inline_md(p)}</p>' for p in sec["paragraphs"])
        buls_html = []
        for k in sec["bullet_order"]:
            if k == "Speaker note":
                continue
            cls = ' class="takeaway-row"' if k == "Takeaway" else ""
            buls_html.append(f'<li{cls}><strong>{esc(k)}:</strong> {render_inline_md(sec["bullets"][k])}</li>')
        svg_plate = build_svg_for_slide(idx)

        sec_cards.append(f"""    <article class="brief-sec" id="{anchor}">
      <div class="b-meta">
        <span class="s2s-eyebrow">Section {num} of 12</span>
        <a class="slide-jump" href="trend-6a-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
      </div>
      <h2>{esc(sec["title"])}</h2>
      <p class="b-subhead">{esc(sec["subhead"])}</p>
      <div class="why-q"><strong>Why-Question:</strong> {render_inline_md(sec["why_q"])}</div>
      <div class="b-figure">{svg_plate}</div>
      <div class="b-prose">{paras_html}</div>
      <ul class="b-facts">{"".join(buls_html)}</ul>
    </article>""")

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Trend 6A · AI-Driven Materials and Energy Chemistry · Executive Brief</title>
  <link rel="stylesheet" href="../s2s/kit/s2s-tokens.css">
  <script defer src="../s2s/kit/s2s-jump.js"></script>
  <style>
{FONT_CSS}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; min-height:48px; padding:6px 16px; display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; color:#f4ede1; text-decoration:none; }}
    .ctrls {{ display:flex; align-items:center; gap:6px; flex-wrap:wrap; }}
    .ctrls a, .ctrls button {{ font-family:var(--s2s-mono); color:#f4ede1; background:transparent; border:1px solid #6b5b4f; border-radius:var(--s2s-radius); padding:4px 9px; font-size:0.74rem; text-decoration:none; cursor:pointer; }}
    .ctrls a:hover, .ctrls button:hover {{ border-color:#e3b98f; color:#e3b98f; }}
    .ctrls a.primary {{ background:var(--s2s-rust); border-color:var(--s2s-rust); color:#fbf8f2; }}
    .hero {{ max-width:960px; margin:24px auto 16px; padding:24px 28px; background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-top:4px solid var(--s2s-rust); border-radius:var(--s2s-radius); }}
    .hero h1 {{ margin:6px 0 8px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.6rem,3vw,2.25rem); line-height:1.15; }}
    .hero p {{ margin:0 0 12px; color:var(--s2s-muted); font-size:1rem; line-height:1.45; }}
    .gate-pill {{ display:inline-block; font-family:var(--s2s-mono); font-size:0.74rem; background:var(--s2s-sand); color:var(--s2s-rust); padding:4px 10px; border-radius:4px; border:1px dashed var(--s2s-rust); }}
    .layout {{ max-width:960px; margin:0 auto 48px; padding:0 16px; }}
    .toc {{ background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-radius:var(--s2s-radius); padding:16px 20px; margin-bottom:20px; }}
    .s2s-eyebrow {{ text-transform:none; }}
    .toc-title {{ font-family:var(--s2s-mono); font-size:0.78rem; color:var(--s2s-rust); letter-spacing:0.06em; margin:0 0 10px; }}
    .toc-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:6px 16px; }}
    .toc-grid a {{ color:var(--s2s-ink); text-decoration:none; font-size:0.86rem; padding:4px 0; border-bottom:1px solid var(--s2s-sand); display:block; }}
    .toc-grid a:hover {{ color:var(--s2s-rust); }}
    .toc-grid a span {{ font-family:var(--s2s-mono); color:var(--s2s-rust); margin-right:6px; font-size:0.78rem; }}
    .brief-sec {{ background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-radius:var(--s2s-radius); padding:22px 26px; margin-bottom:20px; }}
    .b-meta {{ display:flex; justify-content:space-between; align-items:center; gap:8px; color:var(--s2s-muted); margin-bottom:6px; }}
    .slide-jump {{ font-family:var(--s2s-mono); font-size:0.74rem; color:var(--s2s-rust); text-decoration:none; }}
    .slide-jump:hover {{ text-decoration:underline; }}
    .brief-sec h2 {{ margin:0 0 6px; font-family:var(--s2s-serif); font-weight:400; font-size:1.45rem; line-height:1.2; }}
    .b-subhead {{ margin:0 0 12px; font-family:var(--s2s-serif); font-style:italic; color:var(--s2s-muted); font-size:0.98rem; }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:8px 12px; border-radius:4px; font-size:0.9rem; margin-bottom:14px; }}
    .b-figure {{ max-width:680px; margin:14px auto; }}
    .s2s-plate {{ width:100%; height:auto; display:block; border-radius:8px; }}
    .b-prose p {{ font-size:0.96rem; line-height:1.6; margin:0 0 12px; }}
    .b-facts {{ margin:12px 0 0; padding:0; list-style:none; display:flex; flex-direction:column; gap:8px; }}
    .b-facts li {{ background:var(--s2s-page); border:1px solid var(--s2s-line); border-radius:4px; padding:8px 12px; font-size:0.88rem; line-height:1.45; }}
    .b-facts li.takeaway-row {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); }}
    @media (max-width:640px) {{ .hero, .brief-sec {{ padding:16px; }} }}
    @media print {{ .topbar {{ display:none; }} .brief-sec {{ break-inside:avoid; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 6A Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-6a-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 6A</div>
    <h1>AI-Driven Materials and Energy Chemistry</h1>
    <p>How generative crystal models, universal atomic-force simulators, and automated furnace labs shorten the path from computer formula to verified battery and catalyst materials—and why synthesis recipes and diffraction audits still decide reality.</p>
    <span class="gate-pill">Draft awaiting human meaning review · Claims gated</span>
  </section>
  <main class="layout">
    <nav class="toc" aria-label="Sections">
      <div class="toc-title">Twelve Plain-English Sections</div>
      <div class="toc-grid">{"".join(toc_links)}</div>
    </nav>
{chr(10).join(sec_cards)}
  </main>
</body>
</html>
"""


def main() -> None:
    data = parse_dossier(SRC_MD)
    OUT_DECK.parent.mkdir(parents=True, exist_ok=True)
    OUT_DECK.write_text(build_deck_html(data), encoding="utf-8")
    OUT_BRIEF.write_text(build_brief_html(data), encoding="utf-8")
    print(f"Wrote {OUT_DECK} ({OUT_DECK.stat().st_size:,} bytes)")
    print(f"Wrote {OUT_BRIEF} ({OUT_BRIEF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
