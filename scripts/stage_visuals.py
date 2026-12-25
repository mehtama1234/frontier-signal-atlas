#!/usr/bin/env python3
"""Handcrafted SVG Visual Plate, Data Chart, 2.5D Isometric Cutaway & Custom Icon Engine.

100% pure Python stdlib. Generates 18 publication-grade, zero-CDN vector SVGs
(viewBox="0 0 640 420") and 18 custom 28x28 editorial icons in the strict
Coffee, Cream, Espresso + Occasional Rust print-monograph palette.
"""
from __future__ import annotations

import html
import math
import re
from typing import Any

# Exact Sense-to-Silicon / site/house-kit/tokens.css Palette
PAPER_PAGE = "#f4ede1"      # --paper (the page)
CARD = "#fbf8f2"            # --card (raised sheet: cards, figure plates)
SAND = "#ece3d3"            # --sand (quiet band or ground)
ESPRESSO = "#2a1f19"        # --espresso (dark blocks, title slides, stamps)
INK = "#211a16"             # --ink (crisp text and isometric ink edges)
MUTE = "#54493f"            # --mute (secondary text)
QUIET = "#6b5f54"           # --quiet (captions, notes)
LINE = "#dccfba"            # --line (hairlines)
LINE_STRONG = "#b9a98f"     # --line-strong (stronger rules, dark fills)
RUST = "#9b4019"            # --rust (the ONE thing in focus)
RUST_WASH = "#f6e9dc"       # --rust-wash (pale ground for a rust hatch)
ON_DARK = "#f4ede1"         # --on-dark (text on espresso)
FACE_TOP = "#fbf8f2"        # --face-top (3-tone isometric top face)
FACE_LEFT = "#ebe3d6"       # --face-left (3-tone isometric left face)
FACE_RIGHT = "#ddd3c4"      # --face-right (3-tone isometric right face)
CREMA_LIGHT = "#e3b98f"     # warm highlight on espresso

# Legacy aliases mapped strictly to house-kit tokens (zero off-palette hexes)
CREAM_CANVAS = PAPER_PAGE
PAPER = CARD
LATTE = SAND
LATTE_DEEP = FACE_RIGHT
GRID_LINE = LINE
BORDER = LINE_STRONG
COCOA_MUTED = QUIET
COCOA_DARK = MUTE
ESPRESSO_DEEP = INK
CREMA = LINE_STRONG
RUST_ACCENT = RUST

FONT_DISPLAY = "'Source Serif 4', Georgia, serif"
FONT_SANS = "Inter, 'IBM Plex Sans', sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, monospace"

PLATE_CATALOG: dict[str, dict[str, str]] = {
    "whitespace_matrix": {
        "id": "whitespace_matrix",
        "title": "2×2 Crowding vs. Open White Space",
        "category": "Market Structure",
        "metric": "6 Open Wedges",
        "accent": RUST,
        "summary": "Plots crowded chat apps against six open areas protected by real hardware, lab checks, and strict rules.",
    },
    "patent_heatmap": {
        "id": "patent_heatmap",
        "title": "Patent Filing Density vs. Open Room",
        "category": "Patent Map",
        "metric": "6 Verified CPC Codes",
        "accent": ESPRESSO,
        "summary": "Compares crowded patent filings against open room across six verified CPC codes.",
    },
    "unit_economics_waterfall": {
        "id": "unit_economics_waterfall",
        "title": "Plain-Math Cost Drop Waterfall",
        "category": "Cost Math",
        "metric": "$22.88 → $2.36 (-90%)",
        "accent": RUST,
        "summary": "Tracks how reusing saved context, smart routing, and code maps drop coding session cost from $22.88 to $2.36.",
    },
    "horizon_roadmap": {
        "id": "horizon_roadmap",
        "title": "2026–2031 Five-Year Milestone & Check-Gate Map",
        "category": "5-Year Horizon",
        "metric": "2 Rust Test Gates",
        "accent": ESPRESSO,
        "summary": "Five-year build timeline across power and chips, checked software, and physical labs with two hard test gates.",
    },
    "six_limits_radar": {
        "id": "six_limits_radar",
        "title": "Six Hard Walls Bottleneck Chart",
        "category": "First Principles",
        "metric": "6 Hard Walls",
        "accent": RUST,
        "summary": "Hexagonal profile of the six hard walls: Missing Info, Slow Wires, Slow Feedback, Rare Examples, Fixed Budget, and Bad Score Rule.",
    },
    "architecture_two_plane": {
        "id": "architecture_two_plane",
        "title": "Two-Plane System & Human Audit Log",
        "category": "System Layout",
        "metric": "Hash-Pinned Log",
        "accent": ESPRESSO,
        "summary": "Connects the Evidence and Research Plane to the Hardware and Run Plane through Human Review and a locked audit log.",
    },
    "iso_energy_800vdc": {
        "id": "iso_energy_800vdc",
        "title": "2.5D Cutaway: High-Voltage Power Rack & Cold Plates",
        "category": "Power & Cooling",
        "metric": "195,636 Plugs / 100 MW",
        "accent": RUST,
        "summary": "High-voltage power rack feeding liquid-cooled server plates through drip-free plugs and a closed cooling loop.",
    },
    "iso_sensing_fusion": {
        "id": "iso_sensing_fusion",
        "title": "2.5D Cutaway: Five-Sense Input Stack",
        "category": "Five Senses",
        "metric": "5 Inputs → 64 Numbers",
        "accent": ESPRESSO,
        "summary": "Camera, radar, laser, touch, and sound streams combining into one shared 64-number scene summary.",
    },
    "iso_bio_wetlab": {
        "id": "iso_bio_wetlab",
        "title": "2.5D Cutaway: Closed-Loop Design & Wet-Lab Bench",
        "category": "Science & Bio",
        "metric": "48-Hour Real Lab Loop",
        "accent": ESPRESSO,
        "summary": "Design planner feeding tiny fluid channels and a real lab test bench that updates the planner every cycle.",
    },
    "iso_software_factory": {
        "id": "iso_software_factory",
        "title": "2.5D Cutaway: Code Map to Signed Release",
        "category": "Checked Software",
        "metric": "0 Host Keys · Locked Box",
        "accent": ESPRESSO,
        "summary": "Code map feeding a locked test box and a strict pass/fail rule before any signed release ships.",
    },
    "iso_world_robotics": {
        "id": "iso_world_robotics",
        "title": "2.5D Cutaway: Exact Contact Physics & Robot Loop",
        "category": "Physical Machines",
        "metric": "1,000 Checks / Second",
        "accent": ESPRESSO,
        "summary": "Exact contact physics paired with a motion predictor driving a force-limited robot arm loop.",
    },
    "iso_silicon_roofline": {
        "id": "iso_silicon_roofline",
        "title": "2.5D Cutaway: Slow Main Memory vs. Fast Local Memory",
        "category": "Chip Memory",
        "metric": "8× Lower Serving Power",
        "accent": RUST,
        "summary": "Contrasts slow main chip memory over a narrow wire against fast local chip memory sitting right next to math units.",
    },
    "graph_test_time_voting": {
        "id": "graph_test_time_voting",
        "title": "Plain-Math Voting Curve & Pass/Fail Group Average",
        "category": "Extra Tries",
        "metric": "1 Try 43% → 8 Tries 57%",
        "accent": RUST,
        "summary": "Shows how taking 8 tries lifts accuracy from 43% to 57% and how a 3-pass, 5-fail group scores 0.375.",
    },
    "graph_overtraining_budget": {
        "id": "graph_overtraining_budget",
        "title": "Total Cost Crossover: Big Short-Trained vs. Small Long-Trained",
        "category": "Training Budget",
        "metric": "7B (10×) Beats 70B Live",
        "accent": ESPRESSO,
        "summary": "Compares a 70B short-trained model against a 7B model trained 10x longer across millions of live answers.",
    },
    "graph_delay_rerun_trap": {
        "id": "graph_delay_rerun_trap",
        "title": "14-Hour Slow-Feedback Budget: Dead-End Trap vs. Early Switch",
        "category": "Feedback Delay",
        "metric": "7 Two-Hour Test Slots",
        "accent": RUST,
        "summary": "Maps 7 two-hour slots to show how 5 tiny tweaks waste a 14-hour day while an early switch finds a working idea.",
    },
    "diagram_verifier_proxy_gap": {
        "id": "diagram_verifier_proxy_gap",
        "title": "Loose Score vs. Strict Check Bar Graph",
        "category": "Score Rules",
        "metric": "Wrong 5 vs. Right 1",
        "accent": RUST,
        "summary": "Contrasts a loose length score giving 5 points to a 5-paragraph wrong answer against a strict pass/fail check.",
    },
    "diagram_data_collapse_loop": {
        "id": "diagram_data_collapse_loop",
        "title": "10-Round Self-Copy Loop vs. Outside-Checked Loop",
        "category": "Rare Cases",
        "metric": "10 Rounds · Tail Survival",
        "accent": ESPRESSO,
        "summary": "Shows rare cases vanishing over 10 rounds of copying old outputs, while outside real checks keep rare cases intact.",
    },
    "diagram_build_vs_buy_moat": {
        "id": "diagram_build_vs_buy_moat",
        "title": "Three-Layer Business Value Stack",
        "category": "Lasting Value",
        "metric": "3 Value Layers",
        "accent": ESPRESSO,
        "summary": "Separates the crowded thin chat layer and shared base models from the lasting physical, security, and check layer.",
    },
    "modular_building_blocks": {
        "id": "modular_building_blocks",
        "title": "Six Reusable Modular Building Blocks",
        "category": "Platform Modules",
        "metric": "6 Snap-In Blocks",
        "accent": ESPRESSO,
        "summary": "Six reusable platform modules snapping onto one shared baseplate, anchored by an independent Human Review Gate.",
    },
    "platform_end_to_end_flow": {
        "id": "platform_end_to_end_flow",
        "title": "From Raw Question to Audited Outcome",
        "category": "Platform Pipeline",
        "metric": "6 Audited Stages",
        "accent": ESPRESSO,
        "summary": "End-to-end flow from initial question and source fingerprints through causal checks and blind human sign-off to published briefs.",
    },
    "field_trends_subtrends_map": {
        "id": "field_trends_subtrends_map",
        "title": "Where Six Technology Fields Head (2026 → 2031)",
        "category": "Field Outlook",
        "metric": "6 Fields · 2026 → 2031",
        "accent": ESPRESSO,
        "summary": "Compares today's hard wall against the next-five-year shift across six core technology fields in plain everyday words.",
    },
}

PLATE_IDS: tuple[str, ...] = tuple(PLATE_CATALOG.keys())

VISUAL_PLATE_TAG_RE = re.compile(r"\*?Visual\s+Plate:\s*([a-z0-9_]+)\*?", re.IGNORECASE)


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _iso_pt(x: float, y: float, z: float, ox: float, oy: float, scale: float = 1.0) -> tuple[float, float]:
    """Project 3D coordinates (x, y, z) to 2.5D isometric 2D screen coordinates."""
    cos30 = 0.8660254
    sin30 = 0.5
    sx = ox + (x - y) * cos30 * scale
    sy = oy + (x + y) * sin30 * scale - z * scale
    return round(sx, 1), round(sy, 1)


def _iso_box(
    x: float,
    y: float,
    z: float,
    dx: float,
    dy: float,
    dz: float,
    ox: float,
    oy: float,
    scale: float,
    top_fill: str,
    left_fill: str,
    right_fill: str,
    stroke: str = INK,
    stroke_width: float = 1.0,
    opacity: float = 1.0,
) -> str:
    """Render a 3-face 2.5D isometric prism (top, left, right)."""
    p000 = _iso_pt(x, y, z, ox, oy, scale)
    p100 = _iso_pt(x + dx, y, z, ox, oy, scale)
    p110 = _iso_pt(x + dx, y + dy, z, ox, oy, scale)
    p010 = _iso_pt(x, y + dy, z, ox, oy, scale)

    p001 = _iso_pt(x, y, z + dz, ox, oy, scale)
    p101 = _iso_pt(x + dx, y, z + dz, ox, oy, scale)
    p111 = _iso_pt(x + dx, y + dy, z + dz, ox, oy, scale)
    p011 = _iso_pt(x, y + dy, z + dz, ox, oy, scale)

    def _pts(pts: list[tuple[float, float]]) -> str:
        return " ".join(f"{px},{py}" for px, py in pts)

    op_attr = f' opacity="{opacity}"' if opacity < 1.0 else ""
    return (
        f"<g{op_attr}>"
        f'<polygon points="{_pts([p010, p110, p111, p011])}" fill="{left_fill}" stroke="{stroke}" stroke-width="{stroke_width}" stroke-linejoin="round"/>'
        f'<polygon points="{_pts([p100, p110, p111, p101])}" fill="{right_fill}" stroke="{stroke}" stroke-width="{stroke_width}" stroke-linejoin="round"/>'
        f'<polygon points="{_pts([p001, p101, p111, p011])}" fill="{top_fill}" stroke="{stroke}" stroke-width="{stroke_width}" stroke-linejoin="round"/>'
        f"</g>"
    )


def _svg_shell(
    pid: str,
    title: str,
    kicker: str,
    subtitle: str,
    accent: str,
    body: str,
    extra_defs: str = "",
) -> str:
    """Wrap plate artwork in a consistent 640x420 house-kit drafting frame."""
    sub_text = subtitle.strip() if subtitle else PLATE_CATALOG[pid]["metric"]
    if len(sub_text) > 54:
        sub_text = sub_text[:51].rstrip() + "..."
    pill_fill = RUST_WASH if accent == RUST else SAND
    pill_stroke = RUST if accent == RUST else LINE_STRONG
    pill_ink = RUST if accent == RUST else ESPRESSO
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 420" width="640" height="420" '
        f'role="img" aria-label="{_esc(title)}">'
        f"<defs>"
        f'<pattern id="{pid}-grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M 24 0 L 0 0 0 24" fill="none" stroke="{LINE}" stroke-width="0.7" opacity="0.55"/>'
        f"</pattern>"
        f"{extra_defs}"
        f"</defs>"
        # Outer warm card sheet with subtle drafting grid
        f'<rect x="0" y="0" width="640" height="420" rx="10" fill="{CARD}"/>'
        f'<rect x="0" y="0" width="640" height="420" rx="10" fill="url(#{pid}-grid)"/>'
        f'<rect x="1" y="1" width="638" height="418" rx="9" fill="none" stroke="{LINE_STRONG}" stroke-width="1.4"/>'
        # Top editorial hairline
        f'<rect x="20" y="1" width="128" height="3" rx="1.5" fill="{accent}"/>'
        # Header band
        f'<rect x="2" y="4" width="636" height="53" fill="{CARD}" opacity="0.92"/>'
        f'<text x="24" y="25" fill="{QUIET}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="1.2">{_esc(kicker.upper())}</text>'
        f'<text x="24" y="46" fill="{INK}" font-family="{FONT_DISPLAY}" font-size="15.5" font-weight="700">{_esc(title)}</text>'
        # Right metric pill
        f'<rect x="444" y="15" width="174" height="24" rx="12" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1"/>'
        f'<text x="531" y="30.5" text-anchor="middle" fill="{pill_ink}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">{_esc(sub_text)}</text>'
        f'<line x1="24" y1="57" x2="616" y2="57" stroke="{LINE}" stroke-width="1.2"/>'
        f"{body}"
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# 1. whitespace_matrix
# ---------------------------------------------------------------------------

def _render_whitespace_matrix(subtitle: str = "") -> str:
    pid = "whitespace_matrix"
    # Plot box: x=76..596 (520px), y=74..346 (272px), midX=336, midY=210
    ws_points = [
        (130, 106, "High-Voltage Cooling"),
        (228, 118, "Local Chip Memory"),
        (156, 154, "Closed-Loop Wet Lab"),
        (266, 150, "Locked Code Checks"),
        (188, 186, "Contact Robot Arms"),
        (292, 182, "Five-Sense Fusion"),
    ]
    crowded_points = [
        (426, 264, "Thin Chat Wrappers"),
        (500, 294, "Prompt Routers"),
        (408, 314, "Simple API Bots"),
        (536, 252, "Generic Helpers"),
        (472, 232, "One-Off Score Tools"),
    ]

    dots: list[str] = []
    for cx, cy, label in ws_points:
        dots.append(
            f'<circle cx="{cx}" cy="{cy}" r="11" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1.2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{RUST}"/>'
            f'<text x="{cx + 14}" y="{cy + 3.5}" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10" font-weight="700">{_esc(label)}</text>'
        )
    for cx, cy, label in crowded_points:
        dots.append(
            f'<circle cx="{cx}" cy="{cy}" r="8" fill="{LATTE_DEEP}" stroke="{COCOA_MUTED}" stroke-width="1"/>'
            f'<circle cx="{cx}" cy="{cy}" r="3.8" fill="{ESPRESSO}"/>'
            f'<text x="{cx}" y="{cy + 16}" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="9.2">{_esc(label)}</text>'
        )

    body = (
        # Quadrant backgrounds
        f'<rect x="76" y="74" width="260" height="136" fill="{RUST_WASH}" opacity="0.55"/>'
        f'<rect x="336" y="74" width="260" height="136" fill="{CREAM_CANVAS}" opacity="0.55"/>'
        f'<rect x="76" y="210" width="260" height="136" fill="{PAPER}" opacity="0.7"/>'
        f'<rect x="336" y="210" width="260" height="136" fill="{LATTE}" opacity="0.85"/>'
        # Quadrant border & crosshairs
        f'<rect x="76" y="74" width="520" height="272" rx="4" fill="none" stroke="{BORDER}" stroke-width="1.3"/>'
        f'<line x1="336" y1="74" x2="336" y2="346" stroke="{BORDER}" stroke-width="1" stroke-dasharray="4 4"/>'
        f'<line x1="76" y1="210" x2="596" y2="210" stroke="{BORDER}" stroke-width="1" stroke-dasharray="4 4"/>'
        # Quadrant labels
        f'<text x="86" y="90" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">OPEN WHITE SPACE · HARD TO COPY</text>'
        f'<text x="586" y="90" text-anchor="end" fill="{COCOA_DARK}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">HEAVY SPEND RACE</text>'
        f'<text x="86" y="336" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="8.8">LOW-MARGIN TOOLS</text>'
        f'<text x="586" y="336" text-anchor="end" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">CROWDED DEMOS</text>'
        + "".join(dots)
        # Axis labels
        + f'<text x="336" y="366" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="10.8" font-weight="600">Number of Competing Teams (Few → Crowded)</text>'
        + f'<text x="26" y="210" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="10.8" font-weight="600" transform="rotate(-90 26 210)">Hard Physical or Check Barrier (↑)</text>'
        # Legend footer
        + f'<rect x="76" y="380" width="520" height="26" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        + f'<circle cx="96" cy="393" r="4.5" fill="{RUST}"/><text x="108" y="396.5" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10" font-weight="600">Open White-Space Wedge (6)</text>'
        + f'<circle cx="316" cy="393" r="4.5" fill="{ESPRESSO}"/><text x="328" y="396.5" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="10">Crowded Demo Cluster (5)</text>'
    )
    return _svg_shell(
        pid,
        "2×2 Crowding vs. Open White Space",
        "Market Structure · Plate 01",
        subtitle,
        RUST,
        body,
    )


# ---------------------------------------------------------------------------
# 2. patent_heatmap
# ---------------------------------------------------------------------------

def _render_patent_heatmap(subtitle: str = "") -> str:
    pid = "patent_heatmap"
    tracks = [
        ("H05K 7/20", "Liquid Rack Cooling", 34, 66),
        ("G06V 10/70", "Five-Sense Combining", 52, 48),
        ("G16B 15/00", "Closed-Loop Lab Tests", 28, 72),
        ("G06F 21/53", "Locked Code Test Box", 31, 69),
        ("G06N 20/00", "Checked Learning Loops", 62, 38),
        ("G01S 13/931", "Radar & Laser Mapping", 44, 56),
    ]
    bar_x = 276
    bar_w = 324
    rows: list[str] = []
    for idx, (cpc, label, filed_pct, open_pct) in enumerate(tracks):
        y = 84 + idx * 45
        fw = round(bar_w * filed_pct / 100.0, 1)
        ow = round(bar_w - fw, 1)
        is_most_open = open_pct >= 66
        open_fill = RUST_WASH if is_most_open else LATTE
        open_stroke = RUST if is_most_open else BORDER
        open_ink = RUST if is_most_open else ESPRESSO
        rows.append(
            f'<rect x="24" y="{y}" width="84" height="26" rx="4" fill="{LATTE}" stroke="{BORDER}" stroke-width="1"/>'
            f'<text x="66" y="{y + 16.5}" text-anchor="middle" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">{_esc(cpc)}</text>'
            f'<text x="118" y="{y + 16.5}" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="11" font-weight="600">{_esc(label)}</text>'
            f'<rect x="{bar_x}" y="{y + 3}" width="{fw}" height="20" rx="3" fill="{ESPRESSO}"/>'
            f'<rect x="{bar_x + fw + 2}" y="{y + 3}" width="{max(10, ow - 2)}" height="20" rx="3" fill="{open_fill}" stroke="{open_stroke}" stroke-width="1"/>'
            f'<text x="{bar_x + fw / 2}" y="{y + 16.5}" text-anchor="middle" fill="{CREAM_CANVAS}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">{filed_pct}%</text>'
            f'<text x="{bar_x + fw + ow / 2}" y="{y + 16.5}" text-anchor="middle" fill="{open_ink}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">{open_pct}% Open</text>'
        )

    body = (
        f'<text x="24" y="74" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="8.8">CPC CODE</text>'
        f'<text x="118" y="74" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="8.8">PLAIN-LANGUAGE AREA</text>'
        f'<text x="{bar_x}" y="74" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">CROWDED FILINGS</text>'
        f'<text x="{bar_x + bar_w}" y="74" text-anchor="end" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">OPEN ROOM</text>'
        + "".join(rows)
        + f'<line x1="{bar_x}" y1="358" x2="{bar_x + bar_w}" y2="358" stroke="{BORDER}" stroke-width="1"/>'
        + f'<text x="{bar_x}" y="371" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9">0%</text>'
        + f'<text x="{bar_x + bar_w / 2}" y="371" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9">50%</text>'
        + f'<text x="{bar_x + bar_w}" y="371" text-anchor="end" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9">100%</text>'
        + f'<rect x="24" y="382" width="592" height="26" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        + f'<rect x="38" y="390" width="12" height="10" rx="2" fill="{ESPRESSO}"/><text x="56" y="398.5" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10">Dense Existing Filings</text>'
        + f'<rect x="210" y="390" width="12" height="10" rx="2" fill="{RUST_WASH}" stroke="{RUST}"/><text x="228" y="398.5" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10">High Open Room (&gt;=66%)</text>'
        + f'<text x="602" y="398.5" text-anchor="end" fill="{COCOA_DARK}" font-family="{FONT_MONO}" font-size="9">6 VERIFIED CPC CODES</text>'
    )
    return _svg_shell(
        pid,
        "Patent Filing Density vs. Open Room",
        "Patent Landscape · Plate 02",
        subtitle,
        ESPRESSO,
        body,
    )


# ---------------------------------------------------------------------------
# 3. unit_economics_waterfall
# ---------------------------------------------------------------------------

def _render_unit_economics_waterfall(subtitle: str = "") -> str:
    pid = "unit_economics_waterfall"
    base_y = 334.0
    scale = 210.0 / 24.0

    def _y(val: float) -> float:
        return round(base_y - val * scale, 1)

    bars = [
        ("Raw Run", 0.0, 22.88, ESPRESSO, "$22.88", CREAM_CANVAS),
        ("Reuse Context", 8.68, 22.88, COCOA_MUTED, "-$14.20", ESPRESSO_DEEP),
        ("Right Size", 3.86, 8.68, CREMA, "-$4.82", ESPRESSO_DEEP),
        ("Code Map", 2.36, 3.86, CREMA_LIGHT, "-$1.50", ESPRESSO_DEEP),
        ("Final Cost", 0.0, 2.36, RUST, "$2.36", RUST),
    ]

    bar_svg: list[str] = []
    for dollar in (0, 6, 12, 18, 24):
        gy = _y(dollar)
        bar_svg.append(
            f'<line x1="54" y1="{gy}" x2="412" y2="{gy}" stroke="{GRID_LINE}" stroke-width="1" stroke-dasharray="3 3"/>'
            f'<text x="48" y="{gy + 3.5}" text-anchor="end" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9">${dollar}</text>'
        )

    for idx, (lbl, low, high, col, val_txt, val_col) in enumerate(bars):
        bx = 64 + idx * 69
        y_top = _y(high)
        y_bot = _y(low)
        bh = max(5.0, round(y_bot - y_top, 1))
        label_color = RUST if col == RUST else ESPRESSO_DEEP
        bar_svg.append(
            f'<rect x="{bx}" y="{y_top}" width="52" height="{bh}" rx="3" fill="{col}" stroke="{ESPRESSO}" stroke-width="0.8"/>'
            f'<text x="{bx + 26}" y="{y_top - 7}" text-anchor="middle" fill="{label_color}" font-family="{FONT_MONO}" font-size="9.8" font-weight="700">{val_txt}</text>'
            f'<text x="{bx + 26}" y="352" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="9.2" font-weight="600">{lbl}</text>'
        )
        if idx < len(bars) - 1:
            conn_y = _y(22.88 if idx == 0 else low)
            bar_svg.append(
                f'<line x1="{bx + 52}" y1="{conn_y}" x2="{bx + 69}" y2="{conn_y}" stroke="{BORDER}" stroke-width="1" stroke-dasharray="2 2"/>'
            )

    kpis = (
        f'<rect x="434" y="84" width="182" height="114" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<text x="448" y="106" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">SERVING POWER</text>'
        f'<text x="448" y="144" fill="{RUST}" font-family="{FONT_DISPLAY}" font-size="32" font-weight="700">8×</text>'
        f'<text x="448" y="164" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="11" font-weight="700">Power Drop</text>'
        f'<text x="448" y="182" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="9.5">Fast local memory + small math</text>'
        f'<rect x="434" y="214" width="182" height="120" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<text x="448" y="236" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">COOLING LOOP COST</text>'
        f'<text x="448" y="274" fill="{ESPRESSO_DEEP}" font-family="{FONT_DISPLAY}" font-size="25" font-weight="700">$1.77M</text>'
        f'<text x="448" y="294" fill="{ESPRESSO}" font-family="{FONT_SANS}" font-size="11" font-weight="700">Build Cost per MW</text>'
        f'<text x="448" y="314" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="9.5">High-voltage rack + cold plates</text>'
    )

    body = (
        f'<text x="54" y="76" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">CACHED CODING SESSION COST ($ PER RUN)</text>'
        + "".join(bar_svg)
        + kpis
        + f'<rect x="24" y="376" width="592" height="28" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        + f'<text x="38" y="394" fill="{RUST}" font-family="{FONT_MONO}" font-size="9.8" font-weight="700">PLAIN MATH:</text>'
        + f'<text x="122" y="394" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5">10,000 monthly runs drop from $228.8k to $23.6k ($2.46M saved per year)</text>'
    )
    return _svg_shell(
        pid,
        "Plain-Math Cost Drop Waterfall",
        "Cost Math · Plate 03",
        subtitle,
        RUST,
        body,
    )


# ---------------------------------------------------------------------------
# 4. horizon_roadmap
# ---------------------------------------------------------------------------

def _render_horizon_roadmap(subtitle: str = "") -> str:
    pid = "horizon_roadmap"
    years = [("2026", 118), ("2027", 236), ("2028", 354), ("2029", 472), ("2030–31", 576)]
    tracks = [
        (
            128,
            "POWER & CHIPS",
            ESPRESSO,
            [
                (118, "800V Trials"),
                (236, "Cold-Plate Racks"),
                (354, "Local Chip Memory"),
                (472, "8× Power Drop"),
                (576, "MW Liquid Pods"),
            ],
        ),
        (
            214,
            "CHECKED SOFTWARE",
            COCOA_DARK,
            [
                (118, "Saved Context"),
                (236, "Locked Test Box"),
                (354, "Exact Code Maps"),
                (472, "Auto-Checked PRs"),
                (576, "Signed Releases"),
            ],
        ),
        (
            300,
            "LABS & ROBOTS",
            COCOA_MUTED,
            [
                (118, "Contact Physics"),
                (236, "48h Lab Loops"),
                (354, "Five-Sense Stack"),
                (472, "Force-Safe Arms"),
                (576, "Field-Tested Units"),
            ],
        ),
    ]

    parts: list[str] = []
    for yr, x in years:
        parts.append(
            f'<line x1="{x}" y1="88" x2="{x}" y2="352" stroke="{GRID_LINE}" stroke-width="1"/>'
            f'<rect x="{x - 28}" y="68" width="56" height="20" rx="10" fill="{LATTE}" stroke="{BORDER}"/>'
            f'<text x="{x}" y="81.5" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">{yr}</text>'
        )

    # Occasional Rust test gates
    for gx, g_lbl in [(295, "TEST GATE A"), (524, "TEST GATE B")]:
        parts.append(
            f'<line x1="{gx}" y1="92" x2="{gx}" y2="354" stroke="{RUST}" stroke-width="1.5" stroke-dasharray="4 4"/>'
            f'<rect x="{gx - 42}" y="352" width="84" height="18" rx="4" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1"/>'
            f'<text x="{gx}" y="364" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.4" font-weight="700">{g_lbl}</text>'
        )

    for ty, t_label, col, milestones in tracks:
        parts.append(
            f'<text x="24" y="{ty - 14}" fill="{col}" font-family="{FONT_MONO}" font-size="9" font-weight="700">{_esc(t_label)}</text>'
            f'<line x1="90" y1="{ty}" x2="594" y2="{ty}" stroke="{col}" stroke-width="2.2"/>'
        )
        for idx, (mx, mlbl) in enumerate(milestones):
            if idx in (2, 4):
                parts.append(
                    f'<polygon points="{mx},{ty - 7.5} {mx + 7.5},{ty} {mx},{ty + 7.5} {mx - 7.5},{ty}" fill="{ESPRESSO}" stroke="{PAPER}" stroke-width="1.2"/>'
                )
            else:
                parts.append(
                    f'<circle cx="{mx}" cy="{ty}" r="5.5" fill="{PAPER}" stroke="{ESPRESSO}" stroke-width="2.2"/>'
                )
            parts.append(
                f'<text x="{mx}" y="{ty + 22}" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="9.2" font-weight="600">{_esc(mlbl)}</text>'
            )

    parts.append(
        f'<rect x="24" y="382" width="592" height="26" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        f'<circle cx="42" cy="395" r="4" fill="{PAPER}" stroke="{ESPRESSO}" stroke-width="2"/><text x="54" y="398.5" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10">Build Milestone</text>'
        f'<polygon points="186,390 191,395 186,400 181,395" fill="{ESPRESSO}"/><text x="198" y="398.5" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10">Cost or Speed Shift</text>'
        f'<line x1="346" y1="395" x2="366" y2="395" stroke="{RUST}" stroke-width="1.8" stroke-dasharray="3 2"/><text x="374" y="398.5" fill="{RUST}" font-family="{FONT_SANS}" font-size="10" font-weight="600">Check Gate (Proves or Stops Plan)</text>'
    )

    return _svg_shell(
        pid,
        "2026–2031 Five-Year Milestone & Check-Gate Map",
        "5-Year Horizon · Plate 04",
        subtitle,
        ESPRESSO,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 5. six_limits_radar
# ---------------------------------------------------------------------------

def _render_six_limits_radar(subtitle: str = "") -> str:
    pid = "six_limits_radar"
    cx, cy = 196.0, 224.0
    radius = 96.0
    limits = [
        ("Slow Wires", 0.92, 0.34),
        ("Missing Info", 0.80, 0.30),
        ("Slow Feedback", 0.88, 0.38),
        ("Rare Examples", 0.84, 0.42),
        ("Fixed Budget", 0.76, 0.28),
        ("Bad Score Rule", 0.90, 0.32),
    ]

    def _polar(idx: int, frac: float) -> tuple[float, float]:
        ang = -math.pi / 2 + idx * (math.pi / 3)
        return round(cx + radius * frac * math.cos(ang), 1), round(cy + radius * frac * math.sin(ang), 1)

    parts: list[str] = []
    for ring in (0.33, 0.66, 1.0):
        pts = " ".join(f"{px},{py}" for px, py in (_polar(i, ring) for i in range(6)))
        parts.append(f'<polygon points="{pts}" fill="none" stroke="{BORDER}" stroke-width="0.9"/>')

    for i, (lbl, _, _) in enumerate(limits):
        ex, ey = _polar(i, 1.0)
        lx, ly = _polar(i, 1.24)
        anchor = "middle"
        if lx < cx - 18:
            anchor = "end"
        elif lx > cx + 18:
            anchor = "start"
        parts.append(
            f'<line x1="{cx}" y1="{cy}" x2="{ex}" y2="{ey}" stroke="{GRID_LINE}" stroke-width="1"/>'
            f'<text x="{lx}" y="{ly + 3}" text-anchor="{anchor}" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700">{_esc(lbl)}</text>'
        )

    raw_pts = " ".join(f"{px},{py}" for px, py in (_polar(i, lim[1]) for i, lim in enumerate(limits)))
    fixed_pts = " ".join(f"{px},{py}" for px, py in (_polar(i, lim[2]) for i, lim in enumerate(limits)))
    parts.append(
        f'<polygon points="{raw_pts}" fill="{RUST}" fill-opacity="0.14" stroke="{RUST}" stroke-width="1.8" stroke-dasharray="4 3"/>'
        f'<polygon points="{fixed_pts}" fill="{ESPRESSO}" fill-opacity="0.22" stroke="{ESPRESSO}" stroke-width="2.2"/>'
    )
    for i, lim in enumerate(limits):
        fx, fy = _polar(i, lim[2])
        parts.append(f'<circle cx="{fx}" cy="{fy}" r="3.5" fill="{ESPRESSO}" stroke="{PAPER}" stroke-width="1"/>')

    parts.append(f'<text x="382" y="84" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">WALL PRESSURE DROP AFTER FIX</text>')
    for i, (lbl, before, after) in enumerate(limits):
        ry = 102 + i * 43
        bw = 216
        bar_col = RUST if i in (0, 5) else ESPRESSO
        parts.append(
            f'<text x="382" y="{ry}" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">{_esc(lbl)}</text>'
            f'<text x="598" y="{ry}" text-anchor="end" fill="{COCOA_DARK}" font-family="{FONT_MONO}" font-size="9">-{int((before - after) * 100)}%</text>'
            f'<rect x="382" y="{ry + 6}" width="{bw}" height="12" rx="3" fill="{LATTE}"/>'
            f'<rect x="382" y="{ry + 6}" width="{round(bw * before, 1)}" height="12" rx="3" fill="{CREMA}" opacity="0.65"/>'
            f'<rect x="382" y="{ry + 6}" width="{round(bw * after, 1)}" height="12" rx="3" fill="{bar_col}"/>'
        )

    parts.append(
        f'<rect x="24" y="382" width="592" height="26" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        f'<line x1="40" y1="395" x2="62" y2="395" stroke="{RUST}" stroke-width="2" stroke-dasharray="4 2"/><text x="70" y="398.5" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10">Unfixed Wall Pressure</text>'
        f'<rect x="240" y="390" width="14" height="10" rx="2" fill="{ESPRESSO}"/><text x="260" y="398.5" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10">Remaining Load After System Fix</text>'
    )

    return _svg_shell(
        pid,
        "Six Hard Walls Bottleneck Chart",
        "First Principles · Plate 05",
        subtitle,
        RUST,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 6. architecture_two_plane
# ---------------------------------------------------------------------------

def _render_architecture_two_plane(subtitle: str = "") -> str:
    pid = "architecture_two_plane"
    body = (
        # Plane 1: Evidence & Research Plane
        f'<rect x="28" y="76" width="388" height="128" rx="8" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1.4"/>'
        f'<rect x="28" y="76" width="388" height="28" rx="8" fill="{ESPRESSO}"/>'
        f'<text x="44" y="94" fill="{CREAM_CANVAS}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">PLANE 1 · EVIDENCE &amp; RESEARCH PLANE</text>'
        f'<rect x="44" y="116" width="112" height="74" rx="5" fill="{PAPER}" stroke="{BORDER}"/>'
        f'<text x="100" y="140" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Three Views</text>'
        f'<text x="100" y="157" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">School · Lab</text>'
        f'<text x="100" y="171" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Real-World Gap</text>'
        f'<rect x="166" y="116" width="112" height="74" rx="5" fill="{PAPER}" stroke="{BORDER}"/>'
        f'<text x="222" y="140" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Five-Step Why</text>'
        f'<text x="222" y="157" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Six Hard Walls</text>'
        f'<text x="222" y="171" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Disproof Check</text>'
        f'<rect x="288" y="116" width="112" height="74" rx="5" fill="{PAPER}" stroke="{BORDER}"/>'
        f'<text x="344" y="140" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Plain Words</text>'
        f'<text x="344" y="157" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Everyday Terms</text>'
        f'<text x="344" y="171" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Pinned Sources</text>'
        # Bidirectional bridge
        f'<line x1="168" y1="204" x2="168" y2="244" stroke="{ESPRESSO}" stroke-width="2"/>'
        f'<polygon points="168,246 163,237 173,237" fill="{ESPRESSO}"/>'
        f'<line x1="276" y1="244" x2="276" y2="204" stroke="{COCOA_DARK}" stroke-width="2"/>'
        f'<polygon points="276,202 271,211 281,211" fill="{COCOA_DARK}"/>'
        f'<rect x="180" y="213" width="84" height="20" rx="4" fill="{PAPER}" stroke="{BORDER}"/>'
        f'<text x="222" y="226" text-anchor="middle" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700">PINNED SPEC</text>'
        # Plane 2: Hardware & Run Plane
        f'<rect x="28" y="246" width="388" height="128" rx="8" fill="{LATTE}" stroke="{COCOA_DARK}" stroke-width="1.4"/>'
        f'<rect x="28" y="246" width="388" height="28" rx="8" fill="{COCOA_DARK}"/>'
        f'<text x="44" y="264" fill="{CREAM_CANVAS}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">PLANE 2 · HARDWARE &amp; RUN PLANE</text>'
        f'<rect x="44" y="286" width="112" height="74" rx="5" fill="{PAPER}" stroke="{BORDER}"/>'
        f'<text x="100" y="310" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Laptop Math Checks</text>'
        f'<text x="100" y="327" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Repeatable</text>'
        f'<text x="100" y="341" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Math Checks</text>'
        f'<rect x="166" y="286" width="112" height="74" rx="5" fill="{PAPER}" stroke="{BORDER}"/>'
        f'<text x="222" y="310" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Memory Budget</text>'
        f'<text x="222" y="327" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Main vs. Local</text>'
        f'<text x="222" y="341" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Power Ceiling</text>'
        f'<rect x="288" y="286" width="112" height="74" rx="5" fill="{PAPER}" stroke="{BORDER}"/>'
        f'<text x="344" y="310" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Locked Box</text>'
        f'<text x="344" y="327" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">0 Host Keys</text>'
        f'<text x="344" y="341" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Pass/Fail Rule</text>'
        # Horizontal arrows to Human Review & Audit Log
        f'<line x1="416" y1="142" x2="452" y2="142" stroke="{RUST}" stroke-width="2"/>'
        f'<polygon points="454,142 446,137 446,147" fill="{RUST}"/>'
        f'<line x1="416" y1="310" x2="452" y2="310" stroke="{RUST}" stroke-width="2"/>'
        f'<polygon points="454,310 446,305 446,315" fill="{RUST}"/>'
        # Right Spine: Human Review & Audit Log
        f'<rect x="454" y="76" width="162" height="298" rx="8" fill="{LATTE}" stroke="{RUST}" stroke-width="1.4"/>'
        f'<rect x="454" y="76" width="162" height="30" rx="8" fill="{RUST}"/>'
        f'<text x="535" y="95" text-anchor="middle" fill="{PAPER}" font-family="{FONT_MONO}" font-size="9" font-weight="700">HUMAN REVIEW &amp; LOG</text>'
        f'<rect x="468" y="120" width="134" height="62" rx="5" fill="{PAPER}" stroke="{RUST}" stroke-width="1"/>'
        f'<text x="535" y="141" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Independent Human</text>'
        f'<text x="535" y="156" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Review Gate</text>'
        f'<text x="535" y="173" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.4" font-weight="700">Locked Until Signed</text>'
        f'<line x1="535" y1="182" x2="535" y2="206" stroke="{ESPRESSO}" stroke-width="1.5"/>'
        f'<polygon points="535,208 530,200 540,200" fill="{ESPRESSO}"/>'
        f'<rect x="468" y="208" width="134" height="62" rx="5" fill="{PAPER}" stroke="{BORDER}"/>'
        f'<text x="535" y="229" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">File Fingerprint</text>'
        f'<text x="535" y="244" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Audit Log</text>'
        f'<text x="535" y="261" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="8.4">Exact Source Match</text>'
        f'<line x1="535" y1="270" x2="535" y2="296" stroke="{ESPRESSO}" stroke-width="1.5"/>'
        f'<polygon points="535,298 530,290 540,290" fill="{ESPRESSO}"/>'
        f'<rect x="468" y="298" width="134" height="60" rx="5" fill="{ESPRESSO}"/>'
        f'<text x="535" y="322" text-anchor="middle" fill="{CREAM_CANVAS}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Published Briefs</text>'
        f'<text x="535" y="340" text-anchor="middle" fill="{CREMA_LIGHT}" font-family="{FONT_MONO}" font-size="8.5">HTML · PDF · PPTX</text>'
        # Footer
        f'<rect x="28" y="384" width="588" height="24" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        f'<text x="322" y="399.5" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_MONO}" font-size="9">NO UNCHECKED CLAIMS · EVERY NUMBER TIED TO A PINNED SOURCE FILE</text>'
    )
    return _svg_shell(
        pid,
        "Two-Plane System & Human Audit Log",
        "System Layout · Plate 06",
        subtitle,
        ESPRESSO,
        body,
    )


# ---------------------------------------------------------------------------
# 7. iso_energy_800vdc
# ---------------------------------------------------------------------------

def _render_iso_energy_800vdc(subtitle: str = "") -> str:
    pid = "iso_energy_800vdc"
    ox, oy, sc = 260.0, 290.0, 24.0
    parts: list[str] = []

    # Floor slab (quiet sand ground)
    parts.append(_iso_box(-5.5, -2.5, -0.4, 13.0, 6.2, 0.4, ox, oy, sc, SAND, FACE_LEFT, FACE_RIGHT, LINE_STRONG, 1.0))

    # Left: High-Voltage Power Rack (3-tone house-kit paper block)
    parts.append(_iso_box(-4.2, -1.2, 0.0, 2.2, 2.6, 5.4, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.1))
    parts.append(_iso_box(-3.6, 1.4, 0.6, 1.0, 0.25, 4.2, ox, oy, sc, SAND, LINE_STRONG, MUTE, INK, 0.85))

    # Center: Liquid-Cooled Server Rack (5 stacked trays in 3-tone house-kit paper)
    for b in range(5):
        bz = 0.2 + b * 1.15
        parts.append(_iso_box(-0.5, -1.4, bz, 3.2, 3.0, 0.85, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.0))
        # ONE focal element: liquid cold-plate manifold strip in rust-wash/rust
        parts.append(_iso_box(-0.4, 1.6, bz + 0.25, 3.0, 0.12, 0.3, ox, oy, sc, RUST_WASH, RUST, RUST, INK, 0.65))

    # Right: Cooling Loop Unit (3-tone house-kit paper block)
    parts.append(_iso_box(4.2, -1.2, 0.0, 2.0, 2.6, 4.2, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.1))

    # Pipes & Drip-Free Plugs (focal warm return loop in Rust)
    c1 = _iso_pt(4.2, 0.0, 1.1, ox, oy, sc)
    c2 = _iso_pt(2.7, 0.0, 1.1, ox, oy, sc)
    h1 = _iso_pt(2.7, 0.8, 4.4, ox, oy, sc)
    h2 = _iso_pt(4.2, 0.8, 4.4, ox, oy, sc)
    p1 = _iso_pt(-2.0, 0.2, 3.6, ox, oy, sc)
    p2 = _iso_pt(-0.5, 0.2, 3.6, ox, oy, sc)

    parts.append(
        f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
        f'<line x1="{c1[0]}" y1="{c1[1]}" x2="{c2[0]}" y2="{c2[1]}" stroke="{QUIET}" stroke-width="4.5" stroke-linecap="round"/>'
        f'<line x1="{h1[0]}" y1="{h1[1]}" x2="{h2[0]}" y2="{h2[1]}" stroke="{RUST}" stroke-width="4.8" stroke-linecap="round"/>'
        f'<circle cx="{(c1[0] + c2[0]) / 2}" cy="{(c1[1] + c2[1]) / 2}" r="5" fill="{CARD}" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="{(h1[0] + h2[0]) / 2}" cy="{(h1[1] + h2[1]) / 2}" r="5.5" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="2"/>'
    )

    # Callout boxes
    parts.append(
        f'<rect x="24" y="74" width="174" height="54" rx="6" fill="{CARD}" stroke="{LINE_STRONG}" stroke-width="1.1"/>'
        f'<text x="34" y="92" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">HIGH-VOLTAGE POWER</text>'
        f'<text x="34" y="108" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">Thinner Copper Wires</text>'
        f'<text x="34" y="122" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9">Less Heat Lost in Delivery</text>'
        f'<rect x="434" y="74" width="182" height="54" rx="6" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1.1"/>'
        f'<text x="444" y="92" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">LIQUID COLD PLATES</text>'
        f'<text x="444" y="108" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">195,636 Drip-Free Plugs</text>'
        f'<text x="444" y="122" fill="{MUTE}" font-family="{FONT_SANS}" font-size="9">Per 100 MW Site · $1.77M/MW</text>'
        f'<rect x="24" y="380" width="592" height="28" rx="5" fill="{SAND}" stroke="{LINE}"/>'
        f'<rect x="38" y="390" width="14" height="8" rx="2" fill="{INK}"/><text x="58" y="398" fill="{INK}" font-family="{FONT_SANS}" font-size="10">High-Voltage Line</text>'
        f'<rect x="192" y="390" width="14" height="8" rx="2" fill="{QUIET}"/><text x="212" y="398" fill="{INK}" font-family="{FONT_SANS}" font-size="10">Cool Liquid In</text>'
        f'<rect x="326" y="390" width="14" height="8" rx="2" fill="{RUST}"/><text x="346" y="398" fill="{INK}" font-family="{FONT_SANS}" font-size="10">Cold Plates &amp; Warm Return</text>'
        f'<text x="602" y="398" text-anchor="end" fill="{RUST}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">195,636 PLUGS / 100 MW</text>'
    )

    return _svg_shell(
        pid,
        "High-Voltage Power Rack & Liquid Cold Plates",
        "2.5D Isometric Cutaway · Plate 07",
        subtitle,
        RUST,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 8. iso_sensing_fusion
# ---------------------------------------------------------------------------

def _render_iso_sensing_fusion(subtitle: str = "") -> str:
    pid = "iso_sensing_fusion"
    ox, oy, sc = 315.0, 260.0, 21.0
    parts: list[str] = []

    # Bottom Output Slab: Shared 64-Number Summary (3-tone house-kit paper)
    parts.append(_iso_box(-3.5, -2.5, -3.2, 7.0, 5.0, 0.8, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.2))

    # ONE focal element: Middle Core Shared Combine Block (rust-wash top + rust highlight)
    parts.append(_iso_box(-1.8, -1.5, -0.6, 3.6, 3.0, 1.8, ox, oy, sc, RUST_WASH, RUST, FACE_RIGHT, RUST, 1.3))

    # Top 5 Sense Tiles (uniform 3-tone house-kit paper blocks)
    sensors = [
        (-5.4, -1.8, 3.8, "Camera"),
        (-2.8, -3.4, 4.4, "Radar"),
        (0.0, -3.8, 4.6, "Laser"),
        (2.8, -3.0, 4.2, "Touch"),
        (4.8, -1.0, 3.6, "Sound"),
    ]
    core_top = _iso_pt(0.0, 0.0, 1.2, ox, oy, sc)
    for sx, sy, sz, lbl in sensors:
        src = _iso_pt(sx + 0.7, sy + 0.7, sz, ox, oy, sc)
        parts.append(
            f'<line x1="{src[0]}" y1="{src[1]}" x2="{core_top[0]}" y2="{core_top[1]}" stroke="{QUIET}" stroke-width="1.5" stroke-dasharray="4 3"/>'
        )
        parts.append(_iso_box(sx, sy, sz, 1.4, 1.4, 0.55, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.0))
        top_pt = _iso_pt(sx + 0.7, sy + 0.7, sz + 0.95, ox, oy, sc)
        parts.append(
            f'<text x="{top_pt[0]}" y="{top_pt[1] - 4}" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="9.8" font-weight="700">{_esc(lbl)}</text>'
        )

    c_bot = _iso_pt(0.0, 0.0, -0.7, ox, oy, sc)
    s_top = _iso_pt(0.0, 0.0, -2.3, ox, oy, sc)
    parts.append(
        f'<line x1="{c_bot[0]}" y1="{c_bot[1]}" x2="{s_top[0]}" y2="{s_top[1]}" stroke="{RUST}" stroke-width="2.8"/>'
        f'<polygon points="{s_top[0]},{s_top[1] + 2} {s_top[0] - 5},{s_top[1] - 7} {s_top[0] + 5},{s_top[1] - 7}" fill="{RUST}"/>'
    )

    parts.append(
        f'<rect x="24" y="264" width="166" height="58" rx="6" fill="{CARD}" stroke="{LINE_STRONG}" stroke-width="1.1"/>'
        f'<text x="34" y="283" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">FIVE-SENSE MERGE</text>'
        f'<text x="34" y="299" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">Time-Matched Streams</text>'
        f'<text x="34" y="313" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9">Every Sensor Aligned Fast</text>'
        f'<rect x="450" y="264" width="166" height="58" rx="6" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1.1"/>'
        f'<text x="460" y="283" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">SHARED COMBINE CORE</text>'
        f'<text x="460" y="299" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">No Single-Sense Blind Spot</text>'
        f'<text x="460" y="313" fill="{MUTE}" font-family="{FONT_SANS}" font-size="9">Works in Fog, Dark &amp; Contact</text>'
        f'<rect x="24" y="380" width="592" height="28" rx="5" fill="{SAND}" stroke="{LINE}"/>'
        f'<text x="320" y="398" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.2">CAMERA · RADAR · LASER · TOUCH · SOUND → ONE SHARED 64-NUMBER SUMMARY</text>'
    )

    return _svg_shell(
        pid,
        "Five-Sense Input Stack to 64-Number Summary",
        "2.5D Isometric Cutaway · Plate 08",
        subtitle,
        ESPRESSO,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 9. iso_bio_wetlab
# ---------------------------------------------------------------------------

def _render_iso_bio_wetlab(subtitle: str = "") -> str:
    pid = "iso_bio_wetlab"
    ox, oy, sc = 285.0, 265.0, 22.0
    parts: list[str] = []

    # Left: Design Planner Slab (3-tone house-kit paper)
    parts.append(_iso_box(-6.0, -1.6, 0.0, 3.0, 3.2, 1.4, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.1))
    m1 = _iso_pt(-4.8, -0.4, 2.3, ox, oy, sc)
    m2 = _iso_pt(-3.9, 0.5, 2.8, ox, oy, sc)
    m3 = _iso_pt(-4.5, 0.9, 1.9, ox, oy, sc)
    parts.append(
        f'<line x1="{m1[0]}" y1="{m1[1]}" x2="{m2[0]}" y2="{m2[1]}" stroke="{INK}" stroke-width="1.8"/>'
        f'<line x1="{m2[0]}" y1="{m2[1]}" x2="{m3[0]}" y2="{m3[1]}" stroke="{QUIET}" stroke-width="1.8"/>'
        f'<line x1="{m1[0]}" y1="{m1[1]}" x2="{m3[0]}" y2="{m3[1]}" stroke="{MUTE}" stroke-width="1.8"/>'
        f'<circle cx="{m1[0]}" cy="{m1[1]}" r="5.5" fill="{ESPRESSO}" stroke="{CARD}" stroke-width="1.2"/>'
        f'<circle cx="{m2[0]}" cy="{m2[1]}" r="6.5" fill="{CARD}" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="{m3[0]}" cy="{m3[1]}" r="5" fill="{SAND}" stroke="{INK}" stroke-width="1.2"/>'
    )

    # Center: Tiny Fluid Channels Chip (3-tone house-kit paper)
    parts.append(_iso_box(-1.2, -1.8, 0.0, 3.8, 3.6, 0.65, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.1))
    ch_pts = [
        _iso_pt(-0.6, -1.0, 0.68, ox, oy, sc),
        _iso_pt(1.8, -1.0, 0.68, ox, oy, sc),
        _iso_pt(1.8, -0.1, 0.68, ox, oy, sc),
        _iso_pt(-0.4, -0.1, 0.68, ox, oy, sc),
        _iso_pt(-0.4, 0.8, 0.68, ox, oy, sc),
        _iso_pt(2.0, 0.8, 0.68, ox, oy, sc),
    ]
    ch_d = "M " + " L ".join(f"{px},{py}" for px, py in ch_pts)
    parts.append(
        f'<path d="{ch_d}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="{ch_pts[0][0]}" cy="{ch_pts[0][1]}" r="3.8" fill="{MUTE}"/>'
        f'<circle cx="{ch_pts[-1][0]}" cy="{ch_pts[-1][1]}" r="3.8" fill="{INK}"/>'
    )

    # Right: Real Lab Test Bench (3-tone house-kit paper)
    parts.append(_iso_box(4.2, -1.6, 0.0, 3.0, 3.2, 1.4, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.1))
    parts.append(_iso_box(5.2, -1.0, 1.4, 0.8, 0.8, 2.2, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.0))

    a1_s = _iso_pt(-2.9, 0.0, 0.8, ox, oy, sc)
    a1_e = _iso_pt(-1.3, 0.0, 0.8, ox, oy, sc)
    a2_s = _iso_pt(2.7, 0.0, 0.8, ox, oy, sc)
    a2_e = _iso_pt(4.1, 0.0, 0.8, ox, oy, sc)
    parts.append(
        f'<line x1="{a1_s[0]}" y1="{a1_s[1]}" x2="{a1_e[0]}" y2="{a1_e[1]}" stroke="{INK}" stroke-width="2.2"/>'
        f'<line x1="{a2_s[0]}" y1="{a2_s[1]}" x2="{a2_e[0]}" y2="{a2_e[1]}" stroke="{INK}" stroke-width="2.2"/>'
    )

    # ONE focal element: Real Lab Feedback Return Loop (Rust + Rust-Wash)
    parts.append(
        f'<path d="M 488 318 C 460 364, 180 364, 140 288" fill="none" stroke="{RUST}" stroke-width="2.4" stroke-dasharray="5 3"/>'
        f'<polygon points="138,283 135,294 145,291" fill="{RUST}"/>'
        f'<rect x="224" y="338" width="196" height="22" rx="11" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1"/>'
        f'<text x="322" y="352.5" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">4. UPDATE FROM REAL LAB RESULT</text>'
    )

    parts.append(
        f'<text x="128" y="94" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">1. DESIGN</text>'
        f'<text x="128" y="109" text-anchor="middle" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9.4">Pick Top Candidates</text>'
        f'<text x="312" y="94" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">2. TINY FLUID CHANNELS</text>'
        f'<text x="312" y="109" text-anchor="middle" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9.4">Run Many Tiny Drops</text>'
        f'<text x="502" y="94" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">3. REAL LAB TEST</text>'
        f'<text x="502" y="109" text-anchor="middle" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9.4">Measure Pass or Fail</text>'
        f'<rect x="24" y="380" width="592" height="28" rx="5" fill="{SAND}" stroke="{LINE}"/>'
        f'<text x="320" y="398" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.2">WALL FIXED: SLOW FEEDBACK · EVERY REAL LAB TEST UPDATES THE NEXT DESIGN</text>'
    )

    return _svg_shell(
        pid,
        "Closed-Loop Design & Wet-Lab Test Bench",
        "2.5D Isometric Cutaway · Plate 09",
        subtitle,
        ESPRESSO,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 10. iso_software_factory
# ---------------------------------------------------------------------------

def _render_iso_software_factory(subtitle: str = "") -> str:
    pid = "iso_software_factory"
    ox, oy, sc = 278.0, 266.0, 21.0
    parts: list[str] = []

    # Stage 1: Code Map Slab (3-tone house-kit paper)
    parts.append(_iso_box(-6.6, -1.6, 0.0, 2.8, 3.2, 1.5, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.1))
    g1 = _iso_pt(-5.8, -0.6, 1.6, ox, oy, sc)
    g2 = _iso_pt(-4.6, -0.4, 1.6, ox, oy, sc)
    g3 = _iso_pt(-5.2, 0.6, 1.6, ox, oy, sc)
    parts.append(
        f'<line x1="{g1[0]}" y1="{g1[1]}" x2="{g2[0]}" y2="{g2[1]}" stroke="{INK}" stroke-width="1.5"/>'
        f'<line x1="{g2[0]}" y1="{g2[1]}" x2="{g3[0]}" y2="{g3[1]}" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="{g1[0]}" cy="{g1[1]}" r="3.5" fill="{INK}"/>'
        f'<circle cx="{g2[0]}" cy="{g2[1]}" r="3.5" fill="{INK}"/>'
        f'<circle cx="{g3[0]}" cy="{g3[1]}" r="3.5" fill="{MUTE}"/>'
    )

    # Stage 2: Locked Test Box (3-tone inner runner + crisp ink outer cage)
    parts.append(_iso_box(-1.6, -1.2, 0.3, 2.4, 2.4, 1.6, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.0))
    parts.append(_iso_box(-2.1, -1.7, 0.0, 3.4, 3.4, 2.6, ox, oy, sc, "none", "none", "none", INK, 1.5, 0.9))

    # ONE focal element: Stage 3 Pass/Fail Rule Gate (rust-wash + rust highlight)
    parts.append(_iso_box(3.2, -1.8, 0.0, 1.0, 3.6, 3.4, ox, oy, sc, RUST_WASH, RUST, FACE_RIGHT, RUST, 1.3))

    # Stage 4: Signed Release Slab (3-tone house-kit paper)
    parts.append(_iso_box(5.6, -1.4, 0.0, 2.4, 2.8, 1.5, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.1))

    f1 = (_iso_pt(-3.7, 0.0, 0.9, ox, oy, sc), _iso_pt(-2.1, 0.0, 0.9, ox, oy, sc))
    f2 = (_iso_pt(1.3, 0.0, 1.2, ox, oy, sc), _iso_pt(3.1, 0.0, 1.2, ox, oy, sc))
    f3 = (_iso_pt(4.3, 0.0, 1.2, ox, oy, sc), _iso_pt(5.5, 0.0, 1.2, ox, oy, sc))
    for p_start, p_end in (f1, f2, f3):
        parts.append(f'<line x1="{p_start[0]}" y1="{p_start[1]}" x2="{p_end[0]}" y2="{p_end[1]}" stroke="{INK}" stroke-width="2.2"/>')

    rej_s = _iso_pt(3.7, 1.8, 0.6, ox, oy, sc)
    parts.append(
        f'<line x1="{rej_s[0]}" y1="{rej_s[1]}" x2="{rej_s[0] - 18}" y2="{rej_s[1] + 36}" stroke="{RUST}" stroke-width="2" stroke-dasharray="3 2"/>'
        f'<text x="{rej_s[0] - 20}" y="{rej_s[1] + 50}" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">FAIL → RETRY</text>'
    )

    parts.append(
        f'<text x="108" y="94" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">CODE MAP</text>'
        f'<text x="108" y="109" text-anchor="middle" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9.2">Saved Context</text>'
        f'<text x="270" y="94" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">LOCKED TEST BOX</text>'
        f'<text x="270" y="109" text-anchor="middle" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9.2">0 Host Keys Inside</text>'
        f'<text x="412" y="94" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">PASS/FAIL RULE</text>'
        f'<text x="412" y="109" text-anchor="middle" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9.2">Build + Real Tests</text>'
        f'<text x="540" y="94" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">SIGNED RELEASE</text>'
        f'<text x="540" y="109" text-anchor="middle" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9.2">Checked &amp; Logged</text>'
        f'<rect x="24" y="380" width="592" height="28" rx="5" fill="{SAND}" stroke="{LINE}"/>'
        f'<text x="320" y="398" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.2">HARD SAFETY WALL · NO UNCHECKED CODE CAN REACH LIVE USERS</text>'
    )

    return _svg_shell(
        pid,
        "Code Map → Locked Test Box → Signed Release",
        "2.5D Isometric Cutaway · Plate 10",
        subtitle,
        ESPRESSO,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 11. iso_world_robotics
# ---------------------------------------------------------------------------

def _render_iso_world_robotics(subtitle: str = "") -> str:
    pid = "iso_world_robotics"
    ox, oy, sc = 276.0, 272.0, 22.0
    parts: list[str] = []

    # Left Dual-Layer Slab: Exact Contact Physics (Bottom) + Motion Predictor (Top) in 3-tone paper
    parts.append(_iso_box(-5.6, -1.8, 0.0, 4.4, 3.6, 1.1, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.1))
    parts.append(_iso_box(-5.6, -1.8, 1.8, 4.4, 3.6, 1.1, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.1))
    for px_o, py_o in [(-5.0, -1.2), (-1.8, -1.2), (-5.0, 1.2), (-1.8, 1.2)]:
        p_bot = _iso_pt(px_o, py_o, 1.1, ox, oy, sc)
        p_top = _iso_pt(px_o, py_o, 1.8, ox, oy, sc)
        parts.append(f'<line x1="{p_bot[0]}" y1="{p_bot[1]}" x2="{p_top[0]}" y2="{p_top[1]}" stroke="{LINE_STRONG}" stroke-width="1.8"/>')

    # Right: Robot Base Platform + Arm Pedestal in 3-tone paper
    parts.append(_iso_box(2.2, -1.8, 0.0, 4.2, 3.6, 0.7, ox, oy, sc, SAND, FACE_LEFT, FACE_RIGHT, INK, 1.1))
    parts.append(_iso_box(3.5, -0.6, 0.7, 1.4, 1.4, 0.9, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.0))

    j0 = _iso_pt(4.2, 0.1, 1.6, ox, oy, sc)
    j1 = _iso_pt(3.6, -0.4, 3.8, ox, oy, sc)
    j2 = _iso_pt(5.4, 0.6, 4.4, ox, oy, sc)
    j3 = _iso_pt(5.9, 1.0, 2.7, ox, oy, sc)
    parts.append(
        f'<line x1="{j0[0]}" y1="{j0[1]}" x2="{j1[0]}" y2="{j1[1]}" stroke="{ESPRESSO}" stroke-width="8.5" stroke-linecap="round"/>'
        f'<line x1="{j1[0]}" y1="{j1[1]}" x2="{j2[0]}" y2="{j2[1]}" stroke="{MUTE}" stroke-width="7" stroke-linecap="round"/>'
        f'<line x1="{j2[0]}" y1="{j2[1]}" x2="{j3[0]}" y2="{j3[1]}" stroke="{QUIET}" stroke-width="4.8" stroke-linecap="round"/>'
        f'<circle cx="{j0[0]}" cy="{j0[1]}" r="6.5" fill="{FACE_TOP}" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="{j1[0]}" cy="{j1[1]}" r="6" fill="{FACE_LEFT}" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="{j2[0]}" cy="{j2[1]}" r="5.5" fill="{FACE_RIGHT}" stroke="{INK}" stroke-width="1.5"/>'
        # ONE focal element: Force-Limited Gripper Contact Ring + 1,000 Checks/s Feedback Loop
        f'<circle cx="{j3[0]}" cy="{j3[1]}" r="10.5" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1.5" stroke-dasharray="3 2"/>'
        f'<circle cx="{j3[0]}" cy="{j3[1]}" r="4.2" fill="{RUST}"/>'
    )

    cmd_s = _iso_pt(-1.1, 0.0, 2.3, ox, oy, sc)
    cmd_e = _iso_pt(2.8, -0.2, 2.3, ox, oy, sc)
    parts.append(
        f'<line x1="{cmd_s[0]}" y1="{cmd_s[1]}" x2="{cmd_e[0]}" y2="{cmd_e[1]}" stroke="{INK}" stroke-width="2.2"/>'
        f'<polygon points="{cmd_e[0] + 2},{cmd_e[1]} {cmd_e[0] - 7},{cmd_e[1] - 4} {cmd_e[0] - 7},{cmd_e[1] + 4}" fill="{INK}"/>'
        f'<path d="M 466 322 C 412 362, 232 362, 184 316" fill="none" stroke="{RUST}" stroke-width="2.2" stroke-dasharray="5 3"/>'
        f'<polygon points="180,312 183,322 191,316" fill="{RUST}"/>'
        f'<rect x="234" y="338" width="192" height="22" rx="11" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1"/>'
        f'<text x="330" y="352.5" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">1,000 FORCE CHECKS / SECOND</text>'
    )

    parts.append(
        f'<rect x="24" y="74" width="198" height="58" rx="6" fill="{CARD}" stroke="{LINE_STRONG}" stroke-width="1.1"/>'
        f'<text x="34" y="92" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">PHYSICS + PREDICTOR</text>'
        f'<text x="34" y="108" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">Motion Plan + Exact Contact</text>'
        f'<text x="34" y="122" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9">Blocks Impossible Moves</text>'
        f'<rect x="434" y="74" width="182" height="58" rx="6" fill="{CARD}" stroke="{LINE_STRONG}" stroke-width="1.1"/>'
        f'<text x="444" y="92" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">ROBOT ARM LOOP</text>'
        f'<text x="444" y="108" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">Force-Limited Gripper</text>'
        f'<text x="444" y="122" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9">Safe Touch on Real Parts</text>'
        f'<rect x="24" y="380" width="592" height="28" rx="5" fill="{SAND}" stroke="{LINE}"/>'
        f'<text x="320" y="398" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.2">EXACT CONTACT RULES STOP FAKE MOTION PLANS BEFORE THE ARM MOVES</text>'
    )

    return _svg_shell(
        pid,
        "Exact Contact Physics + Motion Predictor Loop",
        "2.5D Isometric Cutaway · Plate 11",
        subtitle,
        ESPRESSO,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 12. iso_silicon_roofline
# ---------------------------------------------------------------------------

def _render_iso_silicon_roofline(subtitle: str = "") -> str:
    pid = "iso_silicon_roofline"
    ox, oy, sc = 278.0, 276.0, 22.0
    parts: list[str] = []

    # Base board (quiet sand ground)
    parts.append(_iso_box(-6.2, -2.4, -0.45, 13.8, 5.2, 0.45, ox, oy, sc, SAND, FACE_LEFT, FACE_RIGHT, LINE_STRONG, 1.0))

    # Left: Slow Main Chip Memory Stack (4 layers in 3-tone paper)
    for layer in range(4):
        lz = layer * 0.62
        parts.append(_iso_box(-5.5, -1.6, lz, 3.0, 3.4, 0.48, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.0))

    # ONE focal element: Narrow Wire Bridge (Slow Wire Wall in Rust-Wash / Rust)
    parts.append(_iso_box(-2.4, -0.35, 0.1, 2.8, 0.7, 0.25, ox, oy, sc, RUST_WASH, RUST, RUST, INK, 1.1))

    # Right: Chip Die with Fast Local Memory + Math Units (3-tone house-kit paper)
    parts.append(_iso_box(0.5, -1.9, 0.0, 6.2, 4.0, 0.5, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 1.1))

    for row in range(2):
        for col_i in range(3):
            tx = 1.0 + col_i * 1.85
            ty = -1.4 + row * 1.75
            # Fast local memory tile (3-tone paper)
            parts.append(_iso_box(tx, ty, 0.5, 0.7, 1.3, 0.65, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, INK, 0.85))
            # Math unit right beside it (espresso-anchored block)
            parts.append(_iso_box(tx + 0.8, ty, 0.5, 0.8, 1.3, 1.05, ox, oy, sc, SAND, LINE_STRONG, MUTE, INK, 0.85))

    parts.append(
        f'<rect x="24" y="74" width="188" height="58" rx="6" fill="{CARD}" stroke="{LINE_STRONG}" stroke-width="1.1"/>'
        f'<text x="34" y="92" fill="{MUTE}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">SLOW MAIN MEMORY</text>'
        f'<text x="34" y="108" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">Long Trip Over Narrow Wire</text>'
        f'<text x="34" y="122" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9">Math Units Wait for Numbers</text>'
        f'<rect x="422" y="74" width="194" height="58" rx="6" fill="{CARD}" stroke="{LINE_STRONG}" stroke-width="1.1"/>'
        f'<text x="432" y="92" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">FAST LOCAL MEMORY</text>'
        f'<text x="432" y="108" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">Local Reuse → 8× Less Power</text>'
        f'<text x="432" y="122" fill="{QUIET}" font-family="{FONT_SANS}" font-size="9">Keeps Math Units Busy</text>'
        f'<rect x="218" y="218" width="112" height="20" rx="10" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1.1"/>'
        f'<text x="274" y="231" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700">SLOW WIRE WALL</text>'
        f'<rect x="24" y="380" width="592" height="28" rx="5" fill="{SAND}" stroke="{LINE}"/>'
        f'<rect x="38" y="390" width="12" height="8" rx="2" fill="{FACE_LEFT}" stroke="{INK}"/><text x="56" y="398" fill="{INK}" font-family="{FONT_SANS}" font-size="10">Slow Main Memory</text>'
        f'<rect x="182" y="390" width="12" height="8" rx="2" fill="{FACE_TOP}" stroke="{INK}"/><text x="200" y="398" fill="{INK}" font-family="{FONT_SANS}" font-size="10">Fast Local Memory</text>'
        f'<rect x="332" y="390" width="12" height="8" rx="2" fill="{LINE_STRONG}" stroke="{INK}"/><text x="350" y="398" fill="{INK}" font-family="{FONT_SANS}" font-size="10">Math Units</text>'
        f'<text x="602" y="398" text-anchor="end" fill="{RUST}" font-family="{FONT_MONO}" font-size="9" font-weight="700">SLOW WIRES WALL</text>'
    )

    return _svg_shell(
        pid,
        "Slow Main Chip Memory vs. Fast Local Memory",
        "2.5D Isometric Cutaway · Plate 12",
        subtitle,
        RUST,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 13. graph_test_time_voting (NEW)
# ---------------------------------------------------------------------------

def _render_graph_test_time_voting(subtitle: str = "") -> str:
    pid = "graph_test_time_voting"
    # Left panel: Voting Curve (1 try 43% -> 2 tries 47% -> 4 tries 53% -> 8 tries 57%)
    # Plot box: x=62..374, y=94..316 (y=316 is 35%, y=94 is 65%)
    def _vy(pct: float) -> float:
        return round(316.0 - ((pct - 35.0) / 30.0) * 222.0, 1)

    pts = [
        (92, 43.0, "1 try"),
        (178, 47.0, "2 tries"),
        (264, 53.0, "4 tries"),
        (350, 57.0, "8 tries"),
    ]
    grid_parts: list[str] = []
    for pct in (40, 45, 50, 55, 60):
        gy = _vy(pct)
        grid_parts.append(
            f'<line x1="62" y1="{gy}" x2="374" y2="{gy}" stroke="{GRID_LINE}" stroke-width="1" stroke-dasharray="3 3"/>'
            f'<text x="54" y="{gy + 3.5}" text-anchor="end" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9">{pct}%</text>'
        )

    line_d = "M " + " L ".join(f"{px},{_vy(pct)}" for px, pct, _ in pts)
    area_d = line_d + f" L {pts[-1][0]},316 L {pts[0][0]},316 Z"

    dot_parts: list[str] = []
    for idx, (px, pct, lbl) in enumerate(pts):
        py = _vy(pct)
        col = RUST if idx == 3 else ESPRESSO
        dot_parts.append(
            f'<circle cx="{px}" cy="{py}" r="5.5" fill="{col}" stroke="{PAPER}" stroke-width="1.5"/>'
            f'<text x="{px}" y="{py - 11}" text-anchor="middle" fill="{col}" font-family="{FONT_MONO}" font-size="9.8" font-weight="700">{int(pct)}%</text>'
            f'<text x="{px}" y="334" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="9.5" font-weight="600">{lbl}</text>'
        )

    # Right panel: Pass/Fail Group Average (3 pass / 5 fail = 0.375)
    tiles: list[str] = []
    for i in range(8):
        col_i = i % 4
        row_i = i // 4
        tx = 418 + col_i * 46
        ty = 138 + row_i * 48
        is_pass = i < 3
        fill = RUST if is_pass else LATTE_DEEP
        ink = PAPER if is_pass else COCOA_DARK
        tag = "PASS" if is_pass else "FAIL"
        tiles.append(
            f'<rect x="{tx}" y="{ty}" width="40" height="38" rx="5" fill="{fill}" stroke="{ESPRESSO}" stroke-width="0.9"/>'
            f'<text x="{tx + 20}" y="{ty + 22.5}" text-anchor="middle" fill="{ink}" font-family="{FONT_MONO}" font-size="8.6" font-weight="700">{tag}</text>'
        )

    body = (
        f'<text x="62" y="78" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">VOTING CURVE: MORE TRIES LIFT RIGHT ANSWERS</text>'
        f'<rect x="62" y="90" width="312" height="226" rx="4" fill="{PAPER}" stroke="{BORDER}" stroke-width="1.1"/>'
        + "".join(grid_parts)
        + f'<path d="{area_d}" fill="{CREMA}" opacity="0.22"/>'
        + f'<path d="{line_d}" fill="none" stroke="{ESPRESSO}" stroke-width="2.6" stroke-linejoin="round"/>'
        + "".join(dot_parts)
        + f'<text x="218" y="356" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="10">Extra Tries Spent Before Picking Final Answer</text>'
        # Right panel
        + f'<rect x="402" y="90" width="214" height="266" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.2"/>'
        + f'<text x="418" y="112" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">8-TRY GROUP SCORE</text>'
        + f'<text x="418" y="128" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9.5">3 pass + 5 fail in one test group</text>'
        + "".join(tiles)
        + f'<rect x="418" y="244" width="182" height="96" rx="6" fill="{PAPER}" stroke="{RUST}" stroke-width="1.1"/>'
        + f'<text x="509" y="266" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">GROUP AVERAGE</text>'
        + f'<text x="509" y="302" text-anchor="middle" fill="{RUST}" font-family="{FONT_DISPLAY}" font-size="28" font-weight="700">0.375</text>'
        + f'<text x="509" y="324" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="9.2">3 / 8 = +0.625 pass, -0.375 fail</text>'
        # Footer
        + f'<rect x="24" y="378" width="592" height="28" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        + f'<text x="320" y="396" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.2">Extra tries turn a 43% single guess into 57% checked agreement — but only when a clear check exists.</text>'
    )
    return _svg_shell(
        pid,
        "Plain-Math Voting Curve & Group Average",
        "Extra Tries · Plate 13",
        subtitle,
        RUST,
        body,
    )


# ---------------------------------------------------------------------------
# 14. graph_overtraining_budget (NEW)
# ---------------------------------------------------------------------------

def _render_graph_overtraining_budget(subtitle: str = "") -> str:
    pid = "graph_overtraining_budget"
    # Plot box: x=76..594 (518px), y=88..324 (236px)
    # X-axis: Millions of live answers (0M to 500M)
    # Y-axis: Total Spend (Training + Live Answers)
    # 70B short-trained: starts lower at x=0 (y=292), rises steeply to y=104 at 500M
    # 7B trained 10x longer: starts higher at x=0 (y=240), rises gently to y=194 at 500M
    # Crossover around x=240 (~160M live answers)
    grid_lines: list[str] = []
    for idx, lbl in enumerate(("0M", "125M", "250M", "375M", "500M")):
        gx = 76 + idx * 129.5
        grid_lines.append(
            f'<line x1="{gx}" y1="88" x2="{gx}" y2="324" stroke="{GRID_LINE}" stroke-width="1"/>'
            f'<text x="{gx}" y="340" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9">{lbl}</text>'
        )
    for gy, ylbl in [(324, "$0"), (265, "Low"), (206, "Med"), (147, "High"), (88, "Peak")]:
        grid_lines.append(
            f'<line x1="76" y1="{gy}" x2="594" y2="{gy}" stroke="{GRID_LINE}" stroke-width="1" stroke-dasharray="3 3"/>'
            f'<text x="68" y="{gy + 3.5}" text-anchor="end" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="8.8">{ylbl}</text>'
        )

    # Crossover coordinates:
    # Line A (70B short-trained): (76, 294) -> (594, 102)
    # Line B (7B trained 10x):    (76, 240) -> (594, 196)
    # Solve intersection: 294 - 192*t = 240 - 44*t => 54 = 148*t => t = 0.365 => x=265, y=224
    cross_x, cross_y = 265, 224

    body = (
        f'<rect x="76" y="88" width="518" height="236" rx="4" fill="{PAPER}" stroke="{BORDER}" stroke-width="1.2"/>'
        # Shaded savings region after crossover
        f'<polygon points="{cross_x},{cross_y} 594,102 594,196" fill="{RUST_WASH}" opacity="0.72"/>'
        + "".join(grid_lines)
        # 70B short-trained line (Espresso dashed)
        + f'<line x1="76" y1="294" x2="594" y2="102" stroke="{ESPRESSO}" stroke-width="2.6" stroke-dasharray="6 4"/>'
        # 7B 10x trained line (Rust solid)
        + f'<line x1="76" y1="240" x2="594" y2="196" stroke="{RUST}" stroke-width="3"/>'
        # Crossover marker
        + f'<line x1="{cross_x}" y1="88" x2="{cross_x}" y2="324" stroke="{RUST}" stroke-width="1.2" stroke-dasharray="3 3"/>'
        + f'<circle cx="{cross_x}" cy="{cross_y}" r="6" fill="{RUST}" stroke="{PAPER}" stroke-width="1.8"/>'
        + f'<rect x="{cross_x - 64}" y="100" width="128" height="24" rx="12" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1"/>'
        + f'<text x="{cross_x}" y="115.5" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">COST CROSSOVER</text>'
        # Direct curve labels
        + f'<text x="462" y="132" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">70B Short-Trained</text>'
        + f'<text x="462" y="145" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Cheap to train, costly live</text>'
        + f'<text x="424" y="226" fill="{RUST}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">7B Trained 10× Longer</text>'
        + f'<text x="424" y="239" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="9">Higher upfront, cheap live</text>'
        # Axis labels
        + f'<text x="335" y="362" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="10.8" font-weight="600">Total Live Answers Served (Millions)</text>'
        + f'<text x="26" y="206" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="10.8" font-weight="600" transform="rotate(-90 26 206)">Total Cost (Train + Serve)</text>'
        # Footer
        + f'<rect x="24" y="378" width="592" height="28" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        + f'<text x="320" y="396" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.2">At high live volume, training a smaller model 10× longer wins on total cost.</text>'
    )
    return _svg_shell(
        pid,
        "Total Cost Crossover: 70B Short vs. 7B Long",
        "Training Budget · Plate 14",
        subtitle,
        ESPRESSO,
        body,
    )


# ---------------------------------------------------------------------------
# 15. graph_delay_rerun_trap (NEW)
# ---------------------------------------------------------------------------

def _render_graph_delay_rerun_trap(subtitle: str = "") -> str:
    pid = "graph_delay_rerun_trap"
    # 7 two-hour slots across 14 hours: x=106..596 -> each slot 68px wide + 2px gap
    slot_w = 66
    gap = 4
    start_x = 108

    hour_headers: list[str] = []
    for s in range(7):
        sx = start_x + s * (slot_w + gap)
        hour_headers.append(
            f'<text x="{sx + slot_w / 2}" y="86" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="8.8">H{s * 2}–{(s + 1) * 2}</text>'
        )

    # Track A: Dead-End Trap (5 tiny tweaks in one dead end, then run out of time)
    trap_slots = [
        ("Tweak 1", LATTE_DEEP, ESPRESSO_DEEP),
        ("Tweak 2", LATTE_DEEP, ESPRESSO_DEEP),
        ("Tweak 3", LATTE_DEEP, ESPRESSO_DEEP),
        ("Tweak 4", LATTE_DEEP, ESPRESSO_DEEP),
        ("Tweak 5", LATTE_DEEP, ESPRESSO_DEEP),
        ("Still Bad", ESPRESSO, CREAM_CANVAS),
        ("No Time", ESPRESSO_DEEP, CREAM_CANVAS),
    ]
    # Track B: Early Switch (2 checks, switch to new idea at Hour 4, pass by Hour 10)
    switch_slots = [
        ("Idea A", LATTE, ESPRESSO_DEEP),
        ("Fails Check", ESPRESSO, CREAM_CANVAS),
        ("Switch → B", RUST, PAPER),
        ("Refine B", CREMA_LIGHT, ESPRESSO_DEEP),
        ("Pass Check", RUST_WASH, RUST),
        ("Verify", CREMA, ESPRESSO_DEEP),
        ("Shipped", ESPRESSO, CREAM_CANVAS),
    ]

    rows: list[str] = []
    for s, (lbl, fill, ink) in enumerate(trap_slots):
        sx = start_x + s * (slot_w + gap)
        rows.append(
            f'<rect x="{sx}" y="114" width="{slot_w}" height="62" rx="5" fill="{fill}" stroke="{BORDER}" stroke-width="1"/>'
            f'<text x="{sx + slot_w / 2}" y="143" text-anchor="middle" fill="{ink}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700">{lbl}</text>'
            f'<text x="{sx + slot_w / 2}" y="160" text-anchor="middle" fill="{ink}" font-family="{FONT_MONO}" font-size="8" opacity="0.8">2h wait</text>'
        )

    for s, (lbl, fill, ink) in enumerate(switch_slots):
        sx = start_x + s * (slot_w + gap)
        stroke = RUST if fill in (RUST, RUST_WASH) else BORDER
        rows.append(
            f'<rect x="{sx}" y="244" width="{slot_w}" height="62" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
            f'<text x="{sx + slot_w / 2}" y="273" text-anchor="middle" fill="{ink}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700">{lbl}</text>'
            f'<text x="{sx + slot_w / 2}" y="290" text-anchor="middle" fill="{ink}" font-family="{FONT_MONO}" font-size="8" opacity="0.85">2h slot</text>'
        )

    # Early switch callout arrow at slot 2
    sw_x = start_x + 2 * (slot_w + gap) + slot_w / 2

    body = (
        f'<text x="24" y="86" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">14-HOUR DAY</text>'
        + "".join(hour_headers)
        # Track A label
        + f'<text x="24" y="138" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Dead-End</text>'
        + f'<text x="24" y="153" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9.2">5 tiny tweaks</text>'
        + f'<text x="24" y="167" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9.2">in 1 bad path</text>'
        # Track B label
        + f'<text x="24" y="268" fill="{RUST}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Early Switch</text>'
        + f'<text x="24" y="283" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="9.2">Drop dead end</text>'
        + f'<text x="24" y="297" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="9.2">at Hour 4</text>'
        + "".join(rows)
        # Divider + Switch callout
        + f'<line x1="24" y1="208" x2="616" y2="208" stroke="{GRID_LINE}" stroke-width="1" stroke-dasharray="4 3"/>'
        + f'<rect x="{sw_x - 74}" y="196" width="148" height="22" rx="11" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1"/>'
        + f'<text x="{sw_x}" y="210.5" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700">EARLY SWITCH SAVES 10 HOURS</text>'
        # Outcome strip
        + f'<rect x="108" y="324" width="486" height="36" rx="6" fill="{PAPER}" stroke="{BORDER}"/>'
        + f'<text x="122" y="346" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10" font-weight="700">5 tiny tweaks burn 10 hours (71% of the day) before testing a second idea.</text>'
        # Footer
        + f'<rect x="24" y="378" width="592" height="28" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        + f'<text x="320" y="396" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="9.2">SLOW FEEDBACK WALL · EACH 2-HOUR TEST COSTS A FULL SLOT YOU CANNOT BUY BACK</text>'
    )
    return _svg_shell(
        pid,
        "14-Hour Slow-Feedback Budget: 7 Two-Hour Slots",
        "Feedback Delay · Plate 15",
        subtitle,
        RUST,
        body,
    )


# ---------------------------------------------------------------------------
# 16. diagram_verifier_proxy_gap (NEW)
# ---------------------------------------------------------------------------

def _render_diagram_verifier_proxy_gap(subtitle: str = "") -> str:
    pid = "diagram_verifier_proxy_gap"
    # Two side-by-side panels:
    # Left: Loose Length Score (5-paragraph wrong answer gets 5; 1-paragraph right answer gets 1)
    # Right: Strict Pass/Fail Check (5-paragraph wrong answer gets 0; 1-paragraph right answer gets PASS)
    body = (
        # Left Card: Loose Score Rule
        f'<rect x="28" y="78" width="280" height="282" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<rect x="28" y="78" width="280" height="30" rx="8" fill="{ESPRESSO}"/>'
        f'<text x="168" y="97" text-anchor="middle" fill="{CREAM_CANVAS}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">LOOSE SCORE (REWARDS LENGTH)</text>'
        # Baseline y=288
        f'<line x1="56" y1="288" x2="282" y2="288" stroke="{BORDER}" stroke-width="1.2"/>'
        # Bar 1: 5-paragraph wrong answer -> score 5 (height 140)
        f'<rect x="82" y="148" width="68" height="140" rx="4" fill="{RUST}" stroke="{ESPRESSO_DEEP}" stroke-width="1"/>'
        f'<text x="116" y="139" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="11" font-weight="700">Score: 5</text>'
        f'<text x="116" y="220" text-anchor="middle" fill="{PAPER}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700">WRONG</text>'
        f'<text x="116" y="306" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700">5-Paragraph</text>'
        f'<text x="116" y="320" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Wrong Answer</text>'
        # Bar 2: 1-paragraph right answer -> score 1 (height 28)
        f'<rect x="190" y="260" width="68" height="28" rx="4" fill="{CREMA}" stroke="{ESPRESSO}" stroke-width="1"/>'
        f'<text x="224" y="251" text-anchor="middle" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="11" font-weight="700">Score: 1</text>'
        f'<text x="224" y="306" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700">1-Paragraph</text>'
        f'<text x="224" y="320" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Right Answer</text>'
        f'<text x="168" y="346" text-anchor="middle" fill="{RUST}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">WRONG WINNER PICKED</text>'

        # Right Card: Strict Check Rule
        f'<rect x="332" y="78" width="280" height="282" rx="8" fill="{PAPER}" stroke="{ESPRESSO}" stroke-width="1.4"/>'
        f'<rect x="332" y="78" width="280" height="30" rx="8" fill="{RUST}"/>'
        f'<text x="472" y="97" text-anchor="middle" fill="{PAPER}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">STRICT CHECK (PASS / FAIL)</text>'
        f'<line x1="360" y1="288" x2="586" y2="288" stroke="{BORDER}" stroke-width="1.2"/>'
        # Bar 1: 5-paragraph wrong -> 0 (FAIL)
        f'<rect x="386" y="274" width="68" height="14" rx="3" fill="{LATTE_DEEP}" stroke="{COCOA_MUTED}" stroke-width="1"/>'
        f'<text x="420" y="264" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700">FAIL (0)</text>'
        f'<text x="420" y="306" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700">5-Paragraph</text>'
        f'<text x="420" y="320" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Wrong Answer</text>'
        # Bar 2: 1-paragraph right -> PASS (100%)
        f'<rect x="494" y="148" width="68" height="140" rx="4" fill="{ESPRESSO}" stroke="{ESPRESSO_DEEP}" stroke-width="1"/>'
        f'<text x="528" y="139" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="11" font-weight="700">PASS (1)</text>'
        f'<text x="528" y="220" text-anchor="middle" fill="{CREAM_CANVAS}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700">RIGHT</text>'
        f'<text x="528" y="306" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700">1-Paragraph</text>'
        f'<text x="528" y="320" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9">Right Answer</text>'
        f'<text x="472" y="346" text-anchor="middle" fill="{ESPRESSO}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700">RIGHT ANSWER WINS</text>'

        # Footer
        f'<rect x="28" y="378" width="584" height="28" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        f'<text x="320" y="396" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.2">Bad Score Rule Wall: when a rule rewards length instead of truth, longer wrong answers beat short right ones.</text>'
    )
    return _svg_shell(
        pid,
        "Loose Score vs. Strict Check Bar Graph",
        "Score Rules · Plate 16",
        subtitle,
        RUST,
        body,
    )


# ---------------------------------------------------------------------------
# 17. diagram_data_collapse_loop (NEW)
# ---------------------------------------------------------------------------

def _render_diagram_data_collapse_loop(subtitle: str = "") -> str:
    pid = "diagram_data_collapse_loop"
    # Plot box: x=76..594, y=94..316 (y=316 is 0% rare cases left, y=94 is 100% rare cases intact)
    def _cy(pct: float) -> float:
        return round(316.0 - (pct / 100.0) * 222.0, 1)

    rounds = list(range(1, 11))
    # Self-copy loop: rare cases vanish steeply
    self_copy = [100, 74, 52, 35, 22, 13, 8, 5, 3, 2]
    # Outside-checked loop: rare cases stay intact
    checked = [100, 98, 96, 95, 94, 94, 93, 93, 92, 92]

    def _cx(r: int) -> float:
        return round(92.0 + (r - 1) * 53.5, 1)

    grid: list[str] = []
    for pct in (0, 25, 50, 75, 100):
        gy = _cy(pct)
        grid.append(
            f'<line x1="76" y1="{gy}" x2="594" y2="{gy}" stroke="{GRID_LINE}" stroke-width="1" stroke-dasharray="3 3"/>'
            f'<text x="68" y="{gy + 3.5}" text-anchor="end" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9">{pct}%</text>'
        )
    for r in rounds:
        rx = _cx(r)
        grid.append(
            f'<text x="{rx}" y="334" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9">R{r}</text>'
        )

    checked_d = "M " + " L ".join(f"{_cx(r)},{_cy(v)}" for r, v in zip(rounds, checked))
    copy_d = "M " + " L ".join(f"{_cx(r)},{_cy(v)}" for r, v in zip(rounds, self_copy))

    dots: list[str] = []
    for r, v in zip(rounds, checked):
        dots.append(f'<circle cx="{_cx(r)}" cy="{_cy(v)}" r="4" fill="{ESPRESSO}" stroke="{PAPER}" stroke-width="1.2"/>')
    for r, v in zip(rounds, self_copy):
        dots.append(f'<circle cx="{_cx(r)}" cy="{_cy(v)}" r="4" fill="{RUST}" stroke="{PAPER}" stroke-width="1.2"/>')

    body = (
        f'<rect x="76" y="88" width="518" height="228" rx="4" fill="{PAPER}" stroke="{BORDER}" stroke-width="1.2"/>'
        + "".join(grid)
        + f'<path d="{checked_d}" fill="none" stroke="{ESPRESSO}" stroke-width="2.8"/>'
        + f'<path d="{copy_d}" fill="none" stroke="{RUST}" stroke-width="2.8" stroke-dasharray="6 4"/>'
        + "".join(dots)
        # Direct curve labels
        + f'<rect x="364" y="114" width="214" height="36" rx="6" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1"/>'
        + f'<text x="374" y="130" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10" font-weight="700">Outside-Checked Loop (92% left)</text>'
        + f'<text x="374" y="143" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="8.8">Fresh real data keeps rare cases alive</text>'
        + f'<rect x="344" y="246" width="234" height="36" rx="6" fill="{RUST_WASH}" stroke="{RUST}" stroke-width="1"/>'
        + f'<text x="354" y="262" fill="{RUST}" font-family="{FONT_SANS}" font-size="10" font-weight="700">Self-Copy Loop (2% left by R10)</text>'
        + f'<text x="354" y="275" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="8.8">Copying own output erases rare cases</text>'
        # Axis labels
        + f'<text x="335" y="356" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600">Training Rounds (Round 1 → Round 10)</text>'
        + f'<text x="26" y="202" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600" transform="rotate(-90 26 202)">Rare Cases Still Intact (%)</text>'
        # Footer
        + f'<rect x="24" y="378" width="592" height="28" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        + f'<text x="320" y="396" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="9.2">RARE EXAMPLES WALL · WITHOUT REAL OUTSIDE CHECKS, RARE CASES DISAPPEAR</text>'
    )
    return _svg_shell(
        pid,
        "10-Round Self-Copy Loop vs. Outside-Checked Loop",
        "Rare Cases · Plate 17",
        subtitle,
        ESPRESSO,
        body,
    )


# ---------------------------------------------------------------------------
# 18. diagram_build_vs_buy_moat (NEW)
# ---------------------------------------------------------------------------

def _render_diagram_build_vs_buy_moat(subtitle: str = "") -> str:
    pid = "diagram_build_vs_buy_moat"
    # Three horizontal value layers stacked top to bottom
    body = (
        # Layer 1 (Top): Thin Chat Layer [Crowded]
        f'<rect x="44" y="82" width="552" height="76" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<rect x="44" y="82" width="12" height="76" rx="4" fill="{BORDER}"/>'
        f'<text x="72" y="106" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9" font-weight="700">LAYER 1 · THIN CHAT LAYER</text>'
        f'<text x="72" y="126" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="13.5" font-weight="700">Chat Boxes, Prompt Wrappers &amp; Quick Demos</text>'
        f'<text x="72" y="144" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="10">Easy to copy in a weekend; prices fall fast as rivals match features.</text>'
        f'<rect x="486" y="104" width="94" height="26" rx="13" fill="{PAPER}" stroke="{BORDER}"/>'
        f'<text x="533" y="120.5" text-anchor="middle" fill="{COCOA_MUTED}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">CROWDED</text>'

        # Down arrow
        f'<line x1="320" y1="158" x2="320" y2="174" stroke="{BORDER}" stroke-width="1.8"/>'
        f'<polygon points="320,176 315,169 325,169" fill="{BORDER}"/>'

        # Layer 2 (Middle): Shared Base Models [Commodity]
        f'<rect x="44" y="176" width="552" height="76" rx="8" fill="{LATTE_DEEP}" stroke="{COCOA_MUTED}" stroke-width="1.2"/>'
        f'<rect x="44" y="176" width="12" height="76" rx="4" fill="{COCOA_MUTED}"/>'
        f'<text x="72" y="200" fill="{COCOA_DARK}" font-family="{FONT_MONO}" font-size="9" font-weight="700">LAYER 2 · SHARED BASE MODELS</text>'
        f'<text x="72" y="220" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="13.5" font-weight="700">General Text, Vision &amp; Coding Models</text>'
        f'<text x="72" y="238" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="10">Heavy capital race; open weights and price cuts turn raw answers into utility.</text>'
        f'<rect x="486" y="198" width="94" height="26" rx="13" fill="{PAPER}" stroke="{COCOA_MUTED}"/>'
        f'<text x="533" y="214.5" text-anchor="middle" fill="{COCOA_DARK}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">COMMODITY</text>'

        # Down arrow
        f'<line x1="320" y1="252" x2="320" y2="268" stroke="{RUST}" stroke-width="2"/>'
        f'<polygon points="320,270 315,263 325,263" fill="{RUST}"/>'

        # Layer 3 (Bottom): Physical, Security & Check Layer [Lasting Value]
        f'<rect x="44" y="270" width="552" height="92" rx="8" fill="{ESPRESSO}" stroke="{ESPRESSO_DEEP}" stroke-width="1.4"/>'
        f'<rect x="44" y="270" width="12" height="92" rx="4" fill="{RUST}"/>'
        f'<text x="72" y="295" fill="{CREMA_LIGHT}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">LAYER 3 · PHYSICAL, SECURITY &amp; CHECK LAYER</text>'
        f'<text x="72" y="317" fill="{CREAM_CANVAS}" font-family="{FONT_SANS}" font-size="14" font-weight="700">Cooling, Local Memory, Locked Boxes &amp; Real Lab Checks</text>'
        f'<text x="72" y="338" fill="{CREMA}" font-family="{FONT_SANS}" font-size="10">Grounded in hard physics, real pass/fail tests, and signed audit logs.</text>'
        f'<rect x="468" y="298" width="112" height="28" rx="14" fill="{RUST}" stroke="{CREMA_LIGHT}" stroke-width="1"/>'
        f'<text x="524" y="315.5" text-anchor="middle" fill="{PAPER}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">LASTING VALUE</text>'

        # Footer
        f'<rect x="24" y="378" width="592" height="28" rx="5" fill="{LATTE}" stroke="{GRID_LINE}"/>'
        f'<text x="320" y="396" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="9.2">BUILD AT LAYER 3 · RENT LAYER 2 · AVOID CROWDED LAYER 1</text>'
    )
    return _svg_shell(
        pid,
        "Three-Layer Business Value Stack",
        "Lasting Value · Plate 18",
        subtitle,
        ESPRESSO,
        body,
    )


# ---------------------------------------------------------------------------
# 19. modular_building_blocks
# ---------------------------------------------------------------------------

def _render_modular_building_blocks(subtitle: str = "") -> str:
    pid = "modular_building_blocks"
    ox, oy, sc = 320.0, 232.0, 23.0
    parts: list[str] = []

    # Shared modular baseplate slab (quiet sand ground + recessed grid lines)
    parts.append(
        _iso_box(-5.2, -3.3, -0.55, 10.4, 6.6, 0.55, ox, oy, sc, SAND, FACE_LEFT, FACE_RIGHT, LINE_STRONG, 1.1)
    )
    # Subtle rail seams on top of the shared baseplate
    for gx in (-1.65, 1.65):
        a = _iso_pt(gx, -3.2, 0.0, ox, oy, sc)
        b = _iso_pt(gx, 3.2, 0.0, ox, oy, sc)
        parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{LINE_STRONG}" stroke-width="0.9" stroke-dasharray="3 2"/>')
    ra = _iso_pt(-5.1, 0.0, 0.0, ox, oy, sc)
    rb = _iso_pt(5.1, 0.0, 0.0, ox, oy, sc)
    parts.append(f'<line x1="{ra[0]}" y1="{ra[1]}" x2="{rb[0]}" y2="{rb[1]}" stroke="{LINE_STRONG}" stroke-width="0.9" stroke-dasharray="3 2"/>')

    # Painter's order (back to front by x + y) for 5 neutral 3-tone paper blocks + 1 rust focal block
    neutral_blocks = [
        ("1", -4.6, -2.7, 1.30),
        ("4", -4.6, 0.5, 1.40),
        ("2", -1.3, -2.7, 1.40),
        ("5", -1.3, 0.5, 1.50),
        ("3", 2.0, -2.7, 1.50),
    ]
    for num, bx, by, bz in neutral_blocks:
        # Alignment socket pad on baseplate
        parts.append(_iso_box(bx - 0.12, by - 0.12, 0.0, 2.84, 2.44, 0.14, ox, oy, sc, PAPER, LINE, LINE_STRONG, LINE_STRONG, 0.8))
        # Main modular block
        parts.append(_iso_box(bx, by, 0.14, 2.6, 2.2, bz, ox, oy, sc, FACE_TOP, FACE_LEFT, FACE_RIGHT, ESPRESSO_DEEP, 1.1))
        # Top cap accent bar
        parts.append(_iso_box(bx + 0.35, by + 0.35, 0.14 + bz, 1.9, 1.5, 0.16, ox, oy, sc, SAND, FACE_LEFT, FACE_RIGHT, COCOA_DARK, 0.8))
        # Crisp numeral stamped on top face
        tc = _iso_pt(bx + 1.3, by + 1.1, 0.32 + bz, ox, oy, sc)
        parts.append(
            f'<text x="{tc[0]}" y="{tc[1] + 3.5}" text-anchor="middle" fill="{ESPRESSO_DEEP}" '
            f'font-family="{FONT_MONO}" font-size="10.5" font-weight="700">{num}</text>'
        )

    # Slot 6 baseplate socket + dashed snap guide lines for the ONE rust focal block
    bx6, by6, bz6, lift6 = 2.0, 0.5, 1.65, 0.62
    parts.append(_iso_box(bx6 - 0.12, by6 - 0.12, 0.0, 2.84, 2.44, 0.14, ox, oy, sc, RUST_WASH, LINE_STRONG, MUTE, RUST_ACCENT, 1.0))
    for cx_o, cy_o in ((bx6, by6), (bx6 + 2.6, by6), (bx6 + 2.6, by6 + 2.2), (bx6, by6 + 2.2)):
        p_sock = _iso_pt(cx_o, cy_o, 0.14, ox, oy, sc)
        p_blk = _iso_pt(cx_o, cy_o, lift6, ox, oy, sc)
        parts.append(f'<line x1="{p_sock[0]}" y1="{p_sock[1]}" x2="{p_blk[0]}" y2="{p_blk[1]}" stroke="{RUST_ACCENT}" stroke-width="1.1" stroke-dasharray="2.5 2"/>')

    # ONE Rust Focal Element: Block 6 (Human Review Gate) snapping onto the shared baseplate
    parts.append(_iso_box(bx6, by6, lift6, 2.6, 2.2, bz6, ox, oy, sc, RUST_WASH, RUST_ACCENT, RUST_ACCENT, ESPRESSO_DEEP, 1.25))
    parts.append(_iso_box(bx6 + 0.35, by6 + 0.35, lift6 + bz6, 1.9, 1.5, 0.18, ox, oy, sc, PAPER, RUST_WASH, RUST_ACCENT, RUST_ACCENT, 0.9))
    tc6 = _iso_pt(bx6 + 1.3, by6 + 1.1, lift6 + bz6 + 0.20, ox, oy, sc)
    parts.append(
        f'<text x="{tc6[0]}" y="{tc6[1] + 3.5}" text-anchor="middle" fill="{RUST_ACCENT}" '
        f'font-family="{FONT_MONO}" font-size="11" font-weight="700">6</text>'
    )

    # Callout anchors on each block top
    p1 = _iso_pt(-3.3, -1.6, 1.55, ox, oy, sc)
    p2 = _iso_pt(0.0, -1.6, 1.65, ox, oy, sc)
    p3 = _iso_pt(3.3, -1.6, 1.75, ox, oy, sc)
    p4 = _iso_pt(-3.3, 1.6, 1.65, ox, oy, sc)
    p5 = _iso_pt(0.0, 1.6, 1.75, ox, oy, sc)
    p6 = _iso_pt(3.3, 1.6, lift6 + bz6 + 0.18, ox, oy, sc)

    # Leader lines (left 3 cards: blocks 1, 4, 5; right 3 cards: blocks 2, 3, 6)
    leaders = [
        (178, 97, p1[0], p1[1], COCOA_DARK),
        (178, 215, p4[0], p4[1], COCOA_DARK),
        (178, 323, p5[0], p5[1], COCOA_DARK),
        (462, 97, p2[0], p2[1], COCOA_DARK),
        (462, 185, p3[0], p3[1], COCOA_DARK),
        (462, 315, p6[0], p6[1], RUST_ACCENT),
    ]
    for lx1, ly1, lx2, ly2, col in leaders:
        parts.append(
            f'<line x1="{lx1}" y1="{ly1}" x2="{lx2}" y2="{ly2}" stroke="{col}" stroke-width="1.15"/>'
            f'<circle cx="{lx2}" cy="{ly2}" r="2.6" fill="{col}"/>'
        )

    # 5 neutral callout cards + 1 rust-bordered focal callout card for Block 6
    cards = [
        (18, 74, "1. Pinned Sources", "Exact file fingerprints", False),
        (18, 192, "4. Laptop Math Checks", "Repeatable offline stress tests", False),
        (18, 300, "5. Single-Source Publisher", "One master feeds all formats", False),
        (462, 74, "2. Five-Step Why", "Causal chain to six hard walls", False),
        (462, 162, "3. Plain-English Gate", "Everyday words, zero hype", False),
        (462, 292, "6. Human Review Gate", "Locked until signed off", True),
    ]
    for cx, cy, title_txt, sub_txt, is_focus in cards:
        fill = RUST_WASH if is_focus else PAPER
        stroke = RUST_ACCENT if is_focus else LINE_STRONG
        sw = "1.5" if is_focus else "1.05"
        tcol = RUST_ACCENT if is_focus else ESPRESSO_DEEP
        scol = COCOA_DARK if is_focus else COCOA_MUTED
        parts.append(
            f'<rect x="{cx}" y="{cy}" width="160" height="46" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            f'<text x="{cx + 10}" y="{cy + 20}" fill="{tcol}" font-family="{FONT_SANS}" font-size="10.2" font-weight="700">{_esc(title_txt)}</text>'
            f'<text x="{cx + 10}" y="{cy + 35}" fill="{scol}" font-family="{FONT_SANS}" font-size="8.8">{_esc(sub_txt)}</text>'
        )

    # Footer bar
    parts.append(
        f'<rect x="24" y="378" width="592" height="28" rx="5" fill="{SAND}" stroke="{LINE}"/>'
        f'<text x="320" y="396" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="9.1">SIX REUSABLE BLOCKS SNAP ONTO ONE BASEPLATE · NO CLAIM SHIPS WITHOUT BLOCK 6</text>'
    )

    return _svg_shell(
        pid,
        "Six Reusable Modular Building Blocks",
        "2.5D Platform Architecture · Plate 19",
        subtitle,
        ESPRESSO,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 20. platform_end_to_end_flow
# ---------------------------------------------------------------------------

def _render_platform_end_to_end_flow(subtitle: str = "") -> str:
    pid = "platform_end_to_end_flow"
    parts: list[str] = []

    row1_y = 84
    row2_y = 242
    card_w = 176
    card_h = 104
    xs = (26, 232, 438)

    stages_row1 = [
        ("01", "Question & Rules", "Plain-language question", "Disproof test set up front", False, False),
        ("02", "Source Fingerprints", "Primary file hash pinned", "Read scope logged honestly", False, False),
        ("03", "Five-Step Causal", "Breakdown to hard wall", "Zero circular result words", False, False),
    ]
    stages_row2 = [
        ("04", "Laptop Stress Checks", "Repeatable math checks", "Runs offline on any laptop", False, False),
        ("05", "Blind Human Sign-Off", "Independent meaning gate", "Holds drafts until approved", True, False),
        ("06", "Whitepapers, 16:9", "Decks & Web Editions", "Built from one master file", False, True),
    ]

    def _draw_stage(x: int, y: int, num: str, h1: str, l1: str, l2: str, is_rust: bool, is_end: bool) -> str:
        box_fill = RUST_WASH if is_rust else PAPER
        box_stroke = RUST_ACCENT if is_rust else (ESPRESSO if is_end else LINE_STRONG)
        sw = "1.7" if is_rust else ("1.4" if is_end else "1.1")
        hdr_fill = RUST_ACCENT if is_rust else (ESPRESSO if is_end else SAND)
        hdr_text = CREAM_CANVAS if (is_rust or is_end) else ESPRESSO_DEEP
        title_col = RUST_ACCENT if is_rust else ESPRESSO_DEEP
        sub_col = COCOA_DARK if is_rust else COCOA_MUTED
        return (
            f'<rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="7" fill="{box_fill}" stroke="{box_stroke}" stroke-width="{sw}"/>'
            f'<rect x="{x}" y="{y}" width="{card_w}" height="24" rx="7" fill="{hdr_fill}"/>'
            f'<rect x="{x}" y="{y + 16}" width="{card_w}" height="8" fill="{hdr_fill}"/>'
            f'<text x="{x + 11}" y="{y + 15.5}" fill="{hdr_text}" font-family="{FONT_MONO}" font-size="9.0" font-weight="700">STAGE {num}</text>'
            + (
                f'<text x="{x + card_w - 10}" y="{y + 15.5}" text-anchor="end" fill="{CREAM_CANVAS}" font-family="{FONT_MONO}" font-size="8.0" font-weight="700">REVIEW GATE</text>'
                if is_rust else ""
            )
            + f'<text x="{x + 11}" y="{y + 47}" fill="{title_col}" font-family="{FONT_SANS}" font-size="11.2" font-weight="700">{_esc(h1)}</text>'
            f'<text x="{x + 11}" y="{y + 68}" fill="{sub_col}" font-family="{FONT_SANS}" font-size="9.3">{_esc(l1)}</text>'
            f'<text x="{x + 11}" y="{y + 84}" fill="{sub_col}" font-family="{FONT_SANS}" font-size="9.3">{_esc(l2)}</text>'
        )

    for idx, (num, h1, l1, l2, is_rust, is_end) in enumerate(stages_row1):
        parts.append(_draw_stage(xs[idx], row1_y, num, h1, l1, l2, is_rust, is_end))

    for idx, (num, h1, l1, l2, is_rust, is_end) in enumerate(stages_row2):
        parts.append(_draw_stage(xs[idx], row2_y, num, h1, l1, l2, is_rust, is_end))

    # Row 1 horizontal connectors: 1 -> 2 -> 3
    mid1 = row1_y + card_h // 2
    for ax in (xs[0] + card_w, xs[1] + card_w):
        parts.append(
            f'<line x1="{ax}" y1="{mid1}" x2="{ax + 24}" y2="{mid1}" stroke="{ESPRESSO}" stroke-width="1.8"/>'
            f'<polygon points="{ax + 29},{mid1} {ax + 21},{mid1 - 4.5} {ax + 21},{mid1 + 4.5}" fill="{ESPRESSO}"/>'
        )

    # Clean stepped bus from Stage 03 bottom down to Stage 04 top
    bus_y = 214
    sx3 = xs[2] + card_w // 2
    sx4 = xs[0] + card_w // 2
    parts.append(
        f'<path d="M {sx3} {row1_y + card_h} L {sx3} {bus_y} L {sx4} {bus_y} L {sx4} {row2_y - 6}" '
        f'fill="none" stroke="{COCOA_DARK}" stroke-width="1.7" stroke-linejoin="round"/>'
        f'<polygon points="{sx4},{row2_y - 1} {sx4 - 4.5},{row2_y - 9} {sx4 + 4.5},{row2_y - 9}" fill="{COCOA_DARK}"/>'
        f'<rect x="242" y="{bus_y - 10}" width="156" height="20" rx="10" fill="{PAPER}" stroke="{LINE_STRONG}" stroke-width="1"/>'
        f'<text x="320" y="{bus_y + 3.2}" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="8.4" font-weight="700">PINNED SPEC HANDOFF</text>'
    )

    # Row 2 horizontal connectors: 4 -> 5 (rust focal gate) -> 6
    mid2 = row2_y + card_h // 2
    ax4 = xs[0] + card_w
    parts.append(
        f'<line x1="{ax4}" y1="{mid2}" x2="{ax4 + 24}" y2="{mid2}" stroke="{ESPRESSO}" stroke-width="1.8"/>'
        f'<polygon points="{ax4 + 29},{mid2} {ax4 + 21},{mid2 - 4.5} {ax4 + 21},{mid2 + 4.5}" fill="{ESPRESSO}"/>'
    )
    ax5 = xs[1] + card_w
    parts.append(
        f'<line x1="{ax5}" y1="{mid2}" x2="{ax5 + 24}" y2="{mid2}" stroke="{RUST_ACCENT}" stroke-width="2.0"/>'
        f'<polygon points="{ax5 + 29},{mid2} {ax5 + 21},{mid2 - 4.5} {ax5 + 21},{mid2 + 4.5}" fill="{RUST_ACCENT}"/>'
    )

    # Footer bar
    parts.append(
        f'<rect x="26" y="374" width="588" height="28" rx="5" fill="{SAND}" stroke="{LINE}"/>'
        f'<text x="320" y="392" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="9.0">EVERY PUBLISHED BRIEF TRACES BACK TO A PINNED FILE, A MATH CHECK &amp; HUMAN SIGN-OFF</text>'
    )

    return _svg_shell(
        pid,
        "From Raw Question to Audited Outcome",
        "Platform Pipeline · Plate 20",
        subtitle,
        ESPRESSO,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 21. field_trends_subtrends_map
# ---------------------------------------------------------------------------

def _render_field_trends_subtrends_map(subtitle: str = "") -> str:
    pid = "field_trends_subtrends_map"
    parts: list[str] = []

    # Column geometry: Field (24..166) | Today's Wall (174..376) | Rust Shift Rail (382..406) | Next-5-Yr Shift (412..616)
    parts.append(
        f'<rect x="24" y="68" width="142" height="22" rx="4" fill="{ESPRESSO}"/>'
        f'<text x="95" y="82.5" text-anchor="middle" fill="{CREAM_CANVAS}" font-family="{FONT_MONO}" font-size="8.4" font-weight="700">TECHNOLOGY FIELD</text>'
        f'<rect x="174" y="68" width="202" height="22" rx="4" fill="{SAND}" stroke="{LINE_STRONG}" stroke-width="0.9"/>'
        f'<text x="275" y="82.5" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="8.4" font-weight="700">TODAY\'S HARD WALL (2026)</text>'
        f'<rect x="412" y="68" width="204" height="22" rx="4" fill="{ESPRESSO}"/>'
        f'<text x="514" y="82.5" text-anchor="middle" fill="{CREAM_CANVAS}" font-family="{FONT_MONO}" font-size="8.4" font-weight="700">NEXT-FIVE-YEAR SHIFT (2031)</text>'
    )

    # ONE Rust Focal Element: Central 2026 -> 2031 Shift Spine
    parts.append(
        f'<rect x="382" y="68" width="24" height="294" rx="6" fill="{RUST_WASH}" stroke="{RUST_ACCENT}" stroke-width="1.35"/>'
        f'<text x="394" y="82.5" text-anchor="middle" fill="{RUST_ACCENT}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">→</text>'
    )

    rows = [
        ("Chips & Memory", "Fast math waits on slow", "main memory wires", "Local chip memory & compact", "low-bit number storage"),
        ("Self-Checking Code", "Loose scores reward long,", "plausible wrong answers", "Locked test boxes with strict", "pass/fail merge gates"),
        ("Physical Robotics", "Stiff arms jam on tiny", "real-world contact slips", "Force-aware motion checked", "every millisecond"),
        ("Science & Materials", "Slow lab cycles waste weeks", "on unverified guesses", "Closed-loop benches learning", "from passes & failures"),
        ("Energy & Edge Sensing", "Power heat limits & noisy", "single-sensor blind spots", "High-voltage liquid cooling &", "fused five-sense inputs"),
        ("Markets & Safety", "Thin chat apps copied in", "weeks with weak trust", "Audited workflows backed by", "hard locks & physical checks"),
    ]

    for i, (field, w1, w2, s1, s2) in enumerate(rows):
        ry = 96 + i * 45
        rh = 39
        row_bg = PAPER if i % 2 == 0 else CREAM_CANVAS
        # Field cell
        parts.append(
            f'<rect x="24" y="{ry}" width="142" height="{rh}" rx="5" fill="{SAND}" stroke="{LINE_STRONG}" stroke-width="0.9"/>'
            f'<text x="34" y="{ry + 23}" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="10.0" font-weight="700">{_esc(field)}</text>'
        )
        # 2026 Hard Wall cell
        parts.append(
            f'<rect x="174" y="{ry}" width="202" height="{rh}" rx="5" fill="{row_bg}" stroke="{LINE}" stroke-width="0.9"/>'
            f'<text x="184" y="{ry + 16}" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="9.2">{_esc(w1)}</text>'
            f'<text x="184" y="{ry + 30}" fill="{COCOA_MUTED}" font-family="{FONT_SANS}" font-size="9.2">{_esc(w2)}</text>'
        )
        # Shift chevron inside the single rust spine
        cy = ry + rh / 2
        parts.append(
            f'<line x1="387" y1="{cy}" x2="398" y2="{cy}" stroke="{RUST_ACCENT}" stroke-width="1.6"/>'
            f'<polygon points="402,{cy} 396,{cy - 3.6} 396,{cy + 3.6}" fill="{RUST_ACCENT}"/>'
        )
        # 2031 Shift cell
        parts.append(
            f'<rect x="412" y="{ry}" width="204" height="{rh}" rx="5" fill="{PAPER}" stroke="{LINE_STRONG}" stroke-width="1.0"/>'
            f'<text x="422" y="{ry + 16}" fill="{ESPRESSO_DEEP}" font-family="{FONT_SANS}" font-size="9.3" font-weight="700">{_esc(s1)}</text>'
            f'<text x="422" y="{ry + 30}" fill="{COCOA_DARK}" font-family="{FONT_SANS}" font-size="9.2">{_esc(s2)}</text>'
        )

    # Footer bar
    parts.append(
        f'<rect x="24" y="374" width="592" height="28" rx="5" fill="{SAND}" stroke="{LINE}"/>'
        f'<text x="320" y="392" text-anchor="middle" fill="{ESPRESSO_DEEP}" font-family="{FONT_MONO}" font-size="9.0">ACROSS ALL SIX FIELDS, LASTING GAINS COME FROM HARD CHECKS — NOT BIGGER GUESSES</text>'
    )

    return _svg_shell(
        pid,
        "Where Six Technology Fields Head (2026 → 2031)",
        "Five-Year Field Outlook · Plate 21",
        subtitle,
        ESPRESSO,
        "".join(parts),
    )


_RENDERERS = {
    "whitespace_matrix": _render_whitespace_matrix,
    "patent_heatmap": _render_patent_heatmap,
    "unit_economics_waterfall": _render_unit_economics_waterfall,
    "horizon_roadmap": _render_horizon_roadmap,
    "six_limits_radar": _render_six_limits_radar,
    "architecture_two_plane": _render_architecture_two_plane,
    "iso_energy_800vdc": _render_iso_energy_800vdc,
    "iso_sensing_fusion": _render_iso_sensing_fusion,
    "iso_bio_wetlab": _render_iso_bio_wetlab,
    "iso_software_factory": _render_iso_software_factory,
    "iso_world_robotics": _render_iso_world_robotics,
    "iso_silicon_roofline": _render_iso_silicon_roofline,
    "graph_test_time_voting": _render_graph_test_time_voting,
    "graph_overtraining_budget": _render_graph_overtraining_budget,
    "graph_delay_rerun_trap": _render_graph_delay_rerun_trap,
    "diagram_verifier_proxy_gap": _render_diagram_verifier_proxy_gap,
    "diagram_data_collapse_loop": _render_diagram_data_collapse_loop,
    "diagram_build_vs_buy_moat": _render_diagram_build_vs_buy_moat,
    "modular_building_blocks": _render_modular_building_blocks,
    "platform_end_to_end_flow": _render_platform_end_to_end_flow,
    "field_trends_subtrends_map": _render_field_trends_subtrends_map,
}


def get_plate_svg(plate_id: str, subtitle: str = "") -> str:
    """Return the handcrafted 640x420 SVG string for a given plate_id."""
    renderer = _RENDERERS.get(plate_id, _render_architecture_two_plane)
    return renderer(subtitle=subtitle)


def get_all_plates_svg() -> dict[str, str]:
    """Return a deterministic mapping of all 18 plate IDs -> handcrafted SVG strings."""
    return {pid: get_plate_svg(pid) for pid in PLATE_IDS}


def get_plate_meta(plate_id: str) -> dict[str, str]:
    """Return metadata (title, category, metric, accent, summary) for a plate_id."""
    return dict(PLATE_CATALOG.get(plate_id, PLATE_CATALOG["architecture_two_plane"]))


def extract_explicit_plate_id(text: str) -> str | None:
    """Extract an explicit `*Visual Plate: <id>*` tag if present and valid."""
    if not text:
        return None
    m = VISUAL_PLATE_TAG_RE.search(text)
    if m:
        candidate = m.group(1).strip().lower()
        if candidate in PLATE_CATALOG:
            return candidate
    return None


def infer_plate_id(
    slide_title: str,
    slide_text: str,
    topic_slug: str,
    visual_cue: str = "",
) -> str:
    """Infer the best-matched visual plate ID across all 18 plates.

    1. Explicit `*Visual Plate: <id>*` tags always win.
    2. Scores slide-specific signals (title + visual_cue + body) across all 18 plates.
    3. Falls back to topic_slug vertical affinity so every slide gets a tailored plate.
    """
    for candidate_src in (visual_cue, slide_text, slide_title):
        explicit = extract_explicit_plate_id(candidate_src)
        if explicit:
            return explicit

    title_cue = f"{slide_title} {visual_cue}".lower()
    full_text = f"{slide_title} {visual_cue} {slide_text}".lower()
    slug_low = topic_slug.lower()

    # High-priority plain-math graphs & structural plates
    structural_rules: list[tuple[str, tuple[str, ...]]] = [
        ("modular_building_blocks", ("modular building blocks", "reusable modular", "six reusable", "snap-in blocks", "shared baseplate", "building blocks")),
        ("platform_end_to_end_flow", ("end-to-end flow", "end to end flow", "raw question to audited", "platform pipeline", "source fingerprints", "blind human sign-off")),
        ("field_trends_subtrends_map", ("six technology fields", "field trends", "subtrends", "today's hard wall", "next-five-year shift", "where six technology")),
        ("patent_heatmap", ("patent", "cpc", "open ip", "thicket", "intellectual property", "h05k", "g06v", "g16b")),
        ("graph_test_time_voting", ("test-time", "test time", "voting", "majority vote", "pass@k", "43%", "57%", "0.375", "extra tries", "search budget")),
        ("graph_overtraining_budget", ("overtrain", "70b", "7b", "10x longer", "scaling law", "chinchilla", "training budget", "cost crossover", "inference-optimal", "small model", "smaller model", "post-training", "train longer")),
        ("graph_delay_rerun_trap", ("14-hour", "14 hour", "two-hour", "2-hour", "rerun trap", "slow feedback", "feedback delay", "feedback_or_delay", "dead end", "early switch", "long delay", "wait time", "turnaround")),
        ("diagram_verifier_proxy_gap", ("proxy gap", "reward hack", "length bias", "5-paragraph", "loose score", "strict check", "goodhart", "sycophancy", "judge bias")),
        ("diagram_data_collapse_loop", ("model collapse", "data collapse", "self-copy", "synthetic data", "rare cases", "tail collapse", "10-round", "10 round")),
        ("diagram_build_vs_buy_moat", ("build vs buy", "build vs. buy", "value stack", "thin chat", "wrapper", "commodity", "lasting value", "defensible layer")),
        ("whitespace_matrix", ("white space", "white-space", "crowding", "red ocean", "startup wedge", "market map", "commercial opportunit", "investor", "moat")),
        ("unit_economics_waterfall", ("unit economics", "cost collapse", "$22.88", "$2.36", "capex", "pricing", "savings", "economics", "roi", "payback", "margin")),
        ("horizon_roadmap", ("3-5 year", "3–5 year", "horizon", "roadmap", "2026", "2027", "2028", "2029", "2030", "2031", "next 3", "timeline", "outlook", "disproof gate")),
        ("six_limits_radar", ("six fundamental", "6 fundamental", "fundamental limit", "six limit", "why-ladder", "why ladder", "bottleneck profile", "six hard walls")),
        ("architecture_two_plane", ("two-plane", "two plane", "rooflineos", "blind meaning review", "audit ledger", "sha-256", "evidence plane", "control plane")),
    ]

    for pid, keywords in structural_rules:
        if any(kw in title_cue for kw in keywords):
            return pid

    # Domain 2.5D Isometric Cutaway rules
    iso_rules: list[tuple[str, tuple[str, ...]]] = [
        ("iso_energy_800vdc", ("800 vdc", "800vdc", "cold-plate", "cold plate", "liquid cool", "thermal", "megawatt", "power sidecar", "uqd", "195,636", "grid", "energy", "datacenter", "data center")),
        ("iso_sensing_fusion", ("multimodal", "new senses", "sensor fusion", "radar", "lidar", "tactile", "acoustic", "grounding", "camera", "64-number")),
        ("iso_bio_wetlab", ("wet-lab", "wet lab", "bio", "protein", "microfluidic", "assay", "molecular", "crystal", "drug", "science", "materials", "synthesis")),
        ("iso_software_factory", ("software factory", "microvm", "sandbox", "merge gate", "pull request", "call-graph", "call graph", "coding", "software engineering", "devops", "agent", "verifier")),
        ("iso_world_robotics", ("world model", "robot", "actuator", "manipulation", "embodied", "control loop", "physics", "torque", "trajectory", "autonomous vehicle")),
        ("iso_silicon_roofline", ("roofline", "hbm", "sram", "memory wall", "silicon", "hardware", "quantiz", "serving", "inference", "gpu", "kernel", "bandwidth", "tensor")),
    ]

    best_iso = ""
    best_score = 0
    for pid, keywords in iso_rules:
        score = sum(3 for kw in keywords if kw in title_cue) + sum(1 for kw in keywords if kw in full_text)
        if score > best_score:
            best_score = score
            best_iso = pid

    if best_iso and best_score >= 2:
        return best_iso

    # Check structural rules on full_text as secondary match
    for pid, keywords in structural_rules:
        if sum(1 for kw in keywords if kw in full_text) >= 2:
            return pid

    # Topic-slug fallback map
    slug_map: list[tuple[str, tuple[str, ...]]] = [
        ("platform_end_to_end_flow", ("06-platform-architecture", "platform-architecture")),
        ("modular_building_blocks", ("modular-blocks", "building-blocks")),
        ("field_trends_subtrends_map", ("field-outlook", "field-trends")),
        ("iso_energy_800vdc", ("infrastructure", "energy", "power", "topic-13", "whitepaper-13")),
        ("iso_sensing_fusion", ("multimodal", "senses", "fusion", "topic-20", "whitepaper-20")),
        ("iso_bio_wetlab", ("science", "bio", "materials", "discovery", "topic-06", "whitepaper-06", "topic-14", "whitepaper-14")),
        ("iso_software_factory", ("software", "agents", "topic-07", "whitepaper-07", "topic-11", "whitepaper-11", "topic-12", "whitepaper-12")),
        ("iso_world_robotics", ("world_model", "physical_ai", "robotics", "manipulation", "flows", "topic-03", "whitepaper-03", "topic-09", "whitepaper-09", "topic-17", "whitepaper-17")),
        ("iso_silicon_roofline", ("silicon", "roofline", "hardware", "efficient_ai", "distributed", "03-", "topic-04", "whitepaper-04", "topic-08", "whitepaper-08", "topic-19", "whitepaper-19")),
        ("graph_test_time_voting", ("test_time", "topic-01", "whitepaper-01")),
        ("graph_overtraining_budget", ("scaling", "topic-02", "whitepaper-02")),
        ("diagram_data_collapse_loop", ("flywheel", "continual", "topic-15", "whitepaper-15")),
        ("diagram_verifier_proxy_gap", ("alignment", "safety", "topic-05", "whitepaper-05", "topic-18", "whitepaper-18")),
        ("unit_economics_waterfall", ("economics", "topic-10", "whitepaper-10")),
        ("diagram_build_vs_buy_moat", ("investor", "pitch", "market", "strategic", "04-")),
        ("six_limits_radar", ("information", "collective", "topic-16", "whitepaper-16")),
    ]
    for pid, tokens in slug_map:
        if any(tok in slug_low for tok in tokens):
            return pid

    return "architecture_two_plane"


def get_whitepaper_plates(slug: str, text: str) -> list[str]:
    """Return 3–4 complementary visual plate IDs for a whitepaper.

    Orders them as:
      1. Hero plate (primary topic plate)
      2. Mechanism / Plain-Math Graph plate
      3. Economics / Horizon plate
      4. Commercial / Value-Stack plate (when distinct)
    """
    if "06-platform-architecture-modular-blocks-and-field-outlook" in slug.lower():
        return [
            "platform_end_to_end_flow",
            "modular_building_blocks",
            "field_trends_subtrends_map",
            "horizon_roadmap",
        ]

    hero = infer_plate_id(slug.replace("-", " "), text[:1800], slug)
    lower = f"{slug} {text}".lower()

    # Choose a complementary mechanism/graph plate
    mech_candidates: list[tuple[str, tuple[str, ...]]] = [
        ("graph_test_time_voting", ("voting", "test-time", "test time", "majority", "tries", "search")),
        ("graph_overtraining_budget", ("overtrain", "70b", "7b", "scaling", "training budget", "serving")),
        ("graph_delay_rerun_trap", ("delay", "feedback", "wet-lab", "wet lab", "14-hour", "experiment")),
        ("diagram_verifier_proxy_gap", ("proxy", "reward", "verifier", "rubric", "judge", "alignment", "safety")),
        ("diagram_data_collapse_loop", ("synthetic", "collapse", "self-copy", "rare case", "continual", "flywheel")),
        ("iso_silicon_roofline", ("roofline", "memory", "sram", "hbm", "watt", "silicon", "chip")),
        ("six_limits_radar", ("fundamental limit", "six limit", "hard wall", "why-ladder")),
    ]
    mechanism = "six_limits_radar"
    for pid, kws in mech_candidates:
        if pid != hero and any(k in lower for k in kws):
            mechanism = pid
            break

    # Choose an economics / horizon plate
    horizon = "unit_economics_waterfall" if any(k in lower for k in ("cost", "dollar", "capex", "margin", "$", "economics", "price")) else "horizon_roadmap"
    if horizon == hero or horizon == mechanism:
        horizon = "horizon_roadmap" if horizon != "horizon_roadmap" else "unit_economics_waterfall"

    # Choose a commercial / value-stack plate
    if any(k in lower for k in ("patent", "cpc", "ip")):
        commercial = "patent_heatmap"
    elif any(k in lower for k in ("wrapper", "commodity", "build vs", "moat", "enterprise", "commercial")):
        commercial = "diagram_build_vs_buy_moat"
    else:
        commercial = "whitespace_matrix"

    plates: list[str] = []
    for pid in (hero, mechanism, horizon, commercial, "horizon_roadmap", "architecture_two_plane"):
        if pid in PLATE_CATALOG and pid not in plates:
            plates.append(pid)
        if len(plates) == 4:
            break
    return plates


# ---------------------------------------------------------------------------
# Custom 28x28 Editorial Icons (Espresso, Crema, Occasional Rust)
# ---------------------------------------------------------------------------

def get_vertical_icon_svg(plate_id: str) -> str:
    """Return a crisp 28x28 custom editorial icon matching each visual plate."""
    meta = get_plate_meta(plate_id)
    border_col = RUST if meta["accent"] == RUST else BORDER

    glyphs: dict[str, str] = {
        "whitespace_matrix": (
            f'<line x1="14" y1="6" x2="14" y2="22" stroke="{BORDER}" stroke-width="1.2"/>'
            f'<line x1="6" y1="14" x2="22" y2="14" stroke="{BORDER}" stroke-width="1.2"/>'
            f'<circle cx="10" cy="10" r="2.8" fill="{RUST}"/>'
            f'<circle cx="18.5" cy="18.5" r="2.2" fill="{ESPRESSO}"/>'
        ),
        "patent_heatmap": (
            f'<rect x="6" y="7" width="16" height="3.2" rx="1.4" fill="{ESPRESSO}"/>'
            f'<rect x="6" y="12.4" width="11" height="3.2" rx="1.4" fill="{CREMA_LIGHT}"/>'
            f'<rect x="6" y="17.8" width="14" height="3.2" rx="1.4" fill="{RUST}"/>'
        ),
        "unit_economics_waterfall": (
            f'<rect x="6" y="8" width="3.6" height="13" rx="1" fill="{ESPRESSO}"/>'
            f'<rect x="12.2" y="12" width="3.6" height="9" rx="1" fill="{CREMA_LIGHT}"/>'
            f'<rect x="18.4" y="16" width="3.6" height="5" rx="1" fill="{RUST}"/>'
        ),
        "horizon_roadmap": (
            f'<line x1="5.5" y1="14" x2="22.5" y2="14" stroke="{ESPRESSO}" stroke-width="1.8"/>'
            f'<circle cx="8" cy="14" r="2.3" fill="{PAPER}" stroke="{ESPRESSO}" stroke-width="1.4"/>'
            f'<polygon points="14,10.2 17.8,14 14,17.8 10.2,14" fill="{RUST}"/>'
            f'<circle cx="20" cy="14" r="2.3" fill="{CREMA_LIGHT}" stroke="{ESPRESSO}" stroke-width="1.2"/>'
        ),
        "six_limits_radar": (
            f'<polygon points="14,5.5 21,9.5 21,18.5 14,22.5 7,18.5 7,9.5" fill="none" stroke="{ESPRESSO}" stroke-width="1.4"/>'
            f'<polygon points="14,9 18,12 17,17 14,19 10,16 11,11" fill="{CREMA_LIGHT}" fill-opacity="0.7" stroke="{RUST}" stroke-width="1.2"/>'
        ),
        "architecture_two_plane": (
            f'<rect x="6" y="6.5" width="16" height="5" rx="1.5" fill="{ESPRESSO}"/>'
            f'<rect x="6" y="16.5" width="16" height="5" rx="1.5" fill="{CREMA_LIGHT}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<line x1="14" y1="11.5" x2="14" y2="16.5" stroke="{RUST}" stroke-width="1.8"/>'
        ),
        "iso_energy_800vdc": (
            f'<polygon points="15.5,5.5 9,14.5 13.8,14.5 12.5,22.5 19,13.5 14.2,13.5" fill="{RUST}" stroke="{ESPRESSO}" stroke-width="0.7"/>'
        ),
        "iso_sensing_fusion": (
            f'<circle cx="14" cy="14" r="2.6" fill="{RUST}"/>'
            f'<circle cx="14" cy="14" r="6" fill="none" stroke="{ESPRESSO}" stroke-width="1.3" stroke-dasharray="2.5 2"/>'
            f'<circle cx="14" cy="14" r="9.4" fill="none" stroke="{CREMA_LIGHT}" stroke-width="1.4"/>'
        ),
        "iso_bio_wetlab": (
            f'<circle cx="9.5" cy="10" r="2.4" fill="{ESPRESSO}"/>'
            f'<circle cx="18.5" cy="11" r="2.4" fill="{RUST}"/>'
            f'<circle cx="14" cy="19" r="2.4" fill="{CREMA_LIGHT}" stroke="{ESPRESSO}" stroke-width="0.9"/>'
            f'<line x1="11.5" y1="10.8" x2="16.3" y2="11" stroke="{ESPRESSO}" stroke-width="1.2"/>'
            f'<line x1="10.5" y1="12.2" x2="13" y2="16.8" stroke="{ESPRESSO}" stroke-width="1.2"/>'
            f'<line x1="17.5" y1="13" x2="15" y2="16.8" stroke="{ESPRESSO}" stroke-width="1.2"/>'
        ),
        "iso_software_factory": (
            f'<path d="M14 6 L20.5 9.2 V14.6 C20.5 18.4 17.8 21.1 14 22.3 C10.2 21.1 7.5 18.4 7.5 14.6 V9.2 Z" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1.4"/>'
            f'<polyline points="10.8,14.2 13.2,16.4 17.5,11.6" fill="none" stroke="{RUST}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "iso_world_robotics": (
            f'<polygon points="14,6 21,10 14,14 7,10" fill="{CREMA_LIGHT}" stroke="{ESPRESSO}" stroke-width="1.1"/>'
            f'<polygon points="7,10 14,14 14,22 7,18" fill="{ESPRESSO}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<polygon points="21,10 14,14 14,22 21,18" fill="{COCOA_MUTED}" stroke="{ESPRESSO}" stroke-width="1"/>'
        ),
        "iso_silicon_roofline": (
            f'<rect x="8.5" y="8.5" width="11" height="11" rx="2" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1.4"/>'
            f'<rect x="11.5" y="11.5" width="5" height="5" rx="1" fill="{RUST}"/>'
            f'<line x1="11" y1="5.5" x2="11" y2="8.5" stroke="{ESPRESSO}" stroke-width="1.3"/>'
            f'<line x1="17" y1="5.5" x2="17" y2="8.5" stroke="{ESPRESSO}" stroke-width="1.3"/>'
            f'<line x1="11" y1="19.5" x2="11" y2="22.5" stroke="{ESPRESSO}" stroke-width="1.3"/>'
            f'<line x1="17" y1="19.5" x2="17" y2="22.5" stroke="{ESPRESSO}" stroke-width="1.3"/>'
        ),
        "graph_test_time_voting": (
            f'<polyline points="6.5,19.5 11.5,16.5 16.5,12 21.5,8.5" fill="none" stroke="{ESPRESSO}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="6.5" cy="19.5" r="2" fill="{CREMA_LIGHT}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<circle cx="21.5" cy="8.5" r="2.4" fill="{RUST}"/>'
        ),
        "graph_overtraining_budget": (
            f'<line x1="6" y1="20" x2="22" y2="8" stroke="{ESPRESSO}" stroke-width="1.6" stroke-dasharray="2.5 2"/>'
            f'<line x1="6" y1="16" x2="22" y2="14" stroke="{RUST}" stroke-width="1.8"/>'
            f'<circle cx="12.5" cy="15.2" r="2.3" fill="{RUST}"/>'
        ),
        "graph_delay_rerun_trap": (
            f'<circle cx="14" cy="14" r="7.5" fill="none" stroke="{ESPRESSO}" stroke-width="1.5"/>'
            f'<polyline points="14,9.5 14,14 18,16" fill="none" stroke="{RUST}" stroke-width="1.8" stroke-linecap="round"/>'
        ),
        "diagram_verifier_proxy_gap": (
            f'<rect x="7" y="8" width="5.5" height="13" rx="1.2" fill="{CREMA_LIGHT}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="15.5" y="13" width="5.5" height="8" rx="1.2" fill="{RUST}"/>'
            f'<line x1="5.5" y1="21" x2="22.5" y2="21" stroke="{ESPRESSO}" stroke-width="1.2"/>'
        ),
        "diagram_data_collapse_loop": (
            f'<path d="M 8 10 C 12 7, 18 8, 20 12" fill="none" stroke="{ESPRESSO}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<path d="M 20 16 C 17 20, 11 20, 8 17" fill="none" stroke="{RUST}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<polygon points="21,13 17.5,12 19.5,9.5" fill="{ESPRESSO}"/>'
            f'<polygon points="7,16 10.5,17 8.5,19.5" fill="{RUST}"/>'
        ),
        "diagram_build_vs_buy_moat": (
            f'<rect x="6" y="7" width="16" height="3.6" rx="1" fill="{LATTE_DEEP}" stroke="{BORDER}" stroke-width="0.9"/>'
            f'<rect x="6" y="12.2" width="16" height="3.6" rx="1" fill="{CREMA_LIGHT}" stroke="{ESPRESSO}" stroke-width="0.9"/>'
            f'<rect x="6" y="17.4" width="16" height="4" rx="1" fill="{ESPRESSO}"/>'
            f'<rect x="6" y="17.4" width="3.5" height="4" rx="1" fill="{RUST}"/>'
        ),
        "modular_building_blocks": (
            f'<rect x="6" y="7.5" width="4.8" height="4.8" rx="1" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="11.6" y="7.5" width="4.8" height="4.8" rx="1" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="17.2" y="7.5" width="4.8" height="4.8" rx="1" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="6" y="14.5" width="4.8" height="4.8" rx="1" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="11.6" y="14.5" width="4.8" height="4.8" rx="1" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="17.2" y="13.5" width="4.8" height="5.8" rx="1" fill="{RUST}" stroke="{ESPRESSO}" stroke-width="1"/>'
        ),
        "platform_end_to_end_flow": (
            f'<rect x="5.5" y="7" width="4.5" height="4.5" rx="1" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="11.8" y="7" width="4.5" height="4.5" rx="1" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="18" y="7" width="4.5" height="4.5" rx="1" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="5.5" y="16.5" width="4.5" height="4.5" rx="1" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="11.8" y="16.5" width="4.5" height="4.5" rx="1" fill="{RUST}" stroke="{ESPRESSO}" stroke-width="1"/>'
            f'<rect x="18" y="16.5" width="4.5" height="4.5" rx="1" fill="{ESPRESSO}"/>'
            f'<line x1="10" y1="9.2" x2="11.8" y2="9.2" stroke="{ESPRESSO}" stroke-width="1.2"/>'
            f'<line x1="16.3" y1="9.2" x2="18" y2="9.2" stroke="{ESPRESSO}" stroke-width="1.2"/>'
            f'<line x1="10" y1="18.7" x2="11.8" y2="18.7" stroke="{ESPRESSO}" stroke-width="1.2"/>'
            f'<line x1="16.3" y1="18.7" x2="18" y2="18.7" stroke="{RUST}" stroke-width="1.3"/>'
        ),
        "field_trends_subtrends_map": (
            f'<rect x="5.5" y="7.5" width="6.5" height="3" rx="0.8" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="0.9"/>'
            f'<rect x="5.5" y="12.5" width="6.5" height="3" rx="0.8" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="0.9"/>'
            f'<rect x="5.5" y="17.5" width="6.5" height="3" rx="0.8" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="0.9"/>'
            f'<rect x="16" y="7.5" width="6.5" height="3" rx="0.8" fill="{ESPRESSO}"/>'
            f'<rect x="16" y="12.5" width="6.5" height="3" rx="0.8" fill="{ESPRESSO}"/>'
            f'<rect x="16" y="17.5" width="6.5" height="3" rx="0.8" fill="{ESPRESSO}"/>'
            f'<line x1="14" y1="7" x2="14" y2="21" stroke="{RUST}" stroke-width="2" stroke-linecap="round"/>'
        ),
    }

    glyph = glyphs.get(plate_id, glyphs["architecture_two_plane"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 28 28" '
        f'fill="none" aria-hidden="true">'
        f'<rect x="1" y="1" width="26" height="26" rx="6" fill="{PAPER}" stroke="{border_col}" stroke-width="1.2"/>'
        f"{glyph}"
        f"</svg>"
    )
