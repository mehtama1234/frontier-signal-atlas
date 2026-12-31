#!/usr/bin/env python3
"""Build Trend 5C Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-5c-hardware-and-code-codesign.md

Writes:
  site/trends/trend-5c-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-5c-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-5c-hardware-and-code-codesign.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-5c-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-5c-brief.html"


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
    doc_title = "Trend 5C · Quantum Hardware and Code Co-Design"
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
        # Slide 01: Flat Nearest-Neighbor Overhead Wall (1,000 physical -> 1 logical)
        grid_cells = []
        for r in range(6):
            for c in range(6):
                gx = 42 + c * 32
                gy = 86 + r * 26
                fill = "#ece4d5" if (r + c) % 2 == 0 else "#dccfba"
                if r in (2, 3) and c in (2, 3):
                    fill = "#9b4019"
                grid_cells.append(f'<rect x="{gx}" y="{gy}" width="28" height="22" rx="2" fill="{fill}" stroke="#8f7d69" stroke-width="0.9"/>')
        body = (
            '<rect x="24" y="54" width="234" height="226" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="74" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Flat Nearest-Neighbor Patch</text>'
            + "".join(grid_cells)
            + '<text x="141" y="262" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">~1,000 physical = 1 logical unit</text>'
            # Right side: Scale Wall comparison
            '<rect x="278" y="54" width="320" height="226" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="294" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Hardware Overhead Wall</text>'
            '<text x="294" y="104" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Flat Grid Factoring (Gidney &amp; Ekera 2021)</text>'
            '<rect x="294" y="112" width="280" height="24" rx="3" fill="#9b4019"/>'
            '<text x="434" y="128" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">~20,000,000 physical units · 8 hours</text>'
            '<text x="294" y="162" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Flat Grid Chemistry (200 Logical Units)</text>'
            '<rect x="294" y="170" width="160" height="24" rx="3" fill="#3a2e26"/>'
            '<text x="374" y="186" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">~200,000 physical units</text>'
            '<text x="294" y="220" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Co-Designed Compact Code Target (~10x Less)</text>'
            '<rect x="294" y="228" width="54" height="24" rx="3" fill="#e3b98f" stroke="#9b4019" stroke-width="1.2"/>'
            '<text x="358" y="244" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">~20,000 physical units</text>'
        )
        return _svg_wrap("Flat-Grid Overhead Wall", "Slide 01 · The Problem", body,
                         "Nearest-neighbor grids spend roughly 1,000 physical parts to protect a single logical unit.")

    if idx == 2:
        # Slide 02: Four Competing Physical Constraints
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Physical Walls Blocking Easy Long-Range Links</text>'
            + _iso_box(28, 82, 264, 82, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="160" y="106" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Wall 1 · Solid Chips</text>'
            '<text x="160" y="126" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Fridge Wiring Heat</text>'
            '<text x="160" y="146" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Microwatt cold stage · Crossing-wire bleed</text>'
            + _iso_box(316, 82, 264, 82, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="448" y="106" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Wall 2 · Movable Matter</text>'
            '<text x="448" y="126" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Slow Atom Travel</text>'
            '<text x="448" y="146" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Hundreds of microseconds per move</text>'
            + _iso_box(28, 186, 264, 82, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="160" y="210" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Wall 3 · Optical Light</text>'
            '<text x="160" y="230" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Fiber Photon Loss</text>'
            '<text x="160" y="250" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Missing light pulses break shared states</text>'
            + _iso_box(316, 186, 264, 82, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="448" y="210" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Wall 4 · Dense Codes</text>'
            '<text x="448" y="230" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Cramped Gate Routing</text>'
            '<text x="448" y="250" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Hard to twist one unit inside a shared block</text>'
        )
        return _svg_wrap("Four Physical Constraints", "Slide 02 · Why It Is Hard", body,
                         "Every connectivity shortcut shifts the engineering burden onto heat, speed, light loss, or routing.")

    if idx == 3:
        # Slide 03: Bivariate Bicycle Codes (4 neighbors -> 6 neighbors with 2 long-range bridges)
        body = (
            # Left card: 4-neighbor flat grid
            '<rect x="24" y="56" width="234" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="141" y="78" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Flat Grid · 4 Local Links</text>'
            '<line x1="141" y1="112" x2="141" y2="210" stroke="#8f7d69" stroke-width="2.2"/>'
            '<line x1="88" y1="161" x2="194" y2="161" stroke="#8f7d69" stroke-width="2.2"/>'
            '<circle cx="141" cy="161" r="14" fill="#3a2e26"/>'
            '<circle cx="141" cy="112" r="9" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.4"/>'
            '<circle cx="141" cy="210" r="9" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.4"/>'
            '<circle cx="88" cy="161" r="9" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.4"/>'
            '<circle cx="194" cy="161" r="9" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.4"/>'
            '<text x="141" y="246" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">1 logical per large patch</text>'
            '<text x="141" y="264" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Baseline 1x density</text>'
            # Center arrow
            '<line x1="264" y1="166" x2="300" y2="166" stroke="#9b4019" stroke-width="2.6" marker-end="url(#arr-rust)"/>'
            '<text x="282" y="154" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">+2 bridges</text>'
            # Right card: 6-neighbor compact block
            '<rect x="308" y="56" width="290" height="222" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.5"/>'
            '<text x="453" y="78" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Compact Code · 6 Total Links</text>'
            # Local cross
            '<line x1="426" y1="114" x2="426" y2="206" stroke="#8f7d69" stroke-width="2"/>'
            '<line x1="378" y1="160" x2="474" y2="160" stroke="#8f7d69" stroke-width="2"/>'
            # Two long-range rust arches
            '<path d="M426,160 C464,90 524,96 558,128" fill="none" stroke="#9b4019" stroke-width="2.6"/>'
            '<path d="M426,160 C464,228 524,224 558,194" fill="none" stroke="#9b4019" stroke-width="2.6"/>'
            '<circle cx="426" cy="160" r="14" fill="#9b4019"/>'
            '<circle cx="426" cy="114" r="8" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.3"/>'
            '<circle cx="426" cy="206" r="8" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.3"/>'
            '<circle cx="378" cy="160" r="8" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.3"/>'
            '<circle cx="474" cy="160" r="8" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.3"/>'
            '<circle cx="558" cy="128" r="10" fill="#e3b98f" stroke="#9b4019" stroke-width="1.6"/>'
            '<circle cx="558" cy="194" r="10" fill="#e3b98f" stroke="#9b4019" stroke-width="1.6"/>'
            '<text x="558" y="112" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.5">Far 1</text>'
            '<text x="558" y="216" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.5">Far 2</text>'
            '<text x="453" y="246" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">288 physical = 12 logical units</text>'
            '<text x="453" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">~10x lower hardware overhead</text>'
        )
        return _svg_wrap("Two Long-Range Wire Bridges", "Slide 03 · Compact Codes", body,
                         "Bravyi et al. (2024): adding two long wire bridges per unit cuts physical hardware roughly tenfold.")

    if idx == 4:
        # Slide 04: Moving Neutral Atoms & Trapped Ions
        body = (
            # Top band: Neutral Atom Laser Tweezers
            '<rect x="24" y="54" width="572" height="106" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="74" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12">Neutral-Atom Laser Tweezers (Harvard &amp; QuEra · 48 Logical Units)</text>'
            + _iso_box(40, 92, 134, 48, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="107" y="114" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Storage Array</text>'
            '<text x="107" y="130" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Laser traps</text>'
            '<path d="M188,116 C220,86 254,86 286,116" fill="none" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            '<text x="237" y="90" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Parallel move</text>'
            + _iso_box(294, 92, 140, 48, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="364" y="114" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Block Gate Zone</text>'
            '<text x="364" y="130" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Whole grids link</text>'
            '<line x1="446" y1="116" x2="472" y2="116" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            + _iso_box(480, 92, 98, 48, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="529" y="114" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Readout</text>'
            '<text x="529" y="130" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Zero metal</text>'
            # Bottom band: Trapped-Ion Racetrack
            '<rect x="24" y="172" width="572" height="106" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="192" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12">Trapped-Ion Shuttling Racetrack (Quantinuum)</text>'
            '<rect x="52" y="206" width="516" height="54" rx="27" fill="#ece4d5" stroke="#3a2e26" stroke-width="2"/>'
            '<rect x="92" y="217" width="436" height="32" rx="16" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<circle cx="144" cy="233" r="8" fill="#3a2e26"/>'
            '<circle cx="174" cy="233" r="8" fill="#3a2e26"/>'
            '<text x="234" y="237" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Cold Memory Zone</text>'
            '<line x1="330" y1="233" x2="366" y2="233" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            '<circle cx="390" cy="233" r="9" fill="#9b4019"/>'
            '<circle cx="414" cy="233" r="9" fill="#9b4019"/>'
            '<text x="470" y="237" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Laser Gate Zone</text>'
        )
        return _svg_wrap("Moving Atoms and Trapped Ions", "Slide 04 · Movable Matter", body,
                         "Physical motion turns fixed chip wiring into software-controlled geometry with arbitrary links.")

    if idx == 5:
        # Slide 05: Noise-Biased Cat Hardware & Optical Fusion
        body = (
            # Left card: Cat-State Noise Bias
            '<rect x="24" y="56" width="276" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Noise-Biased Cat Hardware</text>'
            '<text x="38" y="95" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Alice &amp; Bob · Hardware suppresses bit flips</text>'
            '<text x="38" y="124" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10">Bit-Flip Error Rate (Hardware Suppressed)</text>'
            '<rect x="38" y="132" width="236" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="38" y="132" width="24" height="18" rx="3" fill="#3a2e26"/>'
            '<text x="70" y="145" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.2">Near zero</text>'
            '<text x="38" y="176" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10">Phase-Flip Error Rate (Code Focuses Here)</text>'
            '<rect x="38" y="184" width="236" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="38" y="184" width="184" height="18" rx="3" fill="#9b4019"/>'
            '<text x="216" y="197" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.2">One-sided code</text>'
            '<rect x="38" y="220" width="236" height="42" rx="5" fill="#ece4d5" stroke="#dccfba"/>'
            '<text x="156" y="238" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Simpler outer error code</text>'
            '<text x="156" y="253" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Fewer physical resonators needed</text>'
            # Right card: Optical Fusion Fabric
            '<rect x="318" y="56" width="280" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="332" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Optical Fusion &amp; Fiber Links</text>'
            '<text x="332" y="95" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">PsiQuantum &amp; Photonic · Standard chip factories</text>'
            + _iso_box(336, 114, 96, 54, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="384" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Silicon Chip</text>'
            '<text x="384" y="154" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.5">Light source</text>'
            '<path d="M442,140 C464,122 474,158 494,140" fill="none" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            + _iso_box(500, 114, 80, 54, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="540" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Fusion</text>'
            '<text x="540" y="154" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.5">Glass fiber</text>'
            '<rect x="336" y="192" width="244" height="70" rx="5" fill="#ece4d5" stroke="#dccfba"/>'
            '<text x="458" y="214" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Low-Heat Cabinet Linking</text>'
            '<text x="458" y="232" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Light travels cleanly across optical fibers</text>'
            '<text x="458" y="249" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Built on standard silicon wafer lines</text>'
        )
        return _svg_wrap("Noise-Biased and Optical Architectures", "Slide 05 · Tailored Physics", body,
                         "Co-design works both ways: reshape the noise in hardware or weave flowing light pulses across fibers.")

    if idx == 6:
        # Slide 06: Four Unresolved Failure Cliffs
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Where Compact Hardware and Code Co-Design Still Breaks</text>'
            '<rect x="24" y="78" width="572" height="198" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            # Row 1
            '<text x="40" y="104" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">1. Slow Atom Shuttling Cycles</text>'
            '<rect x="258" y="91" width="210" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="258" y="91" width="168" height="18" rx="3" fill="#9b4019"/>'
            '<text x="478" y="104" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Hours -&gt; Days</text>'
            # Row 2
            '<text x="40" y="148" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">2. Optical Photon Loss Cliff</text>'
            '<rect x="258" y="135" width="210" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="258" y="135" width="184" height="18" rx="3" fill="#3a2e26"/>'
            '<text x="478" y="148" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.2">Strict % cutoff</text>'
            # Row 3
            '<text x="40" y="192" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">3. Multi-Layer Wire Crosstalk</text>'
            '<rect x="258" y="179" width="210" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="258" y="179" width="146" height="18" rx="3" fill="#9b4019"/>'
            '<text x="478" y="192" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Signal bleed</text>'
            # Row 4
            '<text x="40" y="236" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">4. Selective Logic in Shared Blocks</text>'
            '<rect x="258" y="223" width="210" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="258" y="223" width="192" height="18" rx="3" fill="#3a2e26"/>'
            '<text x="478" y="236" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.2">Hard routing</text>'
            '<text x="40" y="264" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Compact memory is only half the problem; fast, clean logical gates decide real runtime.</text>'
        )
        return _svg_wrap("Four Unresolved Failure Cliffs", "Slide 06 · Failure Modes", body,
                         "Memory density alone is not enough when slow cycles, lost photons, or cramped gates stall real runs.")

    if idx == 7:
        # Slide 07: Startup & Industry Landscape (4 Architectural Camps)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Eight Leaders Split Across Four Co-Design Architectures</text>'
            + _iso_box(24, 88, 130, 182, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="89" y="112" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Camp 1</text>'
            '<text x="89" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Wired Chips</text>'
            '<line x1="38" y1="144" x2="140" y2="144" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="89" y="168" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Intl. Business</text>'
            '<text x="89" y="182" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Machines</text>'
            '<text x="89" y="198" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9">Compact bridges</text>'
            '<text x="89" y="228" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Google Quantum</text>'
            '<text x="89" y="244" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9">Willow flat grid</text>'
            + _iso_box(168, 88, 130, 182, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="233" y="112" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Camp 2</text>'
            '<text x="233" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Movable Atoms</text>'
            '<line x1="182" y1="144" x2="284" y2="144" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="233" y="172" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">QuEra</text>'
            '<text x="233" y="188" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9">Laser tweezers</text>'
            '<text x="233" y="224" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Harvard Lab</text>'
            '<text x="233" y="240" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9">48 logical demo</text>'
            + _iso_box(312, 88, 130, 182, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="377" y="112" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Camp 3</text>'
            '<text x="377" y="132" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Trapped Ions</text>'
            '<line x1="326" y1="144" x2="428" y2="144" stroke="#dccfba"/>'
            '<text x="377" y="172" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Quantinuum</text>'
            '<text x="377" y="188" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9">Ion racetrack</text>'
            '<text x="377" y="224" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">IonQ</text>'
            '<text x="377" y="240" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9">Optical ion links</text>'
            + _iso_box(456, 88, 134, 182, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="523" y="112" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Camp 4</text>'
            '<text x="523" y="132" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Bias &amp; Light</text>'
            '<line x1="470" y1="144" x2="576" y2="144" stroke="#dccfba"/>'
            '<text x="523" y="168" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Alice &amp; Bob</text>'
            '<text x="523" y="182" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="8.8">Cat resonators</text>'
            '<text x="523" y="208" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">PsiQuantum</text>'
            '<text x="523" y="222" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="8.8">Silicon fusion</text>'
            '<text x="523" y="246" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Photonic</text>'
            '<text x="523" y="260" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="8.8">Spin fiber links</text>'
        )
        return _svg_wrap("Four Co-Design Industry Camps", "Slide 07 · Market Map", body,
                         "Compare architectures by connectivity physics and code pairing, never by raw unit counts.")

    if idx == 8:
        # Slide 08: Crowded Isolated Hardware vs Open Bridge Layers
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Crowded Single-Box Hardware vs. Open Cross-Cabinet Bridges</text>'
            # Left: Crowded single-box hardware
            + _iso_box(28, 92, 224, 174, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="140" y="118" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Crowded Capital</text>'
            '<text x="140" y="142" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="14">Single-Fridge</text>'
            '<text x="140" y="160" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="14">Hardware Silos</text>'
            '<text x="140" y="190" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Billions chasing bigger</text>'
            '<text x="140" y="206" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">standalone cabinets</text>'
            '<text x="140" y="240" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Hits one-fridge ceiling</text>'
            # Arrow
            '<line x1="268" y1="178" x2="306" y2="178" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            # Right top: Open Gap 1
            + _iso_box(316, 92, 266, 78, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="449" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Open Gap 1 · Physical Link</text>'
            '<text x="449" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Inter-Fridge Optical Links</text>'
            '<text x="449" y="156" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Cold microwave-to-light fiber bridges</text>'
            # Right bottom: Open Gap 2
            + _iso_box(316, 188, 266, 78, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="449" y="212" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Open Gap 2 · Software Stack</text>'
            '<text x="449" y="234" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Co-Designed Code Compilers</text>'
            '<text x="449" y="252" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Maps circuits, atom moves, and fast decoders</text>'
        )
        return _svg_wrap("Where Capital Crowds vs. Open Gaps", "Slide 08 · Capital Map", body,
                         "Every hardware team eventually hits a single-cabinet wall and needs optical bridges and smart compilers.")

    if idx == 9:
        # Slide 09: Patent & Defensibility Boundaries (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Textbook Codes vs. Cross-Layer Co-Design Seams</text>'
            + _iso_box(34, 214, 536, 48, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Public Prior Art · Standard Parity Codes, Flat Grids &amp; Basic Tweezers</text>'
            '<text x="302" y="252" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Openly published · Not defensible as broad claims</text>'
            + _iso_box(34, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="117" y="134" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Seam 1</text>'
            '<text x="117" y="154" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Inter-Cryostat</text>'
            '<text x="117" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Optical Link Sync</text>'
            + _iso_box(218, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="301" y="134" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Seam 2</text>'
            '<text x="301" y="154" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Defect-Aware</text>'
            '<text x="301" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Code Compiler</text>'
            + _iso_box(402, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="485" y="134" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Seam 3</text>'
            '<text x="485" y="154" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Loss-Aware</text>'
            '<text x="485" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Decoder Hardware</text>'
            '<rect x="382" y="54" width="212" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="488" y="70" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
        )
        return _svg_wrap("Cross-Layer Patent Boundaries", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): concrete link and compiler seams beat broad claims.")

    if idx == 10:
        # Slide 10: Course 14 Built & Verified Artifacts (Zero Synthetic Scores)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Course 14: Quantum Error Correction · Verified Open Suite</text>'
            + _iso_box(28, 88, 130, 122, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="93" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Artifact 1</text>'
            '<text x="93" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">10 Chapters</text>'
            '<text x="93" y="160" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Plain-English</text>'
            '<text x="93" y="176" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">first principles</text>'
            + _iso_box(172, 88, 130, 122, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="237" y="114" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Artifact 2</text>'
            '<text x="237" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Comparator</text>'
            '<text x="237" y="160" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Code overhead &amp;</text>'
            '<text x="237" y="176" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">platform lab</text>'
            + _iso_box(316, 88, 130, 122, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="381" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Artifact 3</text>'
            '<text x="381" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Mastery Check</text>'
            '<text x="381" y="160" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Tests physical</text>'
            '<text x="381" y="176" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">reasoning</text>'
            + _iso_box(460, 88, 130, 122, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="525" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Artifact 4</text>'
            '<text x="525" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Source Hashes</text>'
            '<text x="525" y="160" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Cryptographic</text>'
            '<text x="525" y="176" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">paper ledger</text>'
            '<rect x="28" y="230" width="562" height="44" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="309" y="250" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Every overhead curve traces back to published primary papers</text>'
            '<text x="309" y="266" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Strictly honest record · Zero synthetic or invented vanity scores</text>'
        )
        return _svg_wrap("Course 14 Built and Verified", "Slide 10 · Built Proof", body,
                         "Open plain-English chapters, interactive comparators, and hashed sources ground every claim.")

    if idx == 11:
        # Slide 11: 3-5 Year Outlook (Linked Multi-Module Clusters)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three-to-Five-Year Path to Linked Multi-Module Clusters</text>'
            + _iso_box(28, 174, 166, 92, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="111" y="198" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Today · Single Box</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">First Logical</text>'
            '<text x="111" y="240" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Willow &amp; 48-atom</text>'
            '<text x="111" y="255" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">single-chamber runs</text>'
            '<line x1="206" y1="200" x2="224" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            + _iso_box(224, 132, 166, 134, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">2027–2029 · Links</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Linked Modules</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Optical &amp; microwave</text>'
            '<text x="307" y="218" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">inter-fridge couplers</text>'
            '<text x="307" y="242" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Cold control silicon</text>'
            '<line x1="402" y1="158" x2="420" y2="136" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            + _iso_box(420, 90, 166, 176, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="503" y="114" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">2029–2031 · Utility</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Compact Clusters</text>'
            '<text x="503" y="162" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">~10x lower overhead</text>'
            '<text x="503" y="180" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">100s of logical units</text>'
            '<text x="503" y="198" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Millions of clean gates</text>'
            '<text x="503" y="236" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Catalysts &amp; chemistry</text>'
        )
        return _svg_wrap("Linked Multi-Module Cluster Outlook", "Slide 11 · 3-5 Year Outlook", body,
                         "Linked modules, cold control chips, and compact codes target real scientific chemistry by 2031.")

    # Slide 12: Two-Axis Investor Disproof Scorecard
    body = (
        '<rect x="24" y="54" width="380" height="226" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="40" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two-Axis Investor Architecture Scorecard</text>'
        # Axes
        '<line x1="68" y1="242" x2="386" y2="242" stroke="#8f7d69" stroke-width="1.4" marker-end="url(#arr-dark)"/>'
        '<line x1="68" y1="242" x2="68" y2="94" stroke="#8f7d69" stroke-width="1.4" marker-end="url(#arr-dark)"/>'
        '<text x="227" y="264" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Logical Gate Speed (Slow -&gt; Fast)</text>'
        '<text x="42" y="170" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5" transform="rotate(-90 42 170)">Overhead Efficiency (1,000 -&gt; 100 parts)</text>'
        # Target quadrant box
        '<rect x="234" y="96" width="144" height="68" rx="5" fill="#ece4d5" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
        '<text x="306" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Practical Scale Zone</text>'
        '<text x="306" y="134" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Compact + Fast Gates</text>'
        # Plotted dots
        '<circle cx="326" cy="210" r="6" fill="#3a2e26"/>'
        '<text x="326" y="229" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="9.5">Flat Grid (Fast, Heavy)</text>'
        '<circle cx="142" cy="128" r="6" fill="#8f7d69"/>'
        '<text x="142" y="148" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Movable (Compact, Slow)</text>'
        '<circle cx="306" cy="150" r="7" fill="#9b4019"/>'
        # Right checklist box
        + _iso_box(422, 64, 166, 208, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="505" y="90" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Fair Comparison</text>'
        '<text x="505" y="112" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Demand Two</text>'
        '<text x="505" y="130" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Honest Numbers</text>'
        '<line x1="440" y1="144" x2="570" y2="144" stroke="#e3b98f" stroke-opacity="0.4"/>'
        '<text x="505" y="168" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">1. Physical Parts</text>'
        '<text x="505" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">per clean logical unit</text>'
        '<text x="505" y="214" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">2. Wall-Clock Time</text>'
        '<text x="505" y="230" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">per 1M logical gates</text>'
        '<text x="505" y="256" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="8.8">Skip raw unit hype</text>'
    )
    return _svg_wrap("Investor Two-Axis Disproof Test", "Slide 12 · Disproof Test", body,
                     "Compare every quantum vendor on physical parts per clean logical unit and wall-clock logical gate speed.")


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 5C</span>
        <span class="s-tag">Quantum Hardware &amp; Code Co-Design</span>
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
  <title>Trend 5C · Quantum Hardware and Code Co-Design · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 5C Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-5c-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-5c-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 5C · Quantum Hardware and Code Co-Design · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 5C Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-5c-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 5C</div>
    <h1>Quantum Hardware and Code Co-Design</h1>
    <p>How long-range wire bridges, movable atoms and ions, noise-biased resonators, and optical fusion slash flat-grid quantum hardware overhead roughly tenfold.</p>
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
