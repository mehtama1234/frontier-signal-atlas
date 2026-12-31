#!/usr/bin/env python3
"""Build Trend 4C Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-4c-robotic-wet-labs-and-dead-end-logs.md

Writes:
  site/trends/trend-4c-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-4c-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-4c-robotic-wet-labs-and-dead-end-logs.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-4c-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-4c-brief.html"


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
    doc_title = "Trend 4C · Robotic Wet Labs That Log Every Dead End"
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
  <rect x="16" y="13" width="204" height="20" rx="10" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>
  <text x="118" y="26.5" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">{esc(tag)}</text>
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
        # Slide 01: Missing Negative Data — 1 Published Win vs 39 Hidden Dead Ends
        vials = []
        for row in range(4):
            for col in range(10):
                vx = 36 + col * 24
                vy = 104 + row * 34
                if row == 0 and col == 0:
                    fill = "#9b4019"
                    stroke = "#3a2e26"
                else:
                    fill = "#ece4d5"
                    stroke = "#c5b59f"
                vials.append(f'<rect x="{vx}" y="{vy}" width="14" height="22" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.1"/>')
        body = (
            '<rect x="22" y="56" width="268" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="36" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">40 Bench Runs in a Lab</text>'
            '<text x="36" y="94" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">1 published win · 39 buried dead ends</text>'
            + "".join(vials)
            + '<rect x="36" y="246" width="236" height="22" rx="4" fill="#f4ede1" stroke="#dccfba" stroke-width="1"/>'
            '<text x="154" y="261" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Journals hide 97.5% of failed runs</text>'
            # Right side: 2.5D loop comparison
            '<text x="314" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Why Dry Models Repeat Mistakes</text>'
            + _iso_box(316, 94, 266, 68, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="449" y="116" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Paper-Only Dry AI Model</text>'
            '<text x="449" y="135" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Sees 1 win · Never sees 39 dead ends</text>'
            '<text x="449" y="152" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Re-suggests same broken recipe</text>'
            '<line x1="449" y1="168" x2="449" y2="194" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            + _iso_box(316, 200, 266, 70, 14, "#e3b98f", "#9b4019", "#6d2b0f", "#3a2e26")
            + '<text x="449" y="223" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Robotic Lab With Dead-End Log</text>'
            '<text x="449" y="242" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Logs all 40 runs with exact traces</text>'
            '<text x="449" y="259" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Cuts repeat bench failures fast</text>'
        )
        return _svg_wrap("The Missing Negative-Data Crisis", "Slide 01 · The Problem", body,
                         "Recording every failed bench run gives scientific models the half of reality journals throw away.")

    if idx == 2:
        # Slide 02: Four Physical Wet-Lab Walls (2x2 2.5D tiles)
        body = (
            '<text x="24" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Physical Walls Software Tests Never Face</text>'
            + _iso_box(24, 82, 270, 88, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="38" y="104" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Wall 1 · Fluids</text>'
            '<text x="38" y="124" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Sticky Liquids &amp; Bubbles</text>'
            '<text x="38" y="144" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Thick drops cling to tips and skew doses.</text>'
            '<text x="38" y="160" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Weight scales catch missing microliters.</text>'

            + _iso_box(316, 82, 270, 88, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="330" y="104" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Wall 2 · Hardware</text>'
            '<text x="330" y="124" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Silent Pipette Drift</text>'
            '<text x="330" y="144" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Worn seals shift delivery over a week.</text>'
            '<text x="330" y="160" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Daily calibration logs stop silent bias.</text>'

            + _iso_box(24, 188, 270, 88, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="38" y="210" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Wall 3 · Biology</text>'
            '<text x="38" y="230" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Slow Living Cell Clocks</text>'
            '<text x="38" y="250" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Cells need days to grow and vary by donor.</text>'
            '<text x="38" y="266" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Tiny humidity shifts alter whole plates.</text>'

            + _iso_box(316, 188, 270, 88, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="330" y="210" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Wall 4 · Hazards</text>'
            '<text x="330" y="230" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Reactive Chemical Safety</text>'
            '<text x="330" y="250" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Wrong acid-solvent mixes vent toxic gas.</text>'
            '<text x="330" y="266" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10">Physical lockouts must guard every step.</text>'
        )
        return _svg_wrap("Four Physical Wet-Lab Walls", "Slide 02 · Why It Is Hard", body,
                         "Real wet labs fight fluids, drifted pumps, slow living cells, and chemical hazards every hour.")

    if idx == 3:
        # Slide 03: Programmable Synthesis Pipeline (Digital Recipe -> Compiler -> Workcells -> Trace)
        body = (
            '<text x="24" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Compiling Digital Recipes Into Calibrated Robotic Workcells</text>'
            + _iso_box(24, 102, 122, 124, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="85" y="130" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Step 1 · Plan</text>'
            '<text x="85" y="152" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Digital Recipe</text>'
            '<text x="85" y="176" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Reagents &amp; ratios</text>'
            '<text x="85" y="194" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Heat &amp; stir times</text>'
            '<text x="85" y="212" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Purity targets</text>'

            '<line x1="156" y1="164" x2="180" y2="164" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'

            + _iso_box(186, 102, 122, 124, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="247" y="130" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Step 2 · Compile</text>'
            '<text x="247" y="152" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Lab Compiler</text>'
            '<text x="247" y="176" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Chemify language</text>'
            '<text x="247" y="194" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Valve &amp; pump map</text>'
            '<text x="247" y="212" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.8">Exact step clock</text>'

            '<line x1="318" y1="164" x2="342" y2="164" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'

            + _iso_box(348, 84, 236, 44, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="466" y="104" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Modular Chemistry Reactors</text>'
            '<text x="466" y="120" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Chemify · Automated Synthesis</text>'

            + _iso_box(348, 142, 236, 44, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="466" y="162" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Cloud Biology &amp; Cell Imaging</text>'
            '<text x="466" y="178" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Emerald Cloud Lab · Recursion</text>'

            + _iso_box(348, 200, 236, 44, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="466" y="220" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Solid Powder &amp; Furnace Tracks</text>'
            '<text x="466" y="236" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Berkeley A-Lab · Materials</text>'

            '<rect x="24" y="256" width="568" height="24" rx="4" fill="#fbf8f2" stroke="#dccfba" stroke-width="1"/>'
            '<text x="308" y="272" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.2">Every compiled run outputs timestamped temperatures, drop weights, and raw purity traces.</text>'
        )
        return _svg_wrap("Programmable Robotic Workcells", "Slide 03 · Approach 1", body,
                         "Separating digital recipes from physical hardware turns hand craft into auditable machine runs.")

    if idx == 4:
        # Slide 04: Bare Fail Tag vs Calibrated Dead-End Ledger
        body = (
            # Left card: Bare fail tag
            '<rect x="24" y="58" width="242" height="218" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="80" fill="#54493f" font-family="Fraunces,Georgia,serif" font-size="12.5">Bare Failure Tag (Ambiguous)</text>'
            + _iso_box(42, 102, 194, 52, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="139" y="124" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10.5">Run 042 · Failed</text>'
            '<text x="139" y="142" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Zero hardware or room logs</text>'
            '<text x="40" y="182" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Models cannot tell why:</text>'
            '<text x="40" y="202" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">? Did the chemistry truly fail?</text>'
            '<text x="40" y="220" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">? Did the pipette under-dose 10%?</text>'
            '<text x="40" y="238" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">? Did humid air spoil the bottle?</text>'
            '<text x="40" y="260" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Result: noisy, uncomparable data</text>'

            # Right card: Calibrated dead-end ledger
            '<rect x="284" y="58" width="314" height="218" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.4"/>'
            '<text x="300" y="80" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Calibrated Dead-End Ledger</text>'
            + _iso_box(300, 96, 270, 32, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="435" y="116" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">1. Raw Purity &amp; Structure Trace</text>'
            + _iso_box(300, 136, 270, 32, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="435" y="156" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">2. Pipette Weight &amp; Drift Curve</text>'
            + _iso_box(300, 176, 270, 32, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="435" y="196" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">3. Reagent Lot &amp; Bottle Age</text>'
            + _iso_box(300, 216, 270, 32, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="435" y="236" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">4. Room Humidity &amp; Temp Log</text>'
            '<text x="441" y="266" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Separates true science dead ends from drift</text>'
        )
        return _svg_wrap("Calibrated Dead-End Ledgers", "Slide 04 · Approach 2", body,
                         "A dead end only teaches a model when paired with reagent lots, room humidity, and pipette drift logs.")

    if idx == 5:
        # Slide 05: Uncertainty-Guided Loop + Pre-Pipette Safety Interlock
        body = (
            '<text x="24" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Active Uncertainty Loop Guarded by Pre-Pipette Hardware Locks</text>'
            + _iso_box(24, 94, 152, 74, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="100" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">1 · Uncertainty Map</text>'
            '<text x="100" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Pick Best Test</text>'
            '<text x="100" y="156" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Most learning / dollar</text>'

            '<line x1="186" y1="131" x2="218" y2="131" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'

            + _iso_box(224, 86, 172, 90, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="310" y="110" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">2 · Hardware Gate</text>'
            '<text x="310" y="130" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Safety Interlock</text>'
            '<text x="310" y="148" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.6">Blocks hazard mixes &amp;</text>'
            '<text x="310" y="164" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.6">restricted sequences</text>'

            '<line x1="408" y1="131" x2="438" y2="131" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'

            + _iso_box(444, 94, 150, 74, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="519" y="118" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">3 · Bench Run</text>'
            '<text x="519" y="138" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Robotic Pipette</text>'
            '<text x="519" y="156" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Runs only if cleared</text>'

            # Return feedback arc
            '<path d="M519,174 L519,224 L100,224 L100,174" fill="none" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            '<rect x="196" y="208" width="228" height="30" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="310" y="227" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">4 · Log Win or Dead End &amp; Update Model</text>'

            '<rect x="24" y="252" width="572" height="26" rx="4" fill="#ece4d5" stroke="#9b4019" stroke-width="1" stroke-dasharray="4 3"/>'
            '<text x="310" y="269" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Unsafe plan? Power stays locked off before any pipette tip moves.</text>'
        )
        return _svg_wrap("Uncertainty Loop + Safety Interlock", "Slide 05 · Approach 3", body,
                         "Pick the highest-learning bench test, then enforce physical safety lockouts before any arm moves.")

    if idx == 6:
        # Slide 06: Where Robots Excel vs Where They Still Stall
        body = (
            '<text x="24" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">High-Uptime Tasks Today vs. Unsolved Physical Walls</text>'
            # Left column: High uptime today
            '<rect x="24" y="80" width="276" height="198" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="40" y="102" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">High Uptime Today</text>'
            + _iso_box(40, 116, 236, 38, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="158" y="139" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Standard Plate Assays &amp; Cell Imaging</text>'
            + _iso_box(40, 166, 236, 38, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="158" y="189" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Clean Liquid Mixing &amp; Binding Checks</text>'
            + _iso_box(40, 216, 236, 38, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="158" y="239" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Powder Dosing &amp; Furnace Screening</text>'

            # Right column: Still breaks
            '<rect x="318" y="80" width="278" height="198" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.3" stroke-dasharray="5 3"/>'
            '<text x="334" y="102" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Still Needs Human Rescue</text>'
            + _iso_box(334, 116, 238, 38, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="453" y="139" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Multi-Step Organic Tar Purification</text>'
            + _iso_box(334, 166, 238, 38, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="453" y="189" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Overnight Dropped Tips &amp; Clogged Tubes</text>'
            + _iso_box(334, 216, 238, 38, 10, "#ece4d5", "#e3b98f", "#c99b6d")
            + '<text x="453" y="239" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5">Cross-Lab Protocol Portability &amp; Cost</text>'
        )
        return _svg_wrap("Today's Uptime vs. Physical Walls", "Slide 06 · Where It Breaks", body,
                         "Automate repeatable assays and clean mixes first; sticky purifications and 2 a.m. jams still need humans.")

    if idx == 7:
        # Slide 07: Startup Landscape (3 architectural pillars)
        body = (
            '<text x="24" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Layers Closing the Physical Proof Loop</text>'
            # Pillar 1
            + _iso_box(24, 86, 174, 186, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="111" y="110" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Layer 1 · Wet Benches</text>'
            '<text x="111" y="130" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Robotic Labs</text>'
            '<line x1="40" y1="142" x2="182" y2="142" stroke="#e3b98f" stroke-width="0.9"/>'
            '<text x="111" y="164" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Chemify ($70M)</text>'
            '<text x="111" y="180" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.3">Compiled synthesis</text>'
            '<text x="111" y="204" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Lila Sciences</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.3">Automated lab factories</text>'
            '<text x="111" y="244" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Emerald Cloud Lab</text>'
            '<text x="111" y="260" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.3">Remote scripted facility</text>'

            # Pillar 2
            + _iso_box(220, 86, 174, 186, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="110" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Layer 2 · Test Rigs</text>'
            '<text x="307" y="130" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Materials &amp; Chem</text>'
            '<line x1="236" y1="142" x2="378" y2="142" stroke="#8f7d69" stroke-width="0.9"/>'
            '<text x="307" y="168" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">CuspAI ($450M)</text>'
            '<text x="307" y="185" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.3">Inverse materials + rigs</text>'
            '<text x="307" y="218" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Orbital Materials ($50M)</text>'
            '<text x="307" y="235" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.3">Open atomic models +</text>'
            '<text x="307" y="250" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.3">real heat test rigs</text>'

            # Pillar 3
            + _iso_box(416, 86, 174, 186, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="503" y="110" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Layer 3 · Planners</text>'
            '<text x="503" y="130" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Research Agents</text>'
            '<line x1="432" y1="142" x2="574" y2="142" stroke="#dccfba" stroke-width="0.9"/>'
            '<text x="503" y="168" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">FutureHouse</text>'
            '<text x="503" y="185" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.3">Open science agents</text>'
            '<text x="503" y="218" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Edison Scientific ($70M)</text>'
            '<text x="503" y="235" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.3">Commercial spinout</text>'
            '<text x="503" y="250" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="9.3">Needs wet-lab loops</text>'
        )
        return _svg_wrap("Wet-Lab & Materials Landscape", "Slide 07 · Startups", body,
                         "Physical benches, materials test rigs, and research planners are wiring into closed proof loops.")

    if idx == 8:
        # Slide 08: Capital Skew Bar Chart ($23.14B Total, Under 2% in Robotic Wet Labs)
        body = (
            '<text x="24" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">40-Startup Funding Skew ($23.14B Latest Rounds)</text>'
            # Row 1: Engineering Sim
            '<text x="24" y="98" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Engineering Simulation</text>'
            '<rect x="184" y="84" width="330" height="20" rx="3" fill="#3a2e26"/>'
            '<text x="522" y="98" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10">$12.78B (55.2%)</text>'
            # Row 2: Protein & Antibody
            '<text x="24" y="132" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Protein &amp; Antibody Models</text>'
            '<rect x="184" y="118" width="146" height="20" rx="3" fill="#6b5b4f"/>'
            '<text x="338" y="132" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">$5.64B (24.4%)</text>'
            # Row 3: Research Agents
            '<text x="24" y="166" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Automated Research Agents</text>'
            '<rect x="184" y="152" width="60" height="20" rx="3" fill="#8f7d69"/>'
            '<text x="252" y="166" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">$2.32B (10.0%)</text>'
            # Row 4: Materials & Chem
            '<text x="24" y="200" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Materials &amp; Chemistry</text>'
            '<rect x="184" y="186" width="18" height="20" rx="3" fill="#c99b6d"/>'
            '<text x="210" y="200" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">$0.63B (2.7%)</text>'
            # Row 5: Robotic Wet Labs (highlighted)
            '<text x="24" y="234" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Robotic Wet Labs</text>'
            '<rect x="184" y="220" width="13" height="20" rx="3" fill="#9b4019"/>'
            '<text x="206" y="234" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">$0.45B (1.9%) — Gates real-world proof!</text>'
            # Bottom callout strip
            '<rect x="24" y="254" width="572" height="26" rx="4" fill="#ece4d5" stroke="#9b4019" stroke-width="1"/>'
            '<text x="310" y="271" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Nearly 80% of capital buys upstream models; under 2% builds the robotic wet labs that test them.</text>'
        )
        return _svg_wrap("Where Capital Crowds vs. Open Gap", "Slide 08 · Capital Skew", body,
                         "Robotic wet labs hold under 2% of tracked scientific AI funding yet gate proof for the entire stack.")

    if idx == 9:
        # Slide 09: Patent Boundaries (Waiting on Patent Counsel)
        body = (
            '<text x="24" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Prior Art Floor vs. Defensible Cross-Layer Control Seams</text>'
            # Top two elevated defensible seams
            + _iso_box(24, 86, 272, 92, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="160" y="108" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Seam 1 · Waiting on Patent Counsel</text>'
            '<text x="160" y="128" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Uncertainty-Coupled Scheduling</text>'
            '<text x="160" y="148" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.6">Inline purity traces re-order arms</text>'
            '<text x="160" y="164" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.6">and reagents mid-run automatically</text>'

            + _iso_box(316, 86, 272, 92, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="452" y="108" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Seam 2 · Waiting on Patent Counsel</text>'
            '<text x="452" y="128" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Pre-Pipette Safety Interlocks</text>'
            '<text x="452" y="148" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.6">Locked controller verifies hazard &amp;</text>'
            '<text x="452" y="164" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.6">sequence rules before motor power</text>'

            # Bottom floor: Public prior art
            + _iso_box(24, 204, 564, 56, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="306" y="226" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Public Prior Art (Do Not Claim Broadly)</text>'
            '<text x="306" y="246" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.2">Basic liquid-handling robots · Standard plate readers · Generic lab scheduling software</text>'
        )
        return _svg_wrap("Patent & Defensibility Seams", "Slide 09 · Patent Seams", body,
                         "All patent notes remain Waiting on Patent Counsel; protect concrete control and safety hardware seams.")

    if idx == 10:
        # Slide 10: What We Built & Verified (4 open artifacts, zero synthetic scores)
        body = (
            '<text x="24" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Open Grounded Artifacts · Zero Synthetic Vanity Scores</text>'
            + _iso_box(24, 86, 130, 126, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="89" y="110" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Course 08</text>'
            '<text x="89" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">AI for Biology</text>'
            '<text x="89" y="156" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Water physics &amp;</text>'
            '<text x="89" y="172" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">uncertainty-guided</text>'
            '<text x="89" y="188" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">wet-lab cycles</text>'

            + _iso_box(168, 86, 130, 126, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="233" y="110" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Course 10</text>'
            '<text x="233" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">40 Startups</text>'
            '<text x="233" y="156" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">$23.14B capital</text>'
            '<text x="233" y="172" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">skew audit &amp;</text>'
            '<text x="233" y="188" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">1.9% wet-lab gap</text>'

            + _iso_box(312, 86, 130, 126, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="377" y="110" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Atlas Tool</text>'
            '<text x="377" y="132" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Patent Map</text>'
            '<text x="377" y="156" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Counsel-gated</text>'
            '<text x="377" y="172" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">hardware seams</text>'
            '<text x="377" y="188" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">&amp; prior-art walls</text>'

            + _iso_box(456, 86, 130, 126, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="521" y="110" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Integrity</text>'
            '<text x="521" y="132" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Source Hashes</text>'
            '<text x="521" y="156" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Exact digital</text>'
            '<text x="521" y="172" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">fingerprints on</text>'
            '<text x="521" y="188" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">every source file</text>'

            '<rect x="24" y="236" width="572" height="38" rx="5" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.2"/>'
            '<text x="310" y="259" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Every funding number and technical boundary links back to an inspectable file—zero fake metrics.</text>'
        )
        return _svg_wrap("Grounded Artifacts We Built", "Slide 10 · What We Built", body,
                         "Course 08, Course 10, the Patent Explorer, and cryptographic hashes anchor every claim honestly.")

    if idx == 11:
        # Slide 11: 2027-2031 Networked Robotic Labs Overnight Verification
        body = (
            '<text x="24" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">2027–2031: Published Papers Verified Overnight on Linked Labs</text>'
            + _iso_box(24, 114, 118, 96, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="83" y="142" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Hour 0</text>'
            '<text x="83" y="164" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">New Paper</text>'
            '<text x="83" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Portable recipe</text>'

            '<line x1="152" y1="162" x2="188" y2="112" stroke="#9b4019" stroke-width="1.8" marker-end="url(#arr-rust)"/>'
            '<line x1="152" y1="162" x2="188" y2="162" stroke="#9b4019" stroke-width="1.8" marker-end="url(#arr-rust)"/>'
            '<line x1="152" y1="162" x2="188" y2="212" stroke="#9b4019" stroke-width="1.8" marker-end="url(#arr-rust)"/>'

            + _iso_box(194, 86, 168, 44, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="278" y="106" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Accredited Hub A</text>'
            '<text x="278" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Safety check + Run</text>'

            + _iso_box(194, 140, 168, 44, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="278" y="160" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Accredited Hub B</text>'
            '<text x="278" y="176" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Independent repeat</text>'

            + _iso_box(194, 194, 168, 44, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="278" y="214" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Accredited Hub C</text>'
            '<text x="278" y="230" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Cross-site drift check</text>'

            '<line x1="370" y1="108" x2="412" y2="152" stroke="#3a2e26" stroke-width="1.8" marker-end="url(#arr-dark)"/>'
            '<line x1="370" y1="162" x2="412" y2="162" stroke="#3a2e26" stroke-width="1.8" marker-end="url(#arr-dark)"/>'
            '<line x1="370" y1="216" x2="412" y2="172" stroke="#3a2e26" stroke-width="1.8" marker-end="url(#arr-dark)"/>'

            + _iso_box(418, 106, 174, 112, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="505" y="130" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Within 48 Hours</text>'
            '<text x="505" y="152" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Signed Ledger</text>'
            '<text x="505" y="174" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.6">Raw purity traces</text>'
            '<text x="505" y="192" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.6">Public pass-fail seal</text>'
            '<text x="505" y="208" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Dead ends shared</text>'

            '<rect x="24" y="254" width="572" height="24" rx="4" fill="#fbf8f2" stroke="#dccfba" stroke-width="1"/>'
            '<text x="310" y="270" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.2">[3-5 Year Outlook] Fragile recipes get caught in two days instead of wasting years.</text>'
        )
        return _svg_wrap("2027–2031 Networked Overnight Checks", "Slide 11 · 5-Year Outlook", body,
                         "Linked robotic hubs will turn published recipes into repeatable overnight physical checks.")

    # Slide 12: Lab Director's One-Meeting Disproof Test
    body = (
        '<text x="24" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Lab Director Audit: Skip the Video, Inspect Three Live Logs</text>'
        + _iso_box(24, 92, 170, 136, 12, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="109" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Check 1 · Failures</text>'
        '<text x="109" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Dead-End Log</text>'
        '<text x="109" y="162" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Last month raw fails</text>'
        '<text x="109" y="180" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Every jam &amp; ruined</text>'
        '<text x="109" y="196" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">plate with trace</text>'
        '<text x="109" y="216" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">No log = Staged demo</text>'

        '<line x1="204" y1="160" x2="222" y2="160" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'

        + _iso_box(226, 92, 170, 136, 12, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="311" y="116" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Check 2 · Stability</text>'
        '<text x="311" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">30-Day Drift Curve</text>'
        '<text x="311" y="162" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Pipette weight checks</text>'
        '<text x="311" y="180" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Purity-check baseline</text>'
        '<text x="311" y="196" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Room humidity band</text>'
        '<text x="311" y="216" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Proves honest data</text>'

        '<line x1="406" y1="160" x2="424" y2="160" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'

        + _iso_box(428, 92, 166, 136, 12, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="511" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Check 3 · Safety</text>'
        '<text x="511" y="138" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Interlock Log</text>'
        '<text x="511" y="162" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Blocked hazard mixes</text>'
        '<text x="511" y="180" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Sequence screen hits</text>'
        '<text x="511" y="196" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Hardware lockout proof</text>'
        '<text x="511" y="216" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Pass all 3 = Real lab</text>'

        '<rect x="24" y="246" width="570" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="266" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.4" font-weight="500">Never buy a wet lab on a highlight reel; buy the team that shows every dead end and drift curve.</text>'
    )
    return _svg_wrap("Lab Director Disproof Test", "Slide 12 · Disproof Test", body,
                     "Ask for last month's failure log, 30-day pipette drift curve, and safety lockout log before signing.")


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 4C</span>
        <span class="s-tag">Robotic Wet Labs &amp; Dead-End Logs</span>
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
  <title>Trend 4C · Robotic Wet Labs That Log Every Dead End · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 4C Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-4c-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-4c-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 4C · Robotic Wet Labs That Log Every Dead End · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 4C Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-4c-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 4C</div>
    <h1>Robotic Wet Labs That Log Every Dead End</h1>
    <p>How programmable chemistry benches, calibrated dead-end ledgers, and hardware-locked pre-pipette safety gates turn slow manual trial and error into repeatable scientific proof.</p>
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
