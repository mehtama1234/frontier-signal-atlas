#!/usr/bin/env python3
"""Build Trend 2B Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-2b-photonics-and-chiplets.md

Writes:
  site/trends/trend-2b-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-2b-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-2b-photonics-and-chiplets.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-2b-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-2b-brief.html"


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
    doc_title = "Trend 2B · Moving Data With Light and Tightly Packed Chiplets"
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
  <rect x="16" y="13" width="192" height="20" rx="10" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>
  <text x="112" y="26.5" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">{esc(tag)}</text>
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
        # Slide 01: Horowitz Energy Cliff (Math vs Wire Movement)
        body = (
            '<rect x="24" y="56" width="322" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Energy Per Operation vs. Wire Distance</text>'
            # Bar 1: Local Silicon Math
            '<text x="40" y="106" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Multiply Two Numbers in Silicon</text>'
            '<rect x="40" y="114" width="248" height="16" rx="3" fill="#ece4d5"/>'
            '<rect x="40" y="114" width="10" height="16" rx="3" fill="#3a2e26"/>'
            '<text x="58" y="126" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">~0.1 picojoule</text>'
            # Bar 2: Chiplet Bridge
            '<text x="40" y="152" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Short Silicon Bridge (millimeters)</text>'
            '<rect x="40" y="160" width="248" height="16" rx="3" fill="#ece4d5"/>'
            '<rect x="40" y="160" width="44" height="16" rx="3" fill="#8f7d69"/>'
            '<text x="92" y="172" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">~0.5 picojoule/bit</text>'
            # Bar 3: Copper Circuit Board
            '<text x="40" y="198" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Copper Circuit Board (20 cm)</text>'
            '<rect x="40" y="206" width="248" height="16" rx="3" fill="#ece4d5"/>'
            '<rect x="40" y="206" width="132" height="16" rx="3" fill="#c99b6d"/>'
            '<text x="180" y="218" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">~15 picojoules/bit</text>'
            # Bar 4: Rack Cable Hop
            '<text x="40" y="244" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Rack Copper + Switch Hop</text>'
            '<rect x="40" y="252" width="248" height="16" rx="3" fill="#ece4d5"/>'
            '<rect x="40" y="252" width="244" height="16" rx="3" fill="#9b4019"/>'
            '<text x="278" y="264" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">100x–1,000x math</text>'
            # Right 2.5D stacked chip -> board -> rack
            '<text x="370" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Where Rack Watts Go</text>'
            + _iso_box(378, 96, 198, 42, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="477" y="115" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Math Core</text>'
            '<text x="477" y="130" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Fast &amp; cheap</text>'
            '<line x1="477" y1="142" x2="477" y2="164" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(378, 170, 198, 40, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="477" y="194" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Copper Board Traces</text>'
            '<line x1="477" y1="214" x2="477" y2="232" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(378, 236, 198, 40, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="477" y="255" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Rack Cable Wait</text>'
            '<text x="477" y="269" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Dominates energy</text>'
        )
        return _svg_wrap("Horowitz Energy Cliff", "Slide 01 · Wire Energy", body,
                         "Mark Horowitz (2014) showed moving data across wires costs orders of magnitude more than math.")

    if idx == 2:
        # Slide 02: Three Hard Physical Walls
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Simultaneous Physical Ceilings on AI Hardware</text>'
            # Wall 1: Copper Signal Fade
            + _iso_box(26, 88, 174, 184, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="113" y="110" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 1 · Copper</text>'
            '<text x="113" y="129" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">2-Meter Fade</text>'
            '<line x1="44" y1="210" x2="180" y2="210" stroke="#8f7d69" stroke-width="1.2"/>'
            '<path d="M46,152 C78,158 106,192 178,207" fill="none" stroke="#9b4019" stroke-width="2.6"/>'
            '<text x="113" y="226" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">224 Gb/s per lane</text>'
            '<text x="113" y="246" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="9.8">Skin effect turns fast</text>'
            '<text x="113" y="260" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="9.8">pulses into heat</text>'
            # Wall 2: Scanner Size Ceiling
            + _iso_box(222, 88, 174, 184, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="309" y="110" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 2 · Silicon</text>'
            '<text x="309" y="129" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">858 sq mm Cap</text>'
            '<rect x="262" y="144" width="94" height="62" rx="3" fill="#54493f" stroke="#e3b98f" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<circle cx="322" cy="176" r="6" fill="#9b4019"/>'
            '<text x="309" y="226" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">1 speck kills whole die</text>'
            '<text x="309" y="246" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Scanner lens caps max</text>'
            '<text x="309" y="260" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">single-chip area</text>'
            # Wall 3: Laser Heat Wear
            + _iso_box(418, 88, 174, 184, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="505" y="110" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 3 · Thermal</text>'
            '<text x="505" y="129" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">90 deg C Heat</text>'
            '<rect x="444" y="150" width="54" height="46" rx="3" fill="#3a2e26"/>'
            '<text x="471" y="177" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Hot Die</text>'
            '<path d="M503,162 Q510,173 503,184" fill="none" stroke="#e3b98f" stroke-width="1.6"/>'
            '<path d="M511,162 Q518,173 511,184" fill="none" stroke="#e3b98f" stroke-width="1.6"/>'
            '<rect x="522" y="158" width="46" height="30" rx="3" fill="#fbf8f2"/>'
            '<text x="545" y="177" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Laser</text>'
            '<text x="505" y="226" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Lifespan drops fast</text>'
            '<text x="505" y="246" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Semiconductor lasers</text>'
            '<text x="505" y="260" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">fail near hot chips</text>'
        )
        return _svg_wrap("Three Hard Physical Walls", "Slide 02 · Why It Is Hard", body,
                         "David Miller physics, scanner area limits, and laser heat wear squeeze every cluster design.")

    if idx == 3:
        # Slide 03: Chiplets on Silicon Bridges & Hybrid Copper Bonding
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Multi-Chiplet Package Cross-Section (Bridges + Hybrid Bonding)</text>'
            # Base substrate
            + _iso_box(36, 224, 532, 34, 18, "#ece4d5", "#dccfba", "#c8b8a2")
            + '<text x="302" y="245" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Package Substrate (Power &amp; Mechanical Support)</text>'
            # Fine silicon interposer / bridge
            + _iso_box(58, 182, 488, 32, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="302" y="202" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10">Fine Silicon Interposer &amp; Embedded Bridges (Universal Open Standard)</text>'
            # 4 Chiplets sitting on top
            + _iso_box(68, 102, 104, 62, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="120" y="130" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Stacked</text>'
            '<text x="120" y="146" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Memory</text>'
            + _iso_box(190, 96, 104, 68, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="242" y="128" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Compute</text>'
            '<text x="242" y="145" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Tile A</text>'
            + _iso_box(312, 96, 104, 68, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="364" y="128" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Compute</text>'
            '<text x="364" y="145" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Tile B</text>'
            + _iso_box(434, 102, 104, 62, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="486" y="130" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Stacked</text>'
            '<text x="486" y="146" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Memory</text>'
            # Direct hybrid copper micro-bonds
            '<line x1="120" y1="164" x2="120" y2="182" stroke="#9b4019" stroke-width="2" stroke-dasharray="3 2"/>'
            '<line x1="242" y1="164" x2="242" y2="182" stroke="#9b4019" stroke-width="2" stroke-dasharray="3 2"/>'
            '<line x1="364" y1="164" x2="364" y2="182" stroke="#9b4019" stroke-width="2" stroke-dasharray="3 2"/>'
            '<line x1="486" y1="164" x2="486" y2="182" stroke="#9b4019" stroke-width="2" stroke-dasharray="3 2"/>'
            '<rect x="192" y="264" width="236" height="20" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1"/>'
            '<text x="310" y="278" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Direct hybrid copper bonds · &lt;0.5 pJ/bit</text>'
        )
        return _svg_wrap("Chiplets & Hybrid Copper Bonding", "Slide 03 · Approach 1", body,
                         "Pre-tested small tiles on silicon bridges beat the 858 sq mm scanner ceiling with high yield.")

    if idx == 4:
        # Slide 04: Co-Packaged Laser Engines vs Front-Panel Pluggables
        body = (
            # Top row: Old front-panel pluggable path
            '<rect x="24" y="54" width="572" height="96" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="74" fill="#54493f" font-family="Fraunces,Georgia,serif" font-size="12">Old Path: Pluggable Modules at Rack Front Panel (High Copper Loss)</text>'
            + _iso_box(38, 90, 112, 42, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="94" y="115" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Switch Die</text>'
            '<line x1="158" y1="111" x2="346" y2="111" stroke="#8f7d69" stroke-width="3.5" stroke-dasharray="6 3"/>'
            '<text x="252" y="103" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">25 cm lossy copper + amplifiers</text>'
            + _iso_box(352, 90, 118, 42, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="411" y="115" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Front Module</text>'
            '<line x1="478" y1="111" x2="574" y2="111" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            '<text x="530" y="102" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Fiber</text>'
            # Bottom row: Co-packaged optical engine
            '<rect x="24" y="162" width="572" height="118" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.5"/>'
            '<text x="38" y="182" fill="#9b4019" font-family="Fraunces,Georgia,serif" font-size="12">Co-Packaged Path: Optical Engine Right Beside Silicon (&gt;50% Power Cut)</text>'
            + _iso_box(38, 198, 110, 48, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="93" y="226" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Switch / AI Die</text>'
            '<line x1="156" y1="222" x2="180" y2="222" stroke="#9b4019" stroke-width="3"/>'
            '<text x="168" y="212" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.5">3 mm</text>'
            + _iso_box(186, 198, 146, 48, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="259" y="219" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Optical Engine</text>'
            '<text x="259" y="235" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Modulates light</text>'
            '<line x1="340" y1="214" x2="574" y2="214" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            '<text x="458" y="206" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Data fiber out (no board copper)</text>'
            + _iso_box(426, 228, 148, 38, 8, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="500" y="250" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Cool External Laser</text>'
            '<line x1="422" y1="246" x2="342" y2="236" stroke="#3a2e26" stroke-width="1.6" stroke-dasharray="4 2" marker-end="url(#arr-dark)"/>'
            '<text x="382" y="264" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.5">Steady light in</text>'
        )
        return _svg_wrap("Co-Packaged Laser Engines", "Slide 04 · Approach 2", body,
                         "Broadcom Bailly, Nvidia Photonics, and Ayar Labs move modulators beside the die and lasers outside.")

    if idx == 5:
        # Slide 05: Tiny Tilting Mirrors (Optical Circuit Switching)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Direct Light Routing Without Electrical Conversion (Google Jupiter)</text>'
            # Left incoming racks
            + _iso_box(28, 92, 114, 40, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="85" y="116" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Rack Row A</text>'
            + _iso_box(28, 152, 114, 40, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="85" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Rack Row B</text>'
            + _iso_box(28, 212, 114, 40, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="85" y="236" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Rack Row C</text>'
            # Center 2.5D Mirror Chamber
            + _iso_box(208, 92, 198, 160, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="307" y="114" text-anchor="middle" fill="#9b4019" font-family="Fraunces,Georgia,serif" font-size="12.5">Tilting Mirror Array</text>'
            # Tilted mirrors inside chamber
            '<line x1="252" y1="138" x2="274" y2="124" stroke="#3a2e26" stroke-width="3.2"/>'
            '<line x1="252" y1="184" x2="274" y2="170" stroke="#3a2e26" stroke-width="3.2"/>'
            '<line x1="336" y1="146" x2="358" y2="160" stroke="#3a2e26" stroke-width="3.2"/>'
            '<line x1="336" y1="210" x2="358" y2="224" stroke="#3a2e26" stroke-width="3.2"/>'
            # Light beams crossing purely optically
            '<polyline points="148,112 263,131 347,217 466,232" fill="none" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            '<polyline points="148,172 263,177 347,153 466,112" fill="none" stroke="#c99b6d" stroke-width="2.4" marker-end="url(#arr-dark)"/>'
            '<line x1="148" y1="232" x2="208" y2="232" stroke="#8f7d69" stroke-width="1.6" stroke-dasharray="4 3"/>'
            '<text x="307" y="242" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Zero electrical chips in path</text>'
            # Right outgoing racks
            + _iso_box(474, 92, 114, 40, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="531" y="116" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Target Row 1</text>'
            + _iso_box(474, 152, 114, 40, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="531" y="176" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Spare Row 2</text>'
            + _iso_box(474, 212, 114, 40, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="531" y="236" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Target Row 3</text>'
            '<text x="309" y="278" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.2">Speed-agnostic · Routes around failed racks in milliseconds</text>'
        )
        return _svg_wrap("Optical Circuit Switching", "Slide 05 · Approach 3", body,
                         "Tilting mirrors steer raw light directly between fibers, slashing switch wattage and transceivers.")

    if idx == 6:
        # Slide 06: Four Current Research Failure Modes (2x2 2.5D grid)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Stubborn Physics &amp; Factory Yield Gates</text>'
            # Card 1: Laser & Ring Heat Drift
            + _iso_box(28, 86, 268, 84, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="44" y="108" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Gate 1 · Thermal</text>'
            '<text x="44" y="128" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Laser &amp; Ring Heat Drift</text>'
            '<text x="44" y="148" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Small temperature swings shift tuned</text>'
            '<text x="44" y="162" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">silicon rings off their light color.</text>'
            # Card 2: Fiber Alignment Yield
            + _iso_box(316, 86, 268, 84, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="332" y="108" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Gate 2 · Assembly</text>'
            '<text x="332" y="128" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Sub-Micron Fiber Yield</text>'
            '<text x="332" y="148" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Dust or tiny alignment slips leak light</text>'
            '<text x="332" y="162" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">and cut factory assembly yield.</text>'
            # Card 3: Package Warpage
            + _iso_box(28, 190, 268, 84, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="44" y="212" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Gate 3 · Mechanical</text>'
            '<text x="44" y="232" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Organic Package Warpage</text>'
            '<text x="44" y="252" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Wide plastic substrates bow under heat</text>'
            '<text x="44" y="266" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">and crack fine solder and fiber joints.</text>'
            # Card 4: Optical Memory Delay
            + _iso_box(316, 190, 268, 84, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="332" y="212" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Gate 4 · Timing</text>'
            '<text x="332" y="232" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Optical Memory Wait Time</text>'
            '<text x="332" y="252" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Converting memory reads to light adds</text>'
            '<text x="332" y="266" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">delay on tiny random lookups.</text>'
        )
        return _svg_wrap("Where Current Research Breaks", "Slide 06 · Failure Modes", body,
                         "Heat drift, micron fiber alignment, warpage, and memory wait time gate mass volume.")

    if idx == 7:
        # Slide 07: Startup & Industry Landscape (3 Pillars)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Hardware Layers Powering Optical &amp; Chiplet Clusters</text>'
            # Pillar 1: Optical Engines
            + _iso_box(26, 90, 174, 182, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="113" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Layer 1</text>'
            '<text x="113" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Optical Engines</text>'
            '<line x1="46" y1="146" x2="180" y2="146" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="113" y="168" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Ayar Labs · Lightmatter</text>'
            '<text x="113" y="185" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Celestial AI · Enosemi</text>'
            '<text x="113" y="212" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Broadcom Bailly</text>'
            '<text x="113" y="229" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Nvidia Photonics</text>'
            '<text x="113" y="254" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Light beside silicon</text>'
            # Pillar 2: Chiplet Links
            + _iso_box(222, 90, 174, 182, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="309" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Layer 2</text>'
            '<text x="309" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Chiplet Links</text>'
            '<line x1="242" y1="146" x2="376" y2="146" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="309" y="168" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Eliyan</text>'
            '<text x="309" y="185" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Dense standard-board links</text>'
            '<text x="309" y="212" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Blue Cheetah</text>'
            '<text x="309" y="229" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Low-power analog links</text>'
            '<text x="309" y="254" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Open chiplet standard</text>'
            # Pillar 3: Foundry Packaging
            + _iso_box(418, 90, 174, 182, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="505" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Layer 3</text>'
            '<text x="505" y="134" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Foundry Lines</text>'
            '<line x1="438" y1="146" x2="572" y2="146" stroke="#dccfba"/>'
            '<text x="505" y="168" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Taiwan Semiconductor</text>'
            '<text x="505" y="185" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Silicon interposers</text>'
            '<text x="505" y="212" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Hybrid Bonding</text>'
            '<text x="505" y="229" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Optical wafer integration</text>'
            '<text x="505" y="254" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Global supply gate</text>'
        )
        return _svg_wrap("Startup & Industry Landscape", "Slide 07 · Market Map", body,
                         "Optical engines, dense chiplet links, and foundry packaging lines each control one vital layer.")

    if idx == 8:
        # Slide 08: Crowded Pluggables vs Open Thermal-Optical Co-Design
        body = (
            '<rect x="24" y="56" width="572" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="80" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Pricing Power: Standard Pluggables vs. Optical Test &amp; Co-Design</text>'
            '<line x1="66" y1="242" x2="564" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="66" y1="100" x2="66" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="315" y="264" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Time &amp; optical lane density per package (2025 to 2030)</text>'
            # Falling commodity curve
            '<path d="M74,118 C186,130 326,184 554,224" fill="none" stroke="#8f7d69" stroke-width="2.6" stroke-dasharray="6 4"/>'
            '<circle cx="554" cy="224" r="4.5" fill="#8f7d69"/>'
            '<text x="326" y="218" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.2">Standard pluggable transceivers (price war)</text>'
            # Rising open-gap curve
            '<path d="M74,218 C192,196 340,144 554,108" fill="none" stroke="#9b4019" stroke-width="3.2"/>'
            '<circle cx="554" cy="108" r="5" fill="#9b4019"/>'
            '<text x="296" y="114" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Wafer optical test, fiber yield &amp; co-design</text>'
            # Crossover callout
            '<circle cx="246" cy="166" r="6" fill="#3a2e26"/>'
            '<line x1="246" y1="172" x2="246" y2="242" stroke="#3a2e26" stroke-width="1" stroke-dasharray="3 3"/>'
            '<text x="258" y="162" text-anchor="start" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Margin shift</text>'
        )
        return _svg_wrap("Crowded Modules vs. Open Gaps", "Slide 08 · Capital vs. Gaps", body,
                         "Standard pluggables compress on price while wafer-level optical test and co-design gain value.")

    if idx == 9:
        # Slide 09: Patent Seams (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Optical Art vs. Coupled Thermal-Optical Seams</text>'
            # Open public base
            + _iso_box(34, 214, 536, 48, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Public Prior Art · Basic Silicon Waveguides &amp; Silicon Interposers</text>'
            '<text x="302" y="252" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Openly published · Broad optical claims do not hold up</text>'
            # Three defensible rust seams stacked above
            + _iso_box(34, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="117" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 1</text>'
            '<text x="117" y="152" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Thermal-Aware</text>'
            '<text x="117" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Optical Routing</text>'
            + _iso_box(218, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="301" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 2</text>'
            '<text x="301" y="152" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Chiplet Boundary</text>'
            '<text x="301" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Health Monitor</text>'
            + _iso_box(402, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="485" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 3</text>'
            '<text x="485" y="152" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">External-Laser</text>'
            '<text x="485" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Live Failover</text>'
            # Status stamp
            '<rect x="382" y="54" width="212" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="488" y="70" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
        )
        return _svg_wrap("Coupled Optical & Chiplet Seams", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): coupled heat-light seams beat broad claims.")

    if idx == 10:
        # Slide 10: Course 13 What We Built & Verified
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Course 13 Open Guide, Energy Simulator &amp; Fingerprinted Sources</text>'
            + _iso_box(30, 94, 256, 114, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="158" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Course 13 Guide</text>'
            '<text x="158" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">10 Plain Chapters</text>'
            '<text x="158" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Wire cliff · Chiplets · Copper fade</text>'
            '<text x="158" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Audio brief · 1-page cheat sheet</text>'
            + _iso_box(322, 94, 256, 114, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="450" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Interactive Lab</text>'
            '<text x="450" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Copper vs. Laser</text>'
            '<text x="450" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Live energy &amp; reach sliders</text>'
            '<text x="450" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Mastery check · Source hashes</text>'
            # Bottom verification seal
            '<rect x="30" y="228" width="558" height="44" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="309" y="248" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Every primary reference carries a cryptographic source fingerprint</text>'
            '<text x="309" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.3">Honest engineering record · Zero invented or unverified vanity scores</text>'
        )
        return _svg_wrap("Course 13 Built & Verified", "Slide 10 · Built Proof", body,
                         "Open plain-English chapters, interactive copper-vs-laser sliders, and fingerprinted sources.")

    if idx == 11:
        # Slide 11: 3-5 Year Outlook (Glass Substrates & Optical Memory Pools)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">From Switch Optics to Optical Memory Fabrics (2026–2031)</text>'
            # Stage 1
            + _iso_box(28, 174, 166, 92, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="111" y="198" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Today · Switches</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Switch Optics</text>'
            '<text x="111" y="242" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Co-packaged rack switches</text>'
            '<line x1="206" y1="200" x2="224" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 2
            + _iso_box(224, 132, 166, 134, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">2027–2029 · Flat</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Glass Substrates</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Flat glass package cores</text>'
            '<text x="307" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Optics on compute dies</text>'
            '<text x="307" y="244" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Tighter fiber alignment</text>'
            '<line x1="402" y1="158" x2="420" y2="136" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 3
            + _iso_box(420, 90, 166, 176, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="503" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">2029–2031 · Rows</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Memory Fabrics</text>'
            '<text x="503" y="162" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Optical memory pools</text>'
            '<text x="503" y="182" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Wafer-scale chiplets</text>'
            '<text x="503" y="202" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Cross-rack light fabric</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Server row as 1 chip</text>'
        )
        return _svg_wrap("2027–2031 Optical Fabric Wave", "Slide 11 · 5-Year Outlook", body,
                         "Flat glass substrates and optical memory pools turn entire server rows into one machine.")

    # Slide 12: Ten-Minute Compute-Bound vs Wire-Bound Disproof Test
    body = (
        '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Ten-Minute Cluster Audit: Compute-Bound or Wire-Bound?</text>'
        + _iso_box(28, 96, 166, 132, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="111" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Step 1 · 3 Mins</text>'
        '<text x="111" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Math Active %</text>'
        '<text x="111" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Log real math-core</text>'
        '<text x="111" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">activity on live job</text>'
        '<text x="111" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Spot idle gaps</text>'
        '<line x1="204" y1="162" x2="222" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(226, 96, 166, 132, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="309" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Step 2 · 4 Mins</text>'
        '<text x="309" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Wire Wait Split</text>'
        '<text x="309" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Compare math time</text>'
        '<text x="309" y="186" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">vs. collective sync</text>'
        '<text x="309" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">&gt;30% = Wire-bound</text>'
        '<line x1="402" y1="162" x2="420" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(424, 96, 166, 132, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="122" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Step 3 · 3 Mins</text>'
        '<text x="507" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Cable Watt Share</text>'
        '<text x="507" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Read rack switch +</text>'
        '<text x="507" y="186" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">module power meters</text>'
        '<text x="507" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Fix wires first</text>'
        '<rect x="28" y="244" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">When wires set the pace, tighter chiplets and optical links beat faster math chips every time.</text>'
    )
    return _svg_wrap("Ten-Minute Wire Audit", "Slide 12 · Disproof Test", body,
                     "Check math activity, wire-sync wait share, and rack cable wattage before buying faster chips.")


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 2B</span>
        <span class="s-tag">Light &amp; Tightly Packed Chiplets</span>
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
  <title>Trend 2B · Moving Data With Light and Tightly Packed Chiplets · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 2B Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-2b-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-2b-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 2B · Moving Data With Light and Tightly Packed Chiplets · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 2B Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-2b-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 2B</div>
    <h1>Moving Data With Light and Tightly Packed Chiplets</h1>
    <p>Why moving numbers across copper wires now burns more power than doing the math inside silicon—and how silicon bridges, co-packaged laser engines, and optical mirror switches break the wire wall.</p>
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
