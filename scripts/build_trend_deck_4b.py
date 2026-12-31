#!/usr/bin/env python3
"""Build Trend 4B Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-4b-virtual-cells-on-unseen-tissues.md

Writes:
  site/trends/trend-4b-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-4b-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-4b-virtual-cells-on-unseen-tissues.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-4b-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-4b-brief.html"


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
    doc_title = "Trend 4B · Virtual Cells Tested on Unseen Human Tissues"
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

def _svg_wrap(title: str, tag: str, body: str, caption: str, idx: int) -> str:
    return f"""<svg viewBox="0 0 620 320" width="100%" role="img" aria-label="{esc(title)}" class="s2s-plate" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg-warm-{idx}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fbf8f2"/>
      <stop offset="100%" stop-color="#f1e8d9"/>
    </linearGradient>
    <marker id="arr-dark-{idx}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1,1 L9,5 L1,9 z" fill="#3a2e26"/>
    </marker>
    <marker id="arr-rust-{idx}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1,1 L9,5 L1,9 z" fill="#9b4019"/>
    </marker>
  </defs>
  <rect x="0" y="0" width="620" height="320" rx="8" fill="url(#bg-warm-{idx})" stroke="#dccfba" stroke-width="1.5"/>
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
        # Slide 01: Flat Plastic Lab Dish vs. Living Human Patient Tissue
        dots = []
        for row in range(3):
            for col in range(5):
                cx = 64 + col * 36
                cy = 136 + row * 24
                dots.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="#ece4d5" stroke="#8f7d69" stroke-width="1.2"/>')
        body = (
            '<text x="32" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Flat Lab Dish (Easy to Fit)</text>'
            + _iso_box(32, 108, 212, 104, 16, "#fbf8f2", "#f4ede1", "#dccfba")
            + "".join(dots)
            + '<rect x="32" y="232" width="222" height="40" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="143" y="250" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Uniform cloned cells · Even broth</text>'
            '<text x="143" y="265" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">High dish score, misses clinic</text>'
            # Center gap arrow
            '<line x1="264" y1="162" x2="314" y2="162" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust-1)"/>'
            '<text x="289" y="150" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Gap</text>'
            # Right: 2.5D stacked living patient tissue
            '<text x="330" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Living Human Tissue (Hard)</text>'
            + _iso_box(336, 198, 232, 34, 18, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="452" y="219" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Blood Vessels &amp; Shifting Oxygen</text>'
            + _iso_box(336, 158, 232, 34, 18, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="452" y="179" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Immune Neighbors &amp; Distress Signals</text>'
            + _iso_box(336, 118, 232, 34, 18, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="452" y="139" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Scar Walls Blocking Drug Entry</text>'
            + _iso_box(336, 82, 232, 30, 18, "#ece4d5", "#e3b98f", "#c99b6d")
            + '<text x="452" y="101" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Mixed Tumor &amp; Organ Cell Types</text>'
            '<text x="452" y="262" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Dish-trained models break here</text>'
        )
        return _svg_wrap("Flat Lab Dish vs. Living Tissue", "Slide 01 · The Gap", body,
                         "Uniform flat dishes strip out blood flow, immune neighbors, and scar walls.", idx)

    if idx == 2:
        # Slide 02: Three Physical Walls Inside Living Cells
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Physical Walls That Hide True Drug Effects</text>'
            # Wall 1: Lab Batch Noise
            + _iso_box(28, 92, 168, 174, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="112" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 1</text>'
            '<text x="112" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Lab Batch Noise</text>'
            '<line x1="48" y1="150" x2="176" y2="150" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="112" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Plate A vs. Plate B</text>'
            '<text x="112" y="196" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Lab drift looks bigger</text>'
            '<text x="112" y="213" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">than the actual drug</text>'
            '<text x="112" y="246" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Models memorize plates</text>'
            # Wall 2: Curved Gene Feedback Loops
            + _iso_box(224, 92, 168, 174, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="308" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 2</text>'
            '<text x="308" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Gene Loops</text>'
            '<line x1="244" y1="150" x2="372" y2="150" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="308" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Backup Pathways</text>'
            '<text x="308" y="196" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Blocking one target</text>'
            '<text x="308" y="213" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">wakes stress switches</text>'
            '<text x="308" y="246" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Non-linear ripples</text>'
            # Wall 3: Scarce Patient Biopsies
            + _iso_box(420, 92, 168, 174, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="504" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 3</text>'
            '<text x="504" y="138" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Scarce Biopsies</text>'
            '<line x1="440" y1="150" x2="568" y2="150" stroke="#dccfba"/>'
            '<text x="504" y="176" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Tiny Tissue Samples</text>'
            '<text x="504" y="196" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Hard to test hundreds</text>'
            '<text x="504" y="213" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">of drugs on one patient</text>'
            '<text x="504" y="246" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Sparse causal data</text>'
        )
        return _svg_wrap("Three Physical Walls Inside Cells", "Slide 02 · Why It Is Hard", body,
                         "Lab batch noise, curved gene loops, and scarce biopsies break naive single-cell predictors.", idx)

    if idx == 3:
        # Slide 03: Massive Active Drug & Gene Atlases (Replogle, Tahoe-100M, Arc/CZ)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">From Passive Snapshots to 100-Million-Cell Active Atlases</text>'
            # Left: Passive vs Active comparison
            + _iso_box(26, 92, 212, 72, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="132" y="116" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Passive Tissue Snapshots</text>'
            '<text x="132" y="135" text-anchor="middle" fill="#8f7d69" font-family="Inter Tight,sans-serif" font-size="10">Dozens of genes move together</text>'
            '<text x="132" y="152" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Cannot split cause vs. bystander</text>'
            '<line x1="132" y1="168" x2="132" y2="192" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust-3)"/>'
            + _iso_box(26, 198, 212, 72, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="132" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Active Drug &amp; Gene Screens</text>'
            '<text x="132" y="241" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Push one gene or drug at a time</text>'
            '<text x="132" y="258" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Direct single-cell cause &amp; effect</text>'
            # Right card: Three landmark atlases
            '<rect x="274" y="84" width="322" height="190" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="290" y="106" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Verified Active Atlas Landmarks</text>'
            '<rect x="290" y="118" width="290" height="42" rx="4" fill="#ece4d5" stroke="#dccfba"/>'
            '<text x="302" y="136" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Replogle Atlas (2022)</text>'
            '<text x="302" y="152" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Millions of cells · Genome-scale gene edits</text>'
            '<rect x="290" y="168" width="290" height="44" rx="4" fill="#9b4019"/>'
            '<text x="302" y="186" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Tahoe-100M Drug Atlas (2025)</text>'
            '<text x="302" y="203" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">100M single cells · 50 lines · 1,100+ drugs</text>'
            '<rect x="290" y="220" width="290" height="42" rx="4" fill="#3a2e26"/>'
            '<text x="302" y="238" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Arc &amp; Chan Zuckerberg Open Hubs</text>'
            '<text x="302" y="254" fill="#dccfba" font-family="JetBrains Mono,monospace" font-size="9">Shared Virtual Cell platforms &amp; baselines</text>'
        )
        return _svg_wrap("Massive Active Drug & Gene Atlases", "Slide 03 · Active Atlases", body,
                         "Active screens measure real downstream shifts, yet still need human tissue validation.", idx)

    if idx == 4:
        # Slide 04: Strict Held-Out Tissue Benchmarks vs Simple Linear Rules
        body = (
            '<rect x="24" y="56" width="322" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Ahlmann-Eltze Audit (2024–2025)</text>'
            '<text x="40" y="96" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Unseen gene-edit prediction vs. simple baselines</text>'
            # Bar 1: Random leaked split
            '<text x="40" y="128" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Leaked Same-Plate Split (Illusion)</text>'
            '<rect x="40" y="136" width="276" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="40" y="136" width="246" height="18" rx="3" fill="#8f7d69"/>'
            '<text x="278" y="149" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.2">High (memorized)</text>'
            # Bar 2: Early cell model on unseen edits
            '<text x="40" y="178" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Early Cell Foundation Models (Unseen)</text>'
            '<rect x="40" y="186" width="276" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="40" y="186" width="168" height="18" rx="3" fill="#3a2e26"/>'
            '<text x="200" y="199" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.2">Matched or trailed</text>'
            # Bar 3: Simple linear rule on unseen edits
            '<text x="40" y="228" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Simple Linear Rule Baseline (Unseen)</text>'
            '<rect x="40" y="236" width="276" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="40" y="236" width="188" height="18" rx="3" fill="#9b4019"/>'
            '<text x="220" y="249" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.2">Matched / beat</text>'
            # Right: 3 Strict Holdout Gates
            '<text x="370" y="74" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Strict Holdout Walls</text>'
            + _iso_box(372, 92, 212, 48, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="478" y="114" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Cell-Exclusive Split</text>'
            '<text x="478" y="130" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Hold out entire cell types</text>'
            + _iso_box(372, 154, 212, 48, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="478" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Gene-Exclusive Split</text>'
            '<text x="478" y="192" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Never seen during training</text>'
            + _iso_box(372, 216, 212, 48, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="478" y="238" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Drug-Exclusive Split</text>'
            '<text x="478" y="254" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Separate plates, zero leaks</text>'
        )
        return _svg_wrap("Held-Out Tissue vs. Simple Linear Rule", "Slide 04 · Reality Check", body,
                         "Ahlmann-Eltze (2024–25) proved simple linear rules expose leaked splits immediately.", idx)

    if idx == 5:
        # Slide 05: Patient-Derived Tissue Models & Clean Origin Ledgers
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two Gates Pharma Buyers Require Before Signing</text>'
            # Left pipeline: Biology Gate
            + _iso_box(28, 92, 248, 174, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="152" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Gate A · Living Biology</text>'
            '<text x="152" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Patient Tissue Models</text>'
            '<line x1="48" y1="150" x2="256" y2="150" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="152" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11">3D Patient Mini-Tumors</text>'
            '<text x="152" y="194" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Orakl Oncology · Clinic survival match</text>'
            '<text x="152" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11">Human Bone &amp; Organ Atlases</text>'
            '<text x="152" y="240" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Relation Therapeutics · Real tissues</text>'
            # Connector arrow
            '<line x1="292" y1="180" x2="322" y2="180" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust-5)"/>'
            # Right ledger: Legal & Consent Gate
            + _iso_box(330, 92, 256, 174, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="458" y="116" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Gate B · Legal Safety</text>'
            '<text x="458" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Sample-Origin Ledger</text>'
            '<line x1="350" y1="150" x2="566" y2="150" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="458" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11">Hospital Biopsy Consent</text>'
            '<text x="458" y="194" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Auditable privacy &amp; revocation trail</text>'
            '<text x="458" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11">Nagoya Protocol Rules</text>'
            '<text x="458" y="240" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Verified benefit-sharing · Zero poison</text>'
        )
        return _svg_wrap("Patient Tissues & Sample-Origin Ledgers", "Slide 05 · Clinical Trust", body,
                         "Real patient tissues fix the biology gap; clean origin ledgers prevent legal data poisoning.", idx)

    if idx == 6:
        # Slide 06: Four Stubborn Gaps Where Current Research Still Breaks
        body = (
            '<text x="26" y="64" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Hard Boundaries Where Virtual Cells Still Break</text>'
            # Top-Left
            + _iso_box(28, 82, 266, 86, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="44" y="106" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Break 01 · Unseen Cell Types</text>'
            '<text x="44" y="128" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Different Organ Wiring</text>'
            '<text x="44" y="150" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Rules learned in cancer dishes fail in brain or heart</text>'
            # Top-Right
            + _iso_box(318, 82, 266, 86, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="334" y="106" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Break 02 · Multi-Drug Combos</text>'
            '<text x="334" y="128" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Non-Linear Drug Pairs</text>'
            '<text x="334" y="150" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Two drugs trigger amplified effects or toxicity</text>'
            # Bottom-Left
            + _iso_box(28, 184, 266, 86, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="44" y="208" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Break 03 · Immune Neighbors</text>'
            '<text x="44" y="230" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Multi-Cell Cross-Talk</text>'
            '<text x="44" y="252" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Single-cell models treat cells as isolated islands</text>'
            # Bottom-Right
            + _iso_box(318, 184, 266, 86, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="334" y="208" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Break 04 · Donor Variation</text>'
            '<text x="334" y="230" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Human-to-Human Shift</text>'
            '<text x="334" y="252" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Age, ancestry, and health change drug response</text>'
        )
        return _svg_wrap("Four Unsolved Failure Boundaries", "Slide 06 · Where It Breaks", body,
                         "Use virtual cells as scoped experiment planners inside tested tissues, never as oracles.", idx)

    if idx == 7:
        # Slide 07: Startup & Open Hub Landscape ($0.25B Underfunded Cluster)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Virtual-Cell Builder Layers ($0.25B Tracked Cluster)</text>'
            # Pillar 1: Patient Tissue Biobanks
            + _iso_box(28, 92, 168, 174, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="112" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Layer 1</text>'
            '<text x="112" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Patient Tissues</text>'
            '<line x1="46" y1="145" x2="178" y2="145" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="112" y="167" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Orakl Oncology</text>'
            '<text x="112" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">$34M · 3D tumor models</text>'
            '<text x="112" y="206" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Relation &amp; Noetik</text>'
            '<text x="112" y="221" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Bone &amp; spatial tumors</text>'
            '<text x="112" y="250" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Clinic-linked biopsies</text>'
            # Pillar 2: Active Atlas & Time-Series Labs
            + _iso_box(224, 92, 168, 174, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="308" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Layer 2</text>'
            '<text x="308" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Active Cell Labs</text>'
            '<line x1="242" y1="145" x2="374" y2="145" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="308" y="167" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Tahoe Therapeutics</text>'
            '<text x="308" y="182" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Tahoe-100M drug atlas</text>'
            '<text x="308" y="206" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Rivercell &amp; Turbine</text>'
            '<text x="308" y="221" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">$25M each · Holdouts</text>'
            '<text x="308" y="250" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Time-series &amp; checks</text>'
            # Pillar 3: Biodiversity & Open Hubs
            + _iso_box(420, 92, 168, 174, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="504" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Layer 3</text>'
            '<text x="504" y="134" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Origin &amp; Open</text>'
            '<line x1="438" y1="145" x2="570" y2="145" stroke="#dccfba"/>'
            '<text x="504" y="167" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Basecamp Research</text>'
            '<text x="504" y="182" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">$140M · Nagoya origin</text>'
            '<text x="504" y="206" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Arc &amp; Chan Zuckerberg</text>'
            '<text x="504" y="221" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Open Virtual Cell hubs</text>'
            '<text x="504" y="250" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Shared open baselines</text>'
        )
        return _svg_wrap("Virtual-Cell Startup & Open Landscape", "Slide 07 · Market Map", body,
                         "Only $0.25B (under 1.1%) of tracked scientific AI capital sits inside virtual cells.", idx)

    if idx == 8:
        # Slide 08: Capital Crowding ($23.14B) vs. Open Virtual-Cell Gap (1.1%)
        body = (
            '<rect x="24" y="56" width="572" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Tracked Scientific AI Funding ($23.14B Across 40 Startups)</text>'
            '<text x="42" y="96" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Nearly 80% crowds into simulation and shape folding; virtual cells hold under 1.1%</text>'
            # Row 1: Engineering Sim
            '<text x="42" y="126" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Engineering Simulation</text>'
            '<rect x="210" y="114" width="320" height="17" rx="3" fill="#3a2e26"/>'
            '<text x="538" y="126" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10">$12.78B</text>'
            # Row 2: Protein Folding
            '<text x="42" y="156" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Protein &amp; Antibody Models</text>'
            '<rect x="210" y="144" width="141" height="17" rx="3" fill="#54493f"/>'
            '<text x="360" y="156" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">$5.64B</text>'
            # Row 3: Agents, Materials, Math, Molecules
            '<text x="42" y="186" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Agents, Materials &amp; Sensing</text>'
            '<rect x="210" y="174" width="100" height="17" rx="3" fill="#8f7d69"/>'
            '<text x="319" y="186" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">$4.02B</text>'
            # Row 4: Robotic Wet Labs
            '<text x="42" y="216" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Robotic Wet Labs</text>'
            '<rect x="210" y="204" width="18" height="17" rx="3" fill="#c99b6d"/>'
            '<text x="236" y="216" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">$0.45B (1.9%)</text>'
            # Row 5: Virtual Cells (Rust Highlight)
            '<text x="42" y="248" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Virtual Cells (Clinical Gate)</text>'
            '<rect x="210" y="236" width="12" height="18" rx="3" fill="#9b4019"/>'
            '<text x="230" y="249" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">$0.25B (1.1%) · Open Gap</text>'
        )
        return _svg_wrap("Capital Crowding vs. The 1.1% Gap", "Slide 08 · Capital Map", body,
                         "Shape folding is crowded; virtual cells decide which drug targets survive real human trials.", idx)

    if idx == 9:
        # Slide 09: Patent & Defensibility Seams (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Cell Models vs. Cross-Layer Verification Seams</text>'
            '<rect x="382" y="52" width="212" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="488" y="68" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
            # Two concrete rust seams above
            + _iso_box(32, 98, 256, 94, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="160" y="124" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Seam 1 · Causal Gate</text>'
            '<text x="160" y="146" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Batch-Clean Check</text>'
            '<text x="160" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Strips plate drift &amp; scores against</text>'
            '<text x="160" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">held-out linear baseline automatically</text>'
            + _iso_box(316, 98, 256, 94, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="444" y="124" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Seam 2 · Legal Trail</text>'
            '<text x="444" y="146" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Origin Consent Ledger</text>'
            '<text x="444" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Links biopsy consent &amp; Nagoya rules</text>'
            '<text x="444" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">straight to exact training weights</text>'
            # Public prior art base
            + _iso_box(32, 214, 540, 50, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Public Prior Art · Standard Cell Networks &amp; Public Gene Tables</text>'
            '<text x="302" y="254" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Openly published · Broad AI-biology claims will not hold up</text>'
        )
        return _svg_wrap("Batch-Clean & Consent Ledger Seams", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): concrete runtime seams beat broad claims.", idx)

    if idx == 10:
        # Slide 10: What We Built and Verified (Course 08 & Course 10)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Verified Open Guides, Interactive Simulators &amp; Honest Audits</text>'
            + _iso_box(30, 94, 256, 114, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="158" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Course 08 · Open Guide</text>'
            '<text x="158" y="140" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">AI for Biology</text>'
            '<text x="158" y="164" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Single-cell switches · Gene knockouts</text>'
            '<text x="158" y="182" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Water binding · Active wet-lab loops</text>'
            + _iso_box(322, 94, 256, 114, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="450" y="118" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Course 10 · Open Guide</text>'
            '<text x="450" y="140" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">40-Startup Map</text>'
            '<text x="450" y="164" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">$23.14B audited across 8 groups</text>'
            '<text x="450" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">$0.25B virtual-cell cluster &amp; gaps</text>'
            # Bottom verification seal
            '<rect x="30" y="226" width="558" height="46" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="309" y="246" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Interactive cell-shift simulator · Mastery checks · Cryptographic source fingerprints</text>'
            '<text x="309" y="263" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Strictly honest record · Zero synthetic or invented vanity scores</text>'
        )
        return _svg_wrap("What We Built and Verified", "Slide 10 · Built Proof", body,
                         "Course 08 and Course 10 pair plain-English chapters with interactive disproof tools.", idx)

    if idx == 11:
        # Slide 11: 2027-2031 Path to Multi-Tissue Organ Twins
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">From Isolated Cells to Multi-Tissue Organ Twins (2027–2031)</text>'
            # Stage 1
            + _iso_box(28, 174, 166, 92, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="111" y="198" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Today · Static</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Single Cells</text>'
            '<text x="111" y="242" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">One dish, one snapshot</text>'
            '<line x1="204" y1="200" x2="222" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark-11)"/>'
            # Stage 2
            + _iso_box(224, 132, 166, 134, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">2027–2029 · Dynamic</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Tissue Maps</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Time-series single cells</text>'
            '<text x="307" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Spatial tumor slices</text>'
            '<text x="307" y="244" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">3D patient organ chips</text>'
            '<line x1="400" y1="158" x2="418" y2="136" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust-11)"/>'
            # Stage 3
            + _iso_box(420, 90, 166, 176, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="503" y="114" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">2029–2031 · Clinical</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Organ Twins</text>'
            '<text x="503" y="162" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Liver + heart + gut</text>'
            '<text x="503" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Immune side effects</text>'
            '<text x="503" y="202" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Drug-pair toxicity</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Before patient dose 1</text>'
        )
        return _svg_wrap("2027–2031 Multi-Tissue Organ Twins", "Slide 11 · 5-Year Outlook", body,
                         "Connecting organs over time flags hidden liver and heart toxicity before human trials start.", idx)

    # Slide 12: Ten-Minute Biotech Buyer Disproof Test
    body = (
        '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Ten-Minute Buyer Audit: Three Concrete Gates</text>'
        + _iso_box(28, 96, 166, 132, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="111" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Gate 1 · Holdout</text>'
        '<text x="111" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Unseen Tissue</text>'
        '<text x="111" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Hold out 1 full tissue</text>'
        '<text x="111" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Separate lab plate</text>'
        '<text x="111" y="204" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Zero batch leaks</text>'
        '<line x1="204" y1="162" x2="222" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust-12)"/>'
        + _iso_box(226, 96, 166, 132, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="309" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Gate 2 · Baseline</text>'
        '<text x="309" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Linear Rule</text>'
        '<text x="309" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Run simple linear rule</text>'
        '<text x="309" y="186" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">and mean shift beside AI</text>'
        '<text x="309" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Must beat cleanly</text>'
        '<line x1="402" y1="162" x2="420" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust-12)"/>'
        + _iso_box(424, 96, 166, 132, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="122" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Gate 3 · Origin</text>'
        '<text x="507" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Consent Ledger</text>'
        '<text x="507" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Verify biopsy consent</text>'
        '<text x="507" y="186" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Verify Nagoya rules</text>'
        '<text x="507" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Pass all 3 = Trust</text>'
        '<rect x="28" y="244" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Hold out one unseen tissue, beat a simple linear rule, and check origin consent before buying.</text>'
    )
    return _svg_wrap("Ten-Minute Buyer Disproof Test", "Slide 12 · Disproof Test", body,
                     "One unseen tissue, one simple linear rule, and one clean consent ledger expose hype fast.", idx)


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 4B</span>
        <span class="s-tag">Virtual Cells on Unseen Tissues</span>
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
  <title>Trend 4B · Virtual Cells Tested on Unseen Human Tissues · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 4B Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-4b-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-4b-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 4B · Virtual Cells Tested on Unseen Human Tissues · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 4B Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-4b-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 4B</div>
    <h1>Virtual Cells Tested on Unseen Human Tissues</h1>
    <p>Why lab-dish cell predictors fail inside real human organs, how active atlases and linear-baseline holdouts separate real biology from hype, and why patient tissues plus consent ledgers anchor clinical trust.</p>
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
