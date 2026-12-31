#!/usr/bin/env python3
"""Single-Source-of-Truth Renderer: Canonical First-Principles Markdown ->
Sense-to-Silicon Visionary Master Keynote, Master Whitepaper, and Print Copies.

Pulls 100% of prose, headlines, subheaders, why-questions, mechanisms, disproof tests,
verified proofs, takeaways, and speaker notes from content/first-principles-canonical.md.
Uses strictly the official Sense-to-Silicon palette (zero green anywhere) and bespoke
2.5D isometric architectural SVGs with zero jargon and zero unexplained acronyms.
"""
from __future__ import annotations

import html
import re
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ATLAS = Path(__file__).resolve().parents[1]
S2S_SRC = Path(r"C:\Users\mehta\.gemini\antigravity\scratch\rl-first-principles\site\s2s")
S2S_DST = ATLAS / "site" / "s2s"
MD_PATH = ATLAS / "content" / "first-principles-canonical.md"

# Ensure official Sense-to-Silicon fonts & tokens exist in site/s2s/
for sub in ("fonts", "kit"):
    src_d = S2S_SRC / sub
    dst_d = S2S_DST / sub
    dst_d.mkdir(parents=True, exist_ok=True)
    if src_d.is_dir():
        for f in src_d.glob("*"):
            if f.is_file() and not (dst_d / f.name).exists():
                shutil.copy2(f, dst_d / f.name)

FONT_FACES = """
    @font-face { font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
"""

# Palette constants (Official Sense-to-Silicon — ZERO green anywhere)
C_CREAM = "#f4ede1"
C_PAPER = "#fbf8f2"
C_SAND = "#ece4d5"
C_LINE = "#dccfba"
C_INK = "#211a16"
C_MUTED = "#54493f"
C_ESPRESSO = "#3a2e26"
C_RUST = "#9b4019"
C_CREMA = "#e3b98f"
C_PEACH = "#f7ebe3"


def parse_canonical_md() -> tuple[str, str, dict[str, str], list[dict]]:
    raw = MD_PATH.read_text(encoding="utf-8")
    h1 = re.search(r"^# (.+)$", raw, flags=re.M).group(1).strip()
    lead_sub = re.search(r"^> (.+)$", raw, flags=re.M).group(1).strip()

    meta: dict[str, str] = {}
    top_part = raw.split("\n---", 1)[0]
    for ln in top_part.splitlines():
        mm = re.match(r"^- ([a-z_]+):\s*(.+)$", ln.strip())
        if mm:
            meta[mm.group(1)] = mm.group(2).strip()

    blocks = re.split(r"\n## ", raw)[1:]
    sections: list[dict] = []
    for blk in blocks:
        lines = blk.splitlines()
        head_raw = lines[0].strip()
        m_num = re.match(r"^(\d+)\s*·\s*(.+)$", head_raw)
        num = m_num.group(1) if m_num else "00"
        title = m_num.group(2).strip() if m_num else head_raw
        sub = ""
        fields: dict[str, str] = {}
        paragraphs: list[str] = []
        in_expl = False
        for ln in lines[1:]:
            s = ln.strip()
            if s.startswith("> ") and not sub:
                sub = s[2:].strip()
                continue
            if s == "### Explanation":
                in_expl = True
                continue
            fm = re.match(r"^- \*\*([^:*]+):\*\*\s*(.+)$", s)
            if fm:
                in_expl = False
                key = fm.group(1).strip().lower().replace(" ", "_").replace("-", "_")
                fields[key] = fm.group(2).strip()
                continue
            if in_expl and s and s != "---":
                paragraphs.append(s)
        sections.append({
            "num": num,
            "title": title,
            "sub": sub,
            "paragraphs": paragraphs,
            **fields,
        })
    return h1, lead_sub, meta, sections


def iso_box(x: float, y: float, w: float, h: float, d: float,
            top: str = C_PAPER, left: str = C_SAND, right: str = C_LINE,
            stroke: str = C_ESPRESSO, sw: float = 1.3) -> str:
    """Draw a clean 2.5D isometric architectural block centered horizontally at x, top corner at y."""
    # Front-top diamond + left/right extruded faces
    p_top = f"{x},{y} {x+w},{y+d} {x},{y+2*d} {x-w},{y+d}"
    p_left = f"{x-w},{y+d} {x},{y+2*d} {x},{y+2*d+h} {x-w},{y+d+h}"
    p_right = f"{x+w},{y+d} {x},{y+2*d} {x},{y+2*d+h} {x+w},{y+d+h}"
    return (
        f'<polygon points="{p_left}" fill="{left}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
        f'<polygon points="{p_right}" fill="{right}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
        f'<polygon points="{p_top}" fill="{top}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )


def svg_wrap(inner: str, title: str, subtitle: str, height: int = 278, aria: str = "") -> str:
    al = html.escape(aria or title)
    return (
        f'<svg viewBox="0 0 760 {height}" width="100%" role="img" aria-label="{al}" '
        f'style="max-width:760px;height:auto;display:block;margin:6px auto;background:{C_PAPER};'
        f'border:1.5px solid {C_LINE};border-radius:8px;">'
        f'<rect x="0" y="0" width="760" height="40" fill="{C_CREAM}" rx="6"/>'
        f'<line x1="0" y1="40" x2="760" y2="40" stroke="{C_LINE}" stroke-width="1.2"/>'
        f'<text x="18" y="25" fill="{C_INK}" font-family="Fraunces,Georgia,serif" font-size="14">{html.escape(title)}</text>'
        f'<text x="742" y="24" text-anchor="end" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">{html.escape(subtitle)}</text>'
        f'{inner}</svg>'
    )


# ---------------------------------------------------------------------------
# Bespoke 2.5D Sense-to-Silicon Diagrams (0 jargon, 0 acronyms, 0 overlaps)
# ---------------------------------------------------------------------------

def svg_cover_convergence() -> str:
    inner = [
        # Ground shadow plate
        f'<polygon points="380,224 680,174 380,124 80,174" fill="{C_CREAM}" stroke="{C_LINE}" stroke-width="1.2"/>',
        # Left block: Fast AI Drafts
        iso_box(160, 96, 76, 48, 22, top=C_PAPER, left=C_SAND, right=C_LINE, stroke=C_ESPRESSO),
        f'<text x="160" y="122" text-anchor="middle" fill="{C_INK}" font-family="Fraunces,Georgia,serif" font-size="12.5">Fast AI Drafts</text>',
        f'<text x="160" y="198" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="11">Code, plans, molecules</text>',
        # Center block: Independent Checking Bridge (Rust focal)
        iso_box(380, 74, 88, 66, 24, top=C_PEACH, left=C_CREMA, right=C_RUST, stroke=C_RUST, sw=1.8),
        f'<text x="380" y="102" text-anchor="middle" fill="{C_INK}" font-family="Fraunces,Georgia,serif" font-size="13">Outside Checker</text>',
        f'<text x="380" y="206" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10.5">Compilers · Physics · Wet Labs</text>',
        # Right block: Trusted Real Hardware
        iso_box(600, 96, 76, 48, 22, top=C_PAPER, left=C_SAND, right=C_ESPRESSO, stroke=C_ESPRESSO),
        f'<text x="600" y="122" text-anchor="middle" fill="{C_INK}" font-family="Fraunces,Georgia,serif" font-size="12.5">Trusted Systems</text>',
        f'<text x="600" y="198" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="11">Safe grids, robots, clinics</text>',
        # Arrows
        f'<line x1="238" y1="126" x2="288" y2="126" stroke="{C_RUST}" stroke-width="2.4"/>',
        f'<polygon points="288,121 298,126 288,131" fill="{C_RUST}"/>',
        f'<line x1="470" y1="126" x2="518" y2="126" stroke="{C_ESPRESSO}" stroke-width="2.4"/>',
        f'<polygon points="518,121 528,126 518,131" fill="{C_ESPRESSO}"/>',
        # Bottom summary ribbon
        f'<rect x="24" y="232" width="712" height="32" rx="6" fill="{C_SAND}" stroke="{C_LINE}"/>',
        f'<text x="380" y="252" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">5 Mega-Trends  ·  14 Live Plain-English Guides  ·  40 Science AI Startups ($23.14B)  ·  24 Patent Drafts Awaiting Counsel</text>',
    ]
    return svg_wrap("".join(inner), "Five Everyday Steps From Fast Drafts to Real-World Proof", "Opening Thesis", 276)


def svg_trend_convergence() -> str:
    pillars = [
        (92, "Trend 1", "Bounded Agents", "4 Guides"),
        (236, "Trend 2", "Power & Optics", "4 Guides"),
        (380, "Trend 3", "Real Robots", "2 Guides"),
        (524, "Trend 4", "Living Cells", "1 Guide"),
        (668, "Trend 5", "Quantum Codes", "1 Guide"),
    ]
    parts = [
        # Shared foundation deck
        f'<rect x="34" y="198" width="692" height="44" rx="6" fill="{C_PEACH}" stroke="{C_RUST}" stroke-width="2"/>',
        f'<text x="380" y="218" text-anchor="middle" fill="{C_RUST}" font-family="Fraunces,Georgia,serif" font-size="14">One Central Outside Checking Bridge</text>',
        f'<text x="380" y="234" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="10.5">Exact pass-fail rules, physical sensors, contact checks, wet-lab assays, and microsecond decoders</text>',
    ]
    for cx, k, lbl, sub in pillars:
        parts.append(iso_box(cx, 60, 54, 48, 15, top=C_PAPER, left=C_SAND, right=C_LINE, stroke=C_ESPRESSO))
        parts.append(f'<text x="{cx}" y="79" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">{k}</text>')
        parts.append(f'<rect x="{cx-50}" y="102" width="100" height="36" rx="4" fill="{C_PAPER}" stroke="{C_LINE}" stroke-width="1"/>')
        parts.append(f'<text x="{cx}" y="118" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">{lbl}</text>')
        parts.append(f'<text x="{cx}" y="132" text-anchor="middle" fill="{C_MUTED}" font-family="JetBrains Mono,monospace" font-size="9.5">{sub}</text>')
        parts.append(f'<line x1="{cx}" y1="144" x2="{cx}" y2="192" stroke="{C_RUST}" stroke-width="2" stroke-dasharray="4 3"/>')
        parts.append(f'<polygon points="{cx-5},188 {cx+5},188 {cx},196" fill="{C_RUST}"/>')
    parts.append(f'<text x="380" y="262" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Plus Hub &amp; 40-Startup Market Guide = All 14 Live Domains Unified</text>')
    return svg_wrap("".join(parts), "The Five Mega-Trends Convergence Map", "14 Live Domains", 274)


def svg_six_walls() -> str:
    walls = [
        ("1. Data Movement", "Memory waits, copper loss", 92, True),
        ("2. Missing Facts", "Unseen rules, hidden state", 84, False),
        ("3. Slow Feedback", "Lab lag, decoder delay", 80, False),
        ("4. Physical Ceilings", "Heat, volts, motor torque", 78, True),
        ("5. Weak Scorecards", "Shortcut gaming, yes-bots", 74, False),
        ("6. Narrow Samples", "Unseen tissues, rough floor", 66, False),
    ]
    parts = []
    y = 58
    for name, ex, pct, focal in walls:
        w = int(pct * 2.3)
        fill = C_RUST if focal else C_ESPRESSO
        cap = C_CREMA if focal else C_SAND
        parts.append(f'<text x="172" y="{y+15}" text-anchor="end" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">{name}</text>')
        # 2.5D bar with top bevel
        parts.append(f'<polygon points="184,{y} {184+w},{y} {192+w},{y-6} 192,{y-6}" fill="{cap}" stroke="{fill}" stroke-width="1"/>')
        parts.append(f'<rect x="184" y="{y}" width="{w}" height="19" fill="{fill}" rx="2"/>')
        parts.append(f'<polygon points="{184+w},{y} {192+w},{y-6} {192+w},{y+13} {184+w},{y+19}" fill="{C_INK}" opacity="0.22"/>')
        parts.append(f'<text x="434" y="{y+14}" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="11.5">{ex}</text>')
        y += 34
    parts.append(f'<text x="184" y="268" fill="{C_MUTED}" font-family="JetBrains Mono,monospace" font-size="9.5">Shared across all 14 domains — bigger models cannot bypass these 6 walls</text>')
    return svg_wrap("".join(parts), "Six Universal Physical and Logical Root Walls", "Cross-Domain Map", 280)


def svg_trend1_agents() -> str:
    parts = [
        # Flow cards in 2.5D
        iso_box(106, 86, 62, 46, 16, top=C_PAPER, left=C_SAND, right=C_LINE, stroke=C_ESPRESSO),
        f'<text x="106" y="106" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">AI Writer</text>',
        f'<text x="106" y="182" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Proposes code &amp; steps</text>',

        iso_box(286, 86, 68, 46, 16, top=C_PAPER, left=C_SAND, right=C_LINE, stroke=C_ESPRESSO),
        f'<text x="286" y="106" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">Bounded Graph</text>',
        f'<text x="286" y="182" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Caps loops &amp; tool scope</text>',

        iso_box(476, 72, 76, 60, 18, top=C_PEACH, left=C_CREMA, right=C_RUST, stroke=C_RUST, sw=1.8),
        f'<text x="476" y="96" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="700">Exact Checker</text>',
        f'<text x="476" y="190" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">Isolated Box + Pass/Fail</text>',

        iso_box(656, 86, 62, 46, 16, top=C_PAPER, left=C_SAND, right=C_ESPRESSO, stroke=C_ESPRESSO),
        f'<text x="656" y="106" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">Safe Merge</text>',
        f'<text x="656" y="182" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Audited live action</text>',

        # Arrows
        f'<line x1="170" y1="116" x2="212" y2="116" stroke="{C_ESPRESSO}" stroke-width="2"/>',
        f'<polygon points="212,111 221,116 212,121" fill="{C_ESPRESSO}"/>',
        f'<line x1="356" y1="116" x2="394" y2="116" stroke="{C_RUST}" stroke-width="2.2"/>',
        f'<polygon points="394,111 403,116 394,121" fill="{C_RUST}"/>',
        f'<line x1="554" y1="116" x2="588" y2="116" stroke="{C_ESPRESSO}" stroke-width="2"/>',
        f'<polygon points="588,111 597,116 588,121" fill="{C_ESPRESSO}"/>',

        # Active safety probe loop underneath
        f'<path d="M 476 202 L 476 238 L 106 238 L 106 196" fill="none" stroke="{C_RUST}" stroke-width="1.8" stroke-dasharray="5 3"/>',
        f'<polygon points="101,199 111,199 106,190" fill="{C_RUST}"/>',
        f'<rect x="206" y="224" width="210" height="24" rx="12" fill="{C_SAND}" stroke="{C_RUST}"/>',
        f'<text x="311" y="240" text-anchor="middle" fill="{C_INK}" font-family="JetBrains Mono,monospace" font-size="10">Active Safety Probe &amp; Retry</text>',
    ]
    return svg_wrap("".join(parts), "Trend 1: Outside Checking and Bounded Agent Bridge", "Mega-Trend 1", 268)


def svg_trend2_power() -> str:
    parts = [
        # Left: Grid & 800-Volt DC Buffer
        iso_box(130, 88, 72, 68, 18, top=C_PAPER, left=C_SAND, right=C_LINE, stroke=C_ESPRESSO),
        f'<text x="130" y="110" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Grid + Buffer</text>',
        f'<text x="130" y="210" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Smooths power swings</text>',

        # Center: 250-kW 800-Volt Rack Cutaway
        iso_box(380, 62, 86, 102, 20, top=C_PEACH, left=C_CREMA, right=C_RUST, stroke=C_RUST, sw=1.8),
        f'<text x="380" y="88" text-anchor="middle" fill="{C_INK}" font-family="Fraunces,Georgia,serif" font-size="12.5">800-Volt Rack</text>',
        # Internal shelf lines inside rack
        f'<line x1="306" y1="118" x2="374" y2="136" stroke="{C_ESPRESSO}" stroke-width="1.5"/>',
        f'<line x1="306" y1="142" x2="374" y2="160" stroke="{C_ESPRESSO}" stroke-width="1.5"/>',
        f'<line x1="306" y1="166" x2="374" y2="184" stroke="{C_ESPRESSO}" stroke-width="1.5"/>',
        f'<text x="380" y="220" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">250+ kilowatts · 16x lower current</text>',

        # Right: Direct Liquid Cold Plate Loop
        iso_box(630, 88, 72, 68, 18, top=C_PAPER, left=C_SAND, right=C_ESPRESSO, stroke=C_ESPRESSO),
        f'<text x="630" y="110" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Liquid Plates</text>',
        f'<text x="630" y="210" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Direct heat removal</text>',

        # Connectors
        f'<line x1="206" y1="130" x2="288" y2="130" stroke="{C_RUST}" stroke-width="2.6"/>',
        f'<polygon points="288,125 298,130 288,135" fill="{C_RUST}"/>',
        f'<text x="250" y="121" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">800-Volt DC</text>',

        f'<line x1="470" y1="130" x2="552" y2="130" stroke="{C_ESPRESSO}" stroke-width="2.6"/>',
        f'<polygon points="552,125 562,130 552,135" fill="{C_ESPRESSO}"/>',
        f'<text x="512" y="121" text-anchor="middle" fill="{C_ESPRESSO}" font-family="JetBrains Mono,monospace" font-size="9.5">Coolant Loop</text>',

        # Bottom water & utility strip
        f'<rect x="36" y="236" width="688" height="28" rx="5" fill="{C_SAND}" stroke="{C_LINE}"/>',
        f'<text x="380" y="254" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11">Old 48-volt copper bars and air fans stall above 250 kilowatts; high voltage and liquid plates clear the wall.</text>',
    ]
    return svg_wrap("".join(parts), "Trend 2: 800-Volt Rack Power, Liquid Cooling and Grid Buffers", "Power & Cooling", 276)


def svg_trend2_photonics() -> str:
    parts = [
        # Left: Stitched Chiplet Package
        f'<rect x="34" y="64" width="240" height="148" rx="8" fill="{C_SAND}" stroke="{C_ESPRESSO}" stroke-width="1.5"/>',
        f'<text x="154" y="84" text-anchor="middle" fill="{C_INK}" font-family="Fraunces,Georgia,serif" font-size="12.5">Stitched Chiplet Package</text>',
        iso_box(102, 102, 38, 22, 11, top=C_PAPER, left=C_CREMA, right=C_LINE, stroke=C_ESPRESSO),
        iso_box(204, 102, 38, 22, 11, top=C_PAPER, left=C_CREMA, right=C_LINE, stroke=C_ESPRESSO),
        # Silicon bridge
        f'<rect x="134" y="120" width="38" height="12" rx="2" fill="{C_RUST}"/>',
        f'<text x="154" y="168" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">Silicon Bridge</text>',
        f'<text x="154" y="192" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Beats giant-die yield limits</text>',

        # Center: Laser Engine & Optical Fiber
        iso_box(392, 92, 62, 46, 16, top=C_PEACH, left=C_CREMA, right=C_RUST, stroke=C_RUST, sw=1.8),
        f'<text x="392" y="112" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="700">Laser Engine</text>',
        f'<text x="392" y="188" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">Mounted Beside Chip</text>',

        # Right: Tilting Optical Mirror Switch
        iso_box(628, 92, 72, 46, 16, top=C_PAPER, left=C_SAND, right=C_ESPRESSO, stroke=C_ESPRESSO),
        f'<text x="628" y="112" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">Mirror Switch</text>',
        f'<text x="628" y="188" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Routes light across halls</text>',

        # Laser beam arrows
        f'<line x1="276" y1="124" x2="324" y2="124" stroke="{C_RUST}" stroke-width="2.4"/>',
        f'<polygon points="324,119 333,124 324,129" fill="{C_RUST}"/>',
        f'<line x1="458" y1="124" x2="550" y2="124" stroke="{C_RUST}" stroke-width="2.4" stroke-dasharray="6 3"/>',
        f'<polygon points="550,119 559,124 550,129" fill="{C_RUST}"/>',
        f'<text x="504" y="114" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">Fiber Light</text>',

        # Bottom comparison bar
        f'<rect x="34" y="226" width="692" height="30" rx="5" fill="{C_CREAM}" stroke="{C_LINE}"/>',
        f'<text x="380" y="245" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11">Copper cables lose high-speed signals after one meter; laser fiber carries data across entire buildings cleanly.</text>',
    ]
    return svg_wrap("".join(parts), "Trend 2 (Silicon): Chiplets and Co-Packaged Laser Interconnects", "Photonics & Chiplets", 272)


def svg_trend3_robotics() -> str:
    parts = [
        iso_box(122, 82, 68, 46, 16, top=C_PAPER, left=C_SAND, right=C_LINE, stroke=C_ESPRESSO),
        f'<text x="122" y="102" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">Contact Sim</text>',
        f'<text x="122" y="176" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Varied friction &amp; weight</text>',

        iso_box(380, 72, 80, 56, 18, top=C_PEACH, left=C_CREMA, right=C_RUST, stroke=C_RUST, sw=1.8),
        f'<text x="380" y="96" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="700">Safety Envelope</text>',
        f'<text x="380" y="182" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">Hard Speed &amp; Torque Stops</text>',

        iso_box(636, 82, 68, 46, 16, top=C_PAPER, left=C_SAND, right=C_ESPRESSO, stroke=C_ESPRESSO),
        f'<text x="636" y="102" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">Real Robot</text>',
        f'<text x="636" y="176" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Steel table &amp; force sensors</text>',

        # Forward arrows
        f'<line x1="192" y1="112" x2="294" y2="112" stroke="{C_ESPRESSO}" stroke-width="2.2"/>',
        f'<polygon points="294,107 303,112 294,117" fill="{C_ESPRESSO}"/>',
        f'<text x="245" y="103" text-anchor="middle" fill="{C_MUTED}" font-family="JetBrains Mono,monospace" font-size="9.5">Chunked Actions</text>',

        f'<line x1="462" y1="112" x2="562" y2="112" stroke="{C_RUST}" stroke-width="2.2"/>',
        f'<polygon points="562,107 571,112 562,117" fill="{C_RUST}"/>',
        f'<text x="514" y="103" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">Checked Motion</text>',

        # Return sensor loop
        f'<path d="M 636 190 L 636 234 L 122 234 L 122 190" fill="none" stroke="{C_ESPRESSO}" stroke-width="1.8" stroke-dasharray="5 3"/>',
        f'<polygon points="117,194 127,194 122,185" fill="{C_ESPRESSO}"/>',
        f'<rect x="234" y="220" width="292" height="26" rx="13" fill="{C_SAND}" stroke="{C_ESPRESSO}"/>',
        f'<text x="380" y="237" text-anchor="middle" fill="{C_INK}" font-family="JetBrains Mono,monospace" font-size="10">Live Contact &amp; Slip Feedback Fixes Drift</text>',
    ]
    return svg_wrap("".join(parts), "Trend 3: Robotics Simulation-to-Hardware Loop", "Mega-Trend 3", 268)


def svg_trend4_biology() -> str:
    parts = [
        iso_box(130, 82, 68, 46, 16, top=C_PAPER, left=C_SAND, right=C_LINE, stroke=C_ESPRESSO),
        f'<text x="130" y="102" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">Molecule Draft</text>',
        f'<text x="130" y="176" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Shape + water binding</text>',

        iso_box(380, 72, 78, 56, 18, top=C_PEACH, left=C_CREMA, right=C_RUST, stroke=C_RUST, sw=1.8),
        f'<text x="380" y="96" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="700">Robotic Wet Lab</text>',
        f'<text x="380" y="182" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">Real Binding &amp; Tissue Proof</text>',

        iso_box(630, 82, 68, 46, 16, top=C_PAPER, left=C_SAND, right=C_ESPRESSO, stroke=C_ESPRESSO),
        f'<text x="630" y="102" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">Virtual Cell</text>',
        f'<text x="630" y="176" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Checked on unseen tissue</text>',

        f'<line x1="200" y1="112" x2="296" y2="112" stroke="{C_RUST}" stroke-width="2.2"/>',
        f'<polygon points="296,107 305,112 296,117" fill="{C_RUST}"/>',
        f'<line x1="460" y1="112" x2="556" y2="112" stroke="{C_ESPRESSO}" stroke-width="2.2"/>',
        f'<polygon points="556,107 565,112 556,117" fill="{C_ESPRESSO}"/>',

        # Return negative-result & sample-origin loop
        f'<path d="M 630 190 L 630 234 L 130 234 L 130 190" fill="none" stroke="{C_RUST}" stroke-width="1.8" stroke-dasharray="5 3"/>',
        f'<polygon points="125,194 135,194 130,185" fill="{C_RUST}"/>',
        f'<rect x="202" y="220" width="356" height="26" rx="13" fill="{C_SAND}" stroke="{C_RUST}"/>',
        f'<text x="380" y="237" text-anchor="middle" fill="{C_INK}" font-family="JetBrains Mono,monospace" font-size="10">Log Failed Assays + Sample Origin Into Next Round</text>',
    ]
    return svg_wrap("".join(parts), "Trend 4: Closed-Loop Wet Labs and Virtual Cell Ground Truth", "Mega-Trend 4", 268)


def svg_trend5_quantum() -> str:
    parts = [
        # Left: 2.5D Surface-Code Lattice Grid
        f'<rect x="34" y="60" width="256" height="178" rx="8" fill="{C_CREAM}" stroke="{C_ESPRESSO}" stroke-width="1.4"/>',
        f'<text x="162" y="80" text-anchor="middle" fill="{C_INK}" font-family="Fraunces,Georgia,serif" font-size="12.5">Tiled Parity Grid</text>',
    ]
    # 3x3 isometric-ish lattice of data & helper nodes
    for r in range(3):
        for c in range(3):
            gx = 92 + c * 68
            gy = 104 + r * 42
            if c < 2:
                parts.append(f'<line x1="{gx}" y1="{gy}" x2="{gx+68}" y2="{gy}" stroke="{C_LINE}" stroke-width="2"/>')
            if r < 2:
                parts.append(f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy+42}" stroke="{C_LINE}" stroke-width="2"/>')
            is_helper = (r + c) % 2 == 1
            fill = C_RUST if is_helper else C_ESPRESSO
            parts.append(f'<circle cx="{gx}" cy="{gy}" r="11" fill="{fill}" stroke="{C_PAPER}" stroke-width="1.5"/>')
            lbl = "P" if is_helper else "D"
            parts.append(f'<text x="{gx}" y="{gy+4}" text-anchor="middle" fill="{C_PAPER}" font-family="JetBrains Mono,monospace" font-size="10">{lbl}</text>')
    parts.append(f'<text x="162" y="226" text-anchor="middle" fill="{C_MUTED}" font-family="JetBrains Mono,monospace" font-size="9.5">D = Data Bit · P = Parity Helper</text>')

    # Center: Microsecond Decoder
    parts.extend([
        iso_box(430, 82, 68, 52, 16, top=C_PEACH, left=C_CREMA, right=C_RUST, stroke=C_RUST, sw=1.8),
        f'<text x="430" y="102" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="700">Fast Decoder</text>',
        f'<text x="430" y="186" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">Fixes Flips in Microseconds</text>',
        f'<line x1="294" y1="126" x2="356" y2="126" stroke="{C_RUST}" stroke-width="2.2"/>',
        f'<polygon points="356,121 365,126 356,131" fill="{C_RUST}"/>',

        # Right: Ultra-Cold Cooling Budget
        iso_box(640, 82, 66, 52, 16, top=C_PAPER, left=C_SAND, right=C_ESPRESSO, stroke=C_ESPRESSO),
        f'<text x="640" y="102" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">Cold Fridge</text>',
        f'<text x="640" y="186" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">Wire heat stays under cap</text>',
        f'<line x1="500" y1="126" x2="566" y2="126" stroke="{C_ESPRESSO}" stroke-width="2.2"/>',
        f'<polygon points="566,121 575,126 566,131" fill="{C_ESPRESSO}"/>',

        f'<rect x="316" y="210" width="408" height="28" rx="5" fill="{C_SAND}" stroke="{C_LINE}"/>',
        f'<text x="520" y="228" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="10.5">Below-threshold hardware + microsecond decoding = errors shrink as grids grow.</text>',
    ])
    return svg_wrap("".join(parts), "Trend 5: Indirect Parity Checks and Microsecond Quantum Decoders", "Mega-Trend 5", 260)


def svg_human_cognition() -> str:
    parts = [
        # Left panel: Passive Rubber Stamp
        f'<rect x="30" y="58" width="334" height="178" rx="8" fill="{C_SAND}" stroke="{C_LINE}" stroke-width="1.5"/>',
        f'<text x="50" y="84" fill="{C_MUTED}" font-family="JetBrains Mono,monospace" font-size="10">Fragile Pattern · Silent Skill Loss</text>',
        f'<text x="50" y="110" fill="{C_INK}" font-family="Fraunces,Georgia,serif" font-size="14">Instant Agreeable Answer Bot</text>',
        f'<text x="50" y="138" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Hands over polished final answers immediately</text>',
        f'<text x="50" y="162" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Agrees smoothly with weak user assumptions</text>',
        f'<text x="50" y="186" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Human recall drops; review becomes rubber stamp</text>',
        f'<text x="50" y="216" fill="{C_ESPRESSO}" font-family="JetBrains Mono,monospace" font-size="10">Result: Hidden errors pass human sign-off</text>',

        # Right panel: Active Guiding Tutor & Disproof Review
        f'<rect x="396" y="58" width="334" height="178" rx="8" fill="{C_PEACH}" stroke="{C_RUST}" stroke-width="2"/>',
        f'<text x="416" y="84" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">Durable Pattern · Sharp Judgment</text>',
        f'<text x="416" y="110" fill="{C_INK}" font-family="Fraunces,Georgia,serif" font-size="14">Guiding Hints &amp; Active Disproof</text>',
        f'<text x="416" y="138" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Asks step-by-step hints before showing answers</text>',
        f'<text x="416" y="162" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Surfaces counter-evidence and uncertainty flags</text>',
        f'<text x="416" y="186" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Preserves closed-book skill and careful checking</text>',
        f'<text x="416" y="216" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">Result: Human sign-off stays genuinely protective</text>',
    ]
    return svg_wrap("".join(parts), "Human Judgment: Passive Rubber Stamp vs. Guiding Verification", "Cognition & Society", 256)


def svg_capital_skew() -> str:
    parts = [
        # Left: Crowded Model Towers (2.5D cluster of tall dark towers)
        f'<rect x="28" y="56" width="334" height="186" rx="8" fill="{C_CREAM}" stroke="{C_LINE}"/>',
        f'<text x="195" y="78" text-anchor="middle" fill="{C_ESPRESSO}" font-family="JetBrains Mono,monospace" font-size="10">Crowded Capital · Model Towers</text>',
        iso_box(110, 96, 36, 86, 12, top=C_SAND, left=C_LINE, right=C_ESPRESSO, stroke=C_ESPRESSO),
        iso_box(195, 86, 40, 96, 12, top=C_SAND, left=C_LINE, right=C_ESPRESSO, stroke=C_ESPRESSO),
        iso_box(280, 102, 36, 80, 12, top=C_SAND, left=C_LINE, right=C_ESPRESSO, stroke=C_ESPRESSO),
        f'<text x="195" y="226" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="11">Nearly 80% crowds into competing model weights</text>',

        # Right: Wide-Open Checking Courtyard
        f'<rect x="398" y="56" width="334" height="186" rx="8" fill="{C_PEACH}" stroke="{C_RUST}" stroke-width="2"/>',
        f'<text x="565" y="78" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">Wide-Open Ground · Checking Layers</text>',
        iso_box(482, 122, 46, 38, 12, top=C_PAPER, left=C_CREMA, right=C_RUST, stroke=C_RUST),
        f'<text x="482" y="138" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="10">Checkers</text>',
        iso_box(646, 122, 46, 38, 12, top=C_PAPER, left=C_CREMA, right=C_RUST, stroke=C_RUST),
        f'<text x="646" y="138" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="10">Wet Labs</text>',
        f'<text x="565" y="226" text-anchor="middle" fill="{C_RUST}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">Every model lab buys shared checking tools</text>',
    ]
    return svg_wrap("".join(parts), "Where $23.14 Billion Crowds vs. Where Open Ground Sits", "40 Science AI Startups", 260)


def svg_funding_bars() -> str:
    rows = [
        ("Engineering & Physics", 12.78, True),
        ("Protein Models", 5.64, True),
        ("Research Agents", 2.32, False),
        ("Materials & Chemistry", 0.63, False),
        ("Math & Weather", 0.57, False),
        ("Small Molecules", 0.50, False),
        ("Robotic Wet Labs", 0.45, False),
        ("Virtual Cells", 0.25, False),
    ]
    parts = [f'<line x1="208" y1="52" x2="208" y2="254" stroke="{C_LINE}" stroke-width="1.5"/>']
    y = 56
    for lbl, val, focal in rows:
        w = max(14, int((val / 13.0) * 420))
        fill = C_RUST if focal else C_ESPRESSO
        parts.append(f'<text x="198" y="{y+13}" text-anchor="end" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">{lbl}</text>')
        parts.append(f'<rect x="208" y="{y}" width="{w}" height="17" rx="3" fill="{fill}"/>')
        parts.append(f'<text x="{218+w}" y="{y+13}" fill="{fill}" font-family="JetBrains Mono,monospace" font-size="10.5">${val:.2f}B</text>')
        y += 25
    parts.append(f'<text x="208" y="272" fill="{C_MUTED}" font-family="JetBrains Mono,monospace" font-size="9.5">Engineering &amp; Proteins = 79.6% · Robotic Wet Labs &amp; Virtual Cells = 3.0% combined</text>')
    return svg_wrap("".join(parts), "Latest-Round Funding Across 40 Science AI Startups ($23.14B)", "Capital Skew", 286)


def svg_whitespace_quadrant() -> str:
    parts = [
        f'<defs><pattern id="hS2S" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8" stroke="{C_LINE}" stroke-width="1.5"/></pattern></defs>',
        f'<rect x="26" y="54" width="346" height="96" fill="url(#hS2S)" stroke="{C_LINE}"/>',
        f'<rect x="386" y="54" width="348" height="96" fill="{C_PEACH}" stroke="{C_RUST}" stroke-width="2"/>',
        f'<rect x="26" y="160" width="346" height="86" fill="{C_SAND}" stroke="{C_LINE}"/>',
        f'<rect x="386" y="160" width="348" height="86" fill="{C_CREAM}" stroke="{C_LINE}" stroke-dasharray="5 3"/>',

        f'<text x="42" y="74" fill="{C_MUTED}" font-family="JetBrains Mono,monospace" font-size="10">Crowded · Capital-Heavy</text>',
        f'<text x="42" y="96" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; General chat &amp; generic model weights</text>',
        f'<text x="42" y="116" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Unchecked pure-video world demos</text>',
        f'<text x="42" y="136" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Open-ended multi-agent thin screens</text>',

        f'<text x="402" y="74" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">Prime Open Ground · Lasting Edge</text>',
        f'<text x="402" y="96" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Exact pass-fail code &amp; math checker factories</text>',
        f'<text x="402" y="116" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Heat-coupled 800-volt rack &amp; cooling control</text>',
        f'<text x="402" y="136" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Pre-run safety gates &amp; closed-loop wet labs</text>',

        f'<text x="42" y="180" fill="{C_MUTED}" font-family="JetBrains Mono,monospace" font-size="10">Commodity Trap</text>',
        f'<text x="42" y="204" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Thin prompt fronts with no outside checker</text>',
        f'<text x="42" y="226" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Static public leaderboard dashboards</text>',

        f'<text x="402" y="180" fill="{C_ESPRESSO}" font-family="JetBrains Mono,monospace" font-size="10">Emerging Specialist Niches</text>',
        f'<text x="402" y="204" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Guiding tutors &amp; active safety probing</text>',
        f'<text x="402" y="226" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Sample-origin trails &amp; microsecond decoders</text>',

        f'<text x="380" y="266" text-anchor="middle" fill="{C_INK}" font-family="JetBrains Mono,monospace" font-size="10">Crowded &amp; Thin Edge  &#8594;  Uncrowded Physical &amp; Checker Edge</text>',
    ]
    return svg_wrap("".join(parts), "Open-Ground 2x2 Quadrant: Crowded Plazas vs. Lasting Defense", "Market Strategy", 278)


def svg_patent_walls() -> str:
    parts = [
        f'<rect x="26" y="56" width="336" height="184" rx="8" fill="{C_SAND}" stroke="{C_LINE}"/>',
        f'<text x="44" y="78" fill="{C_ESPRESSO}" font-family="JetBrains Mono,monospace" font-size="10">Dense Incumbent Patent Walls</text>',
        f'<text x="44" y="106" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Base math units &amp; standard optical parts</text>',
        f'<text x="44" y="130" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Generic attention &amp; neural building blocks</text>',
        f'<text x="44" y="154" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Basic cloud load balancing &amp; scheduling</text>',
        f'<text x="44" y="178" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Standard robotic liquid-handler hardware</text>',
        f'<text x="44" y="218" fill="{C_MUTED}" font-family="JetBrains Mono,monospace" font-size="9.5">High legal friction · Crowded prior art</text>',

        f'<rect x="398" y="56" width="336" height="184" rx="8" fill="{C_PEACH}" stroke="{C_RUST}" stroke-width="2"/>',
        f'<text x="416" y="78" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">Open Cross-Layer Seams (24 Drafts)</text>',
        f'<text x="416" y="106" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Live heat sensors tied to memory moves</text>',
        f'<text x="416" y="130" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Wet-lab uncertainty driving lab schedules</text>',
        f'<text x="416" y="154" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Hardware braking tied to robot safety bounds</text>',
        f'<text x="416" y="178" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Pre-run safety gates before live writes</text>',
        f'<text x="416" y="218" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">All 24 drafts · Waiting on Patent Counsel</text>',
    ]
    return svg_wrap("".join(parts), "Patent Boundary Strategy: Dense Walls vs. Cross-Layer Seams", "Patent Strategy", 258)


def svg_patent_corridors() -> str:
    corridors = [
        (114, "Corridor 1", "Chip Heat & Power", "Heat-driven memory & cooling"),
        (292, "Corridor 2", "Closed-Loop Labs", "Uncertainty-guided assays"),
        (468, "Corridor 3", "Physical Safety", "Hard robot braking bounds"),
        (646, "Corridor 4", "Agent Finality", "Pre-run live-write gates"),
    ]
    parts = []
    for cx, k, title, desc in corridors:
        parts.append(iso_box(cx, 66, 66, 52, 15, top=C_PEACH, left=C_CREMA, right=C_RUST, stroke=C_RUST, sw=1.5))
        parts.append(f'<text x="{cx}" y="85" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">{k}</text>')
        parts.append(f'<rect x="{cx-60}" y="108" width="120" height="24" rx="4" fill="{C_PAPER}" stroke="{C_RUST}" stroke-width="1"/>')
        parts.append(f'<text x="{cx}" y="124" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="700">{title}</text>')
        parts.append(f'<text x="{cx}" y="176" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">{desc}</text>')
    parts.extend([
        f'<rect x="30" y="200" width="700" height="40" rx="6" fill="{C_SAND}" stroke="{C_RUST}" stroke-dasharray="5 3" stroke-width="1.5"/>',
        f'<text x="380" y="218" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10.5">Status: Waiting on Patent Counsel (All 24 Patent-Forge Disclosures)</text>',
        f'<text x="380" y="233" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="10.5">Technical drafts organize engineering novelty only; formal prior-art search and attorney review are mandatory.</text>',
    ])
    return svg_wrap("".join(parts), "24 Patent-Forge Disclosures Across Four Clean Corridors", "Waiting on Counsel", 256)


def svg_durable_edge() -> str:
    parts = [
        # Axes
        f'<line x1="76" y1="212" x2="706" y2="212" stroke="{C_ESPRESSO}" stroke-width="1.6"/>',
        f'<line x1="76" y1="64" x2="76" y2="212" stroke="{C_ESPRESSO}" stroke-width="1.6"/>',
        # Falling curve: Base Model Draft Cost
        f'<path d="M 88 86 Q 290 120 680 198" fill="none" stroke="{C_MUTED}" stroke-width="2.5" stroke-dasharray="6 4"/>',
        f'<text x="676" y="188" text-anchor="end" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="11">Base Model Draft Price (-90%)</text>',
        # Rising curve: Outside Checking Volume & Value
        f'<path d="M 88 194 Q 340 162 680 76" fill="none" stroke="{C_RUST}" stroke-width="3.2"/>',
        f'<circle cx="680" cy="76" r="5" fill="{C_RUST}"/>',
        f'<text x="668" y="68" text-anchor="end" fill="{C_RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="700">Independent Checking Demand (10x Drafts)</text>',
        # Annotations
        f'<text x="390" y="236" text-anchor="middle" fill="{C_INK}" font-family="JetBrains Mono,monospace" font-size="10">Time &amp; Falling Generation Cost  &#8594;</text>',
        f'<rect x="96" y="246" width="588" height="24" rx="4" fill="{C_SAND}" stroke="{C_LINE}"/>',
        f'<text x="390" y="262" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="10.5">Thin chat screens lose margin; independent compilers, physics solvers, and wet labs gain volume.</text>',
    ]
    return svg_wrap("".join(parts), "Why Outside Checkers Win When Base Model Prices Fall", "Structural Economics", 280)


def svg_built_architecture() -> str:
    boxes = [
        (106, "14 Live Guides", "Plain-English courses"),
        (288, "Browser Labs", "Interactive simulators"),
        (470, "Mastery Checks", "Flashcards & wall map"),
        (652, "Source Ledger", "Fingerprints & sentinel"),
    ]
    parts = []
    for cx, t, d in boxes:
        parts.append(iso_box(cx, 66, 66, 46, 14, top=C_PAPER, left=C_SAND, right=C_LINE, stroke=C_ESPRESSO))
        parts.append(f'<text x="{cx}" y="86" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="700">{t}</text>')
        parts.append(f'<text x="{cx}" y="154" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10.5">{d}</text>')
    # Honesty boundary 4-pill bar
    lanes = [
        (28, "1. Published Science", "Peer-reviewed baselines", C_PAPER, C_ESPRESSO),
        (206, "2. Built & Live", "14 guides + simulators", C_PEACH, C_RUST),
        (384, "3. Pending Review", "Human & Patent Counsel", C_SAND, C_RUST),
        (562, "4. 3-5 Year Outlook", "Explicitly tagged future", C_CREAM, C_ESPRESSO),
    ]
    parts.append(f'<text x="380" y="184" text-anchor="middle" fill="{C_RUST}" font-family="JetBrains Mono,monospace" font-size="10">Strict Honesty Boundaries Enforced on Every Page</text>')
    for x, head, sub, bg, bd in lanes:
        parts.append(f'<rect x="{x}" y="194" width="168" height="52" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.5"/>')
        parts.append(f'<text x="{x+84}" y="216" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="700">{head}</text>')
        parts.append(f'<text x="{x+84}" y="234" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10">{sub}</text>')
    return svg_wrap("".join(parts), "What We Built Today & Our Strict Honesty Boundaries", "Verified Artifacts", 262)


def svg_platform_2031() -> str:
    pillars = [
        (114, "Checked Chips", "Heat & optics"),
        (292, "Bounded Agents", "Pre-run safety"),
        (468, "Robotic Labs", "Wet-lab proof"),
        (646, "Grid Cooling", "800-volt & water"),
    ]
    parts = [
        f'<rect x="34" y="176" width="692" height="52" rx="6" fill="{C_PEACH}" stroke="{C_RUST}" stroke-width="2"/>',
        f'<text x="380" y="198" text-anchor="middle" fill="{C_RUST}" font-family="Fraunces,Georgia,serif" font-size="14">Shared Ground-Truth Failure &amp; Calibration Ledger [3-5 Year Outlook]</text>',
        f'<text x="380" y="217" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="10.5">Private verified failure logs sharpen every checker quarter after quarter — impossible to scrape off the web.</text>',
    ]
    for cx, t, d in pillars:
        parts.append(iso_box(cx, 62, 64, 42, 14, top=C_PAPER, left=C_SAND, right=C_LINE, stroke=C_ESPRESSO))
        parts.append(f'<text x="{cx}" y="80" text-anchor="middle" fill="{C_INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="700">{t}</text>')
        parts.append(f'<text x="{cx}" y="142" text-anchor="middle" fill="{C_MUTED}" font-family="Inter Tight,sans-serif" font-size="10">{d}</text>')
        parts.append(f'<line x1="{cx}" y1="148" x2="{cx}" y2="174" stroke="{C_RUST}" stroke-width="2"/>')
    return svg_wrap("".join(parts), "Four Checked Pillars Converging Through 2031", "3-5 Year Outlook", 246)


def table_startup_1_4() -> str:
    return (
        '<table class="clean-tbl"><thead><tr><th>Group</th><th>Tracked Leaders</th><th>Core Work</th><th>Missing Ground-Truth Gate</th></tr></thead><tbody>'
        '<tr><td><strong>Research Agents</strong> <code>$2.32B</code></td><td>Discovery Loop, Mirendil, Edison</td><td>Multi-day code &amp; paper search</td><td>Shared dead-end log &amp; audit trail</td></tr>'
        '<tr><td><strong>Protein Models</strong> <code>$5.64B</code></td><td>Isomorphic Labs, Chai, Boltz</td><td>3D folding &amp; antibody design</td><td>Managed water-binding &amp; imaging checks</td></tr>'
        '<tr><td><strong>Small Molecules</strong> <code>$0.50B</code></td><td>Enveda, Proxima, Fathom</td><td>Natural-product &amp; peptide drugs</td><td>Clean chemical-spectrum source trail</td></tr>'
        '<tr><td><strong>Virtual Cells</strong> <code>$0.25B</code></td><td>Basecamp, Orakl, Relation</td><td>Pre-trial cell shift models</td><td>Unseen-tissue checks &amp; legal sample origin</td></tr>'
        '</tbody></table>'
    )


def table_startup_5_8() -> str:
    return (
        '<table class="clean-tbl"><thead><tr><th>Group</th><th>Tracked Leaders</th><th>Core Work</th><th>Missing Physical &amp; Safety Gate</th></tr></thead><tbody>'
        '<tr><td><strong>Robotic Wet Labs</strong> <code>$0.45B</code></td><td>Warp, BigHat, Chemify, Medra</td><td>Automated chemistry &amp; robot arms</td><td>Standard recipe format &amp; biosecurity stop</td></tr>'
        '<tr><td><strong>Materials</strong> <code>$0.63B</code></td><td>CuspAI, Albert, Orbital</td><td>Inverse material &amp; battery design</td><td>Shared mixture rules &amp; failed-run logs</td></tr>'
        '<tr><td><strong>Engineering Physics</strong> <code>$12.78B</code></td><td>Prometheus, PhysicsX, Vinci</td><td>3D mesh physics &amp; chip heat</td><td>Exact conservation-equation fallbacks</td></tr>'
        '<tr><td><strong>Math &amp; Weather</strong> <code>$0.57B</code></td><td>Tomorrow.io, Axiom, JuliaHub</td><td>Formal math proofs &amp; flight twins</td><td>Fast parallel chip-program checkers</td></tr>'
        '</tbody></table>'
    )


def links_data_room() -> str:
    return (
        '<div class="link-grid">'
        '<a class="lbtn" href="index.html">Atlas Hub · All 14 Live Guides</a>'
        '<a class="lbtn" href="constellation.html">14-Domain Concept Explorer</a>'
        '<a class="lbtn" href="trends/index.html">5 Mega-Trends Deep Dive</a>'
        '<a class="lbtn" href="wall-map.html">6 Shared Root Walls Map</a>'
        '<a class="lbtn" href="compare.html">Side-by-Side Domain Comparator</a>'
        '<a class="lbtn" href="patents-explorer.html">24 Patent Drafts (Waiting on Counsel)</a>'
        '<a class="lbtn" href="conference-kit.html">Full Conference Print Kit</a>'
        '<a class="lbtn" href="master-whitepaper.html">Illustrated Master Whitepaper</a>'
        '</div>'
    )


def visual_for_section(sec: dict, for_whitepaper: bool = False) -> str:
    v = sec.get("visual", "")
    mapping = {
        "cover_convergence": svg_cover_convergence,
        "trend_convergence": svg_trend_convergence,
        "six_walls": svg_six_walls,
        "trend1_agents": svg_trend1_agents,
        "trend2_power": svg_trend2_power,
        "trend2_photonics": svg_trend2_photonics,
        "trend3_robotics": svg_trend3_robotics,
        "trend4_biology": svg_trend4_biology,
        "trend5_quantum": svg_trend5_quantum,
        "human_cognition": svg_human_cognition,
        "capital_skew": svg_capital_skew,
        "funding_bars": svg_funding_bars,
        "startup_groups_1_4": table_startup_1_4,
        "startup_groups_5_8": table_startup_5_8,
        "whitespace_quadrant": svg_whitespace_quadrant,
        "patent_walls": svg_patent_walls,
        "patent_corridors": svg_patent_corridors,
        "durable_edge": svg_durable_edge,
        "built_architecture": svg_built_architecture,
    }
    if v == "platform_2031":
        return svg_platform_2031() + links_data_room()
    if v in mapping:
        return mapping[v]()
    return ""


NAV_LINKS = (
    '<a href="index.html">Hub</a>'
    '<a href="constellation.html">14 Guides</a>'
    '<a href="trends/index.html">5 Trends</a>'
    '<a href="wall-map.html">Wall Map</a>'
    '<a href="compare.html">Compare</a>'
    '<a href="conference-kit.html">Print Kit</a>'
)


def render_keynote(h1: str, lead_sub: str, meta: dict[str, str], sections: list[dict]) -> None:
    slides_html = []
    for idx, s in enumerate(sections):
        act = " active" if idx == 0 else ""
        vis = visual_for_section(s)
        slides_html.append(f"""    <section class="slide{act}" data-idx="{idx}">
      <div class="s-meta"><span class="s2s-eyebrow">Slide {s['num']} of {len(sections)} · {html.escape(s.get('limit',''))}</span><span class="s-tag">{html.escape(s.get('tag',''))}</span></div>
      <hr class="double-rule">
      <h1>{html.escape(s['title'])}</h1>
      <p class="subhead">{html.escape(s['sub'])}</p>
      <div class="why-q"><strong>Why-Question:</strong> {html.escape(s.get('why_question',''))}</div>
      <div class="s-body">{vis}</div>
      <div class="exec-strip"><strong>Takeaway:</strong> {html.escape(s.get('takeaway',''))}</div>
      <aside class="notes"><strong>Verified Proof:</strong> {html.escape(s.get('verified_proof',''))} | <strong>Disproof Test:</strong> {html.escape(s.get('how_to_prove_it_wrong',''))} | <strong>Speaker Note:</strong> {html.escape(s.get('speaker_note',''))}</aside>
    </section>""")

    page = f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Sense-to-Silicon · Visionary Master Keynote</title>
  <link rel="stylesheet" href="s2s/kit/s2s-tokens.css">
  <style>
{FONT_FACES}
    body.projector-mode {{ --s2s-page:#fbf8f2; --s2s-paper:#fbf8f2; --s2s-sand:#f4ede1; --s2s-ink:#000000; --s2s-espresso:#000000; --s2s-muted:#222222; --s2s-line:#111111; }}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; padding:8px 18px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px 14px; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; color:#fbf8f2; text-decoration:none; white-space:nowrap; }}
    .topbar nav {{ display:flex; flex-wrap:wrap; align-items:center; gap:10px 14px; font-family:var(--s2s-mono); font-size:0.76rem; }}
    .topbar nav a {{ color:var(--s2s-peach); text-decoration:none; }}
    .topbar nav a:hover {{ color:#fbf8f2; text-decoration:underline; }}
    .deck-bar {{ background:var(--s2s-sand); border-bottom:1.5px solid var(--s2s-line); padding:6px 18px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px; }}
    .deck-bar .ctrls {{ display:flex; flex-wrap:wrap; align-items:center; gap:6px; }}
    .ctrls a, .ctrls button, .ctrls select {{ font-family:var(--s2s-mono); color:var(--s2s-ink); background:var(--s2s-paper); border:1px solid var(--s2s-line); border-radius:var(--s2s-radius); padding:4px 8px; font-size:0.74rem; text-decoration:none; cursor:pointer; }}
    .ctrls button.on {{ background:var(--s2s-rust); border-color:var(--s2s-rust); color:#fbf8f2; }}
    .ctrls select {{ max-width:200px; }}
    .prog-track {{ height:3px; background:var(--s2s-line); width:100%; }}
    .prog-fill {{ height:3px; background:var(--s2s-rust); width:5%; transition:width 0.2s var(--s2s-ease); }}
    .stage {{ max-width:1100px; margin:18px auto; padding:0 16px 36px; }}
    .slide {{ display:none; background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-top:4px solid var(--s2s-rust); border-radius:var(--s2s-radius); padding:22px 28px; min-height:580px; box-shadow:0 10px 26px -12px var(--s2s-plate-shadow); }}
    .slide.active {{ display:flex; flex-direction:column; justify-content:space-between; }}
    .stage.grid-mode {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:16px; max-width:1320px; }}
    .stage.grid-mode .slide {{ display:block; min-height:auto; cursor:pointer; }}
    .s-meta {{ display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; color:var(--s2s-muted); }}
    .s-tag {{ font-family:var(--s2s-mono); font-size:0.72rem; background:var(--s2s-sand); color:var(--s2s-ink); padding:2px 9px; border-radius:999px; }}
    .double-rule {{ border:none; border-top:1px solid var(--s2s-line); border-bottom:1px solid var(--s2s-line); height:3px; margin:7px 0 11px; }}
    h1 {{ margin:0 0 5px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.36rem,2.35vw,1.92rem); color:var(--s2s-ink); line-height:1.18; }}
    .subhead {{ margin:0 0 10px; font-family:var(--s2s-serif); font-style:italic; font-size:0.97rem; color:var(--s2s-muted); line-height:1.4; }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:7px 11px; border-radius:4px; font-size:0.88rem; margin-bottom:10px; color:var(--s2s-ink); }}
    .s-body {{ font-size:0.94rem; line-height:1.5; flex:1; }}
    .exec-strip {{ margin-top:12px; padding:8px 12px; background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); border-radius:4px; font-size:0.86rem; color:var(--s2s-ink); }}
    .clean-tbl {{ width:100%; border-collapse:collapse; font-size:0.84rem; margin:8px 0; }}
    .clean-tbl th, .clean-tbl td {{ border-bottom:1px solid var(--s2s-line); padding:8px 7px; text-align:left; vertical-align:top; }}
    .clean-tbl th {{ font-family:var(--s2s-mono); font-size:0.74rem; background:var(--s2s-sand); color:var(--s2s-ink); }}
    .link-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:9px; margin-top:10px; }}
    .lbtn {{ display:block; background:var(--s2s-sand); border:1.5px solid var(--s2s-line); border-left:4px solid var(--s2s-rust); color:var(--s2s-ink); text-decoration:none; padding:10px 12px; border-radius:var(--s2s-radius); font-size:0.84rem; font-weight:600; }}
    .lbtn:hover {{ background:var(--s2s-paper); border-color:var(--s2s-rust); }}
    code {{ font-family:var(--s2s-mono); background:var(--s2s-sand); padding:1px 5px; border-radius:4px; font-size:0.78rem; }}
    .notes {{ display:none; margin-top:10px; padding:10px 12px; background:var(--s2s-page); border:1px dashed var(--s2s-line); border-radius:var(--s2s-radius); font-size:0.82rem; color:var(--s2s-muted); }}
    body.show-notes .notes {{ display:block; }}
    @media (max-width:640px) {{ .slide {{ padding:15px; }} .clean-tbl {{ display:block; overflow-x:auto; }} }}
    @media print {{ .topbar, .deck-bar, .prog-track {{ display:none; }} .slide {{ display:block !important; page-break-after:always; min-height:auto; box-shadow:none; margin-bottom:14px; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="brand" href="index.html">Sense-to-Silicon · Master Keynote</a>
    <nav>{NAV_LINKS}<a href="master-whitepaper.html">Whitepaper</a></nav>
  </header>
  <div class="deck-bar">
    <div class="ctrls">
      <select id="jumpSel" aria-label="Jump to slide"></select>
      <button id="prevBtn" type="button">&larr; Prev</button>
      <button id="nextBtn" type="button">Next &rarr;</button>
      <button id="notesBtn" type="button">Notes</button>
      <button id="gridBtn" type="button">Grid</button>
      <button id="darkBtn" type="button">Dark</button>
      <button id="projBtn" type="button">Projector</button>
      <button id="timerBtn" type="button">30:00 &gt;</button>
      <button onclick="window.print()" type="button">Print</button>
    </div>
    <span style="font-family:var(--s2s-mono);font-size:0.72rem;color:var(--s2s-muted);">Status: Draft awaiting human meaning review</span>
  </div>
  <div class="prog-track"><div class="prog-fill" id="progFill"></div></div>
  <main class="stage" id="stage">{chr(10).join(slides_html)}</main>
  <script>
    (function () {{
      const slides=Array.from(document.querySelectorAll('.slide')), stage=document.getElementById('stage'), jump=document.getElementById('jumpSel'), prog=document.getElementById('progFill');
      let cur=0;
      slides.forEach((s,i)=>{{ const o=document.createElement('option'); o.value=i; const h=s.querySelector('h1'); o.textContent=(i+1)+' · '+(h?h.textContent.slice(0,28):'Slide'); jump.appendChild(o); }});
      function show(i){{ cur=(i+slides.length)%slides.length; slides.forEach((s,idx)=>s.classList.toggle('active',idx===cur)); jump.value=String(cur); prog.style.width=(((cur+1)/slides.length)*100).toFixed(1)+'%'; }}
      document.getElementById('prevBtn').addEventListener('click',()=>show(cur-1));
      document.getElementById('nextBtn').addEventListener('click',()=>show(cur+1));
      jump.addEventListener('change',()=>show(parseInt(jump.value,10)));
      document.getElementById('notesBtn').addEventListener('click',e=>{{ document.body.classList.toggle('show-notes'); e.target.classList.toggle('on'); }});
      document.getElementById('gridBtn').addEventListener('click',e=>{{ stage.classList.toggle('grid-mode'); e.target.classList.toggle('on'); }});
      document.getElementById('darkBtn').addEventListener('click',e=>{{ const r=document.documentElement; const nxt=r.getAttribute('data-theme')==='dark'?'light':'dark'; r.setAttribute('data-theme',nxt); e.target.classList.toggle('on',nxt==='dark'); }});
      document.getElementById('projBtn').addEventListener('click',e=>{{ document.body.classList.toggle('projector-mode'); e.target.classList.toggle('on'); }});
      const tBtn=document.getElementById('timerBtn'); let sec=1800, tid=null;
      function drawT(){{ tBtn.textContent=String(Math.floor(sec/60)).padStart(2,'0')+':'+String(sec%60).padStart(2,'0')+(tid?' ||':' >'); }}
      tBtn.addEventListener('click',()=>{{ if(tid){{clearInterval(tid);tid=null;drawT();}}else{{tid=setInterval(()=>{{if(sec>0)sec--;drawT();}},1000);drawT();}} }});
      slides.forEach((s,idx)=>s.addEventListener('click',()=>{{ if(stage.classList.contains('grid-mode')){{stage.classList.remove('grid-mode');show(idx);}} }}));
      document.addEventListener('keydown',e=>{{ if(e.target&&(e.target.tagName==='SELECT'||e.target.tagName==='INPUT'))return; if(e.key==='ArrowRight'||e.key===' ')show(cur+1); else if(e.key==='ArrowLeft')show(cur-1); else if(e.key.toLowerCase()==='n')document.getElementById('notesBtn').click(); else if(e.key.toLowerCase()==='g')document.getElementById('gridBtn').click(); else if(e.key.toLowerCase()==='p')document.getElementById('projBtn').click(); else if(e.key.toLowerCase()==='d')document.getElementById('darkBtn').click(); }});
      show(0);
    }})();
  </script>
  <script src="s2s/kit/s2s-jump.js"></script>
</body>
</html>"""
    (ATLAS / "site" / "master-keynote.html").write_text(page, encoding="utf-8")


FOURTEEN_DOMAINS = [
    ("01", "Research Atlas Hub", "Cross-Domain", "Central hub connecting all 14 live guides, tools, and print copies"),
    ("02", "AI for Systems", "Mega-Trend 2", "Memory walls, rack power limits, and hardware co-design"),
    ("03", "AI, Cognition & Society", "Mega-Trend 1", "Human memory, guiding tutors, and active safety sign-off"),
    ("04", "Reinforcement Learning", "Mega-Trend 1", "Trial-and-error learning from exact pass-fail checks"),
    ("05", "Language Models & Reasoning", "Mega-Trend 1", "Prompt memory, reasoning steps, and outside checking"),
    ("06", "Efficient AI & Chips", "Mega-Trend 2", "Smaller weights, low-bit math, and fast local chip memory"),
    ("07", "Agent Harnesses & Safety", "Mega-Trend 1", "Bounded step graphs, isolated test boxes, and safety probes"),
    ("08", "AI for Biology & Drugs", "Mega-Trend 4", "Protein folding, water binding, virtual cells, and wet labs"),
    ("09", "World Models & Video", "Mega-Trend 3", "3D geometry, contact physics, and physical video checks"),
    ("10", "40 Science AI Startups", "Market Map", "Funding skew ($23.14B) and missing checking layers"),
    ("11", "Robotics & Sim-to-Real", "Mega-Trend 3", "Sharp contact physics, chunked actions, and motor stops"),
    ("12", "AI Energy, Cooling & Grid", "Mega-Trend 2", "800-volt racks, liquid cold plates, grid buffers, and water"),
    ("13", "Silicon Photonics & Chiplets", "Mega-Trend 2", "Stitched silicon bridges, laser optics, and mirror switches"),
    ("14", "Quantum Error Correction", "Mega-Trend 5", "Indirect parity grids, microsecond decoders, and cold budgets"),
]


def render_whitepaper(h1: str, lead_sub: str, meta: dict[str, str], sections: list[dict]) -> None:
    sec_html = []
    for s in sections:
        vis = visual_for_section(s, for_whitepaper=True)
        expl_html = "".join(f'<p class="expl">{html.escape(p)}</p>' for p in s.get("paragraphs", []))
        sec_html.append(f"""    <section class="sec" id="sec-{s['num']}">
      <div class="meta-row"><span class="s2s-eyebrow">{s['num']} · {html.escape(s.get('tag',''))}</span><span class="tag">{html.escape(s.get('limit',''))}</span></div>
      <h2>{html.escape(s['title'])}</h2>
      <p class="subhead">{html.escape(s['sub'])}</p>
      <div class="why-q"><strong>Why-Question:</strong> {html.escape(s.get('why_question',''))}</div>
      {expl_html}
      {vis}
      <div class="fp-grid" style="margin-top:12px;">
        <div class="fp-card"><strong>What happens</strong><p>{html.escape(s.get('what_happens',''))}</p></div>
        <div class="fp-card"><strong>Why it works</strong><p>{html.escape(s.get('why_it_works',''))}</p></div>
        <div class="fp-card"><strong>Why it breaks</strong><p>{html.escape(s.get('why_it_breaks',''))}</p></div>
        <div class="fp-card"><strong>How to prove it wrong</strong><p>{html.escape(s.get('how_to_prove_it_wrong',''))}</p></div>
      </div>
      <div class="exec-strip"><strong>Verified Proof:</strong> {html.escape(s.get('verified_proof',''))}</div>
    </section>""")

    domain_rows = "".join(
        f'<tr><td><code>{n}</code></td><td><strong>{html.escape(name)}</strong></td><td>{html.escape(tr)}</td><td>{html.escape(desc)}</td></tr>'
        for n, name, tr, desc in FOURTEEN_DOMAINS
    )

    page = f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Sense-to-Silicon · Visionary Master Whitepaper</title>
  <link rel="stylesheet" href="s2s/kit/s2s-tokens.css">
  <style>
{FONT_FACES}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); line-height:1.58; overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; padding:10px 18px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px 14px; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; color:#fbf8f2; text-decoration:none; }}
    .topbar nav {{ display:flex; flex-wrap:wrap; gap:10px 14px; font-family:var(--s2s-mono); font-size:0.76rem; }}
    .topbar nav a {{ color:var(--s2s-peach); text-decoration:none; }}
    .topbar nav a:hover, .topbar nav a.active {{ color:#fbf8f2; text-decoration:underline; }}
    .wrap {{ max-width:1020px; margin:0 auto; padding:26px 20px 64px; }}
    .hero, .sec {{ background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-radius:var(--s2s-radius); padding:24px 28px; margin-bottom:20px; }}
    .hero {{ border-top:5px solid var(--s2s-rust); }}
    h1 {{ margin:0 0 8px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.6rem,3vw,2.28rem); color:var(--s2s-ink); line-height:1.18; }}
    h2 {{ margin:4px 0 6px; font-family:var(--s2s-serif); font-weight:400; font-size:1.34rem; color:var(--s2s-ink); line-height:1.22; }}
    .subhead {{ margin:0 0 12px; font-family:var(--s2s-serif); font-style:italic; font-size:0.97rem; color:var(--s2s-muted); }}
    .expl {{ margin:0 0 10px; font-size:0.95rem; color:var(--s2s-ink); }}
    .meta-row {{ display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; color:var(--s2s-muted); }}
    .tag {{ font-family:var(--s2s-mono); font-size:0.74rem; padding:2px 8px; border-radius:999px; background:var(--s2s-sand); color:var(--s2s-ink); }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:8px 12px; border-radius:4px; font-size:0.9rem; margin-bottom:12px; }}
    .fp-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:10px; }}
    .fp-card {{ background:var(--s2s-page); border:1px solid var(--s2s-line); border-radius:var(--s2s-radius); padding:11px; font-size:0.87rem; }}
    .fp-card strong {{ display:block; color:var(--s2s-rust); font-family:var(--s2s-mono); font-size:0.74rem; text-transform:uppercase; margin-bottom:4px; }}
    .fp-card p {{ margin:0; }}
    .exec-strip {{ margin-top:12px; padding:8px 12px; background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); border-radius:4px; font-size:0.85rem; }}
    .twrap {{ overflow-x:auto; }}
    .clean-tbl, table {{ width:100%; border-collapse:collapse; font-size:0.84rem; margin:8px 0; }}
    th, td {{ border-bottom:1px solid var(--s2s-line); padding:8px 7px; text-align:left; vertical-align:top; }}
    th {{ font-family:var(--s2s-mono); font-size:0.74rem; background:var(--s2s-sand); color:var(--s2s-ink); }}
    .link-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:10px; margin-top:12px; }}
    .lbtn {{ display:block; background:var(--s2s-sand); border:1.5px solid var(--s2s-line); border-left:4px solid var(--s2s-rust); color:var(--s2s-ink); text-decoration:none; padding:11px 13px; border-radius:var(--s2s-radius); font-size:0.86rem; font-weight:600; }}
    .st-wait {{ display:inline-block; font-family:var(--s2s-mono); font-size:0.72rem; padding:2px 7px; border:1px dashed var(--s2s-rust); color:var(--s2s-rust); border-radius:4px; }}
    code {{ font-family:var(--s2s-mono); background:var(--s2s-sand); padding:1px 5px; border-radius:4px; font-size:0.78rem; }}
    .site-footer {{ background:var(--s2s-espresso); color:var(--s2s-peach); padding:16px 24px; font-size:0.82rem; display:flex; flex-wrap:wrap; justify-content:space-between; gap:10px; }}
    @media print {{ .topbar {{ display:none; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="brand" href="index.html">Sense-to-Silicon · Master Whitepaper</a>
    <nav>{NAV_LINKS}<a href="master-keynote.html">20-Slide Keynote</a><a href="master-whitepaper.html" class="active">Whitepaper</a></nav>
  </header>
  <main class="wrap">
    <section class="hero">
      <p class="s2s-eyebrow" style="color:var(--s2s-rust);margin:0 0 6px;">Single Source of Truth · review_status: {html.escape(meta.get('review_status','draft_awaiting_meaning_review'))} · claims_allowed: {html.escape(meta.get('claims_allowed','false'))}</p>
      <h1>{html.escape(h1)}</h1>
      <p class="subhead">{html.escape(lead_sub)}</p>
      <p style="margin:0;font-size:0.84rem;color:var(--s2s-muted);">{html.escape(meta.get('scope',''))}</p>
    </section>
{chr(10).join(sec_html)}
    <section class="sec">
      <h2>Appendix A · All Fourteen Unified Plain-English Domains</h2>
      <p class="subhead">Every live guide connects to the same six root walls and five mega-trends across software, silicon, robotics, biology, and quantum systems.</p>
      <div class="twrap"><table><thead><tr><th>No.</th><th>Live Guide</th><th>Mega-Trend</th><th>Plain-English Scope</th></tr></thead><tbody>{domain_rows}</tbody></table></div>
    </section>
    <section class="sec">
      <h2>Appendix B · Four Clean Patent Corridors (24 Drafts)</h2>
      <p class="subhead">Technical drafts organize engineering novelty only and are never legal clearance advice; every disclosure awaits formal Patent Counsel sign-off.</p>
      <div class="twrap"><table><thead><tr><th>Corridor</th><th>Plain-English Mechanism</th><th>Real-World Wall Addressed</th><th>Legal Review State</th></tr></thead><tbody>
        <tr><td><strong>Heat &amp; Power</strong></td><td>Heat-driven memory moves &amp; microfluidic cooling</td><td>Stops 250-kilowatt rack throttling &amp; water spikes</td><td><span class="st-wait">Waiting on Patent Counsel</span></td></tr>
        <tr><td><strong>Closed-Loop Labs</strong></td><td>Uncertainty-guided wet-lab scheduling &amp; recipe checks</td><td>Cuts wasted assays &amp; improves unseen-tissue transfer</td><td><span class="st-wait">Waiting on Patent Counsel</span></td></tr>
        <tr><td><strong>Physical Safety</strong></td><td>Hardware braking envelopes &amp; contact safety shields</td><td>Blocks robot collisions &amp; unsafe motor torque</td><td><span class="st-wait">Waiting on Patent Counsel</span></td></tr>
        <tr><td><strong>Agent Finality</strong></td><td>Pre-run safety gates &amp; scoped tool permissions</td><td>Blocks destructive database writes &amp; rogue merges</td><td><span class="st-wait">Waiting on Patent Counsel</span></td></tr>
      </tbody></table></div>
    </section>
  </main>
  <footer class="site-footer">
    <span>Signal-Desk Research Atlas · Sense-to-Silicon Design Kit · Draft awaiting human meaning review</span>
    <span><a href="master-keynote.html" style="color:#fbf8f2;">Open 20-Slide Keynote</a></span>
  </footer>
  <script src="s2s/kit/s2s-jump.js"></script>
</body>
</html>"""
    (ATLAS / "site" / "master-whitepaper.html").write_text(page, encoding="utf-8")


def export_pdfs_and_verify() -> None:
    dl_dir = ATLAS / "site" / "downloads"
    dl_dir.mkdir(parents=True, exist_ok=True)
    out_dir = ATLAS / "exports" / "master-conference-pack"
    out_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        br = p.chromium.launch()
        for kind, fname, land in [("keynote", "master-keynote.html", True), ("whitepaper", "master-whitepaper.html", False)]:
            for lbl, vw, vh in [("desktop", 1440, 900), ("mobile", 390, 844)]:
                ctx = br.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=2)
                pg = ctx.new_page()
                errs: list[str] = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                pg.goto((ATLAS / "site" / fname).as_uri(), wait_until="networkidle")
                ov = pg.evaluate("() => Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)")
                imgs_ok = pg.evaluate("() => Array.from(document.querySelectorAll('img')).every(i => i.complete && i.naturalWidth > 0)")
                # Check SVG text bounding-box overlaps on visible SVGs
                overlaps = pg.evaluate("""() => {
                  let bad = 0;
                  document.querySelectorAll('svg').forEach(svg => {
                    const r = svg.getBoundingClientRect();
                    if (r.width === 0 || r.height === 0) return;
                    const boxes = Array.from(svg.querySelectorAll('text')).map(t => ({
                      txt: (t.textContent || '').trim(),
                      b: t.getBoundingClientRect()
                    })).filter(x => x.b.width > 0 && x.b.height > 0);
                    for (let i = 0; i < boxes.length; i++) {
                      for (let j = i + 1; j < boxes.length; j++) {
                        const a = boxes[i].b, b = boxes[j].b;
                        const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left);
                        const oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
                        if (ox > 2 && oy > 2) bad++;
                      }
                    }
                  });
                  return bad;
                }""")
                print(f"  S2S {fname} [{lbl}]: ov={ov}px, imgsOk={imgs_ok}, svgOverlaps={overlaps}, errs={len(errs)}")
                if ov > 0 or not imgs_ok or overlaps > 0 or errs:
                    raise RuntimeError(f"Audit failed on {fname} [{lbl}]: ov={ov}, imgs={imgs_ok}, overlaps={overlaps}, errs={errs}")
                if lbl == "desktop":
                    if fname == "master-keynote.html":
                        shot_dir = Path(r"C:\Users\mehta\.gemini\antigravity\brain\ea543976-1957-4689-b487-243eabc63808\scratch\shots")
                        shot_dir.mkdir(parents=True, exist_ok=True)
                        # Check all 20 slides for zero overflow & zero SVG text overlaps
                        for s_idx in range(20):
                            pg.select_option("#jumpSel", str(s_idx))
                            s_ov = pg.evaluate("() => Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)")
                            s_lap = pg.evaluate("""() => {
                              let bad = 0;
                              document.querySelectorAll('.slide.active svg').forEach(svg => {
                                const boxes = Array.from(svg.querySelectorAll('text')).map(t => t.getBoundingClientRect()).filter(b => b.width > 0 && b.height > 0);
                                for (let i = 0; i < boxes.length; i++) {
                                  for (let j = i + 1; j < boxes.length; j++) {
                                    const a = boxes[i], b = boxes[j];
                                    if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 2) bad++;
                                  }
                                }
                              });
                              return bad;
                            }""")
                            if s_ov > 0 or s_lap > 0:
                                raise RuntimeError(f"Slide {s_idx+1} failed: ov={s_ov}px, svgOverlaps={s_lap}")
                            if s_idx == 0:
                                pg.screenshot(path=str(shot_dir / "showcase_visionary_keynote_cover.png"))
                            elif s_idx == 1:
                                pg.screenshot(path=str(shot_dir / "showcase_visionary_keynote_trends.png"))
                            elif s_idx == 11:
                                pg.screenshot(path=str(shot_dir / "showcase_visionary_keynote_startups.png"))
                        pg.select_option("#jumpSel", "0")
                    pdf_bytes = pg.pdf(
                        format="Letter",
                        landscape=land,
                        print_background=True,
                        margin={"top": "0.35in", "bottom": "0.35in", "left": "0.35in", "right": "0.35in"},
                    )
                    (dl_dir / f"master-{kind}.pdf").write_bytes(pdf_bytes)
                    (dl_dir / f"frontier-signal-atlas-master-{kind}.pdf").write_bytes(pdf_bytes)
                    (out_dir / f"signal-desk-master-investor-{kind}.pdf").write_bytes(pdf_bytes)
                ctx.close()
        br.close()
    print("S2S RENDER + DPR-2 AUDIT + PDF EXPORTS PASSED 100%!")


if __name__ == "__main__":
    h1, lead_sub, meta, secs = parse_canonical_md()
    render_keynote(h1, lead_sub, meta, secs)
    render_whitepaper(h1, lead_sub, meta, secs)
    export_pdfs_and_verify()
