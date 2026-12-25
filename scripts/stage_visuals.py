#!/usr/bin/env python3
"""Handcrafted SVG Visual Plate, Data Chart, 2.5D Isometric Cutaway & Custom Icon Engine.

100% pure Python stdlib. Generates publication-grade, zero-CDN vector SVGs
(viewBox="0 0 640 420") in the Signal-Desk editorial palette for all Stage Decks,
Editorial Whitepapers, and stage-editions.json.
"""
from __future__ import annotations

import html
import re
from typing import Any

# Signal-Desk Editorial Palette
BG_DEEP = "#0B1020"
BG_PANEL = "#111827"
BG_SLATE = "#1E293B"
INK = "#F8FAFC"
MUTED = "#94A3B8"
CYAN = "#0EA5E9"
CYAN_LIGHT = "#38BDF8"
EMERALD = "#10B981"
EMERALD_LIGHT = "#34D399"
AMBER = "#F59E0B"
AMBER_LIGHT = "#FCD34D"
ROSE = "#F43F5E"
ROSE_LIGHT = "#FB7185"

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

PLATE_CATALOG: dict[str, dict[str, str]] = {
    "whitespace_matrix": {
        "id": "whitespace_matrix",
        "title": "2×2 Crowding vs. Hard-Limit White-Space Matrix",
        "category": "Market Structure",
        "metric": "6 White-Space Wedges",
        "accent": EMERALD,
        "summary": "Maps capital crowding against physical and verification moats across Energy, Sensing, Bio, Software, Robotics, and Silicon.",
    },
    "patent_heatmap": {
        "id": "patent_heatmap",
        "title": "Patent Density vs. Open-IP CPC Map",
        "category": "IP Landscape",
        "metric": "6 Verified CPC Tracks",
        "accent": CYAN,
        "summary": "Contrasts incumbent patent thickets with open-IP white space across H05K 7/20, G06V 10/70, G16B 15/00, G06F 21/53, G06N 20/00, and G01S 13/931.",
    },
    "unit_economics_waterfall": {
        "id": "unit_economics_waterfall",
        "title": "Plain-Math Cost-Collapse Waterfall",
        "category": "Unit Economics",
        "metric": "$22.88 → $2.36 (-89.7%)",
        "accent": EMERALD,
        "summary": "Architecture-fixed unit economics: 90% prefix caching, 8× serving wattage drop, and $1.77M/MW liquid cooling loop.",
    },
    "horizon_roadmap": {
        "id": "horizon_roadmap",
        "title": "2026–2031 Frontier Milestone & Inflection Timeline",
        "category": "3–5 Year Horizon",
        "metric": "2 Disproof Gates",
        "accent": CYAN,
        "summary": "Multi-track 5-year roadmap spanning Silicon/Power, Verified Software Factories, and Physical/Bio Loops with explicit falsification gates.",
    },
    "six_limits_radar": {
        "id": "six_limits_radar",
        "title": "Six Fundamental Limits Bottleneck Profile",
        "category": "First Principles",
        "metric": "6 Hard Limits",
        "accent": AMBER,
        "summary": "Hexagonal bottleneck radar across information, waiting/movement, feedback/delay, sample support, boundary constraint, and proxy gap.",
    },
    "architecture_two_plane": {
        "id": "architecture_two_plane",
        "title": "Two-Plane Platform Architecture & Audit Ledger",
        "category": "System Architecture",
        "metric": "SHA-256 Pinned",
        "accent": CYAN,
        "summary": "Couples Frontier Signal Atlas (Evidence/Research Plane) with RooflineOS (Hardware/Execution Plane) through Blind Meaning Review.",
    },
    "iso_energy_800vdc": {
        "id": "iso_energy_800vdc",
        "title": "2.5D Cutaway: 800 VDC Sidecar & Cold-Plate Rack",
        "category": "Energy & Thermal",
        "metric": "120 kW/Rack · $1.77M/MW",
        "accent": AMBER,
        "summary": "800 VDC high-voltage power sidecar feeding a liquid-cooled cold-plate server rack via UQD couplings and CDU heat loop.",
    },
    "iso_sensing_fusion": {
        "id": "iso_sensing_fusion",
        "title": "2.5D Cutaway: Multimodal New-Senses Fusion Stack",
        "category": "Multimodal Sensing",
        "metric": "5 Modalities · <8ms Sync",
        "accent": CYAN,
        "summary": "Camera, 77GHz radar, 3D lidar, tactile array, and acoustic streams converging into a compact-state fusion core.",
    },
    "iso_bio_wetlab": {
        "id": "iso_bio_wetlab",
        "title": "2.5D Cutaway: Closed-Loop AI Bio & Microfluidic Wet-Lab",
        "category": "AI for Science & Bio",
        "metric": "48h Assay Feedback Loop",
        "accent": EMERALD,
        "summary": "All-atom molecular predictor coupled to microfluidic assay channels and robotic wet-lab telemetry.",
    },
    "iso_software_factory": {
        "id": "iso_software_factory",
        "title": "2.5D Cutaway: Autonomous Software Factory & Merge Gate",
        "category": "Software Factories",
        "metric": "0 Host Keys · Hash-Pinned",
        "accent": CYAN,
        "summary": "Exact call-graph scanner feeding an isolated MicroVM sandbox cage and cryptographic pass/fail merge verifier.",
    },
    "iso_world_robotics": {
        "id": "iso_world_robotics",
        "title": "2.5D Cutaway: Hybrid Neural-Physics World Model & Robot",
        "category": "Physical AI & Robotics",
        "metric": "1 kHz Torque Feedback",
        "accent": EMERALD,
        "summary": "Neural world predictor constrained by a hard physics contact solver driving a compliant robotic actuator loop.",
    },
    "iso_silicon_roofline": {
        "id": "iso_silicon_roofline",
        "title": "2.5D Cutaway: HBM Memory Wall vs. On-Chip SRAM Roofline",
        "category": "Silicon & Roofline",
        "metric": "8× Serving Wattage Drop",
        "accent": AMBER,
        "summary": "Contrasts wide, congested off-chip HBM bandwidth against local on-chip SRAM tiles feeding matrix compute units.",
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
    stroke: str = "#334155",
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
        f'<g{op_attr}>'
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
    """Wrap plate artwork in a consistent 640x420 Signal-Desk architectural frame."""
    sub_text = subtitle.strip() if subtitle else PLATE_CATALOG[pid]["metric"]
    if len(sub_text) > 54:
        sub_text = sub_text[:51].rstrip() + "..."
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 420" width="640" height="420" '
        f'role="img" aria-label="{_esc(title)}">'
        f"<defs>"
        f'<pattern id="{pid}-grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M 24 0 L 0 0 0 24" fill="none" stroke="#1E293B" stroke-width="0.65" opacity="0.65"/>'
        f"</pattern>"
        f'<linearGradient id="{pid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#0B1020"/>'
        f'<stop offset="100%" stop-color="#111827"/>'
        f"</linearGradient>"
        f'<filter id="{pid}-shadow" x="-12%" y="-12%" width="124%" height="124%">'
        f'<feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#000000" flood-opacity="0.45"/>'
        f"</filter>"
        f"{extra_defs}"
        f"</defs>"
        # Outer frame
        f'<rect x="0" y="0" width="640" height="420" rx="12" fill="url(#{pid}-bg)"/>'
        f'<rect x="0" y="0" width="640" height="420" rx="12" fill="url(#{pid}-grid)"/>'
        f'<rect x="1" y="1" width="638" height="418" rx="11" fill="none" stroke="#1E293B" stroke-width="1.5"/>'
        # Top accent hairline
        f'<rect x="16" y="1" width="140" height="3" rx="1.5" fill="{accent}"/>'
        # Header band
        f'<text x="24" y="27" fill="{accent}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.4">{_esc(kicker.upper())}</text>'
        f'<text x="24" y="47" fill="{INK}" font-family="{FONT_SANS}" font-size="15.5" font-weight="700">{_esc(title)}</text>'
        # Right metric pill
        f'<rect x="436" y="16" width="182" height="24" rx="12" fill="#0F172A" stroke="{accent}" stroke-width="1" opacity="0.92"/>'
        f'<text x="527" y="31.5" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.5" font-weight="600">{_esc(sub_text)}</text>'
        f'<line x1="24" y1="58" x2="616" y2="58" stroke="#1E293B" stroke-width="1"/>'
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
        (132, 104, "800VDC Liquid", EMERALD),
        (225, 114, "SRAM Roofline", CYAN),
        (158, 152, "Closed-Loop Bio", EMERALD),
        (264, 146, "Verified Factory", CYAN),
        (194, 186, "Hybrid Robotics", EMERALD),
        (292, 182, "New-Senses Fusion", CYAN),
    ]
    ro_points = [
        (430, 266, "Chat Wrappers", ROSE),
        (492, 294, "Prompt Routers", ROSE),
        (408, 314, "Thin API Agents", ROSE),
        (536, 256, "Generic Copilot", AMBER),
        (472, 232, "Point Eval Tools", AMBER),
    ]

    dots: list[str] = []
    for cx, cy, label, col in ws_points:
        dots.append(
            f'<circle cx="{cx}" cy="{cy}" r="12" fill="{col}" opacity="0.16"/>'
            f'<circle cx="{cx}" cy="{cy}" r="5.5" fill="{col}" stroke="{INK}" stroke-width="1.2"/>'
            f'<text x="{cx + 10}" y="{cy + 3.5}" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600">{_esc(label)}</text>'
        )
    for cx, cy, label, col in ro_points:
        dots.append(
            f'<circle cx="{cx}" cy="{cy}" r="9" fill="{col}" opacity="0.15"/>'
            f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{col}" stroke="#0B1020" stroke-width="1"/>'
            f'<text x="{cx}" y="{cy + 16}" text-anchor="middle" fill="#CBD5E1" font-family="{FONT_SANS}" font-size="9.5">{_esc(label)}</text>'
        )

    body = (
        # Quadrant backgrounds
        f'<rect x="76" y="74" width="260" height="136" fill="{EMERALD}" opacity="0.09"/>'
        f'<rect x="336" y="74" width="260" height="136" fill="{AMBER}" opacity="0.06"/>'
        f'<rect x="76" y="210" width="260" height="136" fill="#1E293B" opacity="0.22"/>'
        f'<rect x="336" y="210" width="260" height="136" fill="{ROSE}" opacity="0.09"/>'
        # Quadrant border & crosshairs
        f'<rect x="76" y="74" width="520" height="272" rx="6" fill="none" stroke="#334155" stroke-width="1.2"/>'
        f'<line x1="336" y1="74" x2="336" y2="346" stroke="#475569" stroke-width="1" stroke-dasharray="4 4"/>'
        f'<line x1="76" y1="210" x2="596" y2="210" stroke="#475569" stroke-width="1" stroke-dasharray="4 4"/>'
        # Quadrant labels
        f'<text x="88" y="90" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">WHITE-SPACE WEDGE · HIGH MOAT</text>'
        f'<text x="584" y="90" text-anchor="end" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">CAPITAL-HEAVY FRONTIER</text>'
        f'<text x="88" y="336" fill="{MUTED}" font-family="{FONT_MONO}" font-size="9">COMMODITY UTILITY</text>'
        f'<text x="584" y="336" text-anchor="end" fill="{ROSE_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">RED OCEAN · CROWDED</text>'
        # Data points
        + "".join(dots)
        # Axes labels
        + f'<text x="336" y="368" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="11" font-weight="600">Capital Crowding (Low → High Red Ocean)</text>'
        + f'<text x="26" y="210" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="11" font-weight="600" transform="rotate(-90 26 210)">Physical / Verification Moat (↑)</text>'
        # Legend bar
        + f'<rect x="76" y="382" width="520" height="26" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        + f'<circle cx="96" cy="395" r="4" fill="{EMERALD}"/><text x="106" y="398.5" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">Physical / Bio / Robotics Wedge</text>'
        + f'<circle cx="288" cy="395" r="4" fill="{CYAN}"/><text x="298" y="398.5" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">Silicon / Verification Wedge</text>'
        + f'<circle cx="464" cy="395" r="4" fill="{ROSE}"/><text x="474" y="398.5" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">Crowded Wrapper Cluster</text>'
    )
    return _svg_shell(
        pid,
        "Startup Crowding vs. Hard-Limit White Space",
        "Market Structure · Plate 01",
        subtitle,
        EMERALD,
        body,
    )


# ---------------------------------------------------------------------------
# 2. patent_heatmap
# ---------------------------------------------------------------------------

def _render_patent_heatmap(subtitle: str = "") -> str:
    pid = "patent_heatmap"
    tracks = [
        ("H05K 7/20", "800VDC Cold-Plate Thermal", 34, 66),
        ("G06V 10/70", "Multimodal Sensor Fusion", 52, 48),
        ("G16B 15/00", "Closed-Loop Bio Assay", 28, 72),
        ("G06F 21/53", "MicroVM Verified Sandbox", 31, 69),
        ("G06N 20/00", "Test-Time Verifier RL", 62, 38),
        ("G01S 13/931", "Radar / Lidar Grounding", 44, 56),
    ]
    bar_x = 276
    bar_w = 324
    rows: list[str] = []
    for idx, (cpc, label, thicket_pct, open_pct) in enumerate(tracks):
        y = 84 + idx * 45
        tw = round(bar_w * thicket_pct / 100.0, 1)
        ow = round(bar_w - tw, 1)
        rows.append(
            # CPC pill
            f'<rect x="24" y="{y}" width="84" height="26" rx="5" fill="#0F172A" stroke="{CYAN}" stroke-width="1"/>'
            f'<text x="66" y="{y + 16.5}" text-anchor="middle" fill="{CYAN_LIGHT}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">{_esc(cpc)}</text>'
            # Domain label
            f'<text x="118" y="{y + 16.5}" fill="{INK}" font-family="{FONT_SANS}" font-size="11" font-weight="600">{_esc(label)}</text>'
            # Stacked bar
            f'<rect x="{bar_x}" y="{y + 3}" width="{tw}" height="20" rx="3" fill="{ROSE}" opacity="0.82"/>'
            f'<rect x="{bar_x + tw + 2}" y="{y + 3}" width="{max(10, ow - 2)}" height="20" rx="3" fill="{EMERALD}" opacity="0.85"/>'
            f'<text x="{bar_x + tw / 2}" y="{y + 16.5}" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">{thicket_pct}%</text>'
            f'<text x="{bar_x + tw + ow / 2}" y="{y + 16.5}" text-anchor="middle" fill="#04131E" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">{open_pct}% Open</text>'
        )

    body = (
        f'<text x="24" y="74" fill="{MUTED}" font-family="{FONT_MONO}" font-size="9">CPC CLASS</text>'
        f'<text x="118" y="74" fill="{MUTED}" font-family="{FONT_MONO}" font-size="9">TECHNICAL DOMAIN</text>'
        f'<text x="{bar_x}" y="74" fill="{ROSE_LIGHT}" font-family="{FONT_MONO}" font-size="9">INCUMBENT THICKET</text>'
        f'<text x="{bar_x + bar_w}" y="74" text-anchor="end" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9">OPEN IP WHITE SPACE</text>'
        + "".join(rows)
        # Scale ticks
        + f'<line x1="{bar_x}" y1="358" x2="{bar_x + bar_w}" y2="358" stroke="#334155" stroke-width="1"/>'
        + f'<text x="{bar_x}" y="371" fill="{MUTED}" font-family="{FONT_MONO}" font-size="9">0%</text>'
        + f'<text x="{bar_x + bar_w / 2}" y="371" text-anchor="middle" fill="{MUTED}" font-family="{FONT_MONO}" font-size="9">50%</text>'
        + f'<text x="{bar_x + bar_w}" y="371" text-anchor="end" fill="{MUTED}" font-family="{FONT_MONO}" font-size="9">100%</text>'
        # Legend footer
        + f'<rect x="24" y="382" width="592" height="26" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        + f'<rect x="38" y="390" width="12" height="10" rx="2" fill="{ROSE}"/><text x="56" y="398.5" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">Dense Incumbent Patent Thicket</text>'
        + f'<rect x="248" y="390" width="12" height="10" rx="2" fill="{EMERALD}"/><text x="266" y="398.5" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">Defensible Open-IP White Space</text>'
        + f'<text x="602" y="398.5" text-anchor="end" fill="{CYAN_LIGHT}" font-family="{FONT_MONO}" font-size="9">CPC VERIFIED</text>'
    )
    return _svg_shell(
        pid,
        "Patent Density vs. Open-IP CPC Map",
        "IP & Moat Analysis · Plate 02",
        subtitle,
        CYAN,
        body,
    )


# ---------------------------------------------------------------------------
# 3. unit_economics_waterfall
# ---------------------------------------------------------------------------

def _render_unit_economics_waterfall(subtitle: str = "") -> str:
    pid = "unit_economics_waterfall"
    # Baseline y=334 ($0), max height 210px = $24 -> 8.75 px per dollar
    base_y = 334.0
    scale = 210.0 / 24.0

    def _y(val: float) -> float:
        return round(base_y - val * scale, 1)

    bars = [
        ("Uncached", 0.0, 22.88, ROSE, "$22.88"),
        ("90% Cache", 8.68, 22.88, CYAN, "-$14.20"),
        ("Tier Route", 3.86, 8.68, CYAN_LIGHT, "-$4.82"),
        ("Call Graph", 2.36, 3.86, EMERALD_LIGHT, "-$1.50"),
        ("Net Fixed", 0.0, 2.36, EMERALD, "$2.36"),
    ]

    bar_svg: list[str] = []
    # Grid lines
    for dollar in (0, 6, 12, 18, 24):
        gy = _y(dollar)
        bar_svg.append(
            f'<line x1="54" y1="{gy}" x2="412" y2="{gy}" stroke="#1E293B" stroke-width="1" stroke-dasharray="3 3"/>'
            f'<text x="48" y="{gy + 3.5}" text-anchor="end" fill="{MUTED}" font-family="{FONT_MONO}" font-size="9">${dollar}</text>'
        )

    for idx, (lbl, low, high, col, val_txt) in enumerate(bars):
        bx = 64 + idx * 69
        y_top = _y(high)
        y_bot = _y(low)
        bh = max(4.0, round(y_bot - y_top, 1))
        bar_svg.append(
            f'<rect x="{bx}" y="{y_top}" width="52" height="{bh}" rx="4" fill="{col}" filter="url(#{pid}-shadow)"/>'
            f'<text x="{bx + 26}" y="{y_top - 7}" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="10" font-weight="700">{val_txt}</text>'
            f'<text x="{bx + 26}" y="352" text-anchor="middle" fill="#CBD5E1" font-family="{FONT_SANS}" font-size="9.5" font-weight="600">{lbl}</text>'
        )
        if idx < len(bars) - 1:
            conn_y = _y(low if idx > 0 else high)
            if idx == 0:
                conn_y = _y(22.88)
            bar_svg.append(
                f'<line x1="{bx + 52}" y1="{conn_y}" x2="{bx + 69}" y2="{conn_y}" stroke="#64748B" stroke-width="1" stroke-dasharray="2 2"/>'
            )

    # Right KPI side-cards
    kpis = (
        f'<rect x="434" y="84" width="182" height="114" rx="10" fill="#0F172A" stroke="{AMBER}" stroke-width="1.2" filter="url(#{pid}-shadow)"/>'
        f'<text x="448" y="106" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">SERVING ENERGY</text>'
        f'<text x="448" y="144" fill="{INK}" font-family="{FONT_SANS}" font-size="32" font-weight="800">8×</text>'
        f'<text x="448" y="164" fill="#CBD5E1" font-family="{FONT_SANS}" font-size="11" font-weight="600">Wattage Drop</text>'
        f'<text x="448" y="182" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9.5">On-chip SRAM + FP4 roofline</text>'
        f'<rect x="434" y="214" width="182" height="120" rx="10" fill="#0F172A" stroke="{CYAN}" stroke-width="1.2" filter="url(#{pid}-shadow)"/>'
        f'<text x="448" y="236" fill="{CYAN_LIGHT}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">LIQUID COOLING LOOP</text>'
        f'<text x="448" y="274" fill="{INK}" font-family="{FONT_SANS}" font-size="25" font-weight="800">$1.77M</text>'
        f'<text x="448" y="294" fill="#CBD5E1" font-family="{FONT_SANS}" font-size="11" font-weight="600">Capex per MW</text>'
        f'<text x="448" y="314" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9.5">800 VDC + direct cold-plate</text>'
    )

    body = (
        f'<text x="54" y="76" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">CODING SESSION COST COLLAPSE ($ / JOB)</text>'
        + "".join(bar_svg)
        + kpis
        + f'<rect x="24" y="376" width="592" height="28" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        + f'<text x="38" y="394" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="10" font-weight="700">PLAIN-MATH VERDICT:</text>'
        + f'<text x="172" y="394" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10.5">10,000 monthly jobs drop from $228.8k → $23.6k ($2.46M/yr saved)</text>'
    )
    return _svg_shell(
        pid,
        "Plain-Math Cost-Collapse Waterfall",
        "Unit Economics · Plate 03",
        subtitle,
        EMERALD,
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
            "SILICON & POWER",
            CYAN,
            [
                (118, "800VDC Pilots"),
                (236, "Cold-Plate Racks"),
                (354, "SRAM Tiled Pods"),
                (472, "8× Wattage Drop"),
                (576, "MW Liquid Fabric"),
            ],
        ),
        (
            214,
            "VERIFIED SOFTWARE",
            EMERALD,
            [
                (118, "Prefix Cache"),
                (236, "MicroVM Gates"),
                (354, "Call-Graph Ops"),
                (472, "Self-Verify PRs"),
                (576, "Signed Factories"),
            ],
        ),
        (
            300,
            "PHYSICAL & BIO",
            AMBER,
            [
                (118, "Hybrid Simulators"),
                (236, "48h Assay Loops"),
                (354, "Sensor Fusion"),
                (472, "Compliant Arms"),
                (576, "Certified Field AI"),
            ],
        ),
    ]

    parts: list[str] = []
    # Year columns & headers
    for yr, x in years:
        parts.append(
            f'<line x1="{x}" y1="88" x2="{x}" y2="352" stroke="#1E293B" stroke-width="1"/>'
            f'<rect x="{x - 28}" y="68" width="56" height="20" rx="10" fill="#0F172A" stroke="#334155"/>'
            f'<text x="{x}" y="81.5" text-anchor="middle" fill="{INK}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">{yr}</text>'
        )

    # Disproof gates
    for gx, g_lbl in [(295, "DISPROOF GATE A"), (524, "DISPROOF GATE B")]:
        parts.append(
            f'<line x1="{gx}" y1="92" x2="{gx}" y2="354" stroke="{ROSE}" stroke-width="1.3" stroke-dasharray="4 4"/>'
            f'<rect x="{gx - 48}" y="352" width="96" height="18" rx="4" fill="#3F1221" stroke="{ROSE}" stroke-width="0.9"/>'
            f'<text x="{gx}" y="364" text-anchor="middle" fill="{ROSE_LIGHT}" font-family="{FONT_MONO}" font-size="8.2" font-weight="700">{g_lbl}</text>'
        )

    # Tracks and nodes
    for ty, t_label, col, milestones in tracks:
        parts.append(
            f'<text x="24" y="{ty - 14}" fill="{col}" font-family="{FONT_MONO}" font-size="9" font-weight="700">{_esc(t_label)}</text>'
            f'<line x1="90" y1="{ty}" x2="594" y2="{ty}" stroke="{col}" stroke-width="2.5" opacity="0.65"/>'
        )
        for idx, (mx, mlbl) in enumerate(milestones):
            if idx in (2, 4):
                # Inflection diamond
                parts.append(
                    f'<polygon points="{mx},{ty - 8} {mx + 8},{ty} {mx},{ty + 8} {mx - 8},{ty}" fill="{col}" stroke="{INK}" stroke-width="1.2"/>'
                )
            else:
                parts.append(
                    f'<circle cx="{mx}" cy="{ty}" r="5.5" fill="#0B1020" stroke="{col}" stroke-width="2.2"/>'
                )
            parts.append(
                f'<text x="{mx}" y="{ty + 22}" text-anchor="middle" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="9.2" font-weight="600">{_esc(mlbl)}</text>'
            )

    parts.append(
        f'<rect x="24" y="382" width="592" height="26" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        f'<circle cx="42" cy="395" r="4" fill="#0B1020" stroke="{CYAN}" stroke-width="2"/><text x="54" y="398.5" fill="#CBD5E1" font-family="{FONT_SANS}" font-size="10">Deployment Milestone</text>'
        f'<polygon points="196,390 201,395 196,400 191,395" fill="{EMERALD}"/><text x="208" y="398.5" fill="#CBD5E1" font-family="{FONT_SANS}" font-size="10">Cost / Physics Inflection</text>'
        f'<line x1="362" y1="395" x2="380" y2="395" stroke="{ROSE}" stroke-width="1.5" stroke-dasharray="3 2"/><text x="388" y="398.5" fill="#CBD5E1" font-family="{FONT_SANS}" font-size="10">Falsifiable Disproof Gate</text>'
    )

    return _svg_shell(
        pid,
        "2026–2031 Frontier Milestone & Inflection Timeline",
        "3–5 Year Horizon · Plate 04",
        subtitle,
        CYAN,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 5. six_limits_radar
# ---------------------------------------------------------------------------

def _render_six_limits_radar(subtitle: str = "") -> str:
    pid = "six_limits_radar"
    import math

    cx, cy = 198.0, 224.0
    radius = 104.0
    limits = [
        ("waiting_or_movement", "Waiting / Movement", 0.92, 0.34, AMBER),
        ("information", "Information Loss", 0.80, 0.30, CYAN),
        ("feedback_or_delay", "Feedback / Delay", 0.88, 0.38, EMERALD),
        ("sample_support", "Sample Support", 0.84, 0.42, CYAN_LIGHT),
        ("boundary_constraint", "Boundary Limit", 0.76, 0.28, EMERALD_LIGHT),
        ("incentive_or_proxy_gap", "Proxy Gap", 0.90, 0.32, ROSE),
    ]

    def _polar(idx: int, frac: float) -> tuple[float, float]:
        ang = -math.pi / 2 + idx * (math.pi / 3)
        return round(cx + radius * frac * math.cos(ang), 1), round(cy + radius * frac * math.sin(ang), 1)

    parts: list[str] = []
    # Concentric hexagons
    for ring in (0.33, 0.66, 1.0):
        pts = " ".join(f"{px},{py}" for px, py in (_polar(i, ring) for i in range(6)))
        parts.append(f'<polygon points="{pts}" fill="none" stroke="#334155" stroke-width="0.9" opacity="0.8"/>')

    # Spokes + axis labels
    for i, (key, lbl, _, _, _) in enumerate(limits):
        ex, ey = _polar(i, 1.0)
        lx, ly = _polar(i, 1.24)
        anchor = "middle"
        if lx < cx - 18:
            anchor = "end"
        elif lx > cx + 18:
            anchor = "start"
        parts.append(
            f'<line x1="{cx}" y1="{cy}" x2="{ex}" y2="{ey}" stroke="#334155" stroke-width="0.9"/>'
            f'<text x="{lx}" y="{ly + 3}" text-anchor="{anchor}" fill="#E2E8F0" font-family="{FONT_MONO}" font-size="8.8" font-weight="600">{_esc(key)}</text>'
        )

    # Polygons: Unconstrained Hype vs First-Principles Fixed
    hype_pts = " ".join(f"{px},{py}" for px, py in (_polar(i, lim[2]) for i, lim in enumerate(limits)))
    fixed_pts = " ".join(f"{px},{py}" for px, py in (_polar(i, lim[3]) for i, lim in enumerate(limits)))
    parts.append(
        f'<polygon points="{hype_pts}" fill="{ROSE}" fill-opacity="0.16" stroke="{ROSE}" stroke-width="1.8" stroke-dasharray="4 3"/>'
        f'<polygon points="{fixed_pts}" fill="{CYAN}" fill-opacity="0.28" stroke="{EMERALD}" stroke-width="2.2"/>'
    )
    for i, lim in enumerate(limits):
        fx, fy = _polar(i, lim[3])
        parts.append(f'<circle cx="{fx}" cy="{fy}" r="3.5" fill="{EMERALD}" stroke="{INK}" stroke-width="1"/>')

    # Right ranked bottleneck bars
    parts.append(f'<text x="382" y="84" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">BOTTLENECK PRESSURE REDUCTION</text>')
    for i, (key, lbl, before, after, col) in enumerate(limits):
        ry = 100 + i * 44
        bw = 216
        parts.append(
            f'<text x="382" y="{ry}" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600">{_esc(lbl)}</text>'
            f'<text x="598" y="{ry}" text-anchor="end" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9">-{int((before - after) * 100)}%</text>'
            f'<rect x="382" y="{ry + 6}" width="{bw}" height="12" rx="4" fill="#1E293B"/>'
            f'<rect x="382" y="{ry + 6}" width="{round(bw * before, 1)}" height="12" rx="4" fill="{ROSE}" opacity="0.32"/>'
            f'<rect x="382" y="{ry + 6}" width="{round(bw * after, 1)}" height="12" rx="4" fill="{col}"/>'
        )

    parts.append(
        f'<rect x="24" y="382" width="592" height="26" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        f'<line x1="40" y1="395" x2="62" y2="395" stroke="{ROSE}" stroke-width="2" stroke-dasharray="4 2"/><text x="70" y="398.5" fill="#CBD5E1" font-family="{FONT_SANS}" font-size="10">Baseline Unconstrained Bottleneck</text>'
        f'<rect x="280" y="390" width="14" height="10" rx="2" fill="{EMERALD}"/><text x="300" y="398.5" fill="#CBD5E1" font-family="{FONT_SANS}" font-size="10">Architecture-Fixed Residual Load</text>'
    )

    return _svg_shell(
        pid,
        "Six Fundamental Limits Bottleneck Profile",
        "First-Principles Limits · Plate 05",
        subtitle,
        AMBER,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 6. architecture_two_plane
# ---------------------------------------------------------------------------

def _render_architecture_two_plane(subtitle: str = "") -> str:
    pid = "architecture_two_plane"
    body = (
        # Plane 1: Frontier Signal Atlas
        f'<rect x="28" y="78" width="388" height="126" rx="10" fill="#0F172A" stroke="{CYAN}" stroke-width="1.6" filter="url(#{pid}-shadow)"/>'
        f'<rect x="28" y="78" width="388" height="28" rx="10" fill="{CYAN}" opacity="0.18"/>'
        f'<text x="44" y="96" fill="{CYAN_LIGHT}" font-family="{FONT_MONO}" font-size="10" font-weight="700">PLANE 1 · FRONTIER SIGNAL ATLAS (EVIDENCE)</text>'
        f'<rect x="44" y="118" width="112" height="72" rx="6" fill="#1E293B" stroke="#334155"/>'
        f'<text x="100" y="142" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">3-Lens Signal</text>'
        f'<text x="100" y="159" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Academia · Lab</text>'
        f'<text x="100" y="173" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Industry Gap</text>'
        f'<rect x="166" y="118" width="112" height="72" rx="6" fill="#1E293B" stroke="#334155"/>'
        f'<text x="222" y="142" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">5-Rung Ladder</text>'
        f'<text x="222" y="159" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">6 Hard Limits</text>'
        f'<text x="222" y="173" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Disproof Test</text>'
        f'<rect x="288" y="118" width="112" height="72" rx="6" fill="#1E293B" stroke="#334155"/>'
        f'<text x="344" y="142" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">MML Plain Text</text>'
        f'<text x="344" y="159" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Everyday Words</text>'
        f'<text x="344" y="173" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Course Anchors</text>'
        # Bidirectional bridge
        f'<line x1="168" y1="204" x2="168" y2="244" stroke="{CYAN}" stroke-width="2"/>'
        f'<polygon points="168,246 163,237 173,237" fill="{CYAN}"/>'
        f'<line x1="276" y1="244" x2="276" y2="204" stroke="{EMERALD}" stroke-width="2"/>'
        f'<polygon points="276,202 271,211 281,211" fill="{EMERALD}"/>'
        f'<rect x="182" y="213" width="80" height="20" rx="4" fill="#0B1020" stroke="#334155"/>'
        f'<text x="222" y="226" text-anchor="middle" fill="#CBD5E1" font-family="{FONT_MONO}" font-size="8.5">PINNED SPEC</text>'
        # Plane 2: RooflineOS
        f'<rect x="28" y="246" width="388" height="126" rx="10" fill="#0F172A" stroke="{EMERALD}" stroke-width="1.6" filter="url(#{pid}-shadow)"/>'
        f'<rect x="28" y="246" width="388" height="28" rx="10" fill="{EMERALD}" opacity="0.18"/>'
        f'<text x="44" y="264" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="10" font-weight="700">PLANE 2 · ROOFLINEOS (HARDWARE &amp; EXECUTION)</text>'
        f'<rect x="44" y="286" width="112" height="72" rx="6" fill="#1E293B" stroke="#334155"/>'
        f'<text x="100" y="310" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Zero-GPU Labs</text>'
        f'<text x="100" y="327" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Deterministic</text>'
        f'<text x="100" y="341" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Python Proofs</text>'
        f'<rect x="166" y="286" width="112" height="72" rx="6" fill="#1E293B" stroke="#334155"/>'
        f'<text x="222" y="310" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Roofline Engine</text>'
        f'<text x="222" y="327" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">HBM vs. SRAM</text>'
        f'<text x="222" y="341" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Watt/Token Cap</text>'
        f'<rect x="288" y="286" width="112" height="72" rx="6" fill="#1E293B" stroke="#334155"/>'
        f'<text x="344" y="310" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">MicroVM Gate</text>'
        f'<text x="344" y="327" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">0 Host Keys</text>'
        f'<text x="344" y="341" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">CI Verifier</text>'
        # Horizontal connectors to Audit Spine
        f'<line x1="416" y1="142" x2="452" y2="142" stroke="{AMBER}" stroke-width="2"/>'
        f'<polygon points="454,142 446,137 446,147" fill="{AMBER}"/>'
        f'<line x1="416" y1="310" x2="452" y2="310" stroke="{AMBER}" stroke-width="2"/>'
        f'<polygon points="454,310 446,305 446,315" fill="{AMBER}"/>'
        # Right Spine: Blind Meaning Review & SHA-256 Ledger
        f'<rect x="454" y="78" width="162" height="294" rx="10" fill="#0F172A" stroke="{AMBER}" stroke-width="1.6" filter="url(#{pid}-shadow)"/>'
        f'<rect x="454" y="78" width="162" height="32" rx="10" fill="{AMBER}" opacity="0.2"/>'
        f'<text x="535" y="98" text-anchor="middle" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">AUDIT &amp; REVIEW GATE</text>'
        f'<rect x="468" y="124" width="134" height="62" rx="6" fill="#1E293B" stroke="{AMBER}" stroke-width="0.9"/>'
        f'<text x="535" y="144" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Blind Meaning</text>'
        f'<text x="535" y="159" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Review</text>'
        f'<text x="535" y="176" text-anchor="middle" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="8.5">claims_allowed: false</text>'
        f'<line x1="535" y1="186" x2="535" y2="210" stroke="{AMBER}" stroke-width="1.5"/>'
        f'<polygon points="535,212 530,204 540,204" fill="{AMBER}"/>'
        f'<rect x="468" y="212" width="134" height="62" rx="6" fill="#1E293B" stroke="{CYAN}" stroke-width="0.9"/>'
        f'<text x="535" y="233" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">SHA-256 Pin</text>'
        f'<text x="535" y="248" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Audit Ledger</text>'
        f'<text x="535" y="264" text-anchor="middle" fill="{CYAN_LIGHT}" font-family="{FONT_MONO}" font-size="8.5">Immutable Hashes</text>'
        f'<line x1="535" y1="274" x2="535" y2="298" stroke="{EMERALD}" stroke-width="1.5"/>'
        f'<polygon points="535,300 530,292 540,292" fill="{EMERALD}"/>'
        f'<rect x="468" y="300" width="134" height="56" rx="6" fill="#064E3B" stroke="{EMERALD}" stroke-width="1"/>'
        f'<text x="535" y="322" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700">Stage Release</text>'
        f'<text x="535" y="340" text-anchor="middle" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="8.5">HTML · PDF · PPTX</text>'
        # Footer
        f'<rect x="28" y="384" width="588" height="24" rx="5" fill="#0F172A" stroke="#1E293B"/>'
        f'<text x="322" y="399.5" text-anchor="middle" fill="{MUTED}" font-family="{FONT_MONO}" font-size="9">ZERO UNVERIFIED CLAIMS · EVERY STAGE BRIEF TRACEABLE TO SOURCE SHA-256</text>'
    )
    return _svg_shell(
        pid,
        "Two-Plane Platform Architecture",
        "System Architecture · Plate 06",
        subtitle,
        CYAN,
        body,
    )


# ---------------------------------------------------------------------------
# 7. iso_energy_800vdc
# ---------------------------------------------------------------------------

def _render_iso_energy_800vdc(subtitle: str = "") -> str:
    pid = "iso_energy_800vdc"
    ox, oy, sc = 260.0, 290.0, 24.0
    parts: list[str] = []

    # Isometric floor slab
    parts.append(_iso_box(-5.5, -2.5, -0.4, 13.0, 6.2, 0.4, ox, oy, sc, "#162038", "#0F172A", "#1E293B", "#334155"))

    # Left: 800 VDC Power Sidecar
    parts.append(_iso_box(-4.2, -1.2, 0.0, 2.2, 2.6, 5.4, ox, oy, sc, "#D97706", "#92400E", "#B45309", "#FCD34D", 1.1))
    # Sidecar busbar strip
    parts.append(_iso_box(-3.6, 1.4, 0.6, 1.0, 0.25, 4.2, ox, oy, sc, AMBER_LIGHT, AMBER, "#D97706", "#0B1020", 0.8))

    # Center: Liquid-Cooled Cold-Plate Rack (5 stacked compute blades)
    for b in range(5):
        bz = 0.2 + b * 1.15
        parts.append(_iso_box(-0.5, -1.4, bz, 3.2, 3.0, 0.85, ox, oy, sc, "#1E293B", "#0F172A", "#334155", CYAN, 0.9))
        # Cold plate copper/cyan accent stripe
        parts.append(_iso_box(-0.4, 1.6, bz + 0.25, 3.0, 0.12, 0.3, ox, oy, sc, CYAN_LIGHT, CYAN, "#0284C7", "#0B1020", 0.5))

    # Right: Coolant Distribution Unit (CDU) + Manifolds
    parts.append(_iso_box(4.2, -1.2, 0.0, 2.0, 2.6, 4.2, ox, oy, sc, "#0EA5E9", "#0369A1", "#0284C7", "#7DD3FC", 1.1))

    # Isometric Pipes: Cold Supply (Cyan) & Hot Return (Rose) + UQD Couplings
    c1 = _iso_pt(4.2, 0.0, 1.1, ox, oy, sc)
    c2 = _iso_pt(2.7, 0.0, 1.1, ox, oy, sc)
    h1 = _iso_pt(2.7, 0.8, 4.4, ox, oy, sc)
    h2 = _iso_pt(4.2, 0.8, 4.4, ox, oy, sc)
    p1 = _iso_pt(-2.0, 0.2, 3.6, ox, oy, sc)
    p2 = _iso_pt(-0.5, 0.2, 3.6, ox, oy, sc)

    parts.append(
        # 800VDC high-voltage bus conduit
        f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="{AMBER_LIGHT}" stroke-width="5" stroke-linecap="round"/>'
        # Cold supply pipe
        f'<line x1="{c1[0]}" y1="{c1[1]}" x2="{c2[0]}" y2="{c2[1]}" stroke="{CYAN_LIGHT}" stroke-width="5" stroke-linecap="round"/>'
        # Hot return pipe
        f'<line x1="{h1[0]}" y1="{h1[1]}" x2="{h2[0]}" y2="{h2[1]}" stroke="{ROSE_LIGHT}" stroke-width="5" stroke-linecap="round"/>'
        # UQD Couplings
        f'<circle cx="{(c1[0] + c2[0]) / 2}" cy="{(c1[1] + c2[1]) / 2}" r="5" fill="{INK}" stroke="{CYAN}" stroke-width="2"/>'
        f'<circle cx="{(h1[0] + h2[0]) / 2}" cy="{(h1[1] + h2[1]) / 2}" r="5" fill="{INK}" stroke="{ROSE}" stroke-width="2"/>'
    )

    # Callout annotations
    parts.append(
        f'<rect x="24" y="76" width="166" height="54" rx="8" fill="#0F172A" stroke="{AMBER}" stroke-width="1"/>'
        f'<text x="34" y="95" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">800 VDC SIDECAR</text>'
        f'<text x="34" y="111" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600">-45% Copper Busbar</text>'
        f'<text x="34" y="124" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">98% Rack Conversion Eff.</text>'
        f'<rect x="442" y="76" width="174" height="54" rx="8" fill="#0F172A" stroke="{CYAN}" stroke-width="1"/>'
        f'<text x="452" y="95" fill="{CYAN_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">COLD-PLATE + UQD LOOP</text>'
        f'<text x="452" y="111" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600">120 kW/Rack → 1 MW Pod</text>'
        f'<text x="452" y="124" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Zero-Drip Quick Disconnects</text>'
        # Legend
        f'<rect x="24" y="380" width="592" height="28" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        f'<rect x="38" y="390" width="14" height="8" rx="2" fill="{AMBER}"/><text x="58" y="398" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">800 VDC Power Feed</text>'
        f'<rect x="192" y="390" width="14" height="8" rx="2" fill="{CYAN}"/><text x="212" y="398" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">Cold Supply Manifold</text>'
        f'<rect x="356" y="390" width="14" height="8" rx="2" fill="{ROSE}"/><text x="376" y="398" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">Hot Return Loop</text>'
        f'<text x="602" y="398" text-anchor="end" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9.5">$1.77M / MW</text>'
    )

    return _svg_shell(
        pid,
        "800 VDC Power Sidecar & Cold-Plate Liquid Rack",
        "2.5D Isometric Cutaway · Plate 07",
        subtitle,
        AMBER,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 8. iso_sensing_fusion
# ---------------------------------------------------------------------------

def _render_iso_sensing_fusion(subtitle: str = "") -> str:
    pid = "iso_sensing_fusion"
    ox, oy, sc = 315.0, 260.0, 21.0
    parts: list[str] = []

    # Bottom Output Slab: Compact World State Tensor
    parts.append(_iso_box(-3.5, -2.5, -3.2, 7.0, 5.0, 0.8, ox, oy, sc, "#065F46", "#064E3B", "#047857", EMERALD_LIGHT, 1.2))

    # Middle Core: Compact-State Fusion Prism
    parts.append(_iso_box(-1.8, -1.5, -0.6, 3.6, 3.0, 1.8, ox, oy, sc, CYAN_LIGHT, "#0369A1", CYAN, INK, 1.2))

    # Top 5 Isometric Sensor Tiles arranged in an arc
    sensors = [
        (-5.4, -1.8, 3.8, "Camera RGB", CYAN),
        (-2.8, -3.4, 4.4, "77GHz Radar", AMBER),
        (0.0, -3.8, 4.6, "3D Lidar", EMERALD),
        (2.8, -3.0, 4.2, "Tactile Array", ROSE),
        (4.8, -1.0, 3.6, "Acoustic", CYAN_LIGHT),
    ]
    core_top = _iso_pt(0.0, 0.0, 1.2, ox, oy, sc)
    for sx, sy, sz, lbl, col in sensors:
        src = _iso_pt(sx + 0.7, sy + 0.7, sz, ox, oy, sc)
        parts.append(
            f'<line x1="{src[0]}" y1="{src[1]}" x2="{core_top[0]}" y2="{core_top[1]}" stroke="{col}" stroke-width="1.8" stroke-dasharray="4 3" opacity="0.85"/>'
        )
        parts.append(_iso_box(sx, sy, sz, 1.4, 1.4, 0.55, ox, oy, sc, col, "#1E293B", "#0F172A", INK, 0.9))
        top_pt = _iso_pt(sx + 0.7, sy + 0.7, sz + 0.9, ox, oy, sc)
        parts.append(
            f'<text x="{top_pt[0]}" y="{top_pt[1] - 4}" text-anchor="middle" fill="{INK}" font-family="{FONT_SANS}" font-size="9.5" font-weight="700">{_esc(lbl)}</text>'
        )

    # Downward arrow from Fusion Core to World State Slab
    c_bot = _iso_pt(0.0, 0.0, -0.7, ox, oy, sc)
    s_top = _iso_pt(0.0, 0.0, -2.3, ox, oy, sc)
    parts.append(
        f'<line x1="{c_bot[0]}" y1="{c_bot[1]}" x2="{s_top[0]}" y2="{s_top[1]}" stroke="{EMERALD_LIGHT}" stroke-width="3"/>'
        f'<polygon points="{s_top[0]},{s_top[1] + 2} {s_top[0] - 5},{s_top[1] - 7} {s_top[0] + 5},{s_top[1] - 7}" fill="{EMERALD_LIGHT}"/>'
    )

    # Side callouts
    parts.append(
        f'<rect x="24" y="264" width="166" height="58" rx="8" fill="#0F172A" stroke="{CYAN}" stroke-width="1"/>'
        f'<text x="34" y="283" fill="{CYAN_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">FUSION CORE</text>'
        f'<text x="34" y="299" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600">Time-Aligned Latent</text>'
        f'<text x="34" y="313" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">&lt;8ms Cross-Sensor Sync</text>'
        f'<rect x="454" y="264" width="162" height="58" rx="8" fill="#0F172A" stroke="{EMERALD}" stroke-width="1"/>'
        f'<text x="464" y="283" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">GROUNDED STATE</text>'
        f'<text x="464" y="299" fill="{INK}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600">Zero Single-Mode Blind</text>'
        f'<text x="464" y="313" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Occlusion &amp; Fog Resilient</text>'
        f'<rect x="24" y="380" width="592" height="28" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        f'<text x="320" y="398" text-anchor="middle" fill="#E2E8F0" font-family="{FONT_MONO}" font-size="9.5">5 ORTHOGONAL SENSOR MODALITIES → SINGLE COMPACT-STATE CONTROL REPRESENTATION</text>'
    )

    return _svg_shell(
        pid,
        "Multimodal New-Senses Fusion Stack",
        "2.5D Isometric Cutaway · Plate 08",
        subtitle,
        CYAN,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 9. iso_bio_wetlab
# ---------------------------------------------------------------------------

def _render_iso_bio_wetlab(subtitle: str = "") -> str:
    pid = "iso_bio_wetlab"
    ox, oy, sc = 285.0, 265.0, 22.0
    parts: list[str] = []

    # Left: All-Atom Molecular Predictor Slab
    parts.append(_iso_box(-6.0, -1.6, 0.0, 3.0, 3.2, 1.4, ox, oy, sc, "#0284C7", "#0C4A6E", "#0369A1", CYAN_LIGHT, 1.1))
    # Molecular nodes hovering above left slab
    m1 = _iso_pt(-4.8, -0.4, 2.3, ox, oy, sc)
    m2 = _iso_pt(-3.9, 0.5, 2.8, ox, oy, sc)
    m3 = _iso_pt(-4.5, 0.9, 1.9, ox, oy, sc)
    parts.append(
        f'<line x1="{m1[0]}" y1="{m1[1]}" x2="{m2[0]}" y2="{m2[1]}" stroke="{CYAN_LIGHT}" stroke-width="2"/>'
        f'<line x1="{m2[0]}" y1="{m2[1]}" x2="{m3[0]}" y2="{m3[1]}" stroke="{EMERALD_LIGHT}" stroke-width="2"/>'
        f'<line x1="{m1[0]}" y1="{m1[1]}" x2="{m3[0]}" y2="{m3[1]}" stroke="{AMBER_LIGHT}" stroke-width="2"/>'
        f'<circle cx="{m1[0]}" cy="{m1[1]}" r="6" fill="{CYAN}" stroke="{INK}" stroke-width="1.2"/>'
        f'<circle cx="{m2[0]}" cy="{m2[1]}" r="7" fill="{EMERALD}" stroke="{INK}" stroke-width="1.2"/>'
        f'<circle cx="{m3[0]}" cy="{m3[1]}" r="5.5" fill="{AMBER}" stroke="{INK}" stroke-width="1.2"/>'
    )

    # Center: Microfluidic Chip Slab with Serpentine Channels
    parts.append(_iso_box(-1.2, -1.8, 0.0, 3.8, 3.6, 0.65, ox, oy, sc, "#1E293B", "#0F172A", "#334155", EMERALD, 1.2))
    # Serpentine microfluidic path on top face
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
        f'<path d="{ch_d}" fill="none" stroke="{EMERALD_LIGHT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="{ch_pts[0][0]}" cy="{ch_pts[0][1]}" r="4" fill="{CYAN_LIGHT}"/>'
        f'<circle cx="{ch_pts[-1][0]}" cy="{ch_pts[-1][1]}" r="4" fill="{AMBER_LIGHT}"/>'
    )

    # Right: Robotic Wet-Lab Assay Bench
    parts.append(_iso_box(4.2, -1.6, 0.0, 3.0, 3.2, 1.4, ox, oy, sc, "#047857", "#064E3B", "#065F46", EMERALD_LIGHT, 1.1))
    # Robotic gantry column
    parts.append(_iso_box(5.2, -1.0, 1.4, 0.8, 0.8, 2.2, ox, oy, sc, "#475569", "#1E293B", "#334155", INK, 0.8))

    # Forward arrows
    a1_s = _iso_pt(-2.9, 0.0, 0.8, ox, oy, sc)
    a1_e = _iso_pt(-1.3, 0.0, 0.8, ox, oy, sc)
    a2_s = _iso_pt(2.7, 0.0, 0.8, ox, oy, sc)
    a2_e = _iso_pt(4.1, 0.0, 0.8, ox, oy, sc)
    parts.append(
        f'<line x1="{a1_s[0]}" y1="{a1_s[1]}" x2="{a1_e[0]}" y2="{a1_e[1]}" stroke="{CYAN_LIGHT}" stroke-width="2.5"/>'
        f'<line x1="{a2_s[0]}" y1="{a2_s[1]}" x2="{a2_e[0]}" y2="{a2_e[1]}" stroke="{EMERALD_LIGHT}" stroke-width="2.5"/>'
    )

    # Closed-Loop Feedback Arc (Bottom)
    parts.append(
        f'<path d="M 488 318 C 460 364, 180 364, 140 288" fill="none" stroke="{AMBER}" stroke-width="2.2" stroke-dasharray="5 3"/>'
        f'<polygon points="138,283 135,294 145,291" fill="{AMBER}"/>'
        f'<rect x="228" y="338" width="188" height="22" rx="11" fill="#0F172A" stroke="{AMBER}" stroke-width="1"/>'
        f'<text x="322" y="352.5" text-anchor="middle" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">48h PASS/FAIL YIELD FEEDBACK</text>'
    )

    # Labels
    parts.append(
        f'<text x="128" y="96" text-anchor="middle" fill="{CYAN_LIGHT}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">1. ALL-ATOM PLANNER</text>'
        f'<text x="128" y="111" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9.5">3D Shortlist Generator</text>'
        f'<text x="312" y="96" text-anchor="middle" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">2. MICROFLUIDIC CHIP</text>'
        f'<text x="312" y="111" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9.5">Nanoliter Parallel Assays</text>'
        f'<text x="502" y="96" text-anchor="middle" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">3. ROBOTIC WET-LAB</text>'
        f'<text x="502" y="111" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9.5">Mandatory Physical Gate</text>'
        f'<rect x="24" y="380" width="592" height="28" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        f'<text x="320" y="398" text-anchor="middle" fill="#E2E8F0" font-family="{FONT_MONO}" font-size="9.5">BOTTLENECK FIXED: FEEDBACK_OR_DELAY · WET-LAB DATA RETRAINS PLANNER EVERY CYCLE</text>'
    )

    return _svg_shell(
        pid,
        "Closed-Loop AI Bio & Microfluidic Wet-Lab",
        "2.5D Isometric Cutaway · Plate 09",
        subtitle,
        EMERALD,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 10. iso_software_factory
# ---------------------------------------------------------------------------

def _render_iso_software_factory(subtitle: str = "") -> str:
    pid = "iso_software_factory"
    ox, oy, sc = 278.0, 266.0, 21.0
    parts: list[str] = []

    # Stage 1: Exact Call-Graph Scanner Slab
    parts.append(_iso_box(-6.6, -1.6, 0.0, 2.8, 3.2, 1.5, ox, oy, sc, "#1E293B", "#0F172A", "#334155", CYAN, 1.1))
    # Mini graph nodes on top
    g1 = _iso_pt(-5.8, -0.6, 1.6, ox, oy, sc)
    g2 = _iso_pt(-4.6, -0.4, 1.6, ox, oy, sc)
    g3 = _iso_pt(-5.2, 0.6, 1.6, ox, oy, sc)
    parts.append(
        f'<line x1="{g1[0]}" y1="{g1[1]}" x2="{g2[0]}" y2="{g2[1]}" stroke="{CYAN_LIGHT}" stroke-width="1.5"/>'
        f'<line x1="{g2[0]}" y1="{g2[1]}" x2="{g3[0]}" y2="{g3[1]}" stroke="{CYAN_LIGHT}" stroke-width="1.5"/>'
        f'<circle cx="{g1[0]}" cy="{g1[1]}" r="3.5" fill="{CYAN_LIGHT}"/>'
        f'<circle cx="{g2[0]}" cy="{g2[1]}" r="3.5" fill="{CYAN_LIGHT}"/>'
        f'<circle cx="{g3[0]}" cy="{g3[1]}" r="3.5" fill="{EMERALD_LIGHT}"/>'
    )

    # Stage 2: Isolated MicroVM Sandbox Cage (Translucent outer cage + inner runner)
    parts.append(_iso_box(-1.6, -1.2, 0.3, 2.4, 2.4, 1.6, ox, oy, sc, "#0284C7", "#0C4A6E", "#0369A1", CYAN_LIGHT, 1.0))
    parts.append(_iso_box(-2.1, -1.7, 0.0, 3.4, 3.4, 2.6, ox, oy, sc, "none", "none", "none", AMBER_LIGHT, 1.6, 0.9))

    # Stage 3: Cryptographic Pass/Fail Verifier Gate
    parts.append(_iso_box(3.2, -1.8, 0.0, 1.0, 3.6, 3.4, ox, oy, sc, AMBER, "#92400E", "#B45309", AMBER_LIGHT, 1.2))

    # Stage 4: Signed Release Slab
    parts.append(_iso_box(5.6, -1.4, 0.0, 2.4, 2.8, 1.5, ox, oy, sc, EMERALD, "#064E3B", "#047857", EMERALD_LIGHT, 1.2))

    # Flow connectors
    f1 = (_iso_pt(-3.7, 0.0, 0.9, ox, oy, sc), _iso_pt(-2.1, 0.0, 0.9, ox, oy, sc))
    f2 = (_iso_pt(1.3, 0.0, 1.2, ox, oy, sc), _iso_pt(3.1, 0.0, 1.2, ox, oy, sc))
    f3 = (_iso_pt(4.3, 0.0, 1.2, ox, oy, sc), _iso_pt(5.5, 0.0, 1.2, ox, oy, sc))
    for p_start, p_end in (f1, f2, f3):
        parts.append(f'<line x1="{p_start[0]}" y1="{p_start[1]}" x2="{p_end[0]}" y2="{p_end[1]}" stroke="{CYAN_LIGHT}" stroke-width="2.5"/>')

    # Reject branch from Gate
    rej_s = _iso_pt(3.7, 1.8, 0.6, ox, oy, sc)
    parts.append(
        f'<line x1="{rej_s[0]}" y1="{rej_s[1]}" x2="{rej_s[0] - 18}" y2="{rej_s[1] + 36}" stroke="{ROSE}" stroke-width="2" stroke-dasharray="3 2"/>'
        f'<text x="{rej_s[0] - 20}" y="{rej_s[1] + 50}" text-anchor="middle" fill="{ROSE_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">REJECT → RETRY</text>'
    )

    # Top Stage Labels
    parts.append(
        f'<text x="108" y="96" text-anchor="middle" fill="{CYAN_LIGHT}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">CALL-GRAPH</text>'
        f'<text x="108" y="111" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9.2">90% Prefix Cache</text>'
        f'<text x="270" y="96" text-anchor="middle" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">MICROVM CAGE</text>'
        f'<text x="270" y="111" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9.2">0 Host Keys · Isolated</text>'
        f'<text x="412" y="96" text-anchor="middle" fill="{AMBER}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">MERGE GATE</text>'
        f'<text x="412" y="111" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9.2">Compiler + Tests</text>'
        f'<text x="540" y="96" text-anchor="middle" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700">SIGNED SHIP</text>'
        f'<text x="540" y="111" text-anchor="middle" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9.2">SHA-256 Attested</text>'
        f'<rect x="24" y="380" width="592" height="28" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        f'<text x="320" y="398" text-anchor="middle" fill="#E2E8F0" font-family="{FONT_MONO}" font-size="9.5">BOUNDARY_CONSTRAINT ENFORCED · NO UNVERIFIED DIFF CAN REACH PRODUCTION</text>'
    )

    return _svg_shell(
        pid,
        "Autonomous Software Factory & Cryptographic Merge Gate",
        "2.5D Isometric Cutaway · Plate 10",
        subtitle,
        CYAN,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 11. iso_world_robotics
# ---------------------------------------------------------------------------

def _render_iso_world_robotics(subtitle: str = "") -> str:
    pid = "iso_world_robotics"
    ox, oy, sc = 276.0, 272.0, 22.0
    parts: list[str] = []

    # Left Stacked Dual-Layer Slab: Hard Physics Contact Solver (Bottom) + Neural Predictor (Top)
    parts.append(_iso_box(-5.6, -1.8, 0.0, 4.4, 3.6, 1.1, ox, oy, sc, "#047857", "#064E3B", "#065F46", EMERALD_LIGHT, 1.2))
    parts.append(_iso_box(-5.6, -1.8, 1.8, 4.4, 3.6, 1.1, ox, oy, sc, "#0284C7", "#0C4A6E", "#0369A1", CYAN_LIGHT, 1.2))
    # Coupling pillars between Neural and Physics slabs
    for px_o, py_o in [(-5.0, -1.2), (-1.8, -1.2), (-5.0, 1.2), (-1.8, 1.2)]:
        p_bot = _iso_pt(px_o, py_o, 1.1, ox, oy, sc)
        p_top = _iso_pt(px_o, py_o, 1.8, ox, oy, sc)
        parts.append(f'<line x1="{p_bot[0]}" y1="{p_bot[1]}" x2="{p_top[0]}" y2="{p_top[1]}" stroke="{AMBER_LIGHT}" stroke-width="2"/>')

    # Right: Robot Base Platform + Compliant Articulated Arm
    parts.append(_iso_box(2.2, -1.8, 0.0, 4.2, 3.6, 0.7, ox, oy, sc, "#334155", "#0F172A", "#1E293B", "#64748B", 1.1))
    # Robot Turret Base
    parts.append(_iso_box(3.5, -0.6, 0.7, 1.4, 1.4, 0.9, ox, oy, sc, "#475569", "#1E293B", "#334155", CYAN, 1.0))

    # Articulated Arm Segments (2.5D joints)
    j0 = _iso_pt(4.2, 0.1, 1.6, ox, oy, sc)
    j1 = _iso_pt(3.6, -0.4, 3.8, ox, oy, sc)
    j2 = _iso_pt(5.4, 0.6, 4.4, ox, oy, sc)
    j3 = _iso_pt(5.9, 1.0, 2.7, ox, oy, sc)
    parts.append(
        f'<line x1="{j0[0]}" y1="{j0[1]}" x2="{j1[0]}" y2="{j1[1]}" stroke="#94A3B8" stroke-width="9" stroke-linecap="round"/>'
        f'<line x1="{j1[0]}" y1="{j1[1]}" x2="{j2[0]}" y2="{j2[1]}" stroke="#CBD5E1" stroke-width="7.5" stroke-linecap="round"/>'
        f'<line x1="{j2[0]}" y1="{j2[1]}" x2="{j3[0]}" y2="{j3[1]}" stroke="{CYAN_LIGHT}" stroke-width="5" stroke-linecap="round"/>'
        f'<circle cx="{j0[0]}" cy="{j0[1]}" r="7" fill="{CYAN}" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="{j1[0]}" cy="{j1[1]}" r="6.5" fill="{AMBER}" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="{j2[0]}" cy="{j2[1]}" r="5.5" fill="{EMERALD}" stroke="{INK}" stroke-width="1.5"/>'
        # Compliant Force-Sensor Ring at End-Effector
        f'<circle cx="{j3[0]}" cy="{j3[1]}" r="10" fill="{EMERALD}" opacity="0.22" stroke="{EMERALD_LIGHT}" stroke-width="1.4" stroke-dasharray="3 2"/>'
        f'<circle cx="{j3[0]}" cy="{j3[1]}" r="4" fill="{EMERALD_LIGHT}"/>'
    )

    # Action Command Arrow (Top) & Torque Telemetry Arc (Bottom)
    cmd_s = _iso_pt(-1.1, 0.0, 2.3, ox, oy, sc)
    cmd_e = _iso_pt(2.8, -0.2, 2.3, ox, oy, sc)
    parts.append(
        f'<line x1="{cmd_s[0]}" y1="{cmd_s[1]}" x2="{cmd_e[0]}" y2="{cmd_e[1]}" stroke="{CYAN_LIGHT}" stroke-width="2.5"/>'
        f'<polygon points="{cmd_e[0] + 2},{cmd_e[1]} {cmd_e[0] - 7},{cmd_e[1] - 4} {cmd_e[0] - 7},{cmd_e[1] + 4}" fill="{CYAN_LIGHT}"/>'
        f'<path d="M 466 322 C 412 362, 232 362, 184 316" fill="none" stroke="{EMERALD_LIGHT}" stroke-width="2.2" stroke-dasharray="5 3"/>'
        f'<polygon points="180,312 183,322 191,316" fill="{EMERALD_LIGHT}"/>'
        f'<rect x="242" y="338" width="176" height="22" rx="11" fill="#0F172A" stroke="{EMERALD}" stroke-width="1"/>'
        f'<text x="330" y="352.5" text-anchor="middle" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">1 kHz TORQUE FEEDBACK</text>'
    )

    # Callout boxes
    parts.append(
        f'<rect x="24" y="76" width="196" height="58" rx="8" fill="#0F172A" stroke="{CYAN}" stroke-width="1"/>'
        f'<text x="34" y="94" fill="{CYAN_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">HYBRID WORLD MODEL</text>'
        f'<text x="34" y="110" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="600">Neural Rollout + Physics Solver</text>'
        f'<text x="34" y="124" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Enforces Contact Conservation</text>'
        f'<rect x="434" y="76" width="182" height="58" rx="8" fill="#0F172A" stroke="{EMERALD}" stroke-width="1"/>'
        f'<text x="444" y="94" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">COMPLIANT ACTUATOR</text>'
        f'<text x="444" y="110" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="600">Force-Bounded Control</text>'
        f'<text x="444" y="124" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Safe Real-World Contact</text>'
        f'<rect x="24" y="380" width="592" height="28" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        f'<text x="320" y="398" text-anchor="middle" fill="#E2E8F0" font-family="{FONT_MONO}" font-size="9.5">SAMPLE_SUPPORT + PHYSICS GUARD · PREVENTS HALLUCINATED CONTACT TRAJECTORIES</text>'
    )

    return _svg_shell(
        pid,
        "Hybrid Neural-Physics World Model & Robot Loop",
        "2.5D Isometric Cutaway · Plate 11",
        subtitle,
        EMERALD,
        "".join(parts),
    )


# ---------------------------------------------------------------------------
# 12. iso_silicon_roofline
# ---------------------------------------------------------------------------

def _render_iso_silicon_roofline(subtitle: str = "") -> str:
    pid = "iso_silicon_roofline"
    ox, oy, sc = 278.0, 276.0, 22.0
    parts: list[str] = []

    # Substrate interposer base
    parts.append(_iso_box(-6.2, -2.4, -0.45, 13.8, 5.2, 0.45, ox, oy, sc, "#162038", "#0F172A", "#1E293B", "#334155"))

    # Left: Wide Slow Off-Chip HBM Stack (4 stacked DRAM dies)
    for layer in range(4):
        lz = layer * 0.62
        parts.append(_iso_box(-5.5, -1.6, lz, 3.0, 3.4, 0.48, ox, oy, sc, "#9F1239", "#4C0519", "#881337", ROSE_LIGHT, 0.9))

    # Narrow Congested Memory Bus Bridge (The Memory Wall)
    parts.append(_iso_box(-2.4, -0.35, 0.1, 2.8, 0.7, 0.25, ox, oy, sc, AMBER, "#92400E", "#B45309", AMBER_LIGHT, 1.0))

    # Right: On-Chip Die with Local SRAM Tiles + Matrix Tensor Units
    parts.append(_iso_box(0.5, -1.9, 0.0, 6.2, 4.0, 0.5, ox, oy, sc, "#1E293B", "#0F172A", "#334155", CYAN, 1.1))

    # 2x3 Grid of Local SRAM Tiles (Emerald) & Matrix Compute Units (Cyan)
    for row in range(2):
        for col_i in range(3):
            tx = 1.0 + col_i * 1.85
            ty = -1.4 + row * 1.75
            # SRAM tile
            parts.append(_iso_box(tx, ty, 0.5, 0.7, 1.3, 0.65, ox, oy, sc, EMERALD_LIGHT, "#065F46", EMERALD, INK, 0.7))
            # Matrix unit right next to SRAM
            parts.append(_iso_box(tx + 0.8, ty, 0.5, 0.8, 1.3, 1.05, ox, oy, sc, CYAN_LIGHT, "#0369A1", CYAN, INK, 0.7))

    # Callout boxes
    parts.append(
        f'<rect x="24" y="76" width="186" height="58" rx="8" fill="#0F172A" stroke="{ROSE}" stroke-width="1"/>'
        f'<text x="34" y="94" fill="{ROSE_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">OFF-CHIP HBM WALL</text>'
        f'<text x="34" y="110" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="600">Narrow Bus Bottleneck</text>'
        f'<text x="34" y="124" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Compute Idles Waiting on Bytes</text>'
        f'<rect x="424" y="76" width="192" height="58" rx="8" fill="#0F172A" stroke="{EMERALD}" stroke-width="1"/>'
        f'<text x="434" y="94" fill="{EMERALD_LIGHT}" font-family="{FONT_MONO}" font-size="9" font-weight="700">ON-CHIP SRAM TILING</text>'
        f'<text x="434" y="110" fill="{INK}" font-family="{FONT_SANS}" font-size="10.2" font-weight="600">Local Reuse → 8× Lower Watts</text>'
        f'<text x="434" y="124" fill="{MUTED}" font-family="{FONT_SANS}" font-size="9">Keeps Matrix Units Saturated</text>'
        # Bottleneck marker
        f'<rect x="218" y="218" width="112" height="20" rx="10" fill="#3F1221" stroke="{AMBER}" stroke-width="1"/>'
        f'<text x="274" y="231" text-anchor="middle" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700">MEMORY WALL</text>'
        # Legend
        f'<rect x="24" y="380" width="592" height="28" rx="6" fill="#0F172A" stroke="#1E293B"/>'
        f'<rect x="38" y="390" width="12" height="8" rx="2" fill="{ROSE}"/><text x="56" y="398" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">Off-Chip HBM</text>'
        f'<rect x="166" y="390" width="12" height="8" rx="2" fill="{EMERALD}"/><text x="184" y="398" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">Local On-Chip SRAM</text>'
        f'<rect x="330" y="390" width="12" height="8" rx="2" fill="{CYAN}"/><text x="348" y="398" fill="#E2E8F0" font-family="{FONT_SANS}" font-size="10">Matrix Compute Tiles</text>'
        f'<text x="602" y="398" text-anchor="end" fill="{AMBER_LIGHT}" font-family="{FONT_MONO}" font-size="9">WAITING_OR_MOVEMENT</text>'
    )

    return _svg_shell(
        pid,
        "HBM Memory Wall vs. On-Chip SRAM Tiled Roofline",
        "2.5D Isometric Cutaway · Plate 12",
        subtitle,
        AMBER,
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
}


def get_plate_svg(plate_id: str, subtitle: str = "") -> str:
    """Return the handcrafted 640x420 SVG string for a given plate_id."""
    renderer = _RENDERERS.get(plate_id, _render_architecture_two_plane)
    return renderer(subtitle=subtitle)


def get_all_plates_svg() -> dict[str, str]:
    """Return a deterministic mapping of all 12 plate IDs -> handcrafted SVG strings."""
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
    """Infer the best-matched visual plate ID for any slide or whitepaper.

    1. Explicit `*Visual Plate: <id>*` tags always win.
    2. Otherwise scores slide-specific signals (title + visual_cue + body) first,
       then falls back to topic_slug vertical affinity so 100% of slides get a
       high-signal bespoke visual plate.
    """
    for candidate_src in (visual_cue, slide_text, slide_title):
        explicit = extract_explicit_plate_id(candidate_src)
        if explicit:
            return explicit

    title_cue = f"{slide_title} {visual_cue}".lower()
    full_text = f"{slide_title} {visual_cue} {slide_text}".lower()
    slug_low = topic_slug.lower()

    # Slide-level structural plates (high priority when slide explicitly covers these)
    structural_rules: list[tuple[str, tuple[str, ...]]] = [
        ("patent_heatmap", ("patent", "cpc", "open ip", "thicket", "intellectual property", "h05k", "g06v", "g16b")),
        ("whitespace_matrix", ("white space", "white-space", "crowding", "red ocean", "startup wedge", "market map", "commercial opportunit", "investor", "moat")),
        ("unit_economics_waterfall", ("unit economics", "cost collapse", "$22.88", "$2.36", "capex", "pricing", "savings", "economics", "roi", "payback", "margin")),
        ("horizon_roadmap", ("3-5 year", "3–5 year", "horizon", "roadmap", "2026", "2027", "2028", "2029", "2030", "2031", "next 3", "timeline", "outlook", "disproof gate")),
        ("six_limits_radar", ("six fundamental", "6 fundamental", "fundamental limit", "six limit", "why-ladder", "why ladder", "bottleneck profile")),
        ("architecture_two_plane", ("two-plane", "two plane", "rooflineos", "blind meaning review", "audit ledger", "sha-256", "evidence plane", "control plane")),
    ]

    for pid, keywords in structural_rules:
        if any(kw in title_cue for kw in keywords):
            return pid

    # Domain 2.5D Isometric Cutaway rules
    iso_rules: list[tuple[str, tuple[str, ...]]] = [
        ("iso_energy_800vdc", ("800 vdc", "800vdc", "cold-plate", "cold plate", "liquid cool", "thermal", "megawatt", "power sidecar", "uqd", "grid", "energy", "datacenter", "data center")),
        ("iso_sensing_fusion", ("multimodal", "new senses", "sensor fusion", "radar", "lidar", "tactile", "acoustic", "grounding", "camera")),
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

    # Topic-slug fallback map so every topic gets a coherent flagship plate
    slug_map: list[tuple[str, tuple[str, ...]]] = [
        ("iso_energy_800vdc", ("infrastructure", "energy", "power", "topic-13", "whitepaper-13")),
        ("iso_sensing_fusion", ("multimodal", "senses", "fusion", "topic-20", "whitepaper-20")),
        ("iso_bio_wetlab", ("science", "bio", "materials", "discovery", "topic-06", "whitepaper-06", "topic-14", "whitepaper-14")),
        ("iso_software_factory", ("software", "agents", "topic-07", "whitepaper-07", "topic-11", "whitepaper-11", "topic-12", "whitepaper-12")),
        ("iso_world_robotics", ("world_model", "physical_ai", "robotics", "manipulation", "flows", "topic-03", "whitepaper-03", "topic-09", "whitepaper-09", "topic-17", "whitepaper-17")),
        ("iso_silicon_roofline", ("silicon", "roofline", "hardware", "efficient_ai", "distributed", "03-", "topic-04", "whitepaper-04", "topic-08", "whitepaper-08", "topic-19", "whitepaper-19")),
        ("unit_economics_waterfall", ("economics", "topic-10", "whitepaper-10")),
        ("whitespace_matrix", ("investor", "pitch", "market", "strategic", "04-", "topic-02", "whitepaper-02")),
        ("six_limits_radar", ("information", "collective", "alignment", "safety", "topic-05", "whitepaper-05", "topic-16", "whitepaper-16", "topic-18", "whitepaper-18")),
        ("horizon_roadmap", ("flywheel", "continual", "test_time", "topic-01", "whitepaper-01", "topic-15", "whitepaper-15")),
    ]
    for pid, tokens in slug_map:
        if any(tok in slug_low for tok in tokens):
            return pid

    return "architecture_two_plane"


# ---------------------------------------------------------------------------
# 28x28 Custom Vector Icon Badges
# ---------------------------------------------------------------------------

def get_vertical_icon_svg(plate_id: str) -> str:
    """Return a crisp 28x28 custom vector icon badge matching each plate/vertical."""
    meta = get_plate_meta(plate_id)
    accent = meta["accent"]

    glyphs: dict[str, str] = {
        "whitespace_matrix": (
            f'<line x1="14" y1="6" x2="14" y2="22" stroke="{MUTED}" stroke-width="1.2"/>'
            f'<line x1="6" y1="14" x2="22" y2="14" stroke="{MUTED}" stroke-width="1.2"/>'
            f'<circle cx="10" cy="10" r="2.6" fill="{EMERALD}"/>'
            f'<circle cx="18.5" cy="18.5" r="2" fill="{ROSE}"/>'
        ),
        "patent_heatmap": (
            f'<rect x="6" y="7" width="16" height="3.2" rx="1.5" fill="{EMERALD}"/>'
            f'<rect x="6" y="12.4" width="11" height="3.2" rx="1.5" fill="{CYAN}"/>'
            f'<rect x="6" y="17.8" width="14" height="3.2" rx="1.5" fill="{ROSE}"/>'
        ),
        "unit_economics_waterfall": (
            f'<rect x="6" y="8" width="3.5" height="13" rx="1" fill="{ROSE}"/>'
            f'<rect x="12.2" y="12" width="3.5" height="9" rx="1" fill="{CYAN}"/>'
            f'<rect x="18.5" y="16" width="3.5" height="5" rx="1" fill="{EMERALD}"/>'
        ),
        "horizon_roadmap": (
            f'<line x1="6" y1="14" x2="22" y2="14" stroke="{CYAN}" stroke-width="1.8"/>'
            f'<circle cx="8" cy="14" r="2.2" fill="{INK}"/>'
            f'<polygon points="14,10.5 17.5,14 14,17.5 10.5,14" fill="{EMERALD}"/>'
            f'<circle cx="20" cy="14" r="2.2" fill="{AMBER}"/>'
        ),
        "six_limits_radar": (
            f'<polygon points="14,5.5 21,9.5 21,18.5 14,22.5 7,18.5 7,9.5" fill="none" stroke="{AMBER}" stroke-width="1.5"/>'
            f'<polygon points="14,9 18,12 17,17 14,19 10,16 11,11" fill="{CYAN}" fill-opacity="0.5" stroke="{EMERALD}" stroke-width="1.1"/>'
        ),
        "architecture_two_plane": (
            f'<rect x="6" y="6.5" width="16" height="5" rx="1.5" fill="{CYAN}" fill-opacity="0.35" stroke="{CYAN}" stroke-width="1.2"/>'
            f'<rect x="6" y="16.5" width="16" height="5" rx="1.5" fill="{EMERALD}" fill-opacity="0.35" stroke="{EMERALD}" stroke-width="1.2"/>'
            f'<line x1="14" y1="11.5" x2="14" y2="16.5" stroke="{AMBER}" stroke-width="1.6"/>'
        ),
        "iso_energy_800vdc": (
            f'<polygon points="15.5,5.5 9,14.5 13.8,14.5 12.5,22.5 19,13.5 14.2,13.5" fill="{AMBER}" stroke="{AMBER_LIGHT}" stroke-width="0.7"/>'
        ),
        "iso_sensing_fusion": (
            f'<circle cx="14" cy="14" r="2.6" fill="{CYAN_LIGHT}"/>'
            f'<circle cx="14" cy="14" r="6.2" fill="none" stroke="{CYAN}" stroke-width="1.3" stroke-dasharray="2.5 2"/>'
            f'<circle cx="14" cy="14" r="9.5" fill="none" stroke="{EMERALD}" stroke-width="1.1" opacity="0.75"/>'
        ),
        "iso_bio_wetlab": (
            f'<circle cx="9.5" cy="10" r="2.5" fill="{CYAN}"/>'
            f'<circle cx="18.5" cy="11" r="2.5" fill="{EMERALD}"/>'
            f'<circle cx="14" cy="19" r="2.5" fill="{AMBER}"/>'
            f'<line x1="11.5" y1="11" x2="16.5" y2="11" stroke="{INK}" stroke-width="1.2"/>'
            f'<line x1="10.5" y1="12" x2="13" y2="17" stroke="{INK}" stroke-width="1.2"/>'
            f'<line x1="17.5" y1="13" x2="15" y2="17" stroke="{INK}" stroke-width="1.2"/>'
        ),
        "iso_software_factory": (
            f'<path d="M14 6 L20.5 9.2 V14.6 C20.5 18.4 17.8 21.1 14 22.3 C10.2 21.1 7.5 18.4 7.5 14.6 V9.2 Z" fill="{CYAN}" fill-opacity="0.22" stroke="{CYAN}" stroke-width="1.4"/>'
            f'<polyline points="11,14.2 13.2,16.4 17.4,11.8" fill="none" stroke="{EMERALD_LIGHT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "iso_world_robotics": (
            f'<polygon points="14,6 21,10 14,14 7,10" fill="{EMERALD}" fill-opacity="0.4" stroke="{EMERALD}" stroke-width="1.2"/>'
            f'<polygon points="7,10 14,14 14,22 7,18" fill="{CYAN}" fill-opacity="0.3" stroke="{CYAN}" stroke-width="1.1"/>'
            f'<polygon points="21,10 14,14 14,22 21,18" fill="{CYAN}" fill-opacity="0.16" stroke="{CYAN}" stroke-width="1.1"/>'
        ),
        "iso_silicon_roofline": (
            f'<rect x="8.5" y="8.5" width="11" height="11" rx="2" fill="{AMBER}" fill-opacity="0.25" stroke="{AMBER}" stroke-width="1.4"/>'
            f'<rect x="11.5" y="11.5" width="5" height="5" rx="1" fill="{CYAN}"/>'
            f'<line x1="11" y1="5.5" x2="11" y2="8.5" stroke="{MUTED}" stroke-width="1.2"/>'
            f'<line x1="17" y1="5.5" x2="17" y2="8.5" stroke="{MUTED}" stroke-width="1.2"/>'
            f'<line x1="11" y1="19.5" x2="11" y2="22.5" stroke="{MUTED}" stroke-width="1.2"/>'
            f'<line x1="17" y1="19.5" x2="17" y2="22.5" stroke="{MUTED}" stroke-width="1.2"/>'
        ),
    }

    glyph = glyphs.get(plate_id, glyphs["architecture_two_plane"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 28 28" '
        f'fill="none" aria-hidden="true">'
        f'<rect x="1" y="1" width="26" height="26" rx="7" fill="#0F172A" stroke="{accent}" stroke-width="1.2"/>'
        f"{glyph}"
        f"</svg>"
    )
