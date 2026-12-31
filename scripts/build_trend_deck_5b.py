#!/usr/bin/env python3
"""Build Trend 5B Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-5b-microsecond-real-time-decoders.md

Writes:
  site/trends/trend-5b-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-5b-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-5b-microsecond-real-time-decoders.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-5b-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-5b-brief.html"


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
    doc_title = "Trend 5B · Microsecond Real-Time Quantum Decoders"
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
        # Slide 01: Tight Closed Quantum-Classical Loop
        body = (
            '<text x="28" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Live Quantum-Classical Feedback Loop</text>'
            + _iso_box(28, 92, 174, 114, 18, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="115" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Inside Cold Fridge</text>'
            '<text x="115" y="146" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="14">Quantum Chip</text>'
            '<text x="115" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Helper bits check parity</text>'
            '<text x="115" y="186" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">1 round / microsecond</text>'
            # Top forward arrow: Parity alerts
            '<path d="M214,124 L374,124" fill="none" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            '<rect x="232" y="98" width="128" height="20" rx="4" fill="#fbf8f2" stroke="#dccfba" stroke-width="1"/>'
            '<text x="296" y="111.5" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Parity mismatch clues</text>'
            # Bottom return arrow: Correction & branching gate
            '<path d="M380,178 L218,178" fill="none" stroke="#3a2e26" stroke-width="2.4" marker-end="url(#arr-dark)"/>'
            '<rect x="232" y="186" width="128" height="20" rx="4" fill="#fbf8f2" stroke="#dccfba" stroke-width="1"/>'
            '<text x="296" y="199.5" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9">Next branching gate</text>'
            # Right classical decoder box
            + _iso_box(386, 92, 198, 114, 18, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="485" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Beside Fridge</text>'
            '<text x="485" y="146" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="14">Classical Decoder</text>'
            '<text x="485" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Pinpoints flipped bits live</text>'
            '<text x="485" y="186" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Must beat 1 microsecond</text>'
            # Bottom comparison bar
            '<rect x="28" y="228" width="272" height="46" rx="6" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.2"/>'
            '<text x="164" y="247" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Fast Decoder (&lt; 1 microsecond)</text>'
            '<text x="164" y="264" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Queue stays at zero · Program runs live</text>'
            '<rect x="316" y="228" width="276" height="46" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.5" stroke-dasharray="5 3"/>'
            '<text x="454" y="247" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Slow Decoder (&gt; 1 microsecond)</text>'
            '<text x="454" y="264" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Unread alerts pile up · Quantum gates stall</text>'
        )
        return _svg_wrap("Quantum-Classical Loop", "Slide 01 · The Problem", body,
                         "A quantum processor never pauses; a slow classical decoder beside it freezes the program.")

    if idx == 2:
        # Slide 02: Exponential Backlog Cliff
        body = (
            '<rect x="24" y="56" width="318" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Unread Error Queue vs. Time</text>'
            '<line x1="60" y1="238" x2="320" y2="238" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="60" y1="92" x2="60" y2="238" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="190" y="260" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Branching quantum steps over time</text>'
            # Safe flat curve
            '<path d="M64,228 L314,228" fill="none" stroke="#3a2e26" stroke-width="2.6"/>'
            '<circle cx="314" cy="228" r="4" fill="#3a2e26"/>'
            '<text x="234" y="220" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9">0.8 microsec (flat)</text>'
            # Exponential runaway curve
            '<path d="M64,226 C135,222 195,204 242,158 C268,132 288,108 308,96" fill="none" stroke="#9b4019" stroke-width="3"/>'
            '<circle cx="308" cy="96" r="4.5" fill="#9b4019"/>'
            '<text x="194" y="112" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">1.1 microsec (backlog explodes)</text>'
            # Right: 2.5D stacked backlog blocks + wire heat
            '<text x="364" y="74" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Waiting Creates New Noise</text>'
            + _iso_box(366, 206, 212, 30, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="472" y="225" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10">Round 1 · Waiting on decoder</text>'
            + _iso_box(366, 168, 212, 30, 16, "#ece4d5", "#e3b98f", "#c99b6d")
            + '<text x="472" y="187" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10">Round 2 · Fresh noise arrives</text>'
            + _iso_box(366, 130, 212, 30, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="472" y="149" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Round 3 · Queue doubles again</text>'
            + _iso_box(366, 92, 212, 30, 16, "#e3b98f", "#3a2e26", "#211a16")
            + '<text x="472" y="111" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Terabits/sec · Tiny cold power</text>'
            '<rect x="366" y="248" width="224" height="28" rx="5" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>'
            '<text x="478" y="266" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Terhal (2015) · Skoric et al. (2023)</text>'
        )
        return _svg_wrap("The Exponential Backlog Cliff", "Slide 02 · Why It Is Hard", body,
                         "Falling ten percent behind the cycle turns unread clues into an exponential stall.")

    if idx == 3:
        # Slide 03: Sparse Blossom vs Union-Find
        body = (
            # Left card: Sparse Blossom
            '<rect x="24" y="56" width="278" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Sparse Blossom (2023)</text>'
            '<text x="38" y="92" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Explores only active mismatch spots</text>'
            # Mini 5x4 grid of quiet dots with 4 active rust nodes paired
            '<circle cx="62" cy="122" r="4" fill="#dccfba"/><circle cx="102" cy="122" r="4" fill="#dccfba"/>'
            '<circle cx="142" cy="122" r="6" fill="#9b4019"/><circle cx="182" cy="122" r="4" fill="#dccfba"/><circle cx="222" cy="122" r="4" fill="#dccfba"/>'
            '<circle cx="62" cy="156" r="4" fill="#dccfba"/><circle cx="102" cy="156" r="6" fill="#9b4019"/>'
            '<circle cx="142" cy="156" r="4" fill="#dccfba"/><circle cx="182" cy="156" r="4" fill="#dccfba"/><circle cx="222" cy="156" r="6" fill="#9b4019"/>'
            '<circle cx="62" cy="190" r="4" fill="#dccfba"/><circle cx="102" cy="190" r="4" fill="#dccfba"/>'
            '<circle cx="142" cy="190" r="4" fill="#dccfba"/><circle cx="182" cy="190" r="6" fill="#9b4019"/><circle cx="222" cy="190" r="4" fill="#dccfba"/>'
            # Sparse matching links
            '<line x1="102" y1="156" x2="142" y2="122" stroke="#9b4019" stroke-width="2.4"/>'
            '<line x1="182" y1="190" x2="222" y2="156" stroke="#9b4019" stroke-width="2.4"/>'
            '<rect x="38" y="218" width="250" height="44" rx="5" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>'
            '<text x="163" y="236" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">Distance 17 under 1 microsecond</text>'
            '<text x="163" y="252" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="9.5">Single ordinary processor core</text>'
            # Right card: Union-Find
            '<rect x="318" y="56" width="278" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="332" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Union-Find Clusters (2021)</text>'
            '<text x="332" y="92" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Grows fast local clusters in near-linear time</text>'
            # Growing cluster rings
            '<circle cx="408" cy="152" r="32" fill="#e3b98f" fill-opacity="0.38" stroke="#9b4019" stroke-width="1.6" stroke-dasharray="4 3"/>'
            '<circle cx="408" cy="152" r="6" fill="#9b4019"/>'
            '<circle cx="440" cy="136" r="6" fill="#9b4019"/>'
            '<circle cx="516" cy="168" r="28" fill="#ece4d5" fill-opacity="0.7" stroke="#3a2e26" stroke-width="1.6" stroke-dasharray="4 3"/>'
            '<circle cx="504" cy="162" r="6" fill="#3a2e26"/>'
            '<circle cx="528" cy="174" r="6" fill="#3a2e26"/>'
            '<rect x="332" y="218" width="250" height="44" rx="5" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>'
            '<text x="457" y="236" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">Near-linear time · Tiny chip logic</text>'
            '<text x="457" y="252" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Trades tiny accuracy margin for raw speed</text>'
        )
        return _svg_wrap("Sparse Blossom vs. Union-Find", "Slide 03 · Fast Decoders", body,
                         "Skipping quiet regions lets sparse graph matchers and cluster decoders beat 1 microsecond.")

    if idx == 4:
        # Slide 04: Learned Neural Decoders (AlphaQubit)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Real Hardware Noise Into AlphaQubit</text>'
            + _iso_box(26, 86, 152, 42, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="102" y="106" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Wire Crosstalk</text>'
            '<text x="102" y="120" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Pulses bleed over</text>'
            + _iso_box(26, 144, 152, 42, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="102" y="164" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Signal Leakage</text>'
            '<text x="102" y="178" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Leaves 0 / 1 states</text>'
            + _iso_box(26, 202, 152, 42, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="102" y="222" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Analog Readout</text>'
            '<text x="102" y="236" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Soft clue confidence</text>'
            # Arrows into AlphaQubit
            '<line x1="186" y1="107" x2="232" y2="152" stroke="#9b4019" stroke-width="1.8" marker-end="url(#arr-rust)"/>'
            '<line x1="186" y1="165" x2="232" y2="165" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            '<line x1="186" y1="223" x2="232" y2="178" stroke="#9b4019" stroke-width="1.8" marker-end="url(#arr-rust)"/>'
            # Center AlphaQubit block
            + _iso_box(240, 108, 134, 112, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="307" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="14">AlphaQubit</text>'
            '<text x="307" y="162" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">DeepMind (2024)</text>'
            '<text x="307" y="182" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Trained on real</text>'
            '<text x="307" y="198" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Sycamore data</text>'
            # Right trade-off card
            '<rect x="404" y="64" width="194" height="210" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="418" y="88" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Accuracy vs. Clock</text>'
            '<text x="418" y="114" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Real-Chip Accuracy</text>'
            '<rect x="418" y="122" width="164" height="16" rx="3" fill="#ece4d5"/>'
            '<rect x="418" y="122" width="150" height="16" rx="3" fill="#9b4019"/>'
            '<text x="562" y="133.5" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9">Beats matching</text>'
            '<text x="418" y="166" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">1-Microsecond Budget</text>'
            '<rect x="418" y="174" width="164" height="16" rx="3" fill="#ece4d5"/>'
            '<rect x="418" y="174" width="76" height="16" rx="3" fill="#3a2e26"/>'
            '<text x="576" y="185.5" text-anchor="end" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Hard at scale</text>'
            '<rect x="418" y="212" width="164" height="46" rx="4" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>'
            '<text x="500" y="230" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="9.5">Needs smaller weights</text>'
            '<text x="500" y="246" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">or custom neural silicon</text>'
        )
        return _svg_wrap("Machine-Learning Decoders", "Slide 04 · AlphaQubit", body,
                         "Learned decoders capture real crosstalk and leakage, yet must shrink to beat 1 microsecond.")

    if idx == 5:
        # Slide 05: Dedicated Decoder Silicon & Parallel Sliding Windows
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Parallel Sliding Windows Across Dedicated Decoder Silicon</text>'
            # Continuous parity stream bar at top
            '<rect x="26" y="78" width="568" height="28" rx="5" fill="#3a2e26"/>'
            '<text x="310" y="96" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.8">Live 1-Megahertz Parity Stream  &rarr;  Sliced Into Overlapping Time Windows</text>'
            # 3 parallel sliding windows
            + _iso_box(34, 134, 158, 72, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="113" y="158" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Engine 1 · Window A</text>'
            '<text x="113" y="176" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Rounds 1 to 10</text>'
            '<text x="113" y="194" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Overlap seam 9–10</text>'
            + _iso_box(226, 134, 158, 72, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="305" y="158" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Engine 2 · Window B</text>'
            '<text x="305" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Rounds 9 to 18</text>'
            '<text x="305" y="194" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Overlap seam 17–18</text>'
            + _iso_box(418, 134, 158, 72, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="497" y="158" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Engine 3 · Window C</text>'
            '<text x="497" y="176" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Rounds 17 to 26</text>'
            '<text x="497" y="194" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Stitched live</text>'
            # Vertical feed lines
            '<line x1="113" y1="106" x2="113" y2="128" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            '<line x1="305" y1="106" x2="305" y2="128" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            '<line x1="497" y1="106" x2="497" y2="128" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            # Seam connectors
            '<line x1="200" y1="170" x2="222" y2="170" stroke="#3a2e26" stroke-width="2" stroke-dasharray="3 2"/>'
            '<line x1="392" y1="170" x2="414" y2="170" stroke="#3a2e26" stroke-width="2" stroke-dasharray="3 2"/>'
            # Bottom silicon strip
            '<rect x="26" y="226" width="568" height="48" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="310" y="246" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12">Programmable Logic Boards + Custom Decoder Silicon</text>'
            '<text x="310" y="264" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Riverlane Deltaflow · Quantum Machines Pulse Racks · Nvidia Classical Bridges</text>'
        )
        return _svg_wrap("Dedicated Silicon & Parallel Windows", "Slide 05 · Hardware Architecture", body,
                         "Overlapping time windows across dedicated silicon remove software pauses and multiply speed.")

    if idx == 6:
        # Slide 06: Three Unsolved Walls
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Hard Walls Where Current Decoders Still Break</text>'
            + _iso_box(26, 92, 168, 174, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="110" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Wall 1 · Geometry</text>'
            '<text x="110" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Long-Range Codes</text>'
            '<text x="110" y="170" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Cut physical bit count</text>'
            '<text x="110" y="188" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">but tangle error graphs</text>'
            '<text x="110" y="216" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10">Hard to decode in</text>'
            '<text x="110" y="234" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">&lt; 1 microsecond</text>'
            + _iso_box(220, 92, 168, 174, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="304" y="118" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Wall 2 · Tail Spikes</text>'
            '<text x="304" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Correlated Bursts</text>'
            '<text x="304" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Stray hits trigger dense</text>'
            '<text x="304" y="188" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">clusters of alerts</text>'
            '<text x="304" y="216" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10">One rare tail spike</text>'
            '<text x="304" y="234" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">starts a backlog</text>'
            + _iso_box(414, 92, 168, 174, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="498" y="118" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Wall 3 · Fridge Heat</text>'
            '<text x="498" y="142" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Cryogenic Watts</text>'
            '<text x="498" y="170" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Warm stage: milliwatts</text>'
            '<text x="498" y="188" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Cold plate: microwatts</text>'
            '<text x="498" y="216" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10">Extra heat breaks</text>'
            '<text x="498" y="234" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">quantum coherence</text>'
        )
        return _svg_wrap("Three Unsolved Decoder Walls", "Slide 06 · Open Limits", body,
                         "Long-range code tangles, rare burst spikes, and fridge cooling budgets still constrain scale.")

    if idx == 7:
        # Slide 07: Five Industry Leaders Across the Stack
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Five Leaders Anchoring the Classical Decoding Stack</text>'
            + _iso_box(28, 82, 548, 32, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="42" y="102" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10" font-weight="500">1. Q-Ctrl</text>'
            '<text x="172" y="102" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Upstream noise suppression &amp; error-aware control pulses</text>'
            + _iso_box(28, 122, 548, 32, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="42" y="142" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10" font-weight="500">2. Quantum Machines</text>'
            '<text x="172" y="142" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Real-time pulse-control racks with embedded live feedback</text>'
            + _iso_box(28, 162, 548, 32, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="42" y="182" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="10" font-weight="500">3. Riverlane</text>'
            '<text x="172" y="182" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Deltaflow programmable logic boards &amp; custom decoder silicon</text>'
            + _iso_box(28, 202, 548, 32, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="42" y="222" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10" font-weight="500">4. Google DeepMind</text>'
            '<text x="172" y="222" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">AlphaQubit neural decoders trained on real hardware noise</text>'
            + _iso_box(28, 242, 548, 32, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="42" y="262" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10" font-weight="500">5. Nvidia</text>'
            '<text x="172" y="262" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">High-speed classical bridges linking accelerated compute racks</text>'
        )
        return _svg_wrap("Five-Layer Industry Landscape", "Slide 07 · Industry Leaders", body,
                         "Real-time decoding is maturing into its own five-layer hardware and software industry.")

    if idx == 8:
        # Slide 08: Crowded Qubit Races vs Open Decoder Gaps
        body = (
            # Left: Crowded raw qubit funding
            '<rect x="24" y="56" width="278" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Crowded: Single-Platform Qubits</text>'
            '<text x="38" y="106" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Superconducting fabs</text>'
            '<rect x="38" y="112" width="238" height="18" rx="3" fill="#3a2e26"/>'
            '<text x="38" y="148" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Trapped-ion &amp; neutral-atom labs</text>'
            '<rect x="38" y="154" width="206" height="18" rx="3" fill="#54493f"/>'
            '<text x="38" y="190" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Photonic &amp; spin-silicon bets</text>'
            '<rect x="38" y="196" width="174" height="18" rx="3" fill="#8f7d69"/>'
            '<rect x="38" y="232" width="248" height="32" rx="4" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>'
            '<text x="162" y="252" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9">High risk: bets on 1 qubit winner</text>'
            # Right: Open market gaps
            '<rect x="318" y="56" width="278" height="222" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.5"/>'
            '<text x="332" y="78" fill="#9b4019" font-family="Fraunces,Georgia,serif" font-size="12.5">Wide Open: Cross-Platform Layer</text>'
            + _iso_box(334, 98, 236, 38, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="452" y="121" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Hardware-Agnostic Decoder Silicon</text>'
            + _iso_box(334, 152, 236, 38, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="452" y="175" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Cold-Stage Parity Compression</text>'
            + _iso_box(334, 206, 236, 38, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="452" y="229" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Worst-Case Tail-Delay Verifiers</text>'
            '<text x="457" y="266" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Serves every winning qubit family</text>'
        )
        return _svg_wrap("Crowded Qubits vs. Open Decoder Gaps", "Slide 08 · Capital Map", body,
                         "Cross-platform decoder silicon captures value regardless of which physical qubit wins.")

    if idx == 9:
        # Slide 09: Patent Seams (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Defensible Hardware-Algorithm Seams (Waiting on Patent Counsel)</text>'
            # Base layer: Public Prior Art
            + _iso_box(28, 212, 550, 48, 14, "#ece4d5", "#dccfba", "#c8b8a2")
            + '<text x="303" y="234" text-anchor="middle" fill="#3a2e26" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Prior Art (Do Not Claim Broadly)</text>'
            '<text x="303" y="250" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Sparse Blossom · Union-Find · Basic neural parity decoders</text>'
            # Three defensible seam pillars sitting on top
            + _iso_box(34, 92, 162, 102, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="115" y="116" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Seam 1 · Windows</text>'
            '<text x="115" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Multi-Chip Stitching</text>'
            '<text x="115" y="160" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Zero-stall boundary</text>'
            '<text x="115" y="176" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">handoff across chips</text>'
            + _iso_box(222, 92, 162, 102, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="303" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Seam 2 · Deadlines</text>'
            '<text x="303" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Hybrid Fast Fallback</text>'
            '<text x="303" y="160" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Switch neural to cluster</text>'
            '<text x="303" y="176" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">before 1-microsec limit</text>'
            + _iso_box(410, 92, 162, 102, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="491" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Seam 3 · Cryo</text>'
            '<text x="491" y="138" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Cold Compression</text>'
            '<text x="491" y="160" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Trim sparse alerts inside</text>'
            '<text x="491" y="176" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">the milliwatt stage</text>'
            '<rect x="190" y="266" width="240" height="19" rx="9" fill="#fbf8f2" stroke="#9b4019" stroke-width="1" stroke-dasharray="4 2"/>'
            '<text x="310" y="279" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Status: Waiting on Patent Counsel</text>'
        )
        return _svg_wrap("Patent Boundaries at Hardware Seams", "Slide 09 · Patent Seams", body,
                         "Keep public decoding math out of claims; focus counsel review on concrete hardware seams.")

    if idx == 10:
        # Slide 10: What We Built in Course 14
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Course 14: Grounded Open Artifacts (Zero Synthetic Scores)</text>'
            + _iso_box(28, 86, 266, 78, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="44" y="110" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">01 · Canonical Guide</text>'
            '<text x="44" y="132" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">10 Plain-English Chapters</text>'
            '<text x="44" y="150" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Parity, thresholds, decoders, atoms, cryo heat</text>'
            + _iso_box(318, 86, 266, 78, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="334" y="110" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">02 · Interactive Lab</text>'
            '<text x="334" y="132" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Decoder-Backlog Simulator</text>'
            '<text x="334" y="150" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Slide speed vs. cycle and watch queues spike</text>'
            + _iso_box(28, 186, 266, 78, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="44" y="210" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">03 · Mastery Check</text>'
            '<text x="44" y="232" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Zero-Jargon Self Quiz</text>'
            '<text x="44" y="250" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Tests real intuition on thresholds and queues</text>'
            + _iso_box(318, 186, 266, 78, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="334" y="210" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">04 · Sources Ledger</text>'
            '<text x="334" y="232" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Cryptographic File Hashes</text>'
            '<text x="334" y="250" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Anchors 8 published papers · Zero fake scores</text>'
        )
        return _svg_wrap("Course 14 Verified Deliverables", "Slide 10 · What We Built", body,
                         "Every claim links to open Course 14 chapters, our live backlog simulator, and source hashes.")

    if idx == 11:
        # Slide 11: 2027-2031 Outlook
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">2027–2031 Scaling Path to Million-Unit Zero-Backlog Decoding</text>'
            + _iso_box(28, 102, 162, 148, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="109" y="126" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Today · ~100 Bits</text>'
            '<text x="109" y="148" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">First Logical Bits</text>'
            '<text x="109" y="176" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Room-temp boards</text>'
            '<text x="109" y="194" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Flat surface grids</text>'
            '<text x="109" y="226" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9">Proof of concept</text>'
            '<line x1="200" y1="176" x2="218" y2="176" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(224, 102, 162, 148, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="305" y="126" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">2028–2029 · 10k Bits</text>'
            '<text x="305" y="148" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Cold Compression</text>'
            '<text x="305" y="176" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Trim sparse alerts</text>'
            '<text x="305" y="194" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Parallel time windows</text>'
            '<text x="305" y="226" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Cuts fridge wire heat</text>'
            '<line x1="396" y1="176" x2="414" y2="176" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(420, 102, 162, 148, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="501" y="126" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">2031 · Utility Scale</text>'
            '<text x="501" y="148" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Custom Decoder Chips</text>'
            '<text x="501" y="176" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Compact long codes</text>'
            '<text x="501" y="194" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Low-power silicon</text>'
            '<text x="501" y="226" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Zero backlog at scale</text>'
        )
        return _svg_wrap("2027–2031 Custom Decoder Wave", "Slide 11 · 5-Year Outlook", body,
                         "Custom low-power decoder silicon and cold compression power hundred-logical-bit machines.")

    # Slide 12: Ten-Minute Buyer Disproof Test
    body = (
        '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Ten-Minute Buyer Audit: Three Non-Negotiable Gates</text>'
        + _iso_box(28, 94, 166, 134, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="111" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 1 · Stream Live</text>'
        '<text x="111" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">1 Million / Sec</text>'
        '<text x="111" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Run 10 straight minutes</text>'
        '<text x="111" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Reject offline batch files</text>'
        '<text x="111" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Real clock pressure</text>'
        '<line x1="204" y1="161" x2="222" y2="161" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(226, 94, 166, 134, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="309" y="120" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 2 · Stress Burst</text>'
        '<text x="309" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Correlated Hits</text>'
        '<text x="309" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Inject sudden dense</text>'
        '<text x="309" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">crosstalk &amp; stray bursts</text>'
        '<text x="309" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Exposes hidden stalls</text>'
        '<line x1="402" y1="161" x2="420" y2="161" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(424, 94, 166, 134, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="120" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 3 · Tail &amp; Queue</text>'
        '<text x="507" y="142" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Zero Backlog</text>'
        '<text x="507" y="166" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">99.99% tail under cycle</text>'
        '<text x="507" y="184" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Queue depth stays flat</text>'
        '<text x="507" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Pass all 3 = Ready</text>'
        '<rect x="28" y="244" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Ignore mean offline speed; worst-case tail delay at zero backlog is the only metric that counts.</text>'
    )
    return _svg_wrap("Ten-Minute Buyer Audit", "Slide 12 · Disproof Test", body,
                     "Stream live at 1 megahertz with noise bursts and verify worst-case tail delay before buying.")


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 5B</span>
        <span class="s-tag">Microsecond Real-Time Decoders</span>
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
  <title>Trend 5B · Microsecond Real-Time Quantum Decoders · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 5B Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-5b-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-5b-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 5B · Microsecond Real-Time Quantum Decoders · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 5B Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-5b-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 5B</div>
    <h1>Microsecond Real-Time Quantum Decoders</h1>
    <p>Why superconducting quantum processors stall without microsecond classical decoders—and how sparse graph matching, learned noise models, parallel sliding windows, and custom decoder silicon race the exponential backlog cliff.</p>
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
