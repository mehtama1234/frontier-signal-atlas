#!/usr/bin/env python3
"""Build Trend 3A Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-3a-robot-manipulation-and-contact-feedback.md

Writes:
  site/trends/trend-3a-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-3a-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-3a-robot-manipulation-and-contact-feedback.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-3a-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-3a-brief.html"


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
    doc_title = "Trend 3A · Robot Manipulation and Real-World Contact Feedback"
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
        # Slide 01: Staged Dry Lab vs Real Wet Kitchen
        body = (
            # Left card: Staged Lab Video
            '<rect x="24" y="56" width="268" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Staged Lab Demo</text>'
            + _iso_box(42, 102, 214, 34, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="149" y="123" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="11">Fixed lighting and dry table</text>'
            + _iso_box(42, 152, 214, 34, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="149" y="173" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="11">Marked start spot every try</text>'
            + _iso_box(42, 202, 214, 34, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="149" y="223" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="11">Human resets off camera</text>'
            '<text x="158" y="262" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Looks smooth in one clip</text>'
            # Right card: Real Kitchen Sink
            '<rect x="316" y="56" width="280" height="222" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.4"/>'
            '<text x="332" y="78" fill="#9b4019" font-family="Fraunces,Georgia,serif" font-size="13">Real Kitchen Contact</text>'
            + _iso_box(336, 102, 224, 34, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="448" y="123" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Soapy water halves finger grip</text>'
            + _iso_box(336, 152, 224, 34, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="448" y="173" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Wet glass glare shifts depth</text>'
            + _iso_box(336, 202, 224, 34, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="448" y="223" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Stiff arm cracks or drops cup</text>'
            '<text x="456" y="262" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">1 mm slip breaks blind replay</text>'
        )
        return _svg_wrap("Staged Lab vs. Real Kitchen", "Slide 01 · The Problem", body,
                         "Clean lab videos hide dry props and quiet resets; wet real-world contact breaks blind playback.")

    if idx == 2:
        # Slide 02: Smooth Free-Air Motion vs Sharp 1mm Contact Wall
        body = (
            '<rect x="24" y="56" width="302" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Force Cliff at Solid Contact</text>'
            '<line x1="56" y1="238" x2="306" y2="238" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="56" y1="98" x2="56" y2="238" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="181" y="260" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Finger position toward solid wall</text>'
            # Smooth zero force then vertical spike
            '<path d="M62,232 L188,232 L194,110 L294,104" fill="none" stroke="#9b4019" stroke-width="3"/>'
            '<circle cx="192" cy="156" r="4.5" fill="#3a2e26"/>'
            '<text x="118" y="220" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Open air (smooth)</text>'
            '<text x="204" y="132" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">+1 mm = force spike</text>'
            '<text x="204" y="152" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10">Stiff arm jams here</text>'
            # Right: 2.5D Jammed Peg & Soft Control Contrast
            '<text x="348" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two Contact Responses</text>'
            + _iso_box(350, 96, 232, 74, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="466" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Rigid Position Control</text>'
            '<text x="466" y="141" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Pushes harder into 1 mm edge</text>'
            '<text x="466" y="158" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Result: jam or crushed part</text>'
            + _iso_box(350, 192, 232, 74, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="466" y="218" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Soft Force Control</text>'
            '<text x="466" y="237" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Yields sideways and slides in</text>'
            '<text x="466" y="254" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Result: safe seated grasp</text>'
        )
        return _svg_wrap("Sharp Contact Cliffs & Jams", "Slide 02 · Contact Physics", body,
                         "Free-air motion is smooth; touching a solid surface creates a sudden force wall and slip edge.")

    if idx == 3:
        # Slide 03: Broad Physics Randomization + Online Adaptation
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Varied Virtual Practice + Live Motion History</text>'
            # Left: 3 varied physics worlds
            + _iso_box(26, 86, 158, 48, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="105" y="107" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">World A · Low Grip</text>'
            '<text x="105" y="123" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Heavy cup · 30 ms delay</text>'
            + _iso_box(26, 148, 158, 48, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="105" y="169" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">World B · High Grip</text>'
            '<text x="105" y="185" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Light box · Bright glare</text>'
            + _iso_box(26, 210, 158, 48, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="105" y="231" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">World C · Worn Gear</text>'
            '<text x="105" y="247" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Soft pad · Extra slack</text>'
            # Arrows into Online Adapter
            '<line x1="194" y1="110" x2="232" y2="158" stroke="#8f7d69" stroke-width="1.6" marker-end="url(#arr-dark)"/>'
            '<line x1="194" y1="172" x2="232" y2="172" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            '<line x1="194" y1="234" x2="232" y2="186" stroke="#8f7d69" stroke-width="1.6" marker-end="url(#arr-dark)"/>'
            # Middle: Online Adaptation Module
            + _iso_box(240, 114, 156, 116, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="318" y="144" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Online Module</text>'
            '<text x="318" y="166" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Motion History</text>'
            '<text x="318" y="187" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Reads last 0.2 sec</text>'
            '<text x="318" y="205" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Infers true grip/mass</text>'
            # Arrow to Real Hardware
            '<line x1="408" y1="172" x2="444" y2="172" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            + _iso_box(452, 126, 138, 92, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="521" y="156" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Real Robot</text>'
            '<text x="521" y="177" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Adapts on day one</text>'
            '<text x="521" y="196" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">No room retuning</text>'
        )
        return _svg_wrap("Varied Physics + Live Adaptation", "Slide 03 · Sim-to-Real", body,
                         "MuJoCo randomization blocks brittle memorization; rapid history inference adapts to real wear.")

    if idx == 4:
        # Slide 04: Diffusion Policy (Left vs Right) + Action Chunking
        body = (
            # Left box: Left/Right Obstacle Trap
            '<rect x="24" y="56" width="286" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Splitting Two Valid Grasp Paths</text>'
            # Start point & target & obstacle
            '<circle cx="56" cy="176" r="7" fill="#3a2e26"/>'
            '<text x="56" y="198" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Start</text>'
            '<circle cx="168" cy="176" r="18" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.6"/>'
            '<text x="168" y="180" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Jar</text>'
            '<circle cx="276" cy="176" r="7" fill="#9b4019"/>'
            '<text x="276" y="198" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="9.5">Goal</text>'
            # Upper clean path (Diffusion pick)
            '<path d="M63,172 C105,102 225,102 269,172" fill="none" stroke="#9b4019" stroke-width="3"/>'
            '<text x="168" y="110" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Denoising picks 1 clean route</text>'
            # Lower valid demo path
            '<path d="M63,180 C105,248 225,248 269,180" fill="none" stroke="#8f7d69" stroke-width="2" stroke-dasharray="5 4"/>'
            '<text x="168" y="252" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Other valid human demo</text>'
            # Averaged crash line straight into jar
            '<line x1="65" y1="176" x2="146" y2="176" stroke="#3a2e26" stroke-width="2.2" stroke-dasharray="3 3" marker-end="url(#arr-dark)"/>'
            '<text x="106" y="167" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="8.8">Average hits</text>'
            # Right box: Overlapping Action Chunks
            '<rect x="326" y="56" width="270" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="342" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Overlapping Action Chunks</text>'
            + _iso_box(344, 102, 166, 32, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="427" y="122" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.8">Chunk 1 · Steps 1 to 8</text>'
            + _iso_box(378, 150, 166, 32, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="461" y="170" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.8">Chunk 2 · Steps 5 to 12</text>'
            + _iso_box(412, 198, 166, 32, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="495" y="218" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.8">Chunk 3 · Steps 9 to 16</text>'
            '<text x="461" y="258" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Smooth overlap stops step-by-step drift</text>'
        )
        return _svg_wrap("Diffusion Paths & Action Chunks", "Slide 04 · Learned Policies", body,
                         "Diffusion Policy commits to one clean route; Action Chunking blends short blocks to prevent drift.")

    if idx == 5:
        # Slide 05: Vision-to-Touch Handoff Stack
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Layered Sensing From Room Plan Down to Fingertip Slip</text>'
            # Stage 1
            + _iso_box(28, 96, 162, 164, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="109" y="122" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">1 · Coarse Plan</text>'
            '<text x="109" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Room Camera</text>'
            '<text x="109" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Generalist model</text>'
            '<text x="109" y="185" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">picks target object</text>'
            '<text x="109" y="218" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Blind behind arm</text>'
            '<text x="109" y="234" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">near contact</text>'
            '<line x1="200" y1="176" x2="220" y2="176" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'
            # Stage 2
            + _iso_box(226, 96, 162, 164, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">2 · Final Alignment</text>'
            '<text x="307" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Wrist &amp; Torque</text>'
            '<text x="307" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Close-up wrist view</text>'
            '<text x="307" y="185" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">clears arm shadow</text>'
            '<text x="307" y="218" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Joint torque feels</text>'
            '<text x="307" y="234" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">jammed edges fast</text>'
            '<line x1="398" y1="176" x2="418" y2="176" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            # Stage 3
            + _iso_box(424, 96, 164, 164, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="506" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">3 · Live Hold</text>'
            '<text x="506" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Optical Gel Pad</text>'
            '<text x="506" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">GelSight tracks tiny</text>'
            '<text x="506" y="185" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">surface dent &amp; shear</text>'
            '<text x="506" y="218" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Catches cup slip</text>'
            '<text x="506" y="234" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">before it drops</text>'
        )
        return _svg_wrap("Vision-to-Touch Contact Stack", "Slide 05 · Touch Loops", body,
                         "Generalist models pick the object; wrist cameras, joint torque, and GelSight pads hold it safely.")

    if idx == 6:
        # Slide 06: Four Unattended Failure Walls (2x2 2.5D grid)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Real-World Walls That Still Require Human Resets</text>'
            + _iso_box(28, 86, 266, 82, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="161" y="112" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">1 · Slip Recovery Stall</text>'
            '<text x="161" y="133" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.2">Dropped or tilted items freeze</text>'
            '<text x="161" y="150" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Needs automatic re-grasp loop</text>'
            + _iso_box(316, 86, 266, 82, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="449" y="112" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">2 · Soft Cloth &amp; Cables</text>'
            '<text x="449" y="133" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10.2">Shape changes on every touch</text>'
            '<text x="449" y="150" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Hidden knots fool cameras</text>'
            + _iso_box(28, 190, 266, 82, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="161" y="216" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">3 · Hardware Wear Drift</text>'
            '<text x="161" y="237" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.2">Worn rubber, loose belts, heat</text>'
            '<text x="161" y="254" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Breaks fixed calibration over weeks</text>'
            + _iso_box(316, 190, 266, 82, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="449" y="216" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">4 · Safety Force Ceilings</text>'
            '<text x="449" y="237" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.2">Human-safe caps cut lab speed</text>'
            '<text x="449" y="254" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Precision drops under force caps</text>'
        )
        return _svg_wrap("Where Current Research Breaks", "Slide 06 · Failure Modes", body,
                         "True autonomy begins after the first slip; unattended shifts fail on recovery, soft goods, and wear.")

    if idx == 7:
        # Slide 07: Startup Landscape (3 Pillars)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Distinct Slices of the Robotics Manipulation Stack</text>'
            # Pillar 1
            + _iso_box(28, 92, 168, 176, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="112" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Layer 1</text>'
            '<text x="112" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Robot Brains</text>'
            '<line x1="48" y1="148" x2="176" y2="148" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="112" y="174" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Physical Intelligence</text>'
            '<text x="112" y="191" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Generalist control models</text>'
            '<text x="112" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Skild AI</text>'
            '<text x="112" y="239" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Cross-robot brain stack</text>'
            # Pillar 2
            + _iso_box(224, 92, 168, 176, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="308" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Layer 2</text>'
            '<text x="308" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Warehouse Contact</text>'
            '<line x1="244" y1="148" x2="372" y2="148" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="308" y="174" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Covariant</text>'
            '<text x="308" y="191" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Bin picking in live depots</text>'
            '<text x="308" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Dexterity</text>'
            '<text x="308" y="239" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Force-guided truck loading</text>'
            # Pillar 3
            + _iso_box(420, 92, 168, 176, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="504" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Layer 3</text>'
            '<text x="504" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Humanoid Bodies</text>'
            '<line x1="440" y1="148" x2="568" y2="148" stroke="#dccfba"/>'
            '<text x="504" y="172" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Figure</text>'
            '<text x="504" y="188" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Factory bipedal fleet</text>'
            '<text x="504" y="214" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Sanctuary AI</text>'
            '<text x="504" y="230" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Dexterous hand focus</text>'
            '<text x="504" y="254" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Agility Robotics · Logistics</text>'
        )
        return _svg_wrap("Startup Landscape: Three Layers", "Slide 07 · Market Map", body,
                         "Separate walking body demos from teams owning force-safe finger contact at shift speed.")

    if idx == 8:
        # Slide 08: Capital Crowding vs Open Market Gaps
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Crowded Body Showpieces vs. Wide-Open Wrist &amp; Touch Gaps</text>'
            # Left: Crowded side
            '<rect x="26" y="88" width="246" height="186" rx="6" fill="#ece4d5" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="149" y="112" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">CROWDED CAPITAL</text>'
            '<text x="149" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="14">Humanoid Demos</text>'
            '<rect x="46" y="154" width="206" height="30" rx="4" fill="#fbf8f2" stroke="#dccfba"/>'
            '<text x="149" y="173" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Dozens of bipedal frames</text>'
            '<rect x="46" y="194" width="206" height="30" rx="4" fill="#fbf8f2" stroke="#dccfba"/>'
            '<text x="149" y="213" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Same unsolved wrist limits</text>'
            '<text x="149" y="254" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">High burn · Hard to stand out</text>'
            # Arrow
            '<line x1="278" y1="180" x2="306" y2="180" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            # Right: 3 Open Gap 2.5D Blocks
            + _iso_box(314, 88, 270, 52, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="449" y="111" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Gap 1 · Contact-Safe Wrist Control</text>'
            '<text x="449" y="128" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Plug-in force bounds across any arm</text>'
            + _iso_box(314, 154, 270, 52, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="449" y="177" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Gap 2 · Optical Touch Calibration</text>'
            '<text x="449" y="194" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Auto-recalibrate worn gel pads fast</text>'
            + _iso_box(314, 220, 270, 52, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="449" y="243" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Gap 3 · Slip-Recovery Verifiers</text>'
            '<text x="449" y="260" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Score live bump and drop recovery</text>'
        )
        return _svg_wrap("Capital Crowding vs. Open Gaps", "Slide 08 · Market Gaps", body,
                         "Factory value lives in the final ten centimeters of safe contact, not hallway walking videos.")

    if idx == 9:
        # Slide 09: Patent & Defensibility Boundaries (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Simulation Art vs. Hardware-Enforced Contact Seams</text>'
            # Open public base
            + _iso_box(34, 214, 536, 48, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Public Prior Art · Basic Physics Simulation &amp; Demo Cloning</text>'
            '<text x="302" y="252" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Openly published · Not defensible as broad claims</text>'
            # Three defensible rust seams stacked above
            + _iso_box(34, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="117" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 1</text>'
            '<text x="117" y="153" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Force-Bounded</text>'
            '<text x="117" y="169" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Safety Shield</text>'
            + _iso_box(218, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="301" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 2</text>'
            '<text x="301" y="153" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Live Sim-to-Real</text>'
            '<text x="301" y="169" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Wear Calibration</text>'
            + _iso_box(402, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="485" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 3</text>'
            '<text x="485" y="153" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Heartbeat &amp; Slip</text>'
            '<text x="485" y="169" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Cutoff Monitor</text>'
            # Status stamp
            '<rect x="382" y="54" width="212" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="488" y="70" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
        )
        return _svg_wrap("Contact Safety & Calibration Seams", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): firmware-to-sensor seams beat broad claims.")

    if idx == 10:
        # Slide 10: What We Built and Verified (Course 11)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Course Eleven: Open Guide, Live Simulator, Hashed Sources</text>'
            + _iso_box(28, 94, 174, 114, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="115" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Ten Chapters</text>'
            '<text x="115" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Plain Guide</text>'
            '<text x="115" y="165" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Safe angles &amp; contact</text>'
            '<text x="115" y="183" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Chunks &amp; hard cutoffs</text>'
            + _iso_box(220, 94, 174, 114, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="307" y="120" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Browser Lab</text>'
            '<text x="307" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Live Simulator</text>'
            '<text x="307" y="165" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Tune grip and delay</text>'
            '<text x="307" y="183" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Watch rigid arms fail</text>'
            + _iso_box(412, 94, 174, 114, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="499" y="120" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Evidence Lock</text>'
            '<text x="499" y="142" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Quiz &amp; Hashes</text>'
            '<text x="499" y="165" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Interactive mastery</text>'
            '<text x="499" y="183" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">8 hashed references</text>'
            # Bottom honesty seal
            '<rect x="28" y="228" width="560" height="44" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="308" y="248" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Every concept pairs an everyday rule with a hands-on disproof test</text>'
            '<text x="308" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.3">Strictly honest record · Zero synthetic or invented benchmark scores</text>'
        )
        return _svg_wrap("What We Built and Verified", "Slide 10 · Course Eleven", body,
                         "Open plain-English robotics guide, friction-delay simulator, mastery check, and hashed sources.")

    if idx == 11:
        # Slide 11: 2027-2031 Outlook
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three-to-Five-Year Path to Unattended Factory Shifts (2027–2031)</text>'
            # Stage 1
            + _iso_box(28, 174, 166, 92, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="111" y="198" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Today · Supervised</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Lab Pilots</text>'
            '<text x="111" y="242" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Human resets on slip</text>'
            '<line x1="206" y1="200" x2="224" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 2
            + _iso_box(224, 132, 166, 134, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">2027–2029 · Durable</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Rugged Touch</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Low-cost finger skins</text>'
            '<text x="307" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Shared vision + touch</text>'
            '<text x="307" y="244" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Disturbance tests</text>'
            '<line x1="402" y1="158" x2="420" y2="136" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            # Stage 3
            + _iso_box(420, 90, 166, 176, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="503" y="114" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">2029–2031 · Shift-Ready</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Self-Recovery</text>'
            '<text x="503" y="162" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Detects tilted parts</text>'
            '<text x="503" y="182" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Re-grasps without help</text>'
            '<text x="503" y="202" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Certified force shields</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Full unattended shifts</text>'
        )
        return _svg_wrap("2027–2031 Unattended Shift Path", "Slide 11 · 5-Year Outlook", body,
                         "Forecast (2027–2031): unattended recovery after a slip beats prettier first-try demo videos.")

    # Slide 12: Five-Minute Buyer Disproof Test
    body = (
        '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Five-Minute Buyer Audit: Three Live Physical Probes</text>'
        + _iso_box(28, 96, 166, 132, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="111" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Probe 1 · Shift</text>'
        '<text x="111" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Nudge 2 cm</text>'
        '<text x="111" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Move target mid-reach</text>'
        '<text x="111" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Tracks smoothly live</text>'
        '<text x="111" y="204" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Zero table slams</text>'
        '<line x1="204" y1="162" x2="222" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(226, 96, 166, 132, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="309" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Probe 2 · Swap</text>'
        '<text x="309" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Wet or Heavy</text>'
        '<text x="309" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Hand a soapy cup or</text>'
        '<text x="309" y="186" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">heavier box cold</text>'
        '<text x="309" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Zero bench retune</text>'
        '<line x1="402" y1="162" x2="420" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(424, 96, 166, 132, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="122" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Probe 3 · Slip</text>'
        '<text x="507" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Tap Mid-Hold</text>'
        '<text x="507" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Tightens or re-grasps</text>'
        '<text x="507" y="186" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Force caps stay safe</text>'
        '<text x="507" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Pass all 3 = Buy</text>'
        '<rect x="28" y="244" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">One two-centimeter nudge separates live contact intelligence from staged robotics theater.</text>'
    )
    return _svg_wrap("Five-Minute Buyer Disproof Test", "Slide 12 · Disproof Test", body,
                     "Nudge two centimeters, swap in a wet or heavier item, and tap mid-grasp before signing.")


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 3A</span>
        <span class="s-tag">Robot Manipulation &amp; Contact Feedback</span>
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
  <title>Trend 3A · Robot Manipulation and Real-World Contact Feedback · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 3A Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-3a-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-3a-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 3A · Robot Manipulation and Real-World Contact Feedback · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 3A Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-3a-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 3A</div>
    <h1>Robot Manipulation and Real-World Contact Feedback</h1>
    <p>Why lab robot demos still drop wet cups in real kitchens, and how varied physics practice, action chunking, optical touch pads, and hard force shields close the gap.</p>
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
