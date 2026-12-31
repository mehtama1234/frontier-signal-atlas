#!/usr/bin/env python3
"""Build Trend 4A Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-4a-protein-and-molecule-binding-checks.md

Writes:
  site/trends/trend-4a-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-4a-brief.html  (Executive dossier brief with all 12 figures)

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
SRC_MD = ROOT / "content" / "trends" / "trend-4a-protein-and-molecule-binding-checks.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-4a-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-4a-brief.html"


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
    doc_title = "Trend 4A · Protein and Molecule Design With Real Binding Checks"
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
        # Slide 01: Dry Screen Picture vs Real Warm Water Pocket
        body = (
            # Left card: Dry Computer Drawing
            '<rect x="24" y="56" width="268" height="222" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="158" y="78" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Dry Screen Prediction</text>'
            '<text x="158" y="96" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Empty vacuum · Frozen walls</text>'
            # Rigid pocket U-shape
            + _iso_box(68, 122, 42, 92, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + _iso_box(110, 178, 96, 36, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + _iso_box(206, 122, 42, 92, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            # Snug molecule block inside
            + _iso_box(122, 132, 72, 38, 10, "#e3b98f", "#3a2e26", "#211a16")
            + '<text x="158" y="155" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Drug Fit</text>'
            '<text x="158" y="246" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5">Looks tidy and locked on screen</text>'
            '<text x="158" y="264" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9.2">Zero water · Zero thermal motion</text>'
            # Middle arrow
            '<line x1="298" y1="168" x2="322" y2="168" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            # Right card: Real Water & Blood Reality
            '<rect x="328" y="56" width="268" height="222" rx="6" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.4"/>'
            '<text x="462" y="78" text-anchor="middle" fill="#9b4019" font-family="Fraunces,Georgia,serif" font-size="13">Real Water &amp; Blood Test</text>'
            '<text x="462" y="96" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Trapped waters · Breathing walls</text>'
            # Shifted flexible pocket walls
            + _iso_box(366, 132, 38, 84, 14, "#ece4d5", "#dccfba", "#c8b8a2")
            + _iso_box(404, 182, 114, 34, 14, "#ece4d5", "#dccfba", "#c8b8a2")
            + _iso_box(518, 126, 38, 90, 14, "#ece4d5", "#dccfba", "#c8b8a2")
            # Water beads inside pocket
            + '<circle cx="426" cy="168" r="9" fill="#e3b98f" stroke="#9b4019" stroke-width="1.4"/>'
            '<circle cx="454" cy="164" r="9" fill="#e3b98f" stroke="#9b4019" stroke-width="1.4"/>'
            '<circle cx="486" cy="169" r="9" fill="#e3b98f" stroke="#9b4019" stroke-width="1.4"/>'
            '<text x="456" y="198" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="8.8">Trapped pocket water</text>'
            # Drug pushed upward and drifting out
            + _iso_box(426, 112, 72, 32, 10, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="462" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Washes Out</text>'
            '<line x1="462" y1="108" x2="462" y2="100" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            '<text x="462" y="246" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Water cost &amp; flex break binding</text>'
            '<text x="462" y="264" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Pretty sketch becomes a lab dud</text>'
        )
        return _svg_wrap("Dry Screen Picture vs. Real Water", "Slide 01 · The Problem", body,
                         "A dry computer drawing hides trapped water, warm pocket flexing, and atom clashes.")

    if idx == 2:
        # Slide 02: Four Physical Failure Modes (2x2 Architectural Grid)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Physical Forces That Break Dry Docking</text>'
            # Top-Left: Trapped Water
            + _iso_box(28, 84, 266, 84, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="44" y="106" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Force 01 · Pocket Water</text>'
            '<text x="44" y="126" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Trapped Water Bridges</text>'
            '<text x="44" y="144" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Water molecules link drug to protein</text>'
            '<text x="44" y="159" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">or block entry if energy cost is high.</text>'
            # Top-Right: Breathing Proteins
            + _iso_box(318, 84, 266, 84, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="334" y="106" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Force 02 · Warm Motion</text>'
            '<text x="334" y="126" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Breathing Protein Walls</text>'
            '<text x="334" y="144" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Pockets flex nonstop at body heat;</text>'
            '<text x="334" y="159" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">frozen crystal poses miss shifts.</text>'
            # Bottom-Left: PoseBusters Clashes
            + _iso_box(28, 188, 266, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="44" y="210" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Force 03 · PoseBusters (2024)</text>'
            '<text x="44" y="230" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Colliding Atoms &amp; Angles</text>'
            '<text x="44" y="248" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Early AI docking overlapped atoms</text>'
            '<text x="44" y="263" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">and warped rings under neat visuals.</text>'
            # Bottom-Right: Unmakeable Chemistry
            + _iso_box(318, 188, 266, 86, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="334" y="210" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Force 04 · Lab Reality</text>'
            '<text x="334" y="230" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Unmakeable Structures</text>'
            '<text x="334" y="248" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Exotic ring systems look clever yet</text>'
            '<text x="334" y="263" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">fail real bench synthesis steps.</text>'
        )
        return _svg_wrap("Four Realities That Break Dry Shapes", "Slide 02 · Why It Is Hard", body,
                         "Real binding requires valid geometry, realistic water energy, flexible walls, and makeable bonds.")

    if idx == 3:
        # Slide 03: Joint Co-Folding & Generative Binder Design
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two Fast Structural Generation Engines</text>'
            # Top track: Joint Co-Folding
            + _iso_box(28, 86, 132, 68, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="94" y="112" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Target Sequence</text>'
            '<text x="94" y="130" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">+ Small Drug</text>'
            '<line x1="170" y1="120" x2="206" y2="120" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(214, 82, 186, 76, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="307" y="108" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Joint Co-Folding</text>'
            '<text x="307" y="128" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">AlphaFold 3 · Boltz-1 &amp; 2</text>'
            '<text x="307" y="144" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Chai Discovery</text>'
            '<line x1="412" y1="120" x2="444" y2="120" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'
            + _iso_box(452, 86, 142, 68, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="523" y="114" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Joint Pose +</text>'
            '<text x="523" y="132" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.5">Rough Affinity</text>'
            # Bottom track: Baker Lab Diffusion Binder Design
            + _iso_box(28, 188, 132, 68, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="94" y="214" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Target Patch</text>'
            '<text x="94" y="232" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Chosen Site</text>'
            '<line x1="170" y1="222" x2="206" y2="222" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'
            + _iso_box(214, 184, 186, 76, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="210" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Diffusion Design</text>'
            '<text x="307" y="230" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Baker Lab Shape +</text>'
            '<text x="307" y="246" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Sequence Design</text>'
            '<line x1="412" y1="222" x2="444" y2="222" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'
            + _iso_box(452, 188, 142, 68, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="523" y="216" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Custom Protein</text>'
            '<text x="523" y="234" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.5">Binder Drafts</text>'
        )
        return _svg_wrap("Joint Co-Folding & Binder Design", "Slide 03 · Approach 1", body,
                         "Joint co-folding and diffusion design generate starting drafts in minutes, not months.")

    if idx == 4:
        # Slide 04: Two-Stage Physics & Geometry Funnel
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two-Stage Physical Verification Funnel</text>'
            # Stage 1: Co-folding pool
            + _iso_box(24, 98, 120, 126, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="84" y="128" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">1,000 Drafts</text>'
            '<text x="84" y="150" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Fast co-folding</text>'
            '<text x="84" y="166" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">pose proposals</text>'
            '<text x="84" y="202" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Seconds each</text>'
            '<line x1="154" y1="162" x2="176" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            # Stage 2: PoseBusters Geometry Gate
            + _iso_box(184, 98, 148, 126, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="258" y="124" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Stage 1 · Geometry</text>'
            '<text x="258" y="146" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">PoseBusters Gate</text>'
            '<text x="258" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Bond lengths &amp; angles</text>'
            '<text x="258" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Ring flatness &amp; clashes</text>'
            '<text x="258" y="208" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Rejects broken shapes</text>'
            '<line x1="344" y1="162" x2="366" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            # Stage 3: Water-Aware Binding Energy Physics
            + _iso_box(374, 98, 148, 126, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="448" y="124" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Stage 2 · Energy</text>'
            '<text x="448" y="146" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Water Physics</text>'
            '<text x="448" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Explicit pocket water</text>'
            '<text x="448" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Bound vs. free energy</text>'
            '<text x="448" y="208" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Ranks tight binders</text>'
            '<line x1="534" y1="162" x2="554" y2="162" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'
            # Output pill
            '<rect x="558" y="114" width="44" height="96" rx="6" fill="#ece4d5" stroke="#9b4019" stroke-width="1.4"/>'
            '<text x="580" y="156" text-anchor="middle" fill="#9b4019" font-family="Fraunces,Georgia,serif" font-size="13">Top</text>'
            '<text x="580" y="176" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="11" font-weight="500">10</text>'
            # Bottom bar
            '<rect x="24" y="244" width="578" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="313" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Cheap geometry checks strip out impossible poses before expensive water physics runs.</text>'
        )
        return _svg_wrap("Geometry Audits & Water Physics", "Slide 04 · Approach 2", body,
                         "Pairing fast PoseBusters geometry rules with water-aware energy physics removes screen illusions.")

    if idx == 5:
        # Slide 05: Synthesis-Route & Human Off-Target Safety Screening
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two Practical Gates Before Any Chemist Orders Reagents</text>'
            # Left box: Synthesis-Route Planner
            '<rect x="24" y="82" width="276" height="192" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="106" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Gate A · Buildability</text>'
            '<text x="40" y="126" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Synthesis-Route Checker</text>'
            # Tree showing backward steps
            + _iso_box(42, 144, 108, 34, 8, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="96" y="165" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10">Target Molecule</text>'
            '<line x1="156" y1="161" x2="184" y2="146" stroke="#3a2e26" stroke-width="1.6"/>'
            '<line x1="156" y1="161" x2="184" y2="176" stroke="#3a2e26" stroke-width="1.6"/>'
            '<rect x="186" y="134" width="98" height="24" rx="4" fill="#ece4d5" stroke="#8f7d69"/>'
            '<text x="235" y="150" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="9.5">Stock Block 1</text>'
            '<rect x="186" y="166" width="98" height="24" rx="4" fill="#ece4d5" stroke="#8f7d69"/>'
            '<text x="235" y="182" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="9.5">Stock Block 2</text>'
            '<text x="40" y="218" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.2">Pass: Reliable recipe in 4 to 6 steps</text>'
            '<text x="40" y="236" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.2">Reject: 15-step fragile exotic rings</text>'
            '<text x="40" y="258" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Saves months of dead-end bench work</text>'
            # Right box: Human Body Safety & Absorption
            '<rect x="318" y="82" width="280" height="192" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="334" y="106" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">Gate B · Whole-Body Safety</text>'
            '<text x="334" y="126" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Absorption &amp; Off-Target Screen</text>'
            + _iso_box(336, 144, 232, 30, 8, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="452" y="163" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10">Gut Dissolving &amp; Blood Uptake</text>'
            + _iso_box(336, 184, 232, 30, 8, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="452" y="203" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10">Liver Stability (Not Cleared Instantly)</text>'
            + _iso_box(336, 224, 232, 30, 8, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="452" y="243" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10">Heart &amp; Brain Off-Target Safety</text>'
        )
        return _svg_wrap("Synthesis & Off-Target Safety Gates", "Slide 05 · Approach 3", body,
                         "A tight binder fails as medicine if chemists cannot synthesize it or if it hits vital organs.")

    if idx == 6:
        # Slide 06: Three Accuracy Cliffs (Where Research Still Breaks)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Where Current Models Still Drop Sharply</text>'
            '<rect x="24" y="80" width="572" height="196" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            # Four horizontal reliability bars stepping down
            '<text x="40" y="108" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Known Public Crystal Pockets</text>'
            '<rect x="248" y="95" width="320" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="248" y="95" width="278" height="18" rx="3" fill="#3a2e26"/>'
            '<text x="518" y="108" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">High (Familiar)</text>'

            '<text x="40" y="148" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Brand-New Unseen Pockets</text>'
            '<rect x="248" y="135" width="320" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="248" y="135" width="156" height="18" rx="3" fill="#8f7d69"/>'
            '<text x="412" y="148" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Sharp Accuracy Drop</text>'

            '<text x="40" y="188" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Flexible / Hidden Pockets</text>'
            '<rect x="248" y="175" width="320" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="248" y="175" width="108" height="18" rx="3" fill="#9b4019"/>'
            '<text x="364" y="188" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Static Poses Miss Opening</text>'

            '<text x="40" y="228" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Whole-Body Human Safety</text>'
            '<rect x="248" y="215" width="320" height="18" rx="3" fill="#ece4d5"/>'
            '<rect x="248" y="215" width="62" height="18" rx="3" fill="#9b4019"/>'
            '<text x="318" y="228" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Widest Clinical Cliff</text>'

            '<text x="40" y="262" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">Illustrative reliability drop from familiar public archives to living human patients.</text>'
        )
        return _svg_wrap("Three Stubborn Reliability Cliffs", "Slide 06 · Current Limits", body,
                         "Public crystal accuracy masks sharp drops on unseen pockets, flexible loops, and human toxicity.")

    if idx == 7:
        # Slide 07: Startup Landscape (Three Architectural Clusters)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Startup Landscape Across Folding, Assays, and Biodiversity</text>'
            # Cluster 1: Biomolecular Folding & Binders
            + _iso_box(26, 86, 184, 180, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="118" y="110" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">$5.64 Billion Cluster</text>'
            '<text x="118" y="132" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Folding &amp; Binders</text>'
            '<text x="118" y="158" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.2">Isomorphic Labs ($5.0B)</text>'
            '<text x="118" y="176" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.2">Chai Discovery ($400M)</text>'
            '<text x="118" y="194" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.2">Boltz ($110M)</text>'
            '<text x="118" y="218" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.8">+ Generate Biomedicines</text>'
            '<text x="118" y="234" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.8">+ Xaira Therapeutics</text>'
            # Cluster 2: Small Molecules & Enzymes
            + _iso_box(232, 108, 172, 158, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="318" y="132" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">$0.50 Billion Cluster</text>'
            '<text x="318" y="154" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Private Assays</text>'
            '<text x="318" y="180" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10.2">Enveda ($311M)</text>'
            '<text x="318" y="198" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">1B+ natural spectra</text>'
            '<text x="318" y="220" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.8">Custom mass-reading</text>'
            '<text x="318" y="236" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.8">&amp; enzyme pipelines</text>'
            # Cluster 3: Biodiversity Data
            + _iso_box(426, 128, 166, 138, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="509" y="152" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Biodiversity Data</text>'
            '<text x="509" y="174" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Basecamp</text>'
            '<text x="509" y="198" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.2">Basecamp ($140M)</text>'
            '<text x="509" y="216" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Global natural proteins</text>'
            '<text x="509" y="234" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">with legal tracking</text>'
        )
        return _svg_wrap("Biomolecular Startup Clusters", "Slide 07 · Industry Map", body,
                         "Funding splits between $5.64B folding giants and focused private-instrument data builders.")

    if idx == 8:
        # Slide 08: Crowded Capital vs Open Market Gaps
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Where Capital Crowds vs. Wide-Open Checking Gaps</text>'
            '<rect x="24" y="80" width="572" height="196" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            # Bar 1: Folding Models ($5.64B)
            '<text x="40" y="108" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Protein &amp; Antibody Folding</text>'
            '<rect x="40" y="116" width="460" height="22" rx="3" fill="#3a2e26"/>'
            '<text x="490" y="131" text-anchor="end" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="10.5">$5.64B · Crowded</text>'
            # Bar 2: Small Molecules & Enzymes ($0.50B)
            '<text x="40" y="160" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Nature-Derived &amp; Enzymes</text>'
            '<rect x="40" y="168" width="66" height="20" rx="3" fill="#8f7d69"/>'
            '<text x="116" y="182" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">$0.50B · Focused Assays</text>'
            # Bar 3: Robotic Wet Labs ($0.45B)
            '<text x="40" y="206" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Robotic Wet Labs &amp; Binding Proof</text>'
            '<rect x="40" y="214" width="58" height="20" rx="3" fill="#9b4019"/>'
            '<text x="108" y="228" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10" font-weight="500">$0.45B · Wide-Open Bottleneck</text>'
            # Bar 4: Virtual Cells ($0.25B)
            '<text x="40" y="250" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Virtual Cells &amp; Safety Checkers</text>'
            '<rect x="40" y="258" width="34" height="12" rx="3" fill="#e3b98f" stroke="#9b4019"/>'
            '<text x="84" y="268" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">$0.25B · Water &amp; Synthesis Checkers Open</text>'
            # Right callout box
            '<rect x="348" y="158" width="232" height="104" rx="5" fill="#ece4d5" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="464" y="180" text-anchor="middle" fill="#9b4019" font-family="Fraunces,Georgia,serif" font-size="12">Open Opportunity</text>'
            '<text x="464" y="202" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10">Water-aware binding checkers,</text>'
            '<text x="464" y="218" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10">synthesis verifiers, &amp; fast wet labs</text>'
            '<text x="464" y="236" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">serve every folding giant</text>'
        )
        return _svg_wrap("Crowded Folding vs. Open Checkers", "Slide 08 · Market Gaps", body,
                         "Open weights commoditize dry folding while water-aware checkers and robotic labs stay open.")

    if idx == 9:
        # Slide 09: Patent Seams Waiting on Patent Counsel
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Defensible Engineering Seams (Waiting on Patent Counsel)</text>'
            # Bottom base layer: Public Prior Art
            + _iso_box(28, 214, 548, 52, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Public Prior Art (Do Not Claim Broadly)</text>'
            '<text x="302" y="254" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Generic neural co-folding · Standard binding energy equations · Public crystal training</text>'
            # Three raised seam blocks above
            + _iso_box(28, 92, 170, 96, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="113" y="116" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Seam 01 · Physics Gate</text>'
            '<text x="113" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Geometry + Water</text>'
            '<text x="113" y="158" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Repeatable pass/reject</text>'
            '<text x="113" y="174" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">before synthesis spend</text>'

            + _iso_box(218, 92, 170, 96, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="303" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Seam 02 · Buildability</text>'
            '<text x="303" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Synthesis Router</text>'
            '<text x="303" y="158" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Stock-block recipe check</text>'
            '<text x="303" y="174" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">tied to pose generator</text>'

            + _iso_box(408, 92, 168, 96, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="492" y="116" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Seam 03 · Active Loop</text>'
            '<text x="492" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Wet-Lab Router</text>'
            '<text x="492" y="158" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Splits top picks &amp;</text>'
            '<text x="492" y="174" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">uncertainty probes</text>'
        )
        return _svg_wrap("Cross-Layer Verification Seams", "Slide 09 · Patent Bounds", body,
                         "All boundaries remain Waiting on Patent Counsel; avoid broad claims on public folding math.")

    if idx == 10:
        # Slide 10: What We Built & Verified (Strictly Honest)
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Verified Open Artifacts We Built (Zero Invented Scores)</text>'
            + _iso_box(28, 86, 266, 72, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="44" y="108" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Course 08 · Biology Guide</text>'
            '<text x="44" y="128" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">AI for Biology &amp; Drug Discovery</text>'
            '<text x="44" y="146" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Pocket water, moving shapes, &amp; wet-lab calibration</text>'

            + _iso_box(316, 86, 266, 72, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="332" y="108" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Course 10 · Market Map</text>'
            '<text x="332" y="128" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">40 Scientific AI Startups ($23.14B)</text>'
            '<text x="332" y="146" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.8">Maps $5.64B folding cluster vs. $0.45B wet labs</text>'

            + _iso_box(28, 174, 266, 72, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="44" y="196" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Interactive Browser Tool</text>'
            '<text x="44" y="216" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Binding &amp; Validation Simulator</text>'
            '<text x="44" y="234" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.8">Explore dry score failure vs. water-checked filtering</text>'

            + _iso_box(316, 174, 266, 72, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="332" y="196" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Verification &amp; Checks</text>'
            '<text x="332" y="216" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Mastery Checks &amp; File Hashes</text>'
            '<text x="332" y="234" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Plain-English quizzes &amp; exact cryptographic hashes</text>'

            '<rect x="28" y="256" width="562" height="24" rx="4" fill="#fbf8f2" stroke="#dccfba"/>'
            '<text x="309" y="272" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.2">Strictly honest scope: zero synthetic vanity scores or unverified hit claims.</text>'
        )
        return _svg_wrap("Verified Open Guides & Simulator", "Slide 10 · What We Built", body,
                         "Every claim links to open plain-English guides, interactive checks, and exact file hashes.")

    if idx == 11:
        # Slide 11: 2027-2031 Closed-Loop Translation Timeline
        body = (
            '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">2027–2031 Bridge From Test-Tube Binder to Safe Medicine</text>'
            # Stage 1
            + _iso_box(26, 94, 164, 160, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="108" y="118" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9.2">2024–2026 · Today</text>'
            '<text x="108" y="140" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Fast Co-Folding</text>'
            '<text x="108" y="166" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Minutes per shape</text>'
            '<text x="108" y="184" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">8-week manual labs</text>'
            '<text x="108" y="202" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Late toxicity surprises</text>'
            '<text x="108" y="236" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Starting line</text>'

            '<line x1="202" y1="174" x2="222" y2="174" stroke="#9b4019" stroke-width="2.4" marker-end="url(#arr-rust)"/>'
            # Stage 2
            + _iso_box(228, 94, 164, 160, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="310" y="118" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">2027–2029 · Loop</text>'
            '<text x="310" y="140" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">10-Day Wet Labs</text>'
            '<text x="310" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Water-aware physics</text>'
            '<text x="310" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Automated synthesis</text>'
            '<text x="310" y="202" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">5x yearly lab cycles</text>'
            '<text x="310" y="236" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Fast calibration</text>'

            '<line x1="404" y1="174" x2="424" y2="174" stroke="#3a2e26" stroke-width="2.4" marker-end="url(#arr-dark)"/>'
            # Stage 3
            + _iso_box(430, 94, 164, 160, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="512" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">2029–2031 · Clinic</text>'
            '<text x="512" y="140" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Human Safety</text>'
            '<text x="512" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Single-cell organ</text>'
            '<text x="512" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">toxicity panels catch</text>'
            '<text x="512" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">heart &amp; liver risks</text>'
            '<text x="512" y="236" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Faster translation</text>'
        )
        return _svg_wrap("2027–2031 Clinical Translation Wave", "Slide 11 · 5-Year Outlook", body,
                         "Shrinking lab cycles from eight weeks to ten days enables calibrated human safety prediction.")

    # Slide 12: One-Afternoon Drug-Discovery Buyer Disproof Test
    body = (
        '<text x="26" y="66" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">One-Afternoon Audit: Four Concrete Disproof Gates</text>'
        + _iso_box(22, 92, 132, 136, 10, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="88" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Gate 1 · Blind</text>'
        '<text x="88" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">10 Private</text>'
        '<text x="88" y="155" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Pockets</text>'
        '<text x="88" y="180" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Never in public</text>'
        '<text x="88" y="195" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">crystal archives</text>'
        '<text x="88" y="216" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Blocks memory</text>'

        '<line x1="162" y1="160" x2="172" y2="160" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
        + _iso_box(176, 92, 132, 136, 10, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="242" y="116" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Gate 2 · Atoms</text>'
        '<text x="242" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Geometry</text>'
        '<text x="242" y="155" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Clash Audit</text>'
        '<text x="242" y="180" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Check overlaps</text>'
        '<text x="242" y="195" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">&amp; bond angles</text>'
        '<text x="242" y="216" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">PoseBusters pass</text>'

        '<line x1="316" y1="160" x2="326" y2="160" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
        + _iso_box(330, 92, 132, 136, 10, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="396" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Gate 3 · Water</text>'
        '<text x="396" y="138" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Shift Two</text>'
        '<text x="396" y="155" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Waters</text>'
        '<text x="396" y="180" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Verify binding</text>'
        '<text x="396" y="195" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">ranks respond</text>'
        '<text x="396" y="216" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Tests real physics</text>'

        '<line x1="470" y1="160" x2="480" y2="160" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
        + _iso_box(484, 92, 118, 136, 10, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="543" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Gate 4 · Bench</text>'
        '<text x="543" y="138" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Synthesis</text>'
        '<text x="543" y="155" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Recipe</text>'
        '<text x="543" y="180" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Top 20 picks</text>'
        '<text x="543" y="195" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">under 6 steps</text>'
        '<text x="543" y="216" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Pass all 4 = Buy</text>'

        '<rect x="22" y="244" width="580" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="312" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Tidy molecule drawings are cheap; real value lives in physics, water, synthesis, and wet-lab proof.</text>'
    )
    return _svg_wrap("One-Afternoon Drug-Lead Audit", "Slide 12 · Disproof Test", body,
                     "Test unseen pockets, geometry clashes, pocket waters, and synthesis steps before signing.")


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
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 4A</span>
        <span class="s-tag">Protein &amp; Molecule Binding Checks</span>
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
  <title>Trend 4A · Protein and Molecule Design With Real Binding Checks · Keynote Deck</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 4A Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-4a-brief.html">Full Brief</a>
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
        <a class="slide-jump" href="trend-4a-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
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
  <title>Trend 4A · Protein and Molecule Design With Real Binding Checks · Executive Brief</title>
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
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 4A Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-4a-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 4A</div>
    <h1>Protein and Molecule Design With Real Binding Checks</h1>
    <p>Why dry computer-predicted shapes still fail in real water and human blood, and how geometry audits, water-aware binding physics, synthesis planners, and fast wet-lab loops close the gap.</p>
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
