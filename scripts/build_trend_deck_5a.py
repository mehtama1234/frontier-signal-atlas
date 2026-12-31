#!/usr/bin/env python3
"""Build Trend 5A Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-5a-active-quantum-error-correction.md

Writes:
  site/trends/trend-5a-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-5a-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-5a-active-quantum-error-correction.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-5a-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-5a-brief.html"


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
    doc_title = "Trend 5A · Active Quantum Error Correction Below Threshold"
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
  <rect x="16" y="13" width="202" height="20" rx="10" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>
  <text x="117" y="26.5" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">{esc(tag)}</text>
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
        # Slide 01: Above vs Below the Error Threshold
        body = (
            '<rect x="24" y="56" width="308" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Grid Size vs. Logical Error Rate</text>'
            '<line x1="56" y1="242" x2="312" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="56" y1="98" x2="56" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="184" y="264" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Protective grid width (3 to 5 to 7)</text>'
            # Threshold line
            '<line x1="56" y1="168" x2="312" y2="168" stroke="#c8b8a2" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="308" y="162" text-anchor="end" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="8.8">Error threshold cutoff</text>'
            # Above threshold: rising error
            '<path d="M74,152 C140,140 218,124 298,108" fill="none" stroke="#3a2e26" stroke-width="2.6" stroke-dasharray="6 4"/>'
            '<circle cx="298" cy="108" r="4.5" fill="#3a2e26"/>'
            '<text x="152" y="114" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Above cutoff · Worse</text>'
            # Below threshold: plunging error
            '<path d="M74,182 C144,198 220,218 298,232" fill="none" stroke="#9b4019" stroke-width="3.2"/>'
            '<circle cx="298" cy="232" r="4.5" fill="#9b4019"/>'
            '<text x="156" y="228" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Below cutoff · Drops fast</text>'
            # Right side: 2.5D grid comparison
            '<text x="356" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two Sides of the Cutoff</text>'
            + _iso_box(360, 96, 224, 72, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="472" y="122" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Noisy Hardware (Above)</text>'
            '<text x="472" y="141" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Extra wires add more noise</text>'
            '<text x="472" y="157" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Bigger grid = Faster failure</text>'
            + _iso_box(360, 192, 224, 72, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="472" y="218" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Clean Hardware (Below)</text>'
            '<text x="472" y="237" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Error chains grow exponentially rare</text>'
            '<text x="472" y="253" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Bigger grid = Protected unit</text>'
        )
        return _svg_wrap("Threshold Turns Scale Around", "Slide 01 · The Problem", body,
                         "Above the error ceiling, bigger grids amplify noise; below it, errors drop exponentially.")

    if idx == 2:
        # Slide 02: Four Physical Walls Blocking Classical Backups
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Physical Rules That Break Classical Copy-and-Vote</text>'
            + _iso_box(28, 86, 266, 78, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="161" y="112" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Rule 1 · No Cloning</text>'
            '<text x="161" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Cannot Copy Unknown State</text>'
            '<text x="161" y="150" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Triple majority backups are forbidden</text>'
            + _iso_box(318, 86, 266, 78, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="451" y="112" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Rule 2 · Destructive Peeking</text>'
            '<text x="451" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Direct Reading Erases Waves</text>'
            '<text x="451" y="150" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Forces the hidden blend to plain 0 or 1</text>'
            + _iso_box(28, 186, 266, 78, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="161" y="212" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Rule 3 · Ambient Drift</text>'
            '<text x="161" y="232" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Heat, Radio Static &amp; Crosstalk</text>'
            '<text x="161" y="250" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Continuous microsecond disturbances</text>'
            + _iso_box(318, 186, 266, 78, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="451" y="212" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Rule 4 · Correlated Bursts</text>'
            '<text x="451" y="232" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Cosmic Rays Hit Neighbors Together</text>'
            '<text x="451" y="250" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Simultaneous faults defeat isolated checks</text>'
        )
        return _svg_wrap("Why Classical Backups Fail", "Slide 02 · Hard Physics", body,
                         "Quantum protection must spot faults without copying, without peeking, and across burst hits.")

    if idx == 3:
        # Slide 03: Neighbor Parity Checks Without Peeking
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Indirect Parity Check: Compare Neighbors, Keep State Hidden</text>'
            # Left: 4 Data units around 1 Helper unit (Clean state)
            '<rect x="26" y="84" width="248" height="190" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="150" y="104" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Clean Cycle (Neighbors Agree)</text>'
            # Lines to center
            '<line x1="88" y1="142" x2="150" y2="180" stroke="#8f7d69" stroke-width="1.8"/>'
            '<line x1="212" y1="142" x2="150" y2="180" stroke="#8f7d69" stroke-width="1.8"/>'
            '<line x1="88" y1="218" x2="150" y2="180" stroke="#8f7d69" stroke-width="1.8"/>'
            '<line x1="212" y1="218" x2="150" y2="180" stroke="#8f7d69" stroke-width="1.8"/>'
            # 4 data circles
            '<circle cx="88" cy="142" r="18" fill="#3a2e26"/><text x="88" y="146" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Data</text>'
            '<circle cx="212" cy="142" r="18" fill="#3a2e26"/><text x="212" y="146" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Data</text>'
            '<circle cx="88" cy="218" r="18" fill="#3a2e26"/><text x="88" y="222" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Data</text>'
            '<circle cx="212" cy="218" r="18" fill="#3a2e26"/><text x="212" y="222" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Data</text>'
            # Helper center
            '<rect x="122" y="162" width="56" height="36" rx="6" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.4"/>'
            '<text x="150" y="178" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="9.5" font-weight="500">Helper</text>'
            '<text x="150" y="191" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Match</text>'
            '<text x="150" y="260" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Hidden wave untouched</text>'
            # Arrow between panels
            '<line x1="282" y1="180" x2="322" y2="180" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            # Right: 1 Data unit flipped -> Helper alerts
            '<rect x="330" y="84" width="268" height="190" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.4"/>'
            '<text x="464" y="104" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Single Flip Caught Immediately</text>'
            '<line x1="398" y1="142" x2="464" y2="180" stroke="#9b4019" stroke-width="2.2"/>'
            '<line x1="530" y1="142" x2="464" y2="180" stroke="#8f7d69" stroke-width="1.8"/>'
            '<line x1="398" y1="218" x2="464" y2="180" stroke="#8f7d69" stroke-width="1.8"/>'
            '<line x1="530" y1="218" x2="464" y2="180" stroke="#8f7d69" stroke-width="1.8"/>'
            '<circle cx="398" cy="142" r="19" fill="#9b4019"/><text x="398" y="146" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Flip!</text>'
            '<circle cx="530" cy="142" r="18" fill="#3a2e26"/><text x="530" y="146" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Data</text>'
            '<circle cx="398" cy="218" r="18" fill="#3a2e26"/><text x="398" y="222" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Data</text>'
            '<circle cx="530" cy="218" r="18" fill="#3a2e26"/><text x="530" y="222" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Data</text>'
            '<rect x="434" y="162" width="60" height="36" rx="6" fill="#9b4019" stroke="#3a2e26" stroke-width="1.4"/>'
            '<text x="464" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="9.5" font-weight="500">Alert!</text>'
            '<text x="464" y="191" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Mismatch</text>'
            '<text x="464" y="260" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Fault located · Value never read</text>'
        )
        return _svg_wrap("Neighbor Parity Without Peeking", "Slide 03 · Parity Checks", body,
                         "Helper units report agreement or mismatch without ever revealing the stored quantum value.")

    if idx == 4:
        # Slide 04: Google Quantum Willow Scaling (Width 3 -> 5 -> 7)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Google Quantum Willow (December 2024): Halving Error Each Step</text>'
            # Three descending error steps (2.5D blocks)
            + _iso_box(28, 100, 92, 146, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="74" y="128" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Width 3</text>'
            '<text x="74" y="148" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Baseline grid</text>'
            '<text x="74" y="226" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9.2">Error 1.0x</text>'
            '<line x1="132" y1="170" x2="152" y2="170" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(156, 148, 92, 98, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="202" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Width 5</text>'
            '<text x="202" y="196" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10">Halved error</text>'
            '<text x="202" y="226" text-anchor="middle" fill="#dccfba" font-family="JetBrains Mono,monospace" font-size="9.2">~0.47x</text>'
            '<line x1="260" y1="196" x2="280" y2="196" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(284, 186, 92, 60, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="330" y="210" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Width 7</text>'
            '<text x="330" y="230" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">~0.22x</text>'
            # Right card: Lifetime comparison
            '<rect x="400" y="88" width="200" height="176" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="416" y="112" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Lifetime Milestone</text>'
            '<text x="416" y="142" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5">Best single physical unit</text>'
            '<rect x="416" y="150" width="76" height="18" rx="3" fill="#8f7d69"/>'
            '<text x="500" y="163" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">1.0x</text>'
            '<text x="416" y="194" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Protected logical unit</text>'
            '<rect x="416" y="202" width="166" height="18" rx="3" fill="#9b4019"/>'
            '<text x="576" y="215" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">&gt;2.4x</text>'
            '<text x="416" y="248" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Knill-Laflamme-Zurek + Fowler</text>'
        )
        return _svg_wrap("Surface Grid Scaling Below Threshold", "Slide 04 · Willow Proof", body,
                         "Widening Willow's checkerboard from 3 to 5 to 7 cut errors roughly in half at each step.")

    if idx == 5:
        # Slide 05: Leakage Removal & Real-Time Decoding Loop
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Active Leakage Cleanup Paired With Sub-Microsecond Decoding</text>'
            # Left card: Energy levels & Leakage sweep
            '<rect x="26" y="86" width="234" height="188" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="108" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12">Energy-Level Leakage Sweep</text>'
            '<rect x="44" y="126" width="128" height="28" rx="4" fill="#9b4019"/>'
            '<text x="108" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Leaked Level (2)</text>'
            '<rect x="44" y="172" width="128" height="28" rx="4" fill="#3a2e26"/>'
            '<text x="108" y="190" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10">Valid State (1)</text>'
            '<rect x="44" y="218" width="128" height="28" rx="4" fill="#ece4d5" stroke="#3a2e26"/>'
            '<text x="108" y="236" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10">Valid State (0)</text>'
            # Curved return arrow
            '<path d="M178,140 C226,140 226,228 180,228" fill="none" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            '<text x="218" y="182" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Reset</text>'
            '<text x="218" y="195" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">pulse</text>'
            # Right side: Live control loop
            + _iso_box(290, 96, 134, 62, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="357" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Quantum Chip</text>'
            '<text x="357" y="140" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">1 parity map / us</text>'
            '<line x1="436" y1="126" x2="462" y2="126" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(466, 96, 124, 62, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="528" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Fast Decoder</text>'
            '<text x="528" y="140" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">&lt;1 us solve time</text>'
            # Return loop bottom box
            '<line x1="528" y1="164" x2="528" y2="196" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            + _iso_box(290, 200, 300, 62, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="440" y="226" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Live Tracking &amp; Burst Shielding</text>'
            '<text x="440" y="244" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Zero backlog · Stays below threshold over long runs</text>'
        )
        return _svg_wrap("Leakage Cleanup & Real-Time Decoding", "Slide 05 · Active Defense", body,
                         "Sweeping leaked states and decoding faster than 1 microsecond prevent error backlogs.")

    if idx == 6:
        # Slide 06: Three Hard Walls Still Blocking Full Machines
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Open Engineering Walls Beyond Single-Unit Memory</text>'
            # Pillar 1: Cosmic-ray burst
            + _iso_box(28, 92, 168, 174, 15, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="112" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 1 · Bursts</text>'
            '<text x="112" y="140" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Cosmic-Ray Hits</text>'
            '<line x1="48" y1="154" x2="176" y2="154" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="112" y="180" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Vibrations hit many</text>'
            '<text x="112" y="198" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">units at once</text>'
            '<text x="112" y="232" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Breaks independent</text>'
            '<text x="112" y="246" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">noise assumption</text>'
            # Pillar 2: Physical-to-logical ratio
            + _iso_box(224, 92, 168, 174, 15, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="308" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 2 · Ratio</text>'
            '<text x="308" y="140" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Hardware Tax</text>'
            '<line x1="244" y1="154" x2="372" y2="154" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="308" y="180" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Hundreds to 1,000</text>'
            '<text x="308" y="198" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">physical units per 1</text>'
            '<text x="308" y="232" text-anchor="middle" fill="#dccfba" font-family="JetBrains Mono,monospace" font-size="9">Fridge heat &amp; wiring</text>'
            '<text x="308" y="246" text-anchor="middle" fill="#dccfba" font-family="JetBrains Mono,monospace" font-size="9">limits scale sharply</text>'
            # Pillar 3: Magic-state factories
            + _iso_box(420, 92, 168, 174, 15, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="504" y="118" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Wall 3 · Logic</text>'
            '<text x="504" y="140" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Magic Factories</text>'
            '<line x1="440" y1="154" x2="568" y2="154" stroke="#dccfba"/>'
            '<text x="504" y="180" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Universal math needs</text>'
            '<text x="504" y="198" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">purified helper states</text>'
            '<text x="504" y="232" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Uses ~50%+ of total</text>'
            '<text x="504" y="246" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">machine chip area</text>'
        )
        return _svg_wrap("Where Current Research Still Breaks", "Slide 06 · Open Walls", body,
                         "Correlated bursts, high physical ratios, and magic-state factories remain the core hurdles.")

    if idx == 7:
        # Slide 07: Startup & Industry Landscape (7 Leaders in 3 Pillars)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Seven Leaders Across Hardware Physics and Real-Time Decoders</text>'
            # Pillar 1: Superconducting & Cat
            + _iso_box(28, 92, 168, 174, 15, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="112" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Cold Chips</text>'
            '<text x="112" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Superconducting</text>'
            '<line x1="48" y1="148" x2="176" y2="148" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="112" y="174" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Google Quantum</text>'
            '<text x="112" y="191" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.6">Willow surface grids</text>'
            '<text x="112" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Alice &amp; Bob</text>'
            '<text x="112" y="239" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.6">Bit-flip shielded cat units</text>'
            # Pillar 2: Ions, Atoms, Light
            + _iso_box(224, 92, 168, 174, 15, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="308" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Flexible Links</text>'
            '<text x="308" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Ions, Atoms, Light</text>'
            '<line x1="244" y1="148" x2="372" y2="148" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="308" y="170" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Quantinuum &amp; IonQ</text>'
            '<text x="308" y="185" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Clean all-to-all ions</text>'
            '<text x="308" y="208" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">QuEra</text>'
            '<text x="308" y="223" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Movable neutral atoms</text>'
            '<text x="308" y="246" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">PsiQuantum</text>'
            '<text x="308" y="260" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Silicon light chips</text>'
            # Pillar 3: Real-Time Decoders
            + _iso_box(420, 92, 168, 174, 15, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="504" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Shared Stack</text>'
            '<text x="504" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Decoder Silicon</text>'
            '<line x1="440" y1="148" x2="568" y2="148" stroke="#dccfba"/>'
            '<text x="504" y="180" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">Riverlane</text>'
            '<text x="504" y="199" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Dedicated real-time</text>'
            '<text x="504" y="215" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">error decoding chips</text>'
            '<text x="504" y="246" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Works across platforms</text>'
        )
        return _svg_wrap("Industry Landscape: Seven Leaders", "Slide 07 · Market Map", body,
                         "Hardware bets trade speed, wiring, and scale while real-time decoders serve every platform.")

    if idx == 8:
        # Slide 08: Capital Crowding vs Open Market Gaps
        body = (
            '<rect x="24" y="56" width="572" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="80" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Enterprise Value Over Time: Raw Counts vs. Verified Logical Audits</text>'
            '<line x1="66" y1="242" x2="564" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="66" y1="100" x2="66" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="315" y="264" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Industry maturity (2025 to 2030)</text>'
            # Falling vanity count curve
            '<path d="M74,118 C184,132 330,188 554,224" fill="none" stroke="#8f7d69" stroke-width="2.6" stroke-dasharray="6 4"/>'
            '<circle cx="554" cy="224" r="4.5" fill="#8f7d69"/>'
            '<text x="344" y="218" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Crowded raw physical unit counts (fading signal)</text>'
            # Rising logical-gate testing & burst diagnostics curve
            '<path d="M74,218 C196,194 344,144 554,108" fill="none" stroke="#9b4019" stroke-width="3.2"/>'
            '<circle cx="554" cy="108" r="5" fill="#9b4019"/>'
            '<text x="278" y="116" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Verified logical-gate tests &amp; burst diagnostics</text>'
            # Crossover callout
            '<circle cx="246" cy="166" r="6" fill="#3a2e26"/>'
            '<line x1="246" y1="172" x2="246" y2="242" stroke="#3a2e26" stroke-width="1" stroke-dasharray="3 3"/>'
            '<text x="258" y="162" text-anchor="start" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Buyer focus shift</text>'
        )
        return _svg_wrap("Crowded Counts vs. Open Audit Gaps", "Slide 08 · Capital vs. Gaps", body,
                         "Raw physical unit counts are crowded; independent logical-gate and burst diagnostics stay open.")

    if idx == 9:
        # Slide 09: Patent & Defensibility Boundaries (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Grid Math vs. Cross-Layer Control Seams</text>'
            # Status stamp
            '<rect x="382" y="54" width="212" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="488" y="70" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
            # Public prior art base
            + _iso_box(34, 212, 536, 50, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="234" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Public Prior Art · Neighbor Parity &amp; Two-Dimensional Surface Grids</text>'
            '<text x="302" y="252" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Openly published for decades · Not defensible as broad claims</text>'
            # Two concrete rust seams stacked above
            + _iso_box(34, 102, 256, 90, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="162" y="128" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Seam 1 · Cycle Control</text>'
            '<text x="162" y="150" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Leakage-Aware Scheduling</text>'
            '<text x="162" y="172" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Interleaves reset pulses without stalling gates</text>'
            + _iso_box(314, 102, 256, 90, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="442" y="128" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Seam 2 · Live Quarantine</text>'
            '<text x="442" y="150" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Burst-Isolation Routing</text>'
            '<text x="442" y="172" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Flags correlated spikes &amp; shields nearby units</text>'
        )
        return _svg_wrap("Leakage & Burst-Isolation Seams", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): concrete timing and isolation seams.")

    if idx == 10:
        # Slide 10: What We Built & Verified in Course 14
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Course 14: Quantum Error Correction From First Principles</text>'
            + _iso_box(30, 94, 256, 114, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="158" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Open Course Site</text>'
            '<text x="158" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Ten Plain Chapters</text>'
            '<text x="158" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Whitepaper, deck &amp; cheat sheet</text>'
            '<text x="158" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Mastery check &amp; 5-min audio brief</text>'
            + _iso_box(322, 94, 256, 114, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="450" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Interactive Browser Lab</text>'
            '<text x="450" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Threshold Simulator</text>'
            '<text x="450" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Tune physical error &amp; grid distance</text>'
            '<text x="450" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Watch crossing flip from worse to better</text>'
            # Bottom verification seal
            '<rect x="30" y="228" width="558" height="44" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="309" y="248" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Every primary citation carries verifiable cryptographic source fingerprints</text>'
            '<text x="309" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.3">Strictly honest engineering scope · Zero synthetic vanity scores</text>'
        )
        return _svg_wrap("What We Built in Course 14", "Slide 10 · Built Proof", body,
                         "Open plain-English chapters, threshold simulator, mastery check, and verified source hashes.")

    if idx == 11:
        # Slide 11: 2027-2031 Path to Chemistry & Materials
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three-to-Five Year Path to Useful Scientific Computing (2027–2031)</text>'
            # Stage 1
            + _iso_box(28, 174, 166, 92, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="111" y="198" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Today · Milestone 1</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">1 Logical Unit</text>'
            '<text x="111" y="242" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Memory outlives hardware</text>'
            '<line x1="206" y1="200" x2="224" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 2
            + _iso_box(224, 132, 166, 134, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">2027–2029 · Logic</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Multi-Unit Gates</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Clean two-unit operations</text>'
            '<text x="307" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Compact magic factories</text>'
            '<text x="307" y="244" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Denser low-overhead codes</text>'
            '<line x1="402" y1="158" x2="420" y2="136" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 3
            + _iso_box(420, 90, 166, 176, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="503" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">2029–2031 · Science</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">100s of Units</text>'
            '<text x="503" y="162" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Battery electrolytes</text>'
            '<text x="503" y="182" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Catalyst molecules</text>'
            '<text x="503" y="202" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">New material physics</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Far ahead of code-breaking</text>'
        )
        return _svg_wrap("2027–2031 Scientific Utility Window", "Slide 11 · 5-Year Outlook", body,
                         "Reliable logical operations across hundreds of units enable chemistry long before factoring.")

    # Slide 12: Two-Minute Executive Disproof Test
    body = (
        '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two-Minute Executive Audit: Three Concrete Disproof Checks</text>'
        + _iso_box(28, 96, 166, 132, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="111" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Check 1 · Scaling</text>'
        '<text x="111" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Widen the Grid</text>'
        '<text x="111" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Did logical errors fall</text>'
        '<text x="111" y="186" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">or rise at larger width?</text>'
        '<text x="111" y="206" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Must fall cleanly</text>'
        '<line x1="204" y1="162" x2="222" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(226, 96, 166, 132, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="309" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Check 2 · Baseline</text>'
        '<text x="309" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Best Single Unit</text>'
        '<text x="309" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Did logical lifetime beat</text>'
        '<text x="309" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">the best physical part?</text>'
        '<text x="309" y="206" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Not just an average</text>'
        '<line x1="402" y1="162" x2="420" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(424, 96, 166, 132, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="122" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Check 3 · Bursts</text>'
        '<text x="507" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Long-Run Tail</text>'
        '<text x="507" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Check correlated bursts</text>'
        '<text x="507" y="186" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">and live decoding speed</text>'
        '<text x="507" y="206" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Pass all 3 = Real</text>'
        '<rect x="28" y="244" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Ask if a bigger grid cut logical errors—that single test separates real progress from noise.</text>'
    )
    return _svg_wrap("Two-Minute Executive Disproof Test", "Slide 12 · Disproof Test", body,
                     "Check grid-scaling drop, best-unit lifetime beat, and burst tail before trusting any headline.")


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 5A</span>
        <span class="s-tag">Active Quantum Error Correction</span>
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
  <title>Trend 5A · Active Quantum Error Correction Below Threshold · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 5A Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-5a-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-5a-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 5A · Active Quantum Error Correction Below Threshold · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 5A Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-5a-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 5A</div>
    <h1>Active Quantum Error Correction Below Threshold</h1>
    <p>How indirect neighbor parity checks, below-threshold surface grids, active leakage cleanup, and sub-microsecond classical decoders turn fragile quantum hardware into protected logical units.</p>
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
