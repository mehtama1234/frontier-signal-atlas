#!/usr/bin/env python3
"""Build Trend 2A Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-2a-high-voltage-racks-and-liquid-cooling.md

Writes:
  site/trends/trend-2a-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-2a-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-2a-high-voltage-racks-and-liquid-cooling.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-2a-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-2a-brief.html"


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
    doc_title = "Trend 2A · High-Voltage Racks, Liquid Cooling, and Grid-Aware Data Centers"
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
  <rect x="16" y="13" width="188" height="20" rx="10" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>
  <text x="110" y="26.5" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">{esc(tag)}</text>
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
        # Slide 01: Cabinet Power Surge vs 48-Volt Copper & Air Limits
        body = (
            '<rect x="24" y="56" width="298" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Power Inside One Same-Size Cabinet</text>'
            # Three 2.5D rising power bars
            + _iso_box(48, 222, 54, 24, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="75" y="214" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">10</text>'
            '<text x="75" y="262" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">2015 Rack</text>'
            + _iso_box(136, 152, 54, 94, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="163" y="142" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">120</text>'
            '<text x="163" y="262" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10">Today AI</text>'
            + _iso_box(224, 114, 54, 132, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="251" y="102" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">250–1,000</text>'
            '<text x="251" y="262" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Next Wave</text>'
            '<text x="172" y="274" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="8.5">(kilowatts per steel cabinet)</text>'
            # Right: 2.5D Overloaded Cabinet
            '<text x="346" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two Walls Hit Together</text>'
            + _iso_box(352, 94, 224, 78, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="464" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">48-Volt Copper Bars</text>'
            '<text x="464" y="141" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Huge current heats thick slabs</text>'
            '<text x="464" y="158" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Wastes megawatts in metal</text>'
            + _iso_box(352, 192, 224, 78, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="464" y="220" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Forced Room Air Fans</text>'
            '<text x="464" y="239" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Cannot carry heat past 50 kilowatts</text>'
            '<text x="464" y="256" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Hot spots slow down chips</text>'
        )
        return _svg_wrap("Cabinet Power vs. Copper & Air", "Slide 01 · The Problem", body,
                         "Same floor footprint, over ten times the power: 48-volt bars glow warm and fans hit a wall.")

    if idx == 2:
        # Slide 02: Three Colliding Physical Clocks (Current Squared, Water, Grid Years)
        body = (
            # Left: Squared-current heat curve
            '<rect x="24" y="56" width="268" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Wire Heat Grows With Current Squared</text>'
            '<line x1="56" y1="238" x2="270" y2="238" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="56" y1="98" x2="56" y2="238" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="163" y="260" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Electrical current in copper bar</text>'
            '<path d="M62,232 Q155,222 262,108" fill="none" stroke="#9b4019" stroke-width="3"/>'
            '<circle cx="152" cy="204" r="4.5" fill="#3a2e26"/>'
            '<text x="112" y="196" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9">1x current</text>'
            '<circle cx="246" cy="126" r="5" fill="#9b4019"/>'
            '<text x="168" y="122" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">2x current = 4x heat</text>'
            # Right: Mismatched physical clocks
            '<text x="316" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Six-Month Chips vs. Seven-Year Grids</text>'
            + _iso_box(318, 94, 96, 36, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="366" y="116" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">New Chips</text>'
            '<text x="430" y="116" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">6 to 18 months</text>'
            + _iso_box(318, 146, 152, 36, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="394" y="168" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Server Hall Shell</text>'
            '<text x="486" y="168" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">18 months</text>'
            + _iso_box(318, 198, 258, 40, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="447" y="217" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Transformers &amp; Power Lines</text>'
            '<text x="447" y="232" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">5 to 7 years + local water caps</text>'
            '<rect x="318" y="252" width="272" height="26" rx="4" fill="#ece4d5" stroke="#dccfba"/>'
            '<text x="454" y="269" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Grid hardware sets the true campus calendar</text>'
        )
        return _svg_wrap("Three Colliding Physical Limits", "Slide 02 · Why It Is Hard", body,
                         "Squared-current copper loss, local water caps, and five-to-seven-year grid waits collide.")

    if idx == 3:
        # Slide 03: 48-Volt vs 800-Volt Direct-Current Rack Power Shift
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Same Megawatt Load: 48 Volts vs. 800 Volts Direct Current</text>'
            # Top row: Old 48-volt path
            + _iso_box(28, 86, 134, 64, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="95" y="112" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">48-Volt Path</text>'
            '<text x="95" y="130" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">High current</text>'
            # Thick copper bar
            '<rect x="174" y="102" width="236" height="32" rx="4" fill="#9b4019" stroke="#3a2e26" stroke-width="1.2"/>'
            '<text x="292" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Massive Copper Slab · Heavy Heat Loss</text>'
            '<line x1="414" y1="118" x2="442" y2="118" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            + _iso_box(448, 86, 138, 64, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="517" y="112" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Overheated Rack</text>'
            '<text x="517" y="130" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Multi-stage losses</text>'
            # Bottom row: New 800-volt direct-current path
            + _iso_box(28, 184, 134, 68, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="95" y="210" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">800-Volt Direct</text>'
            '<text x="95" y="228" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">16x+ less current</text>'
            # Lean rail
            '<rect x="174" y="211" width="236" height="12" rx="3" fill="#3a2e26"/>'
            '<text x="292" y="202" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Lean High-Voltage Rail · Minimal Copper Heat</text>'
            '<line x1="414" y1="217" x2="442" y2="217" stroke="#3a2e26" stroke-width="2.4" marker-end="url(#arr-dark)"/>'
            + _iso_box(448, 184, 138, 68, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="517" y="210" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Chip-Side Step</text>'
            '<text x="517" y="228" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">250 to 1,000 k-watts</text>'
            '<text x="310" y="274" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Needs arc-safe breakers and stricter insulation for technician safety</text>'
        )
        return _svg_wrap("800-Volt Direct-Current Rack Shift", "Slide 03 · Approach 1", body,
                         "Raising voltage from 48 to 800 volts cuts current over sixteenfold and shrinks copper bars.")

    if idx == 4:
        # Slide 04: Direct-to-Chip Cold Plates & Zero-Evaporation Warm Water
        body = (
            # Left: Cubic fan power curve vs 40-50 kilowatt wall
            '<rect x="24" y="56" width="248" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12">Air Wall at 40–50 Kilowatts</text>'
            '<line x1="50" y1="236" x2="252" y2="236" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="50" y1="100" x2="50" y2="236" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="142" y1="100" x2="142" y2="236" stroke="#9b4019" stroke-width="1.4" stroke-dasharray="4 3"/>'
            '<text x="148" y="114" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Air wall</text>'
            '<path d="M56,228 C110,224 148,196 240,108" fill="none" stroke="#9b4019" stroke-width="2.8"/>'
            '<text x="152" y="256" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Rack heat (2x airflow = 8x fan power)</text>'
            # Right: Closed warm-water loop flow
            '<text x="296" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Closed-Loop Warm-Water Path</text>'
            + _iso_box(298, 94, 130, 68, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="363" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Chip Cold Plate</text>'
            '<text x="363" y="140" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Direct or boiling</text>'
            '<line x1="440" y1="128" x2="466" y2="128" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(472, 94, 120, 68, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="532" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Dry Cooler</text>'
            '<text x="532" y="140" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">45 to 60 deg C</text>'
            # Closed loop return
            '<path d="M532,166 L532,202 L363,202 L363,168" fill="none" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            '<rect x="298" y="216" width="298" height="54" rx="6" fill="#ece4d5" stroke="#dccfba"/>'
            '<text x="447" y="238" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Zero Evaporative Water Loss</text>'
            '<text x="447" y="256" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Water holds 3,000x+ more heat per liter than air</text>'
        )
        return _svg_wrap("Cold Plates & Zero-Evaporation Loops", "Slide 04 · Approach 2", body,
                         "Warm-water cold plates cool 120-kilowatt racks quietly and reject heat without spray towers.")

    if idx == 5:
        # Slide 05: Three-Timescale Grid Buffers & Flexible Scheduling
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Matching Each Power Swing to the Right Physical Buffer</text>'
            # Layer 1: Milliseconds
            + _iso_box(28, 94, 168, 128, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="112" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Milliseconds</text>'
            '<text x="112" y="140" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Rack Capacitors</text>'
            '<text x="112" y="164" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Absorb synchronized</text>'
            '<text x="112" y="180" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">training step spikes</text>'
            '<text x="112" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Inside server hall</text>'
            '<line x1="206" y1="158" x2="222" y2="158" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Layer 2: Minutes
            + _iso_box(226, 94, 168, 128, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="310" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Minutes</text>'
            '<text x="310" y="140" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Campus Batteries</text>'
            '<text x="310" y="164" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Bridge multi-minute</text>'
            '<text x="310" y="180" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">dips and generator starts</text>'
            '<text x="310" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">At substation fence</text>'
            '<line x1="404" y1="158" x2="420" y2="158" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Layer 3: Peak Hours
            + _iso_box(424, 94, 168, 128, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="508" y="118" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Peak Hours</text>'
            '<text x="508" y="140" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Flexible Pacing</text>'
            '<text x="508" y="164" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Trim non-urgent</text>'
            '<text x="508" y="180" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">training by 25%+</text>'
            '<text x="508" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Years faster hookup</text>'
            # Bottom field trial ribbon
            '<rect x="28" y="242" width="564" height="34" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="310" y="263" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Electric Power Research Institute &amp; Emerald AI trials proved 25%+ live peak load reduction</text>'
        )
        return _svg_wrap("Three-Timescale Grid Buffering", "Slide 05 · Approach 3", body,
                         "Capacitors catch milliseconds, batteries cover minutes, and flexible pacing trims summer peaks.")

    if idx == 6:
        # Slide 06: Four Field Failure Modes (2x2 Grid)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Real Failure Modes That Break Production Campuses</text>'
            # Top-Left
            + _iso_box(28, 86, 268, 82, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="46" y="110" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Failure 1 · Inside Silicon</text>'
            '<text x="46" y="130" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Microfluidic Channel Clogging</text>'
            '<text x="46" y="150" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Tiny particles block narrow channels and overheat chips</text>'
            # Top-Right
            + _iso_box(318, 86, 268, 82, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="336" y="110" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Failure 2 · Rack Maintenance</text>'
            '<text x="336" y="130" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Coolant Leaks &amp; Tray Swaps</text>'
            '<text x="336" y="150" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Worn quick-disconnects drip and slow field repairs</text>'
            # Bottom-Left
            + _iso_box(28, 188, 268, 82, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="46" y="212" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Failure 3 · Regional Grid</text>'
            '<text x="46" y="232" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Voltage-Dip Load Trips</text>'
            '<text x="46" y="252" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Abrupt megawatt drops shake nearby utility feeders</text>'
            # Bottom-Right
            + _iso_box(318, 188, 268, 82, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="336" y="212" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Failure 4 · Supply Chain</text>'
            '<text x="336" y="232" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">3-to-5-Year Transformer Waits</text>'
            '<text x="336" y="252" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Scarce electrical steel leaves finished halls dark</text>'
        )
        return _svg_wrap("Where Current Systems Still Break", "Slide 06 · Failure Modes", body,
                         "Real deployments fail at clogs, drips, voltage-dip trips, and transformer backlogs.")

    if idx == 7:
        # Slide 07: Startup & Industry Landscape (3 Physical Layers)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Physical Layers Across Incumbents and Startups</text>'
            # Pillar 1
            + _iso_box(28, 90, 174, 178, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="115" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Layer 1 · Cooling</text>'
            '<text x="115" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Chip to Rack</text>'
            '<line x1="46" y1="145" x2="184" y2="145" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="115" y="167" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Vertiv</text>'
            '<text x="115" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">800V power &amp; chillers</text>'
            '<text x="115" y="205" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">LiquidStack &amp; JetCool</text>'
            '<text x="115" y="220" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Two-phase &amp; micro-jets</text>'
            '<text x="115" y="243" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Corintis</text>'
            '<text x="115" y="257" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Silicon microfluidics</text>'
            # Pillar 2
            + _iso_box(222, 90, 174, 178, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="309" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Layer 2 · Sites</text>'
            '<text x="309" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Flexible Campuses</text>'
            '<line x1="240" y1="145" x2="378" y2="145" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="309" y="167" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Crusoe</text>'
            '<text x="309" y="182" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Stranded &amp; clean power</text>'
            '<text x="309" y="205" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Verrus</text>'
            '<text x="309" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Grid-flexible campuses</text>'
            '<text x="309" y="243" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Emerald AI</text>'
            '<text x="309" y="257" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Grid-aware job pacing</text>'
            # Pillar 3
            + _iso_box(416, 90, 174, 178, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="503" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Layer 3 · Buffers</text>'
            '<text x="503" y="134" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">On-Site Storage</text>'
            '<line x1="434" y1="145" x2="572" y2="145" stroke="#dccfba"/>'
            '<text x="503" y="176" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Exowatt</text>'
            '<text x="503" y="192" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Modular thermal power</text>'
            '<text x="503" y="224" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Redwood Materials</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Grid battery buffers</text>'
        )
        return _svg_wrap("Industry & Startup Landscape", "Slide 07 · Market Map", body,
                         "Winners combine physical heat or power breakthroughs with bankable field service.")

    if idx == 8:
        # Slide 08: Capital Crowding vs Open Control Software Gap
        body = (
            '<rect x="24" y="56" width="572" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="80" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Margin Shift: Commodity Rack Hardware vs. Coupled Control Software</text>'
            '<line x1="66" y1="242" x2="564" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="66" y1="100" x2="66" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="315" y="264" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Standardization &amp; campus density over time (2025 to 2030)</text>'
            # Falling commodity hardware curve
            '<path d="M74,118 C185,128 320,184 554,224" fill="none" stroke="#8f7d69" stroke-width="2.6" stroke-dasharray="6 4"/>'
            '<circle cx="554" cy="224" r="4.5" fill="#8f7d69"/>'
            '<text x="320" y="218" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.2">Generic racks, coolant pipes &amp; basic cold plates (crowded)</text>'
            # Rising coupled control curve
            '<path d="M74,218 C190,196 340,146 554,108" fill="none" stroke="#9b4019" stroke-width="3.2"/>'
            '<circle cx="554" cy="108" r="5" fill="#9b4019"/>'
            '<text x="292" y="114" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Heat-coupled power, cooling &amp; job control (open gap)</text>'
            '<circle cx="244" cy="164" r="6" fill="#3a2e26"/>'
            '<line x1="244" y1="170" x2="244" y2="242" stroke="#3a2e26" stroke-width="1" stroke-dasharray="3 3"/>'
            '<text x="256" y="160" text-anchor="start" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Value crossover</text>'
        )
        return _svg_wrap("Crowded Metal vs. Open Control Seam", "Slide 08 · Capital vs. Gaps", body,
                         "Standard sheet metal commoditizes fast; real-time power-cooling-job control stays wide open.")

    if idx == 9:
        # Slide 09: Patent & Defensibility Boundaries (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Hardware Prior Art vs. Cross-Layer Control Seams</text>'
            '<rect x="382" y="54" width="212" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="488" y="70" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
            # Two concrete seams stacked above public base
            + _iso_box(34, 102, 256, 90, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="162" y="128" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Control Seam 1</text>'
            '<text x="162" y="149" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Heat-Driven Power Shifting</text>'
            '<text x="162" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Shift memory &amp; compute off hot trays</text>'
            + _iso_box(314, 102, 256, 90, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="442" y="128" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Control Seam 2</text>'
            '<text x="442" y="149" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Zero-Evaporation Water Loop</text>'
            '<text x="442" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Co-tune dry coolers, flow &amp; batteries</text>'
            # Public prior art base
            + _iso_box(34, 214, 536, 50, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Public Prior Art · 800-Volt Busbars &amp; Standard Cold Plates</text>'
            '<text x="302" y="253" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Openly published in Open Compute Project specs · Not defensible broadly</text>'
        )
        return _svg_wrap("Defensible Cross-Layer Control Seams", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): protect concrete sensor-to-scheduler seams.")

    if idx == 10:
        # Slide 10: What We Built & Verified (Course 12)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Course 12: Open First-Principles Guide, Simulator &amp; Source Ledger</text>'
            + _iso_box(30, 94, 256, 114, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="158" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Course 12 Curriculum</text>'
            '<text x="158" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">10 Plain-English Chapters</text>'
            '<text x="158" y="164" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">800-volt racks · Liquid cooling</text>'
            '<text x="158" y="182" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Grid swings · Mastery check</text>'
            + _iso_box(322, 94, 256, 114, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="450" y="120" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Interactive &amp; Verified</text>'
            '<text x="450" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Rack &amp; Thermal Lab</text>'
            '<text x="450" y="164" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Live copper-loss &amp; fan sliders</text>'
            '<text x="450" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Cryptographic file fingerprints</text>'
            '<rect x="30" y="228" width="558" height="44" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="309" y="248" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Strict separation: Published national lab reports vs. local browser checks</text>'
            '<text x="309" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.3">Honest engineering ledger · Zero synthetic or invented benchmark scores</text>'
        )
        return _svg_wrap("What We Built and Verified", "Slide 10 · Built Proof", body,
                         "Course 12 pairs ten plain-English chapters with live rack calculators and pinned sources.")

    if idx == 11:
        # Slide 11: [3-5 Year Outlook] 2027-2031 Buildout Staircase
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three-to-Five-Year Infrastructure Roadmap (2027–2031)</text>'
            # Step 1
            + _iso_box(28, 174, 166, 92, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="111" y="198" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Today · 120 k-watts</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Bolted Plates</text>'
            '<text x="111" y="242" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Warm-water cold plates</text>'
            '<line x1="206" y1="200" x2="224" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Step 2
            + _iso_box(224, 132, 166, 134, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">2027–2029 · 600 k-watts</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">800-Volt Rows</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">High-voltage direct rails</text>'
            '<text x="307" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Two-phase &amp; dry coolers</text>'
            '<text x="307" y="242" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Campus battery yards</text>'
            '<line x1="402" y1="158" x2="420" y2="136" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Step 3
            + _iso_box(420, 90, 166, 176, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="503" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">2029–2031 · 1 Megawatt</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Unified Machine</text>'
            '<text x="503" y="162" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Chip-embedded liquid</text>'
            '<text x="503" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Co-located firm power</text>'
            '<text x="503" y="202" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Utility-grade flexibility</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Zero-evaporation sites</text>'
        )
        return _svg_wrap("2027–2031 Infrastructure Wave", "Slide 11 · 5-Year Outlook", body,
                         "Megawatt cabinets, chip-embedded cooling, and co-located clean power merge by 2031.")

    # Slide 12: One-Hour Buyer Disproof Test (Four Concrete Gates)
    body = (
        '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">One-Hour Buyer Audit: Four Physical Gates</text>'
        + _iso_box(24, 96, 130, 128, 12, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="89" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Gate 1</text>'
        '<text x="89" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Water + Power</text>'
        '<text x="89" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Full-chain water</text>'
        '<text x="89" y="182" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">plus site power</text>'
        '<text x="89" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">No hidden spray</text>'
        + _iso_box(168, 96, 130, 128, 12, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="233" y="120" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Gate 2</text>'
        '<text x="233" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Full-Load Loss</text>'
        '<text x="233" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Measured copper</text>'
        '<text x="233" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">and arc safety</text>'
        '<text x="233" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">At 250+ k-watts</text>'
        + _iso_box(312, 96, 130, 128, 12, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="377" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Gate 3</text>'
        '<text x="377" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Live Tray Swap</text>'
        '<text x="377" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Watch real swap</text>'
        '<text x="377" y="182" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">with couplings</text>'
        '<text x="377" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Zero drips</text>'
        + _iso_box(456, 96, 130, 128, 12, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="521" y="120" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Gate 4</text>'
        '<text x="521" y="142" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Grid Ride-Thru</text>'
        '<text x="521" y="166" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Sub-second dip</text>'
        '<text x="521" y="182" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">buffer logs</text>'
        '<text x="521" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Pass all 4 = Buy</text>'
        '<rect x="24" y="244" width="568" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="308" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Power, cooling, water, and grid timing form one chain; audit all four before signing.</text>'
    )
    return _svg_wrap("One-Hour Buyer Audit", "Slide 12 · Disproof Test", body,
                     "Audit full-chain water, full-load copper loss, drip-free swaps, and grid ride-through logs.")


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 2A</span>
        <span class="s-tag">High-Voltage Racks &amp; Liquid Cooling</span>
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
  <title>Trend 2A · High-Voltage Racks, Liquid Cooling, and Grid-Aware Data Centers · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 2A Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-2a-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-2a-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 2A · High-Voltage Racks, Liquid Cooling, and Grid-Aware Data Centers · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 2A Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-2a-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 2A</div>
    <h1>High-Voltage Racks, Liquid Cooling, and Grid-Aware Data Centers</h1>
    <p>How 800-volt direct-current racks, closed-loop warm-water cold plates, and grid-flexible compute pacing break the copper, thermal, and utility walls gating modern AI.</p>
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
