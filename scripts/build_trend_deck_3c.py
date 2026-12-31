#!/usr/bin/env python3
"""Build Trend 3C Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-3c-certified-engineering-simulation.md

Writes:
  site/trends/trend-3c-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-3c-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-3c-certified-engineering-simulation.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-3c-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-3c-brief.html"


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
    doc_title = "Trend 3C · Certified Engineering Simulation and Fast Physics"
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
    <linearGradient id="heat-wash" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ece4d5"/>
      <stop offset="65%" stop-color="#e3b98f"/>
      <stop offset="100%" stop-color="#9b4019"/>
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
        # Slide 01: Smooth AI Heatmap vs. One Critical Corner Failure
        body = (
            '<rect x="24" y="56" width="276" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">99% Smooth Map, 1% Fatal Corner</text>'
            # L-shaped 2.5D mechanical bracket with sharp inner corner hotspot
            '<polygon points="54,102 126,102 126,174 252,174 252,226 54,226" fill="url(#heat-wash)" stroke="#3a2e26" stroke-width="1.5" stroke-linejoin="round"/>'
            '<polygon points="54,102 68,92 140,92 126,102" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.2"/>'
            '<polygon points="126,102 140,92 140,164 126,174" fill="#dccfba" stroke="#3a2e26" stroke-width="1.2"/>'
            '<polygon points="126,174 140,164 266,164 252,174" fill="#e3b98f" stroke="#3a2e26" stroke-width="1.2"/>'
            '<polygon points="252,174 266,164 266,216 252,226" fill="#9b4019" stroke="#3a2e26" stroke-width="1.2"/>'
            # Glowing sharp inner corner ring
            '<circle cx="126" cy="174" r="14" fill="none" stroke="#9b4019" stroke-width="2.2" stroke-dasharray="3 2"/>'
            '<circle cx="126" cy="174" r="5" fill="#9b4019"/>'
            '<line x1="138" y1="164" x2="184" y2="122" stroke="#9b4019" stroke-width="1.6"/>'
            '<rect x="166" y="102" width="122" height="36" rx="4" fill="#9b4019"/>'
            '<text x="227" y="118" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Sharp inner corner</text>'
            '<text x="227" y="132" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">1% error = crack</text>'
            '<text x="162" y="256" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Hardware fails at its sharpest local peak</text>'
            # Right side: Speed vs Sign-Off comparison
            '<text x="326" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Why Factories Wait to Sign Off</text>'
            + _iso_box(328, 96, 256, 72, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="456" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Classical Exact Solver</text>'
            '<text x="456" y="140" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Hours to Days · Certified Safe</text>'
            '<text x="456" y="156" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Balances every single cell strictly</text>'
            + _iso_box(328, 192, 256, 72, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="456" y="218" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Unchecked Fast AI Map</text>'
            '<text x="456" y="236" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Seconds (100x–1,000x) · Uncertified</text>'
            '<text x="456" y="252" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Smooth guess can hide local failure</text>'
        )
        return _svg_wrap("Fast Heatmaps vs. Real Hardware", "Slide 01 · The Problem", body,
                         "A 99% smooth heatmap still triggers million-dollar recalls if one sharp corner misses physical balance.")

    if idx == 2:
        # Slide 02: Local Conservation Balance vs. Sharp Corner Spike
        body = (
            # Left card: Cell balance grid
            '<rect x="24" y="56" width="268" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Strict Cell-by-Cell Balance</text>'
            # 3x3 mesh cells
            '<rect x="82" y="100" width="48" height="42" fill="#ece4d5" stroke="#8f7d69" stroke-width="1"/>'
            '<rect x="130" y="100" width="48" height="42" fill="#ece4d5" stroke="#8f7d69" stroke-width="1"/>'
            '<rect x="178" y="100" width="48" height="42" fill="#ece4d5" stroke="#8f7d69" stroke-width="1"/>'
            '<rect x="82" y="142" width="48" height="42" fill="#ece4d5" stroke="#8f7d69" stroke-width="1"/>'
            '<rect x="130" y="142" width="48" height="42" fill="#9b4019" stroke="#3a2e26" stroke-width="1.6"/>'
            '<rect x="178" y="142" width="48" height="42" fill="#ece4d5" stroke="#8f7d69" stroke-width="1"/>'
            '<rect x="82" y="184" width="48" height="42" fill="#ece4d5" stroke="#8f7d69" stroke-width="1"/>'
            '<rect x="130" y="184" width="48" height="42" fill="#ece4d5" stroke="#8f7d69" stroke-width="1"/>'
            '<rect x="178" y="184" width="48" height="42" fill="#ece4d5" stroke="#8f7d69" stroke-width="1"/>'
            '<text x="154" y="167" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">In = Out</text>'
            # Arrows into and out of center cell
            '<line x1="94" y1="163" x2="126" y2="163" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            '<line x1="182" y1="163" x2="216" y2="163" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            '<line x1="154" y1="112" x2="154" y2="138" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            '<line x1="154" y1="188" x2="154" y2="216" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            '<text x="158" y="252" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Mass, heat, and force must balance locally</text>'
            # Right card: Average Score vs Peak Spike Chart
            '<rect x="312" y="56" width="286" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="328" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Why Average Accuracy Misleads</text>'
            '<line x1="342" y1="234" x2="574" y2="234" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="342" y1="98" x2="342" y2="234" stroke="#8f7d69" stroke-width="1.2"/>'
            # True stress curve with sharp spike
            '<path d="M348,208 L424,204 L454,106 L484,204 L568,208" fill="none" stroke="#9b4019" stroke-width="3"/>'
            '<circle cx="454" cy="106" r="4.5" fill="#9b4019"/>'
            '<text x="466" y="112" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">True corner spike</text>'
            # Smooth AI guess missing the spike
            '<path d="M348,208 C410,204 432,164 454,164 C476,164 498,204 568,208" fill="none" stroke="#3a2e26" stroke-width="2.4" stroke-dasharray="6 4"/>'
            '<circle cx="454" cy="164" r="4" fill="#3a2e26"/>'
            '<text x="466" y="168" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10">Smooth AI guess (-30%)</text>'
            '<text x="458" y="256" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Position along metal part (bolt hole at center)</text>'
        )
        return _svg_wrap("Local Balance vs. Smooth Averages", "Slide 02 · Why It Is Hard", body,
                         "Smooth neural guesses score high on average while clipping the exact sharp peak where metal cracks.")

    if idx == 3:
        # Slide 03: Three Leading Fast Physics Approaches (100x to 1,000x)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Core Architectures Powering Fast Design Sweeps</text>'
            + _iso_box(28, 92, 168, 130, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="112" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Raissi et al. · 2019</text>'
            '<text x="112" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Equation-Guided</text>'
            '<text x="112" y="156" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Adds balance-rule</text>'
            '<text x="112" y="172" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">penalties directly</text>'
            '<text x="112" y="188" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">inside training</text>'
            + _iso_box(222, 92, 168, 130, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="306" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Li et al. · 2020</text>'
            '<text x="306" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Fourier Operators</text>'
            '<path d="M248,166 Q266,148 284,166 T320,166 T356,166" fill="none" stroke="#e3b98f" stroke-width="2"/>'
            '<text x="306" y="192" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Learns wave maps</text>'
            '<text x="306" y="208" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">across finer grids</text>'
            + _iso_box(416, 92, 168, 130, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="500" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Pfaff et al. · 2020</text>'
            '<text x="500" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">MeshGraphNets</text>'
            # Mini mesh triangle graph
            '<line x1="466" y1="168" x2="500" y2="152" stroke="#e3b98f" stroke-width="1.4"/>'
            '<line x1="500" y1="152" x2="534" y2="168" stroke="#e3b98f" stroke-width="1.4"/>'
            '<line x1="466" y1="168" x2="534" y2="168" stroke="#e3b98f" stroke-width="1.4"/>'
            '<circle cx="466" cy="168" r="3.5" fill="#fbf8f2"/><circle cx="500" cy="152" r="3.5" fill="#e3b98f"/><circle cx="534" cy="168" r="3.5" fill="#fbf8f2"/>'
            '<text x="500" y="192" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Passes messages on</text>'
            '<text x="500" y="208" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">curved 3D meshes</text>'
            # Bottom speed strip
            '<rect x="28" y="240" width="564" height="36" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.3"/>'
            '<text x="310" y="262" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Combined result: 100x to 1,000x faster early sweeps (hours compressed into seconds)</text>'
        )
        return _svg_wrap("Neural Operators & Graph Mesh Predictors", "Slide 03 · Approach 1", body,
                         "Wave-space operators and 3D graph meshes speed up early exploration inside tested shape families.")

    if idx == 4:
        # Slide 04: Equation-Residual Checker Gate
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Plugging Fast Predictions Straight Into Exact Balance Rules</text>'
            # Left box: Fast Neural Map
            + _iso_box(28, 120, 134, 96, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="95" y="152" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Fast AI Map</text>'
            '<text x="95" y="172" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Predicted heat,</text>'
            '<text x="95" y="188" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">pressure, stress</text>'
            '<line x1="176" y1="168" x2="216" y2="168" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            # Center box: Equation-Residual Checker
            + _iso_box(224, 102, 164, 132, 20, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="306" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Residual Gate</text>'
            '<text x="306" y="160" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">Test every mesh cell:</text>'
            '<text x="306" y="180" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10">Left - Right = Gap</text>'
            '<text x="306" y="204" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">No ground truth needed</text>'
            '<text x="306" y="220" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Runs in seconds</text>'
            # Split arrows right
            '<line x1="404" y1="142" x2="444" y2="116" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'
            '<line x1="404" y1="194" x2="444" y2="218" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            # Top right: Tiny gap
            + _iso_box(450, 84, 140, 66, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="520" y="110" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Tiny Residual</text>'
            '<text x="520" y="130" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Physics balanced</text>'
            # Bottom right: Spike detected
            + _iso_box(450, 184, 140, 66, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="520" y="210" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Corner Spike</text>'
            '<text x="520" y="230" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Alarm fires live</text>'
        )
        return _svg_wrap("Equation-Residual Error Checkers", "Slide 04 · Approach 2", body,
                         "Measuring leftover balance error on every cell catches bad AI physics maps without a slow solver run.")

    if idx == 5:
        # Slide 05: Active Hybrid Router Architecture
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Active Hybrid Loop: Fast Screening + Certified Classical Fallback</text>'
            # Stage 1
            + _iso_box(28, 102, 152, 104, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="104" y="128" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Stage 1 · Sweep</text>'
            '<text x="104" y="150" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">1,000 Shapes</text>'
            '<text x="104" y="172" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Fast neural model</text>'
            '<text x="104" y="188" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">runs in minutes</text>'
            '<line x1="194" y1="154" x2="222" y2="154" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            # Stage 2
            + _iso_box(228, 102, 156, 104, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="306" y="128" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Stage 2 · Gate</text>'
            '<text x="306" y="150" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Error Router</text>'
            '<text x="306" y="172" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Checks residuals &amp;</text>'
            '<text x="306" y="188" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">unseen corners</text>'
            '<line x1="398" y1="154" x2="426" y2="154" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'
            # Stage 3
            + _iso_box(432, 102, 158, 104, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="511" y="128" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Stage 3 · Sign-Off</text>'
            '<text x="511" y="150" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Exact Solver</text>'
            '<text x="511" y="172" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Certifies risky &amp;</text>'
            '<text x="511" y="188" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">final winning parts</text>'
            # Bottom feedback loop arrow from Stage 3 back to Stage 1
            '<path d="M511,214 L511,258 L104,258 L104,216" fill="none" stroke="#9b4019" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#arr-rust)"/>'
            '<rect x="192" y="244" width="236" height="24" rx="4" fill="#fbf8f2" stroke="#dccfba" stroke-width="1"/>'
            '<text x="310" y="260" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Tricky fallback runs teach next model</text>'
        )
        return _svg_wrap("Active Hybrid Routing Pipeline", "Slide 05 · Approach 3", body,
                         "Hybrid routers spend fast sweeps on screening and reserve exact classical solvers for risky and final parts.")

    if idx == 6:
        # Slide 06: Three Hard Industrial Failure Zones
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Physical Regimes Where Fast Models Still Break</text>'
            # Zone 1: Unseen sharp geometry
            + _iso_box(28, 92, 168, 174, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="112" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Break 1</text>'
            '<text x="112" y="138" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Unseen Corners</text>'
            '<polyline points="68,198 68,158 106,158 106,182 154,182 154,198" fill="none" stroke="#3a2e26" stroke-width="2"/>'
            '<circle cx="106" cy="182" r="6" fill="#9b4019"/>'
            '<text x="112" y="226" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">New bolt holes, ribs,</text>'
            '<text x="112" y="242" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">and sharp notches</text>'
            # Zone 2: Coupled chip heat + warping
            + _iso_box(222, 92, 168, 174, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="306" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Break 2</text>'
            '<text x="306" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Chip Warping</text>'
            # Warped stacked chip arcs
            '<path d="M254,170 Q306,154 358,170" fill="none" stroke="#fbf8f2" stroke-width="2.5"/>'
            '<path d="M254,182 Q306,166 358,182" fill="none" stroke="#e3b98f" stroke-width="2.5"/>'
            '<path d="M254,194 Q306,178 358,194" fill="none" stroke="#fbf8f2" stroke-width="2.5"/>'
            '<text x="306" y="226" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Nanometer heat bends</text>'
            '<text x="306" y="242" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">centimeter boards</text>'
            # Zone 3: Multi-scale swirling turbulence
            + _iso_box(416, 92, 168, 174, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="500" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Break 3</text>'
            '<text x="500" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Fine Turbulence</text>'
            # Swirling vortex lines
            '<path d="M448,174 C472,158 492,188 512,172 C526,160 542,170 538,182 C534,192 520,188 524,178" fill="none" stroke="#e3b98f" stroke-width="2.2"/>'
            '<circle cx="526" cy="178" r="3" fill="#9b4019"/>'
            '<text x="500" y="226" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Tiny eddies shift stall,</text>'
            '<text x="500" y="242" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">noise, and metal fatigue</text>'
        )
        return _svg_wrap("Where Fast Physics Still Breaks", "Slide 06 · Hard Limits", body,
                         "Unseen corners, coupled multi-scale chip warping, and fine swirling eddies still demand exact verification.")

    if idx == 7:
        # Slide 07: $12.78B Engineering Physics Startup Cluster
        body = (
            '<rect x="24" y="54" width="376" height="196" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="75" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Tracked Engineering Physics Cluster ($12.78B)</text>'
            # Ranked funding bars
            '<text x="40" y="102" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Project Prometheus (Stealth)</text>'
            '<rect x="40" y="108" width="340" height="15" rx="3" fill="#3a2e26"/>'
            '<text x="374" y="119" text-anchor="end" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">$12.0B</text>'
            '<text x="40" y="140" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">PhysicsX (25M+ 3D Meshes)</text>'
            '<rect x="40" y="146" width="174" height="15" rx="3" fill="#9b4019"/>'
            '<text x="220" y="157" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">$300M</text>'
            '<text x="40" y="178" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Vinci (Chip Heat &amp; Warping)</text>'
            '<rect x="40" y="184" width="146" height="15" rx="3" fill="#9b4019"/>'
            '<text x="192" y="195" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">$250M</text>'
            '<text x="40" y="216" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Dulo ($130M) &amp; Neural Concept ($100M)</text>'
            '<rect x="40" y="222" width="134" height="15" rx="3" fill="#8f7d69"/>'
            '<text x="180" y="233" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">$230M combined</text>'
            # Right highlight block: Share of 40-startup map
            + _iso_box(418, 66, 170, 176, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="503" y="96" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">#1 Largest Cluster</text>'
            '<text x="503" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="24">55.2%</text>'
            '<text x="503" y="156" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">of $23.14B across</text>'
            '<text x="503" y="172" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">all 40 tracked startups</text>'
            '<line x1="438" y1="190" x2="568" y2="190" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="503" y="212" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">JuliaHub · $65M</text>'
            '<text x="503" y="228" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Certified digital twins</text>'
            # Bottom ecosystem strip
            '<rect x="24" y="256" width="572" height="26" rx="4" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>'
            '<text x="310" y="273" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10">Also building: Luminary Cloud · Pasteur Labs · BeyondMath · Incumbents: Ansys, Synopsys, Siemens</text>'
        )
        return _svg_wrap("Engineering Physics Startup Map ($12.78B)", "Slide 07 · Market Map", body,
                         "Engineering Physics captures over half of our 40-startup map ($12.78B of $23.14B latest rounds).")

    if idx == 8:
        # Slide 08: Crowded Demo Models vs. Wide-Open Checking Gaps
        body = (
            '<rect x="24" y="56" width="572" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="80" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Durable Value Shift: Fast Demo Heatmaps vs. Certified Checking Gates</text>'
            '<line x1="66" y1="242" x2="564" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="66" y1="100" x2="66" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="315" y="264" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Time &amp; open 3D model availability (2025 to 2030)</text>'
            # Falling curve: Standalone demo models
            '<path d="M74,118 C184,128 322,184 554,224" fill="none" stroke="#8f7d69" stroke-width="2.6" stroke-dasharray="6 4"/>'
            '<circle cx="554" cy="224" r="4.5" fill="#8f7d69"/>'
            '<text x="348" y="218" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Standalone fast 3D demos (crowded margin)</text>'
            # Rising curve: Certified residual gates & solver routers
            '<path d="M74,218 C196,196 344,146 554,108" fill="none" stroke="#9b4019" stroke-width="3.2"/>'
            '<circle cx="554" cy="108" r="5" fill="#9b4019"/>'
            '<text x="316" y="114" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Certified residual &amp; sign-off pipelines (open gap)</text>'
            # Crossover dot
            '<circle cx="246" cy="164" r="6" fill="#3a2e26"/>'
            '<line x1="246" y1="170" x2="246" y2="242" stroke="#3a2e26" stroke-width="1" stroke-dasharray="3 3"/>'
            '<text x="258" y="160" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Profit shift</text>'
        )
        return _svg_wrap("Crowded Demos vs. Open Checking Gaps", "Slide 08 · Capital vs. Gaps", body,
                         "Every new fast physics model sends more candidate shapes through the trusted verification gate.")

    if idx == 9:
        # Slide 09: Patent & Defensibility Seams (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Physics Math vs. Concrete Cross-Layer Checking Seams</text>'
            # Public prior art base
            + _iso_box(34, 214, 536, 48, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Public Prior Art · Classical Solvers &amp; Base Neural Operators</text>'
            '<text x="302" y="252" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Openly published · Broad AI-physics claims will not hold</text>'
            # Three defensible rust seams
            + _iso_box(34, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="117" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 1</text>'
            '<text x="117" y="152" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Local Residual</text>'
            '<text x="117" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Sub-Mesh Router</text>'
            + _iso_box(218, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="301" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 2</text>'
            '<text x="301" y="152" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Air-Gapped Chip</text>'
            '<text x="301" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Warpage Gate</text>'
            + _iso_box(402, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="485" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 3</text>'
            '<text x="485" y="152" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Sealed Mesh-to-</text>'
            '<text x="485" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Solver Receipt</text>'
            # Status stamp
            '<rect x="382" y="54" width="212" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="488" y="70" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
        )
        return _svg_wrap("Residual-Gated Fallback Seams", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): concrete fallback and warpage seams beat broad claims.")

    if idx == 10:
        # Slide 10: What We Built & Verified (Zero Synthetic Scores)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Verified Open Artifacts, Audited Dossiers, and Live Simulator</text>'
            + _iso_box(30, 94, 256, 114, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="158" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Audited Directory</text>'
            '<text x="158" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">40-Startup Map ($23.14B)</text>'
            '<text x="158" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Cluster 7 Physics ($12.78B)</text>'
            '<text x="158" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Confirmed vs. undisclosed split</text>'
            + _iso_box(322, 94, 256, 114, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="450" y="120" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Interactive &amp; Hashed</text>'
            '<text x="450" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Capital vs. Proof Tool</text>'
            '<text x="450" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Interactive cluster explorer</text>'
            '<text x="450" y="186" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Cryptographic file fingerprints</text>'
            # Bottom verification seal
            '<rect x="30" y="228" width="558" height="44" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="309" y="248" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Every source record is hashed and open for independent verification</text>'
            '<text x="309" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.3">Strictly honest record · Zero synthetic or invented vanity scores</text>'
        )
        return _svg_wrap("What We Built and Verified", "Slide 10 · Built Proof", body,
                         "Audited 40-startup directory, Engineering Physics cluster breakdown, live simulator, and hashed sources.")

    if idx == 11:
        # Slide 11: 2027-2031 Regulator-Accepted Hybrid Certification Standards
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Road to Regulator-Accepted Hybrid Sign-Off (2027–2031)</text>'
            # Step 1
            + _iso_box(28, 174, 166, 92, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="111" y="198" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Today · Early Split</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Concept Sweeps</text>'
            '<text x="111" y="242" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">100% classical sign-off</text>'
            '<line x1="206" y1="200" x2="224" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Step 2
            + _iso_box(224, 132, 166, 134, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">2027–2029 · Rules</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Shared Bounds</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Exact residual limits</text>'
            '<text x="307" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Unseen-corner suites</text>'
            '<text x="307" y="244" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Auditable fallback logs</text>'
            '<line x1="402" y1="158" x2="420" y2="136" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Step 3
            + _iso_box(420, 90, 166, 176, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="503" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">2029–2031 · Certified</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Hybrid Sign-Off</text>'
            '<text x="503" y="164" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Aerospace structures</text>'
            '<text x="503" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Energy &amp; batteries</text>'
            '<text x="503" y="204" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Stacked chip packages</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Full legal traceability</text>'
        )
        return _svg_wrap("2027–2031 Hybrid Certification Standards", "Slide 11 · 5-Year Outlook", body,
                         "Shared residual limits and unseen-corner benchmarks will open regulated hybrid sign-off by 2031.")

    # Slide 12: One-Afternoon Disproof Test for Engineering Leads
    body = (
        '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">One-Afternoon Physics Vendor Audit: Three Concrete Gates</text>'
        + _iso_box(28, 96, 166, 132, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="111" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 1 · Private</text>'
        '<text x="111" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">1 Unseen Corner</text>'
        '<text x="111" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Pull from internal archive</text>'
        '<text x="111" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Sharp notch or thin channel</text>'
        '<text x="111" y="204" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Run vendor model cold</text>'
        '<line x1="204" y1="162" x2="222" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(226, 96, 166, 132, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="309" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 2 · Peak Error</text>'
        '<text x="309" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Local vs. Exact</text>'
        '<text x="309" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Compare to exact solver</text>'
        '<text x="309" y="186" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Ignore average error</text>'
        '<text x="309" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Check peak corner gap</text>'
        '<line x1="402" y1="162" x2="420" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(424, 96, 166, 132, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="122" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 3 · Live Alarm</text>'
        '<text x="507" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Auto Fallback</text>'
        '<text x="507" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Residual alarm fires</text>'
        '<text x="507" y="186" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Routes to exact solver</text>'
        '<text x="507" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Silent miss = Walk away</text>'
        '<rect x="28" y="244" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Pretty heatmaps are cheap; buy the hybrid system that flags its own corner errors automatically.</text>'
    )
    return _svg_wrap("One-Afternoon Physics Vendor Audit", "Slide 12 · Disproof Test", body,
                     "Test one private unseen corner cold, measure peak local error, and confirm the fallback alarm fires.")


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 3C</span>
        <span class="s-tag">Certified Engineering Simulation</span>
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
  <title>Trend 3C · Certified Engineering Simulation and Fast Physics · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 3C Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-3c-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-3c-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 3C · Certified Engineering Simulation and Fast Physics · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 3C Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-3c-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 3C</div>
    <h1>Certified Engineering Simulation and Fast Physics</h1>
    <p>How fast neural physics sweeps combine with per-cell equation-residual checkers and exact classical solver fallbacks to accelerate aircraft, battery, and stacked-chip design without sacrificing safety.</p>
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
