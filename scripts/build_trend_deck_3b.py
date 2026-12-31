#!/usr/bin/env python3
"""Build Trend 3B Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-3b-physics-checked-world-models.md

Writes:
  site/trends/trend-3b-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-3b-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-3b-physics-checked-world-models.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-3b-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-3b-brief.html"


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
    doc_title = "Trend 3B · Physics-Checked World Models"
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

def _svg_wrap(title: str, tag: str, body: str, caption: str, uid: int) -> str:
    return f"""<svg viewBox="0 0 620 320" width="100%" role="img" aria-label="{esc(title)}" class="s2s-plate" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg-warm-{uid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fbf8f2"/>
      <stop offset="100%" stop-color="#f1e8d9"/>
    </linearGradient>
    <marker id="arr-dark-{uid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1,1 L9,5 L1,9 z" fill="#3a2e26"/>
    </marker>
    <marker id="arr-rust-{uid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1,1 L9,5 L1,9 z" fill="#9b4019"/>
    </marker>
  </defs>
  <rect x="0" y="0" width="620" height="320" rx="8" fill="url(#bg-warm-{uid})" stroke="#dccfba" stroke-width="1.5"/>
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
        # Slide 01: Pure Video Movie Illusion vs. Physics-Checked Solid Contact
        body = (
            # Left card: Pure Video Generator (ball clips through solid table)
            '<rect x="24" y="56" width="276" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="78" fill="#9b4019" font-family="Fraunces,Georgia,serif" font-size="12.5">Pure Video Generator</text>'
            '<text x="38" y="96" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Copies light and texture, lacks solid shape</text>'
            + _iso_box(58, 178, 194, 24, 18, "#ece4d5", "#dccfba", "#c8b8a2")
            + '<path d="M98,118 C126,122 146,154 156,196 C162,218 176,232 194,242" fill="none" stroke="#9b4019" stroke-width="2.4" stroke-dasharray="5 4" marker-end="url(#arr-rust-1)"/>'
            '<circle cx="98" cy="118" r="11" fill="#e3b98f" stroke="#3a2e26" stroke-width="1.2"/>'
            '<circle cx="154" cy="188" r="11" fill="#9b4019" fill-opacity="0.72" stroke="#3a2e26" stroke-width="1.2" stroke-dasharray="3 2"/>'
            '<text x="162" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Solid ball sinks straight through wood</text>'
            # Right card: Physics-Checked World Model (clean solid bounce)
            '<rect x="320" y="56" width="276" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="334" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Physics-Checked Model</text>'
            '<text x="334" y="96" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Enforces solid surface and downward gravity</text>'
            + _iso_box(354, 178, 194, 24, 18, "#fbf8f2", "#3a2e26", "#211a16")
            + '<path d="M392,118 C416,122 434,148 446,166 C462,140 486,128 518,136" fill="none" stroke="#3a2e26" stroke-width="2.6" marker-end="url(#arr-dark-1)"/>'
            '<circle cx="392" cy="118" r="11" fill="#e3b98f" stroke="#3a2e26" stroke-width="1.2"/>'
            '<circle cx="446" cy="166" r="10" fill="#9b4019" stroke="#3a2e26" stroke-width="1.2"/>'
            '<circle cx="524" cy="138" r="10" fill="#e3b98f" stroke="#3a2e26" stroke-width="1.2"/>'
            '<text x="458" y="264" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Rigid contact blocks clipping cleanly</text>'
        )
        return _svg_wrap("Visual Illusion vs. Solid Contact", "Slide 01 · The Problem", body,
                         "Crisp lighting hides broken physics until a solid object hits a real surface.", 1)

    if idx == 2:
        # Slide 02: Pixel Capacity Waste + Self-Fed Rollout Drift
        body = (
            # Left: Pixel Capacity Split (bar breakdown)
            '<rect x="24" y="56" width="268" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Where Pixel Compute Goes</text>'
            '<text x="38" y="106" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Swaying leaves, clouds, glare</text>'
            '<rect x="38" y="114" width="236" height="22" rx="3" fill="#dccfba"/>'
            '<rect x="38" y="114" width="200" height="22" rx="3" fill="#8f7d69"/>'
            '<text x="230" y="129" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">85% noise</text>'
            '<text x="38" y="164" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Movable arm, cup, or car</text>'
            '<rect x="38" y="172" width="236" height="22" rx="3" fill="#ece4d5"/>'
            '<rect x="38" y="172" width="36" height="22" rx="3" fill="#9b4019"/>'
            '<text x="82" y="187" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">15% real control</text>'
            '<rect x="38" y="216" width="236" height="46" rx="4" fill="#ece4d5" stroke="#dccfba"/>'
            '<text x="156" y="236" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Pixel matching scores noise equally</text>'
            '<text x="156" y="253" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Higher resolution makes waste heavier</text>'
            # Right: Rollout Drift Chart
            '<rect x="312" y="56" width="284" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="328" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Self-Fed Rollout Error</text>'
            '<line x1="346" y1="236" x2="574" y2="236" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="346" y1="100" x2="346" y2="236" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="460" y="258" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Predicted frames ahead (1 to 50)</text>'
            # Clean-frame training error exploding
            '<path d="M352,226 C404,222 456,192 508,144 C536,118 554,108 568,104" fill="none" stroke="#9b4019" stroke-width="2.8" stroke-dasharray="6 4"/>'
            '<circle cx="568" cy="104" r="4.5" fill="#9b4019"/>'
            '<text x="480" y="106" text-anchor="end" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="9.8" font-weight="500">Clean-only training melts</text>'
            # Self-fed training staying flat
            '<path d="M352,226 C418,220 492,212 568,204" fill="none" stroke="#3a2e26" stroke-width="2.8"/>'
            '<circle cx="568" cy="204" r="4.5" fill="#3a2e26"/>'
            '<text x="564" y="194" text-anchor="end" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="9.8" font-weight="500">Self-fed training holds steady</text>'
        )
        return _svg_wrap("Pixel Waste & Rollout Drift", "Slide 02 · Why It Is Hard", body,
                         "Raw pixel prediction wastes compute on clutter while tiny frame errors snowball fast.", 2)

    if idx == 3:
        # Slide 03: Compact Internal State Imagination (Ha & Schmidhuber 2018 + DreamerV3 2023)
        body = (
            '<text x="26" y="62" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Fast Mental Rehearsal Inside a Compact Internal State</text>'
            # Step 1: Camera Frame
            + _iso_box(26, 122, 114, 70, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="83" y="151" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Raw Camera</text>'
            '<text x="83" y="169" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Millions of dots</text>'
            '<line x1="150" y1="157" x2="182" y2="157" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark-3)"/>'
            # Step 2: Compact Internal State
            + _iso_box(190, 114, 134, 84, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="257" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Compact State</text>'
            '<text x="257" y="162" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Dozens of numbers</text>'
            '<text x="257" y="180" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Action transitions</text>'
            # Rehearsal loop arrow above box 2 (generous gap below title y=62)
            '<text x="257" y="84" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">1,000x faster offline trials</text>'
            '<path d="M222,107 C222,89 292,89 292,107" fill="none" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust-3)"/>'
            '<line x1="336" y1="157" x2="368" y2="157" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust-3)"/>'
            # Step 3: Fast Policy
            + _iso_box(376, 122, 100, 70, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="426" y="151" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Fast Policy</text>'
            '<text x="426" y="169" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Direct moves</text>'
            '<line x1="486" y1="157" x2="512" y2="157" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark-3)"/>'
            # Step 4: Safe Action
            + _iso_box(520, 127, 72, 60, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="556" y="153" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Real</text>'
            '<text x="556" y="169" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Robot</text>'
            # Bottom landmark strip
            '<rect x="26" y="218" width="568" height="58" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="240" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="11.5">Verified Milestones:</text>'
            '<text x="42" y="260" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Ha &amp; Schmidhuber (2018): compact rehearsal  |  DreamerV3 (2023): 150+ tasks &amp; Minecraft diamonds from scratch</text>'
        )
        return _svg_wrap("Compact Internal State Rehearsal", "Slide 03 · Approach 1", body,
                         "Rehearsing actions inside a tiny numerical summary avoids hardware wear and slow pixel math.", 3)

    if idx == 4:
        # Slide 04: Abstract Physical State Predictor (Meta / LeCun 2024-2025)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Predict Abstract Physical State — Skip Redrawing Pixels</text>'
            # Top track: Abstract state prediction (Active, Rust)
            + _iso_box(28, 92, 138, 54, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="97" y="116" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Observed Clip</text>'
            '<text x="97" y="133" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Scene + Action</text>'
            '<line x1="178" y1="119" x2="214" y2="119" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust-4)"/>'
            + _iso_box(222, 92, 162, 54, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="303" y="116" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Abstract Predictor</text>'
            '<text x="303" y="133" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Objects &amp; forces only</text>'
            '<line x1="396" y1="119" x2="432" y2="119" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust-4)"/>'
            + _iso_box(440, 92, 146, 54, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="513" y="116" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Next State Plan</text>'
            '<text x="513" y="133" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Fast action score</text>'
            # Bottom track: Skipped Pixel Decoder (Dashed / X'd out)
            '<rect x="28" y="182" width="558" height="86" rx="6" fill="#ece4d5" stroke="#8f7d69" stroke-width="1.2" stroke-dasharray="5 4"/>'
            '<text x="48" y="208" fill="#54493f" font-family="Fraunces,Georgia,serif" font-size="12">Bypassed: Heavy Pixel Decoder (Blowing Leaves, Shadows, Texture)</text>'
            '<text x="48" y="232" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.2">Meta video joint-embedding predictors (2024–2025) mask video regions and match abstract features directly.</text>'
            '<text x="48" y="252" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Result: Zero compute wasted painting unpredictable background motion.</text>'
        )
        return _svg_wrap("Abstract State vs. Pixel Decoding", "Slide 04 · Approach 2", body,
                         "Forecasting abstract physical state keeps capacity focused on movable objects and contact.", 4)

    if idx == 5:
        # Slide 05: Hybrid Neural-Plus-Physics Guard Gate
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Neural Imagination Checked by Explicit Geometry and Physics</text>'
            # Left: Neural Proposal
            + _iso_box(26, 114, 146, 94, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="99" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Neural World</text>'
            '<text x="99" y="164" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Rich varied scenes</text>'
            '<text x="99" y="182" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Genie · Cosmos · Wayve</text>'
            '<line x1="184" y1="161" x2="220" y2="161" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust-5)"/>'
            # Center: Physics Check Gate (3 stacked rules)
            + _iso_box(228, 86, 184, 152, 18, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="320" y="112" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Physics Check Gate</text>'
            '<line x1="246" y1="124" x2="394" y2="124" stroke="#e3b98f" stroke-opacity="0.55"/>'
            '<text x="320" y="148" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">1. Shared spatial geometry</text>'
            '<text x="320" y="172" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">2. Rigid-body collision check</text>'
            '<text x="320" y="196" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">3. Gravity &amp; mass bounds</text>'
            '<text x="320" y="222" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Veto impossible steps</text>'
            # Right top: Pass -> Real Motors
            '<line x1="426" y1="136" x2="464" y2="118" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark-5)"/>'
            + _iso_box(472, 86, 118, 62, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="531" y="112" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Safe Plan</text>'
            '<text x="531" y="130" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Send to motors</text>'
            # Right bottom: Fail -> Resample
            '<line x1="426" y1="194" x2="464" y2="212" stroke="#9b4019" stroke-width="2.2" stroke-dasharray="4 3" marker-end="url(#arr-rust-5)"/>'
            + _iso_box(472, 184, 118, 56, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="531" y="208" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Vetoed</text>'
            '<text x="531" y="225" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Block &amp; replan</text>'
        )
        return _svg_wrap("Hybrid Neural-Plus-Physics Gate", "Slide 05 · Approach 3", body,
                         "Neural models supply real-world variety while explicit collision and gravity checks enforce safety.", 5)

    if idx == 6:
        # Slide 06: Four Stubborn Failure Modes (2x2 Architectural Grid)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Real-World Gaps Where Current World Models Still Break</text>'
            # Card 1: Top-Left
            + _iso_box(28, 82, 266, 86, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="44" y="106" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Gap 01 · Hidden Objects</text>'
            '<text x="44" y="128" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">10-Second Occlusion Loss</text>'
            '<text x="44" y="148" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Blocked items vanish or warp behind screens</text>'
            # Card 2: Top-Right
            + _iso_box(318, 82, 266, 86, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="334" y="106" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Gap 02 · Camera Turns</text>'
            '<text x="334" y="128" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Full-Circle Geometry Drift</text>'
            '<text x="334" y="148" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Doorways shift after one full 360-degree pan</text>'
            # Card 3: Bottom-Left
            + _iso_box(28, 186, 266, 86, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="44" y="210" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Gap 03 · Unseen Physics</text>'
            '<text x="44" y="232" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Hidden Mass &amp; Ice Friction</text>'
            '<text x="44" y="252" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Cameras cannot weigh a sealed box or feel ice</text>'
            # Card 4: Bottom-Right
            + _iso_box(318, 186, 266, 86, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="334" y="210" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Gap 04 · Rare Crashes</text>'
            '<text x="334" y="232" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Blurry Average Outcomes</text>'
            '<text x="334" y="252" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Rare edge crashes blur two sharp paths together</text>'
        )
        return _svg_wrap("Four Unsolved Physical Gaps", "Slide 06 · Failure Modes", body,
                         "Eyes alone miss hidden weight and grip; unanchored frames forget blocked objects fast.", 6)

    if idx == 7:
        # Slide 07: Startup & Industry Landscape (Three Distinct Pillars)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Six Leaders Across Driving, Spatial Rooms, and Live Video</text>'
            # Pillar 1: Driving Safety
            + _iso_box(28, 92, 168, 174, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="112" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Pillar 1</text>'
            '<text x="112" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Road &amp; Fleet</text>'
            '<line x1="48" y1="150" x2="176" y2="150" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="112" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Wayve</text>'
            '<text x="112" y="193" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">City driving rehearsal</text>'
            '<text x="112" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Waabi</text>'
            '<text x="112" y="239" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Closed-loop truck tests</text>'
            # Pillar 2: Spatial & Physical Platforms
            + _iso_box(224, 92, 168, 174, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="308" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Pillar 2</text>'
            '<text x="308" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Physical Space</text>'
            '<line x1="244" y1="150" x2="372" y2="150" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="308" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">World Labs</text>'
            '<text x="308" y="193" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Persistent spatial rooms</text>'
            '<text x="308" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Nvidia Cosmos</text>'
            '<text x="308" y="239" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Open physical world stack</text>'
            # Pillar 3: Interactive Video Media
            + _iso_box(420, 92, 168, 174, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="504" y="118" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Pillar 3</text>'
            '<text x="504" y="138" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Live Video</text>'
            '<line x1="440" y1="150" x2="568" y2="150" stroke="#dccfba"/>'
            '<text x="504" y="176" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Runway</text>'
            '<text x="504" y="193" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Creative film &amp; video</text>'
            '<text x="504" y="222" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Odyssey</text>'
            '<text x="504" y="239" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Interactive visual worlds</text>'
        )
        return _svg_wrap("World-Model Industry Landscape", "Slide 07 · Market Map", body,
                         "Separate companies selling visual storytelling from teams certifying physical safety.", 7)

    if idx == 8:
        # Slide 08: Capital Crowding vs Open Industrial Gaps
        body = (
            '<rect x="24" y="56" width="572" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="80" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Margin Power: Entertainment Demos vs. Safety Evaluators</text>'
            '<line x1="66" y1="242" x2="564" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="66" y1="100" x2="66" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="315" y="264" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Time &amp; verified physical edge cases collected (2025 to 2030)</text>'
            # Falling commodity video demo curve
            '<path d="M74,116 C185,128 320,188 554,226" fill="none" stroke="#8f7d69" stroke-width="2.6" stroke-dasharray="6 4"/>'
            '<circle cx="554" cy="226" r="4.5" fill="#8f7d69"/>'
            '<text x="546" y="214" text-anchor="end" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.2">Crowded pure-video demos (falling margin)</text>'
            # Rising physics-checked industrial evaluator curve
            '<path d="M74,220 C190,196 340,144 554,108" fill="none" stroke="#9b4019" stroke-width="3.2"/>'
            '<circle cx="554" cy="108" r="5" fill="#9b4019"/>'
            '<text x="546" y="100" text-anchor="end" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Physics-checked industrial &amp; driving evaluators</text>'
            # Crossover point
            '<circle cx="246" cy="166" r="6" fill="#3a2e26"/>'
            '<line x1="246" y1="172" x2="246" y2="242" stroke="#3a2e26" stroke-width="1" stroke-dasharray="3 3"/>'
            '<text x="258" y="162" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Value shift</text>'
        )
        return _svg_wrap("Capital Crowding vs. Open Gaps", "Slide 08 · Market Value", body,
                         "Viral video clips commoditize fast; private physics-checked safety evaluators build lasting lock-in.", 8)

    if idx == 9:
        # Slide 09: Patent & Defensibility Seams (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Prior Art vs. Concrete Runtime Checking Seams</text>'
            # Status stamp
            '<rect x="388" y="52" width="206" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="491" y="68" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
            # Public prior art base
            + _iso_box(34, 214, 536, 48, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.2" font-weight="500">Public Prior Art · Basic Video Prediction &amp; Classical Physics Engines</text>'
            '<text x="302" y="253" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Broadly published · Not defensible as generic claims</text>'
            # Three concrete runtime seams
            + _iso_box(34, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="117" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 1</text>'
            '<text x="117" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Collision-Gated</text>'
            '<text x="117" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Rollout Resampler</text>'
            + _iso_box(218, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="301" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 2</text>'
            '<text x="301" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Geometry-Locked</text>'
            '<text x="301" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Memory Anchors</text>'
            + _iso_box(402, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="485" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 3</text>'
            '<text x="485" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Mid-Task Contact</text>'
            '<text x="485" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Mass Estimator</text>'
        )
        return _svg_wrap("Runtime Seams & Patent Room", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): tight runtime seams beat vague claims.", 9)

    if idx == 10:
        # Slide 10: What We Built & Verified (Course 09 + 8 Labs + Simulator + Mastery + Fingerprints)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Course 09 World Models: Open Code, Simulator, and Honest Proof</text>'
            + _iso_box(30, 94, 256, 114, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="158" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Course 09 · Open Code</text>'
            '<text x="158" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Eight Python Labs</text>'
            '<text x="158" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Clutter · Drift · Room turns</text>'
            '<text x="158" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Sensor filter · Exact odds</text>'
            + _iso_box(322, 94, 256, 114, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="450" y="120" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Interactive Browser Suite</text>'
            '<text x="450" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Drift &amp; Guard Tools</text>'
            '<text x="450" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Live rollout-drift simulator</text>'
            '<text x="450" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Mastery check &amp; hash registry</text>'
            # Bottom verification seal
            '<rect x="30" y="228" width="558" height="44" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="309" y="248" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Toggle physics guards off directly to reproduce drift and contact failures</text>'
            '<text x="309" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.3">Honest engineering record · Cryptographic source fingerprints · Zero synthetic scores</text>'
        )
        return _svg_wrap("What We Built and Verified", "Slide 10 · Built Proof", body,
                         "Eight Python labs, a browser drift simulator, and fingerprinted sources verify every claim.", 10)

    if idx == 11:
        # Slide 11: 2027-2031 Calibrated Interactive World Twins
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three-to-Five-Year Path to Safety Pre-Flight World Twins</text>'
            # Stage 1
            + _iso_box(28, 174, 166, 92, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="111" y="198" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">2025 · Visual Clips</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Pixel Demos</text>'
            '<text x="111" y="242" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Short clips, unguarded</text>'
            '<line x1="206" y1="200" x2="224" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark-11)"/>'
            # Stage 2
            + _iso_box(224, 132, 166, 134, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">2027–2028 · Hybrid</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Physics Guards</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Shared room geometry</text>'
            '<text x="307" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">30 frames/s checks</text>'
            '<text x="307" y="244" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Contact mass updates</text>'
            '<line x1="402" y1="158" x2="420" y2="136" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust-11)"/>'
            # Stage 3
            + _iso_box(420, 90, 166, 176, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="503" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">2029–2031 · Certified</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">World Twins</text>'
            '<text x="503" y="164" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Live sensor calibration</text>'
            '<text x="503" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Pre-flight policy proof</text>'
            '<text x="503" y="204" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Soft-body &amp; grip bounds</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Required before deploy</text>'
        )
        return _svg_wrap("2027–2031 Calibrated World Twins", "Slide 11 · 5-Year Outlook", body,
                         "Calibrated three-dimensional world twins will test every robot update before real motors move.", 11)

    # Slide 12: Two-Minute Live Buyer Disproof Test
    body = (
        '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two-Minute Live Audit: Expose Any Fake Physics Model</text>'
        + _iso_box(28, 96, 166, 132, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="111" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Step 1 · 30 Seconds</text>'
        '<text x="111" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Hide One Cup</text>'
        '<text x="111" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Slide a rigid cup</text>'
        '<text x="111" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">behind a solid screen</text>'
        '<text x="111" y="204" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Hold hidden for 10s</text>'
        '<line x1="204" y1="162" x2="222" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust-12)"/>'
        + _iso_box(226, 96, 166, 132, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="309" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Step 2 · 45 Seconds</text>'
        '<text x="309" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Full-Circle Pan</text>'
        '<text x="309" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Spin camera 360 deg</text>'
        '<text x="309" y="186" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Return and lift screen</text>'
        '<text x="309" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Cup must stay exact</text>'
        '<line x1="402" y1="162" x2="420" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust-12)"/>'
        + _iso_box(424, 96, 166, 132, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="122" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Step 3 · 45 Seconds</text>'
        '<text x="507" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Drop Rigid Block</text>'
        '<text x="507" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Predict 5s on ramp</text>'
        '<text x="507" y="186" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Zero clipping or melt</text>'
        '<text x="507" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Fail 1 = Movie only</text>'
        '<rect x="28" y="244" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Pretty pixels are cheap; lasting value lives in world models that keep hidden objects solid.</text>'
    )
    return _svg_wrap("Two-Minute Hidden-Object Audit", "Slide 12 · Disproof Test", body,
                     "Hide a cup, spin full circle, and drop a rigid block to expose fake physics immediately.", 12)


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 3B</span>
        <span class="s-tag">Physics-Checked World Models</span>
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
  <title>Trend 3B · Physics-Checked World Models · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 3B Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-3b-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-3b-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 3B · Physics-Checked World Models · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 3B Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-3b-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 3B</div>
    <h1>Physics-Checked World Models</h1>
    <p>How compact internal state models, abstract video predictors, and explicit three-dimensional collision guards turn fragile movie generators into trustworthy pre-flight physics simulators.</p>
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
