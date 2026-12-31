#!/usr/bin/env python3
"""Build Trend 2C Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-2c-hardware-aware-compact-models.md

Writes:
  site/trends/trend-2c-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-2c-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-2c-hardware-aware-compact-models.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-2c-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-2c-brief.html"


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
    doc_title = "Trend 2C · Hardware-Aware Compact Models and Memory-First Design"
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
        # Slide 01: The Memory Wall (Off-chip weights -> narrow wire -> 90%+ idle math units)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Word-by-Word Replies Starve Chip Math</text>'
            # Left 2.5D Off-Chip Memory Stack
            + _iso_box(26, 102, 134, 146, 18, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="93" y="138" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Off-Chip Pool</text>'
            '<text x="93" y="160" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Model Weights</text>'
            '<text x="93" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Full table read</text>'
            '<text x="93" y="200" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">for every single</text>'
            '<text x="93" y="216" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">word written</text>'
            # Narrow Memory Wire Bottleneck
            '<rect x="178" y="166" width="112" height="18" rx="4" fill="#9b4019"/>'
            '<line x1="172" y1="175" x2="296" y2="175" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            '<text x="234" y="156" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Memory Wire</text>'
            '<text x="234" y="200" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Traffic choke point</text>'
            # Right 2.5D Chip Math Array
            + _iso_box(308, 86, 276, 178, 18, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="446" y="110" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Chip Math Circuits</text>'
            # Active sliver vs huge idle block
            '<rect x="326" y="124" width="240" height="26" rx="4" fill="#9b4019"/>'
            '<text x="446" y="141" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="10">Under 10% Busy Doing Math</text>'
            '<rect x="326" y="158" width="240" height="88" rx="4" fill="#f4ede1" stroke="#8f7d69" stroke-width="1.2" stroke-dasharray="5 3"/>'
            '<text x="446" y="196" text-anchor="middle" fill="#3a2e26" font-family="Fraunces,Georgia,serif" font-size="14">Over 90% Sitting Idle</text>'
            '<text x="446" y="218" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Waiting for weights to cross wires</text>'
        )
        return _svg_wrap("The Memory Wall in Live Replies", "Slide 01 · The Problem", body,
                         "Doubling raw math speed barely speeds up word-by-word replies when memory wires stay full.")

    if idx == 2:
        # Slide 02: Rare Giant Outlier Spikes + Growing Conversation Memory
        body = (
            # Left card: Outlier Spike crushing 4-bit buckets
            '<rect x="22" y="56" width="286" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="36" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">One Spike Crushes 16 Steps</text>'
            '<line x1="42" y1="234" x2="290" y2="234" stroke="#8f7d69" stroke-width="1.2"/>'
            # Small normal bars
            '<rect x="52" y="218" width="16" height="16" rx="2" fill="#8f7d69"/>'
            '<rect x="76" y="212" width="16" height="22" rx="2" fill="#8f7d69"/>'
            '<rect x="100" y="220" width="16" height="14" rx="2" fill="#8f7d69"/>'
            '<rect x="124" y="215" width="16" height="19" rx="2" fill="#8f7d69"/>'
            '<rect x="148" y="219" width="16" height="15" rx="2" fill="#8f7d69"/>'
            '<rect x="172" y="214" width="16" height="20" rx="2" fill="#8f7d69"/>'
            # Giant outlier spike
            '<rect x="224" y="96" width="22" height="138" rx="2" fill="#9b4019"/>'
            '<text x="235" y="90" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">100x Spike</text>'
            '<rect x="48" y="242" width="144" height="24" rx="4" fill="#ece4d5"/>'
            '<text x="120" y="258" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="9.8">Normal weights crushed flat</text>'
            # Right card: Growing Conversation Memory 2.5D towers
            '<rect x="322" y="56" width="276" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="336" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Long Chats Swell Memory</text>'
            + _iso_box(344, 198, 54, 46, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="371" y="262" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Short</text>'
            + _iso_box(426, 152, 54, 92, 12, "#e3b98f", "#c99b6d", "#8f7d69")
            + '<text x="453" y="262" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Medium</text>'
            + _iso_box(508, 102, 54, 142, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="535" y="262" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9" font-weight="500">Long Doc</text>'
            '<text x="535" y="168" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="9.5">Fills</text>'
            '<text x="535" y="182" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="9.5">Chip</text>'
        )
        return _svg_wrap("Spikes and Growing Chat Memory", "Slide 02 · Why It Is Hard", body,
                         "Naive four-bit rounding fails on giant outliers while long documents flood saved history.")

    if idx == 3:
        # Slide 03: Hardware-Aware Memory Tiling (FlashAttention)
        body = (
            # Top lane: Old Standard Attention
            '<rect x="22" y="54" width="576" height="96" rx="6" fill="#ece4d5" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="36" y="74" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Standard Attention · Slow Off-Chip Round Trips</text>'
            + _iso_box(38, 88, 134, 44, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="105" y="114" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Off-Chip Memory</text>'
            '<line x1="184" y1="102" x2="262" y2="102" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            '<line x1="262" y1="120" x2="184" y2="120" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            '<rect x="272" y="86" width="166" height="48" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.4" stroke-dasharray="4 3"/>'
            '<text x="355" y="107" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Giant Temp Score Grid</text>'
            '<text x="355" y="123" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Written &amp; re-read</text>'
            '<text x="518" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10" font-weight="500">Wire Bottleneck</text>'
            # Bottom lane: FlashAttention Tiled Scratchpad
            '<rect x="22" y="164" width="576" height="114" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.5"/>'
            '<text x="36" y="184" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">FlashAttention · Tiled Inside Fast On-Chip Scratchpad</text>'
            + _iso_box(38, 202, 118, 56, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="97" y="226" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Small Tiles</text>'
            '<text x="97" y="242" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Read once</text>'
            '<line x1="168" y1="230" x2="210" y2="230" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            + _iso_box(218, 196, 194, 66, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="315" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">On-Chip Scratchpad</text>'
            '<text x="315" y="242" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Update running totals locally</text>'
            '<line x1="426" y1="230" x2="466" y2="230" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            + _iso_box(474, 202, 104, 56, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="526" y="226" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Final Output</text>'
            '<text x="526" y="242" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Exact math</text>'
        )
        return _svg_wrap("Tiled On-Chip Scratchpad Attention", "Slide 03 · Approach 1", body,
                         "Keeping small working blocks inside fast on-chip memory eliminates slow off-chip round trips.")

    if idx == 4:
        # Slide 04: Outlier-Safe Four-Bit Number Shrinking (SmoothQuant & Activation-Aware)
        body = (
            # Left card: SmoothQuant Balance
            '<rect x="22" y="56" width="276" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="36" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Smooth Balance Before Rounding</text>'
            '<text x="36" y="102" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Spiky Input / s   x   Weights * s</text>'
            # Before bars
            '<rect x="38" y="118" width="108" height="72" rx="4" fill="#ece4d5"/>'
            '<text x="92" y="135" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Before Balance</text>'
            '<rect x="52" y="170" width="14" height="12" fill="#8f7d69"/>'
            '<rect x="74" y="142" width="14" height="40" fill="#9b4019"/>'
            '<rect x="96" y="172" width="14" height="10" fill="#8f7d69"/>'
            '<rect x="118" y="168" width="14" height="14" fill="#8f7d69"/>'
            '<line x1="150" y1="154" x2="174" y2="154" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # After bars
            '<rect x="178" y="118" width="106" height="72" rx="4" fill="#f4ede1" stroke="#3a2e26" stroke-width="1"/>'
            '<text x="231" y="135" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="9.5" font-weight="500">After Balance</text>'
            '<rect x="192" y="160" width="14" height="22" fill="#3a2e26"/>'
            '<rect x="214" y="154" width="14" height="28" fill="#3a2e26"/>'
            '<rect x="236" y="162" width="14" height="20" fill="#3a2e26"/>'
            '<rect x="258" y="158" width="14" height="24" fill="#3a2e26"/>'
            '<rect x="38" y="206" width="246" height="54" rx="4" fill="#ece4d5"/>'
            '<text x="161" y="228" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Exact Same Math Product</text>'
            '<text x="161" y="246" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Both sides round cleanly to 4 or 8 bits</text>'
            # Right: 2.5D Activation-Aware 1% Protection
            '<text x="322" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Guard 1% · Shrink 99% Fourfold</text>'
            + _iso_box(326, 98, 252, 46, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="452" y="119" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Top 1% Sensitive Channels</text>'
            '<text x="452" y="135" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Protected with gentle scaling</text>'
            + _iso_box(326, 162, 252, 54, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="452" y="186" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">99% Small-Group 4-Bit Weights</text>'
            '<text x="452" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Local group scales wall off spikes</text>'
            '<rect x="326" y="232" width="260" height="40" rx="5" fill="#ece4d5" stroke="#9b4019" stroke-width="1.2"/>'
            '<text x="456" y="256" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">Result: Up to 4x Less Memory Traffic</text>'
        )
        return _svg_wrap("Outlier-Safe Four-Bit Shrinking", "Slide 04 · Approach 2", body,
                         "Protecting the critical one percent of spike channels lets ninety-nine percent shrink fourfold.")

    if idx == 5:
        # Slide 05: Sparse Specialist Routing + Draft-Then-Verify Decoding
        body = (
            # Top half: Sparse Specialist Routing (2 of 6 active)
            '<rect x="22" y="54" width="576" height="104" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="36" y="74" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12">1. Sparse Specialist Routing · Wake Only 2 of 6 Blocks</text>'
            + _iso_box(36, 94, 72, 46, 8, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="72" y="121" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Idle 1</text>'
            + _iso_box(126, 94, 72, 46, 8, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="162" y="121" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.2" font-weight="500">Active 2</text>'
            + _iso_box(216, 94, 72, 46, 8, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="252" y="121" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Idle 3</text>'
            + _iso_box(306, 94, 72, 46, 8, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="342" y="121" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Idle 4</text>'
            + _iso_box(396, 94, 72, 46, 8, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="432" y="121" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.2" font-weight="500">Active 5</text>'
            + _iso_box(486, 94, 72, 46, 8, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="522" y="121" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Idle 6</text>'
            # Bottom half: Draft-Then-Verify (Tiny drafts 5 -> Big checks 5 in 1 read)
            '<rect x="22" y="168" width="576" height="112" rx="6" fill="#ece4d5" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="36" y="188" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12">2. Draft-Then-Verify · Check 5 Guessed Words in 1 Memory Read</text>'
            + _iso_box(36, 206, 114, 54, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="93" y="229" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Tiny Draft</text>'
            '<text x="93" y="245" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Guesses 5 words</text>'
            '<line x1="160" y1="233" x2="196" y2="233" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            # 5 word pills
            '<rect x="204" y="216" width="32" height="34" rx="4" fill="#fbf8f2" stroke="#3a2e26"/>'
            '<text x="220" y="237" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">W1</text>'
            '<rect x="240" y="216" width="32" height="34" rx="4" fill="#fbf8f2" stroke="#3a2e26"/>'
            '<text x="256" y="237" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">W2</text>'
            '<rect x="276" y="216" width="32" height="34" rx="4" fill="#fbf8f2" stroke="#3a2e26"/>'
            '<text x="292" y="237" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">W3</text>'
            '<rect x="312" y="216" width="32" height="34" rx="4" fill="#fbf8f2" stroke="#3a2e26"/>'
            '<text x="328" y="237" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">W4</text>'
            '<rect x="348" y="216" width="32" height="34" rx="4" fill="#e3b98f" stroke="#9b4019"/>'
            '<text x="364" y="237" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">W5</text>'
            '<line x1="386" y1="233" x2="416" y2="233" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            + _iso_box(424, 204, 152, 58, 10, "#e3b98f", "#3a2e26", "#211a16")
            + '<text x="500" y="228" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Big Model Check</text>'
            '<text x="500" y="246" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">1 read · Exact match</text>'
        )
        return _svg_wrap("Sparse Routing and Fast Drafting", "Slide 05 · Approach 3", body,
                         "Reading fewer specialist weights and checking five drafted words in one pass multiplies speed.")

    if idx == 6:
        # Slide 06: Three Production Failure Walls
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Production Ceilings That Still Break Compact Models</text>'
            + _iso_box(26, 94, 168, 168, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="110" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Wall 1 · Memory</text>'
            '<text x="110" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Long-Doc Bloat</text>'
            '<text x="110" y="172" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Saved word history</text>'
            '<text x="110" y="190" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">grows larger than</text>'
            '<text x="110" y="208" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">the whole model</text>'
            '<text x="110" y="240" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Pin anchor words</text>'
            + _iso_box(224, 94, 168, 168, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="308" y="120" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Wall 2 · Precision</text>'
            '<text x="308" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Sub-4-Bit Cliffs</text>'
            '<text x="308" y="172" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">2-bit and 3-bit grids</text>'
            '<text x="308" y="190" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">trigger sudden errors</text>'
            '<text x="308" y="208" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">in hard math &amp; code</text>'
            '<text x="308" y="240" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Hold 4-bit floor</text>'
            + _iso_box(422, 94, 168, 168, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="506" y="120" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Wall 3 · Traffic</text>'
            '<text x="506" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Hot Specialists</text>'
            '<text x="506" y="172" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Most words crowd</text>'
            '<text x="506" y="190" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">two popular blocks</text>'
            '<text x="506" y="208" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">while others sit idle</text>'
            '<text x="506" y="240" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Balance routing</text>'
        )
        return _svg_wrap("Where Compact Models Still Break", "Slide 06 · Failure Walls", body,
                         "Short demos hide long-document bloat, sub-four-bit cliffs, and uneven specialist traffic.")

    if idx == 7:
        # Slide 07: Custom Silicon Challengers vs Open Serving Engines
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Hardware Challengers vs. Open Serving Engines</text>'
            # Left column: Custom Silicon
            '<rect x="24" y="80" width="280" height="196" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="102" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Physical Silicon Redesign</text>'
            + _iso_box(40, 114, 236, 40, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="158" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Groq · Cerebras · SambaNova</text>'
            '<text x="158" y="147" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Huge on-chip memory &amp; dataflow</text>'
            + _iso_box(40, 166, 236, 40, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="158" y="184" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Etched · MatX</text>'
            '<text x="158" y="199" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Dedicated transformer silicon</text>'
            + _iso_box(40, 218, 236, 40, 10, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="158" y="236" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">d-Matrix</text>'
            '<text x="158" y="251" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Math units built inside memory</text>'
            # Right column: Compilers & Serving Software
            '<rect x="318" y="80" width="278" height="196" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="334" y="102" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Compilers &amp; Serving Engines</text>'
            + _iso_box(334, 118, 236, 62, 10, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="452" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Modular</text>'
            '<text x="452" y="160" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.8">Unified compiler across chips</text>'
            + _iso_box(334, 196, 236, 62, 10, "#e3b98f", "#ece4d5", "#dccfba")
            + '<text x="452" y="220" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">vLLM &amp; SGLang</text>'
            '<text x="452" y="238" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Paged history &amp; fast drafting</text>'
        )
        return _svg_wrap("Custom Silicon and Open Engines", "Slide 07 · Landscape", body,
                         "Chip startups shorten physical wires while open engines eliminate software memory waste.")

    if idx == 8:
        # Slide 08: Crowded Generic Hosting vs Open Market Gaps
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Where Capital Crowds vs. Open High-Margin Gaps</text>'
            # Left box: Crowded Zone
            '<rect x="24" y="82" width="268" height="194" rx="6" fill="#ece4d5" stroke="#8f7d69" stroke-width="1.2" stroke-dasharray="5 3"/>'
            '<text x="40" y="106" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Crowded · Shrinking Margins</text>'
            + _iso_box(42, 124, 218, 54, 10, "#fbf8f2", "#dccfba", "#c8b8a2")
            + '<text x="151" y="147" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Generic Model Hosting</text>'
            '<text x="151" y="164" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Same open weights, price war</text>'
            + _iso_box(42, 196, 218, 54, 10, "#fbf8f2", "#dccfba", "#c8b8a2")
            + '<text x="151" y="219" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Interchangeable Endpoints</text>'
            '<text x="151" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Buyers swap providers in minutes</text>'
            # Right box: Open Gap
            '<rect x="312" y="82" width="284" height="194" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.6"/>'
            '<text x="328" y="106" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Open Gap · Lasting Value</text>'
            + _iso_box(330, 124, 234, 54, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="447" y="147" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Verified Low-Bit Auditors</text>'
            '<text x="447" y="164" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Prove edge cases survive 4-bit</text>'
            + _iso_box(330, 196, 234, 54, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="447" y="219" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Hardware-Tailored Compilers</text>'
            '<text x="447" y="236" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Port 4-bit &amp; sparse across chips</text>'
        )
        return _svg_wrap("Crowded Hosting vs. Open Gaps", "Slide 08 · Market Gaps", body,
                         "Skip interchangeable hosting price wars; build verified low-bit checks and cross-chip compilers.")

    if idx == 9:
        # Slide 09: Patent & Defensibility Seams (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Prior Art vs. Hardware-Coupled Runtime Seams</text>'
            # Left: Public Prior Art
            '<rect x="24" y="82" width="184" height="192" rx="6" fill="#ece4d5" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="116" y="104" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Public Prior Art</text>'
            '<rect x="38" y="118" width="156" height="32" rx="4" fill="#fbf8f2" stroke="#dccfba"/>'
            '<text x="116" y="138" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Standard 4-Bit Math</text>'
            '<rect x="38" y="160" width="156" height="32" rx="4" fill="#fbf8f2" stroke="#dccfba"/>'
            '<text x="116" y="180" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Basic Tiled Attention</text>'
            '<rect x="38" y="202" width="156" height="32" rx="4" fill="#fbf8f2" stroke="#dccfba"/>'
            '<text x="116" y="222" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Generic Drafting Loop</text>'
            '<text x="116" y="258" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Open · Not claimable</text>'
            # Right: Defensible Seams
            '<rect x="228" y="82" width="368" height="192" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.5"/>'
            '<text x="244" y="104" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Defensible Cross-Layer Seams</text>'
            + _iso_box(244, 118, 148, 92, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="318" y="148" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Hardware Trigger</text>'
            '<text x="318" y="168" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Live Memory</text>'
            '<text x="318" y="184" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Pressure Gauge</text>'
            '<line x1="404" y1="164" x2="430" y2="142" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            '<line x1="404" y1="164" x2="430" y2="188" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            + _iso_box(436, 118, 140, 42, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="506" y="143" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Pressure Router</text>'
            + _iso_box(436, 170, 140, 42, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="506" y="195" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">4-to-8-Bit Switch</text>'
            '<rect x="244" y="230" width="336" height="30" rx="4" fill="#ece4d5" stroke="#9b4019" stroke-dasharray="4 3"/>'
            '<text x="412" y="249" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Status: Waiting on Patent Counsel</text>'
        )
        return _svg_wrap("Patent Boundaries at Runtime Seams", "Slide 09 · Patent Seams", body,
                         "Public compression math is open; concrete hardware-coupled routing and precision switches remain.")

    if idx == 10:
        # Slide 10: What We Built and Verified (Strictly Honest)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Open Courses, Live Simulator, and Verified Fingerprints</text>'
            + _iso_box(28, 86, 266, 68, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="161" y="112" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Course 06 · 13 Plain Chapters</text>'
            '<text x="161" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Efficient AI Computing</text>'
            + _iso_box(316, 86, 266, 68, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="449" y="112" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Course 02 · 10 Plain Chapters</text>'
            '<text x="449" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Systems for AI</text>'
            + _iso_box(28, 172, 266, 68, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="161" y="198" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Interactive Browser Tool</text>'
            '<text x="161" y="218" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Memory-Wall &amp; 4-Bit Lab</text>'
            + _iso_box(316, 172, 266, 68, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="449" y="198" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Verification Trail</text>'
            '<text x="449" y="218" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Mastery Checks &amp; Hashes</text>'
            '<rect x="28" y="252" width="562" height="28" rx="4" fill="#fbf8f2" stroke="#dccfba"/>'
            '<text x="309" y="270" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Strictly grounded · Zero synthetic vanity scores claimed anywhere</text>'
        )
        return _svg_wrap("What We Built and Verified", "Slide 10 · Verified Build", body,
                         "Two open plain-English courses, an interactive simulator, mastery checks, and exact file hashes.")

    if idx == 11:
        # Slide 11: 2027-2031 Outlook (Native 4-Bit Training -> Private On-Device Reasoning)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three-to-Five Year Shift to Native 4-Bit Private Devices</text>'
            # Step 1
            + _iso_box(28, 168, 164, 98, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="110" y="192" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">2026 · Today</text>'
            '<text x="110" y="214" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Post-Train Squeeze</text>'
            '<text x="110" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Train wide, shrink later</text>'
            '<text x="110" y="252" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="9.5">Fragile below 4 bits</text>'
            '<line x1="204" y1="206" x2="222" y2="184" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            # Step 2
            + _iso_box(224, 128, 164, 138, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="306" y="152" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">2027–2029</text>'
            '<text x="306" y="176" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Native 4-Bit Train</text>'
            '<text x="306" y="202" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Learn inside 4-bit</text>'
            '<text x="306" y="218" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">grids from day one</text>'
            '<text x="306" y="246" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">No squeeze shock</text>'
            '<line x1="400" y1="168" x2="418" y2="146" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Step 3
            + _iso_box(420, 88, 166, 178, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="503" y="114" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">2029–2031</text>'
            '<text x="503" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Private Devices</text>'
            '<text x="503" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Laptops &amp; phones</text>'
            '<text x="503" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Zero per-word fee</text>'
            '<text x="503" y="206" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Private local data</text>'
            '<text x="503" y="242" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Cloud only for bursts</text>'
        )
        return _svg_wrap("2027–2031 Native Low-Bit Outlook", "Slide 11 · 5-Year Outlook", body,
                         "Training natively in four-bit formats moves private reasoning onto everyday local devices.")

    # Slide 12: One-Afternoon Serving Bill Disproof Test
    body = (
        '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">One-Afternoon Serving Bill Audit: Three Concrete Gates</text>'
        + _iso_box(28, 96, 166, 132, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="111" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 1 · Divide</text>'
        '<text x="111" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Wire Ceiling</text>'
        '<text x="111" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Divide memory speed</text>'
        '<text x="111" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">by active weight bytes</text>'
        '<text x="111" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Max words / sec</text>'
        '<line x1="204" y1="162" x2="222" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(226, 96, 166, 132, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="309" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 2 · Gauge</text>'
        '<text x="309" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Idle Check</text>'
        '<text x="309" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Inspect live chip</text>'
        '<text x="309" y="186" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">math usage gauge</text>'
        '<text x="309" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Under 15% = Wall</text>'
        '<line x1="402" y1="162" x2="420" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(424, 96, 166, 132, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="122" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 3 · Verify</text>'
        '<text x="507" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">20 Hard Tests</text>'
        '<text x="507" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Run tiled 4-bit plus</text>'
        '<text x="507" y="186" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">drafting on private</text>'
        '<text x="507" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Hold exact accuracy</text>'
        '<rect x="28" y="244" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Stop buying idle math circuits; measure wire speed first and prove every four-bit speedup live.</text>'
    )
    return _svg_wrap("One-Afternoon Serving Bill Audit", "Slide 12 · Disproof Test", body,
                     "Divide memory wire speed by active bytes, check idle gauges, and audit twenty private tasks.")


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 2C</span>
        <span class="s-tag">Hardware-Aware Compact Models</span>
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
  <title>Trend 2C · Hardware-Aware Compact Models · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 2C Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-2c-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-2c-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 2C · Hardware-Aware Compact Models · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 2C Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-2c-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 2C</div>
    <h1>Hardware-Aware Compact Models and Memory-First Design</h1>
    <p>How on-chip scratchpad tiling, outlier-safe four-bit shrinking, sparse specialist routing, and draft-then-verify decoding break the memory wall—and where long documents and sub-four-bit cliffs still bite.</p>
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
