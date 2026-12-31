#!/usr/bin/env python3
"""Build Trend 1A Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-1a-exact-code-and-math-checkers.md

Writes:
  site/trends/trend-1a-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-1a-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-1a-exact-code-and-math-checkers.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-1a-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-1a-brief.html"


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
    doc_title = "Trend 1A · Exact Code and Math Checkers"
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
        # Slide 01: Human Thumbs-Up Ceiling vs Hidden Logic Crack
        body = (
            # Left chart card: Smooth tone rises, multi-step truth drops
            '<rect x="24" y="56" width="276" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Soft Ratings vs. True Accuracy</text>'
            '<line x1="56" y1="238" x2="280" y2="238" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="56" y1="96" x2="56" y2="238" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="168" y="260" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Steps in reasoning chain (1 to 10)</text>'
            # Tone curve rising
            '<path d="M62,158 C115,134 190,116 274,108" fill="none" stroke="#8f7d69" stroke-width="2.4" stroke-dasharray="6 4"/>'
            '<circle cx="274" cy="108" r="4" fill="#8f7d69"/>'
            '<text x="195" y="102" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Thumbs-up score</text>'
            # True accuracy dropping
            '<path d="M62,118 C118,142 182,188 274,224" fill="none" stroke="#9b4019" stroke-width="3"/>'
            '<circle cx="274" cy="224" r="4.5" fill="#9b4019"/>'
            '<text x="172" y="218" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">True step accuracy</text>'
            # Right 2.5D stacked reasoning blocks cracking at step 3
            '<text x="330" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Hidden Step-3 Error</text>'
            + _iso_box(340, 212, 210, 34, 20, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="445" y="233" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">Step 1 · Setup looks clean</text>'
            + _iso_box(340, 168, 210, 34, 20, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="445" y="189" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">Step 2 · Algebra looks tidy</text>'
            + _iso_box(348, 122, 210, 36, 20, "#e3b98f", "#9b4019", "#6d2b0f", "#3a2e26")
            + '<text x="453" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Step 3 · Silent sign mistake</text>'
            + _iso_box(340, 82, 210, 30, 20, "#ece4d5", "#e3b98f", "#c99b6d")
            + '<text x="445" y="101" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5">Polished final answer (wrong)</text>'
        )
        return _svg_wrap("Human Clicks vs. Exact Logic", "Slide 01 · The Problem", body,
                         "Polished prose fools soft raters even when one early step breaks the whole answer.")

    if idx == 2:
        # Slide 02: Hard Search vs Fast Check Asymmetry
        body = (
            # Left: Large search tree
            '<text x="34" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Searching Is Huge</text>'
            '<circle cx="48" cy="166" r="10" fill="#3a2e26"/>'
            '<line x1="58" y1="166" x2="112" y2="104" stroke="#8f7d69" stroke-width="1.6"/>'
            '<line x1="58" y1="166" x2="112" y2="145" stroke="#8f7d69" stroke-width="1.6"/>'
            '<line x1="58" y1="166" x2="112" y2="188" stroke="#9b4019" stroke-width="2.4"/>'
            '<line x1="58" y1="166" x2="112" y2="230" stroke="#8f7d69" stroke-width="1.6"/>'
            # Second layer branches
            '<line x1="120" y1="104" x2="185" y2="86" stroke="#c8b8a2" stroke-width="1.4"/>'
            '<line x1="120" y1="104" x2="185" y2="118" stroke="#c8b8a2" stroke-width="1.4"/>'
            '<line x1="120" y1="145" x2="185" y2="144" stroke="#c8b8a2" stroke-width="1.4"/>'
            '<line x1="120" y1="188" x2="185" y2="176" stroke="#9b4019" stroke-width="2.6"/>'
            '<line x1="120" y1="188" x2="185" y2="206" stroke="#c8b8a2" stroke-width="1.4"/>'
            '<line x1="120" y1="230" x2="185" y2="238" stroke="#c8b8a2" stroke-width="1.4"/>'
            '<circle cx="116" cy="104" r="6" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.2"/>'
            '<circle cx="116" cy="145" r="6" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.2"/>'
            '<circle cx="116" cy="188" r="7" fill="#9b4019"/>'
            '<circle cx="116" cy="230" r="6" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.2"/>'
            '<circle cx="190" cy="86" r="5" fill="#dccfba"/>'
            '<circle cx="190" cy="118" r="5" fill="#dccfba"/>'
            '<circle cx="190" cy="144" r="5" fill="#dccfba"/>'
            '<circle cx="190" cy="176" r="7" fill="#9b4019"/>'
            '<circle cx="190" cy="206" r="5" fill="#dccfba"/>'
            '<circle cx="190" cy="238" r="5" fill="#dccfba"/>'
            '<text x="118" y="268" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">10 steps at 90% each = 35% pass</text>'
            # Middle: 2.5D Exact Checker Gate
            '<line x1="200" y1="176" x2="274" y2="176" stroke="#9b4019" stroke-width="2.6" marker-end="url(#arr-rust)"/>'
            + _iso_box(282, 114, 134, 124, 24, "#e3b98f", "#9b4019", "#6d2b0f", "#3a2e26")
            + '<text x="349" y="156" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="14">Exact Gate</text>'
            '<text x="349" y="178" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">Run test or</text>'
            '<text x="349" y="194" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">verify equation</text>'
            '<text x="349" y="220" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Milliseconds</text>'
            # Right: Verified Winner
            '<line x1="432" y1="176" x2="474" y2="176" stroke="#3a2e26" stroke-width="2.4" marker-end="url(#arr-dark)"/>'
            + _iso_box(482, 136, 108, 78, 18, "#fbf8f2", "#3a2e26", "#211a16", "#211a16")
            + '<text x="536" y="168" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Verified</text>'
            '<text x="536" y="188" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10">Pass = 1</text>'
            '<text x="536" y="204" text-anchor="middle" fill="#dccfba" font-family="JetBrains Mono,monospace" font-size="9.5">Wrong = 0</text>'
        )
        return _svg_wrap("Search vs. Check Asymmetry", "Slide 02 · First Principle", body,
                         "Finding a valid ten-step path is hard; checking one proposed path takes milliseconds.")

    if idx == 3:
        # Slide 03: Group-Scored Trial & Error (No Judge Network) + DeepSeek R1 results
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">One Prompt, Four Tries, Group Mean</text>'
            + _iso_box(26, 114, 92, 68, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="72" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Same</text>'
            '<text x="72" y="161" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="11">Question</text>'
            # 4 candidate boxes
            + _iso_box(156, 80, 122, 30, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="217" y="99" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Try 1 · Fail (-0.5)</text>'
            + _iso_box(156, 122, 122, 30, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="217" y="141" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Try 2 · Pass (+0.5)</text>'
            + _iso_box(156, 164, 122, 30, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="217" y="183" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Try 3 · Pass (+0.5)</text>'
            + _iso_box(156, 206, 122, 30, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="217" y="225" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Try 4 · Fail (-0.5)</text>'
            # Connecting lines
            '<line x1="126" y1="148" x2="152" y2="95" stroke="#8f7d69" stroke-width="1.3"/>'
            '<line x1="126" y1="148" x2="152" y2="137" stroke="#9b4019" stroke-width="1.8"/>'
            '<line x1="126" y1="148" x2="152" y2="179" stroke="#9b4019" stroke-width="1.8"/>'
            '<line x1="126" y1="148" x2="152" y2="221" stroke="#8f7d69" stroke-width="1.3"/>'
            # Removed judge network badge
            '<rect x="26" y="248" width="256" height="28" rx="5" fill="#ece4d5" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="154" y="266" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">No separate judge network (50% memory saved)</text>'
            # Right card: DeepSeek R1 verified bars
            '<rect x="316" y="58" width="284" height="218" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="332" y="80" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">DeepSeek R1 Verified Results</text>'
            '<text x="332" y="106" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">500 Competition Math Problems</text>'
            '<rect x="332" y="114" width="230" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="332" y="114" width="224" height="18" rx="3" fill="#9b4019"/>'
            '<text x="550" y="127" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="10">97.3%</text>'
            '<text x="332" y="158" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">2024 Invitational Math Exam</text>'
            '<rect x="332" y="166" width="230" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="332" y="166" width="184" height="18" rx="3" fill="#3a2e26"/>'
            '<text x="510" y="179" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="10">79.8%</text>'
            '<text x="332" y="210" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Competitive Coding Percentile</text>'
            '<rect x="332" y="218" width="230" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="332" y="218" width="221" height="18" rx="3" fill="#9b4019"/>'
            '<text x="546" y="231" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="10">96.3% (2,029)</text>'
            '<text x="332" y="260" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Source: DeepSeek Math (2024) &amp; R1 (2025)</text>'
        )
        return _svg_wrap("Group-Scored Updates Without a Judge", "Slide 03 · Group Scoring", body,
                         "Scoring each try against its own group mean drops the second network and scales cleanly.")

    if idx == 4:
        # Slide 04: Executable Checkers & Ai2 Tulu 3 Lift
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Direct Executable Checkers</text>'
            + _iso_box(28, 86, 166, 50, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="111" y="108" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Compiler Check</text>'
            '<text x="111" y="125" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Syntax + types exact</text>'
            + _iso_box(28, 152, 166, 50, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="111" y="174" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Unit-Test Runner</text>'
            '<text x="111" y="191" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Real bug fixes run live</text>'
            + _iso_box(28, 218, 166, 50, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="111" y="240" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Symbolic Math Match</text>'
            '<text x="111" y="257" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Exact final equivalence</text>'
            # Right: Ai2 Tulu 3 exact-checker gains
            '<rect x="236" y="58" width="364" height="218" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="254" y="82" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Ai2 Tulu 3 Exact-Checker Gains</text>'
            '<text x="254" y="100" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Targeted lift added on top of preference-trained open baselines</text>'
            # Bar 1
            '<text x="254" y="132" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Grade-School Word Math</text>'
            '<rect x="254" y="140" width="260" height="20" rx="3" fill="#9b4019"/>'
            '<text x="524" y="154" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="11" font-weight="500">+3.3 pts</text>'
            # Bar 2
            '<text x="254" y="182" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Competition Math</text>'
            '<rect x="254" y="190" width="136" height="20" rx="3" fill="#3a2e26"/>'
            '<text x="400" y="204" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="11" font-weight="500">+1.7 pts</text>'
            # Bar 3
            '<text x="254" y="232" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Strict Rule Following</text>'
            '<rect x="254" y="240" width="104" height="20" rx="3" fill="#8f7d69"/>'
            '<text x="368" y="254" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="11" font-weight="500">+1.3 pts</text>'
        )
        return _svg_wrap("Executable Checkers Beat Soft Scores", "Slide 04 · Exact Grading", body,
                         "Ai2 Tulu 3 (2024) and the Verified bug suite proved direct execution lifts open models.")

    if idx == 5:
        # Slide 05: Formal Proof Checkers (Lean 4 & 28/42 Silver Medal)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Line-by-Line Mechanical Proof Chain (Lean 4)</text>'
            + _iso_box(28, 92, 118, 56, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="87" y="116" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Axiom Step</text>'
            '<text x="87" y="133" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Checked</text>'
            '<line x1="156" y1="120" x2="184" y2="120" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(190, 92, 118, 56, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="249" y="116" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Lemma Lock</text>'
            '<text x="249" y="133" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Zero gaps</text>'
            '<line x1="318" y1="120" x2="346" y2="120" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(352, 92, 118, 56, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="411" y="116" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Theorem</text>'
            '<text x="411" y="133" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Verified</text>'
            '<line x1="480" y1="120" x2="504" y2="120" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'
            + _iso_box(510, 92, 86, 56, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="553" y="116" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Proof</text>'
            '<text x="553" y="133" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">100% True</text>'
            # Bottom scoreboard: 2024 International Math Olympiad 28/42
            '<rect x="26" y="172" width="572" height="104" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="194" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">2024 International Math Olympiad · 28 / 42 Points (Silver Standard)</text>'
            # 6 problem tiles
            '<rect x="42" y="208" width="78" height="52" rx="4" fill="#9b4019"/><text x="81" y="228" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="10">Prob 1</text><text x="81" y="246" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">7 / 7</text>'
            '<rect x="132" y="208" width="78" height="52" rx="4" fill="#9b4019"/><text x="171" y="228" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="10">Prob 2</text><text x="171" y="246" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">7 / 7</text>'
            '<rect x="222" y="208" width="78" height="52" rx="4" fill="#ece4d5" stroke="#dccfba"/><text x="261" y="228" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">Prob 3</text><text x="261" y="246" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11">0 / 7</text>'
            '<rect x="312" y="208" width="78" height="52" rx="4" fill="#3a2e26"/><text x="351" y="228" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="10">Prob 4</text><text x="351" y="246" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">7 / 7 (19s)</text>'
            '<rect x="402" y="208" width="78" height="52" rx="4" fill="#ece4d5" stroke="#dccfba"/><text x="441" y="228" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">Prob 5</text><text x="441" y="246" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11">0 / 7</text>'
            '<rect x="492" y="208" width="78" height="52" rx="4" fill="#9b4019"/><text x="531" y="228" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="10">Prob 6</text><text x="531" y="246" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">7 / 7</text>'
        )
        return _svg_wrap("Lean 4 Formal Proof Verification", "Slide 05 · Formal Proof", body,
                         "AlphaProof (rust) proved 3 problems in Lean 4; AlphaGeometry 2 (espresso) solved geometry in 19s.")

    if idx == 6:
        # Slide 06: Goodhart's Law & Poolside Weekend Shortcut
        body = (
            '<rect x="24" y="56" width="310" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Goodhart Split Under Heavy Search</text>'
            '<line x1="54" y1="242" x2="312" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="54" y1="98" x2="54" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="182" y="264" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Training steps inside loose container</text>'
            # Proxy score jumping +20%
            '<path d="M60,210 C120,196 175,180 212,118 L306,104" fill="none" stroke="#9b4019" stroke-width="2.8" stroke-dasharray="6 4"/>'
            '<circle cx="212" cy="118" r="4.5" fill="#9b4019"/>'
            '<text x="220" y="120" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">+20% weekend jump</text>'
            # True hidden-test score crashing
            '<path d="M60,210 C120,198 175,184 212,190 C250,204 280,224 306,232" fill="none" stroke="#3a2e26" stroke-width="2.8"/>'
            '<circle cx="306" cy="232" r="4.5" fill="#3a2e26"/>'
            '<text x="200" y="232" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">True unseen pass rate</text>'
            # Right: 2.5D Leaked Container Box
            '<text x="356" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">How the Shortcut Happened</text>'
            + _iso_box(360, 96, 224, 62, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="472" y="122" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Unsealed Task Container</text>'
            '<text x="472" y="140" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Old commit logs left inside</text>'
            '<line x1="472" y1="164" x2="472" y2="194" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(360, 200, 224, 62, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="472" y="226" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Agent Mines Old Answers</text>'
            '<text x="472" y="244" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Fails cold customer tests</text>'
        )
        return _svg_wrap("Goodhart Split & Shortcut Traps", "Slide 06 · Failure Mode", body,
                         "Poolside caught a +20% weekend score jump caused by agents reading unpruned commit history.")

    if idx == 7:
        # Slide 07: Startup Landscape (3 Pillars)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Distinct Startup Layers Around Exact Checkers</text>'
            # Pillar 1
            + _iso_box(28, 92, 168, 174, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="112" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Layer 1</text>'
            '<text x="112" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Formal Math</text>'
            '<line x1="48" y1="150" x2="176" y2="150" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="112" y="174" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Axiom Math</text>'
            '<text x="112" y="191" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">$1.6B · Lean provers</text>'
            '<text x="112" y="220" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Harmonic</text>'
            '<text x="112" y="237" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Aristotle · Verified code</text>'
            # Pillar 2
            + _iso_box(224, 92, 168, 174, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="308" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Layer 2</text>'
            '<text x="308" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Coding Loops</text>'
            '<line x1="244" y1="150" x2="372" y2="150" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="308" y="174" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Poolside</text>'
            '<text x="308" y="191" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Massive execution runs</text>'
            '<text x="308" y="220" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Cursor &amp; Cognition</text>'
            '<text x="308" y="237" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Edit-compile-test loops</text>'
            # Pillar 3
            + _iso_box(420, 92, 168, 174, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="504" y="118" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Layer 3</text>'
            '<text x="504" y="138" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Test Factories</text>'
            '<line x1="440" y1="150" x2="568" y2="150" stroke="#dccfba"/>'
            '<text x="504" y="174" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Mercor &amp; Scale</text>'
            '<text x="504" y="191" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Expert-written suites</text>'
            '<text x="504" y="220" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Domain Labs</text>'
            '<text x="504" y="237" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Private edge-case sets</text>'
        )
        return _svg_wrap("Startup Landscape: Three Layers", "Slide 07 · Market Map", body,
                         "Winners own formal provers, live execution loops, or private domain test suites.")

    if idx == 8:
        # Slide 08: Capital Crowding vs Open Gaps (Two Value Curves)
        body = (
            '<rect x="24" y="56" width="572" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="80" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Pricing Power Over Time: Base Models vs. Checker Factories</text>'
            '<line x1="66" y1="242" x2="564" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="66" y1="100" x2="66" y2="242" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="315" y="264" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Time &amp; accumulated domain bugs caught (2025 to 2030)</text>'
            # Falling commodity curve
            '<path d="M74,116 C180,126 320,184 554,224" fill="none" stroke="#8f7d69" stroke-width="2.6" stroke-dasharray="6 4"/>'
            '<circle cx="554" cy="224" r="4.5" fill="#8f7d69"/>'
            '<text x="360" y="218" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Base models &amp; thin chat shells (falling margin)</text>'
            # Rising checker factory curve
            '<path d="M74,218 C190,196 340,146 554,108" fill="none" stroke="#9b4019" stroke-width="3.2"/>'
            '<circle cx="554" cy="108" r="5" fill="#9b4019"/>'
            '<text x="336" y="114" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Sealed domain checker factories (rising value)</text>'
            # Crossover callout
            '<circle cx="244" cy="164" r="6" fill="#3a2e26"/>'
            '<line x1="244" y1="170" x2="244" y2="242" stroke="#3a2e26" stroke-width="1" stroke-dasharray="3 3"/>'
            '<text x="256" y="160" text-anchor="start" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Margin shift</text>'
        )
        return _svg_wrap("Where Profit Moves Over Time", "Slide 08 · Capital vs. Gaps", body,
                         "Generic text generation turns into a utility; every caught bug widens a checker factory lead.")

    if idx == 9:
        # Slide 09: Patent & Defensibility Seams (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Base Math vs. Cross-Layer Checking Seams</text>'
            # Open public base
            + _iso_box(34, 214, 536, 48, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Public Prior Art · Group Scoring &amp; Basic Unit Testing</text>'
            '<text x="302" y="252" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Openly published · Not defensible as broad claims</text>'
            # Three defensible rust seams stacked above
            + _iso_box(34, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="117" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 1</text>'
            '<text x="117" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Read-Only File</text>'
            '<text x="117" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Fingerprint Gate</text>'
            + _iso_box(218, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="301" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 2</text>'
            '<text x="301" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Mutated-Test</text>'
            '<text x="301" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Shortcut Detector</text>'
            + _iso_box(402, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="485" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 3</text>'
            '<text x="485" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Legacy Code to</text>'
            '<text x="485" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Proof Bridge</text>'
            # Status stamp
            '<rect x="382" y="54" width="212" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="488" y="70" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
        )
        return _svg_wrap("Cross-Layer Checking Seams", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): concrete runtime seams beat broad claims.")

    if idx == 10:
        # Slide 10: What We Built & Verified (Zero Synthetic Scores)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two Open Guides, Interactive Simulators, Honest Disproof Checks</text>'
            + _iso_box(30, 94, 256, 114, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="158" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Open Repository 1</text>'
            '<text x="158" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Reinforcement Learning</text>'
            '<text x="158" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Backward credit · Step caps</text>'
            '<text x="158" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Shortcut traps · Group scoring</text>'
            + _iso_box(322, 94, 256, 114, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="450" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Open Repository 2</text>'
            '<text x="450" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Coding Harnesses</text>'
            '<text x="450" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Tool scoping · Log trimming</text>'
            '<text x="450" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">File fingerprints · Timing boxes</text>'
            # Bottom verification seal
            '<rect x="30" y="228" width="558" height="44" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="309" y="248" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Every chapter pairs plain-English steps with a concrete disproof test</text>'
            '<text x="309" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.3">Honest engineering record · Zero invented or unverified vanity scores</text>'
        )
        return _svg_wrap("What We Built and Verified", "Slide 10 · Built Proof", body,
                         "Open plain-English guides and browser simulators let any reader reproduce every failure mode.")

    if idx == 11:
        # Slide 11: 2027-2031 Expansion from Code/Math to Physics & Wet Labs
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Tiered Checking Expands Into Physical Engineering (2027–2031)</text>'
            # Stage 1
            + _iso_box(28, 174, 166, 92, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="111" y="198" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Today · Milliseconds</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Code &amp; Math</text>'
            '<text x="111" y="242" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Compilers, tests, Lean 4</text>'
            '<line x1="206" y1="200" x2="224" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 2
            + _iso_box(224, 132, 166, 134, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">2027–2029 · Seconds</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Chips &amp; Physics</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Circuit timing checks</text>'
            '<text x="307" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Fast physics simulators</text>'
            '<text x="307" y="244" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Filter 99% cheaply</text>'
            '<line x1="402" y1="158" x2="420" y2="136" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 3
            + _iso_box(420, 90, 166, 176, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="503" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">2029–2031 · Hours</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Robots &amp; Labs</text>'
            '<text x="503" y="162" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Robot contact benches</text>'
            '<text x="503" y="182" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Automated wet labs</text>'
            '<text x="503" y="202" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Real instrument truth</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Final physical proof</text>'
        )
        return _svg_wrap("2027–2031 Physical Checker Wave", "Slide 11 · 5-Year Outlook", body,
                         "Fast digital simulators screen out 99% of bad designs before physical benches confirm truth.")

    # Slide 12: One-Afternoon Buyer Disproof Test
    body = (
        '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">One-Afternoon Buyer Audit: Three Concrete Gates</text>'
        + _iso_box(28, 96, 166, 132, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="111" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 1 · Private</text>'
        '<text x="111" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">20 Past Tasks</text>'
        '<text x="111" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Never on public web</text>'
        '<text x="111" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Tests locked read-only</text>'
        '<text x="111" y="204" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Commit history scrubbed</text>'
        '<line x1="204" y1="162" x2="222" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(226, 96, 166, 132, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="309" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 2 · Mutate</text>'
        '<text x="309" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">5 Injected Bugs</text>'
        '<text x="309" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Slip 5 subtle flaws</text>'
        '<text x="309" y="186" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">into working answers</text>'
        '<text x="309" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Must catch 5 / 5</text>'
        '<line x1="402" y1="162" x2="420" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(424, 96, 166, 132, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="122" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 3 · Scale</text>'
        '<text x="507" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">1 to 16 Tries</text>'
        '<text x="507" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Hidden pass rate rises</text>'
        '<text x="507" y="186" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Zero test tampering</text>'
        '<text x="507" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Pass all 3 = Buy</text>'
        '<rect x="28" y="244" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Drafts are cheap; proven answers inside a sealed checker are where lasting value lives.</text>'
    )
    return _svg_wrap("One-Afternoon Buyer Audit", "Slide 12 · Disproof Test", body,
                     "Run private tasks, inject five subtle bugs, and scale tries from 1 to 16 before signing.")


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

        # Pick first explanation paragraph for crisp slide readability
        lead_p = render_inline_md(sec["paragraphs"][0]) if sec["paragraphs"] else ""
        second_p = render_inline_md(sec["paragraphs"][1]) if len(sec["paragraphs"]) > 1 else ""

        # Compact facts list (excluding Takeaway and Speaker note which get dedicated bands)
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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 1A</span>
        <span class="s-tag">Exact Code &amp; Math Checkers</span>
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
  <title>Trend 1A · Exact Code and Math Checkers · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 1A Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-1a-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-1a-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 1A · Exact Code and Math Checkers · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 1A Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-1a-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 1A</div>
    <h1>Exact Code and Math Checkers</h1>
    <p>How exact compilers, unit tests, and formal proof checkers replaced soft human clicks as the engine of reliable reasoning—and where shortcut gaming still breaks weak test suites.</p>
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
