#!/usr/bin/env python3
"""Handcrafted Coffee, Cream & Espresso (+ Occasional Rust) Visual Communication Engine.

Editorial & Design Rules:
  - Strict Coffee, Cream & Espresso palette (#faf6f0, #fffdf9, #efe7dc, #7a614f, #261b15)
    with occasional Rust (#9e4222) for the single focal point only.
  - Human, magazine-grade headers — zero internal IDs, zero meta-talk, zero snake_case.
  - Honest qualitative visual meters (Low / Medium / High) — zero arbitrary /100 scores.
"""
from __future__ import annotations

import html
import math
from collections import Counter
from typing import Any

CREAM = "#faf6f0"
PAPER = "#fffdf9"
LATTE = "#efe7dc"
LATTE_DARK = "#dfd3c2"
BORDER = "#d2c2ae"
ROAST_LIGHT = "#a8907d"
ROAST = "#7a614f"
ROAST_DARK = "#4d3a2e"
ESPRESSO = "#261b15"
MUTED = "#69574a"
RUST = "#9e4222"
RUST_SOFT = "#f4e5de"

COS30 = math.cos(math.radians(30))
SIN30 = 0.5


def _level_from_score(score: int) -> tuple[int, str]:
    """Convert internal ordering score into honest 3-step qualitative level (1..3)."""
    if score >= 75:
        return 3, "High"
    if score >= 50:
        return 2, "Medium"
    return 1, "Low"


def _five_step(score: int) -> int:
    return max(1, min(5, round(score / 20.0)))


def svg_domain_icon(area_id: str, size: int = 28) -> str:
    """Handcrafted Espresso vector icon with a subtle Rust focal mark."""
    paths: dict[str, str] = {
        "verifiable-reasoning-and-data-flywheels": (
            f'<circle cx="14" cy="14" r="9.5" fill="none" stroke="{ESPRESSO}" stroke-width="1.8"/>'
            f'<path d="M9.5 14.3 L12.7 17.5 L18.8 10.8" fill="none" stroke="{RUST}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "memory-bandwidth-serving-and-hardware-codesign": (
            f'<rect x="7" y="7" width="14" height="14" rx="2.5" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1.8"/>'
            f'<rect x="11" y="11" width="6" height="6" rx="1" fill="{RUST}"/>'
            f'<path d="M10 4v3M14 4v3M18 4v3M10 21v3M14 21v3M18 21v3M4 10h3M4 14h3M4 18h3M21 10h3M21 14h3M21 18h3" stroke="{ESPRESSO}" stroke-width="1.5" stroke-linecap="round"/>'
        ),
        "world-models-and-embodied-physical-control": (
            f'<polygon points="14,4 23,9 23,19 14,24 5,19 5,9" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M14 4v10M14 14l9-5M14 14L5 9" stroke="{ESPRESSO}" stroke-width="1.4"/>'
            f'<circle cx="14" cy="14" r="2.2" fill="{RUST}"/>'
        ),
        "ai-native-software-factories-and-vericoding": (
            f'<path d="M9.5 9.5L5 14l4.5 4.5M18.5 9.5L23 14l-4.5 4.5" fill="none" stroke="{ESPRESSO}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M15.5 7.5l-3 13" fill="none" stroke="{RUST}" stroke-width="2.1" stroke-linecap="round"/>'
        ),
        "alignment-interpretability-and-tool-safety": (
            f'<path d="M14 4L22 7.5V14c0 4.6-3.2 8.2-8 10-4.8-1.8-8-5.4-8-10V7.5L14 4z" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<rect x="11" y="12.5" width="6" height="5" rx="1" fill="{RUST}"/>'
            f'<path d="M12.2 12.5v-1.6a1.8 1.8 0 0 1 3.6 0v1.6" fill="none" stroke="{ESPRESSO}" stroke-width="1.5"/>'
        ),
        "geometry-invariants-and-scientific-discovery": (
            f'<ellipse cx="14" cy="14" rx="10" ry="4.2" fill="none" stroke="{ESPRESSO}" stroke-width="1.5" transform="rotate(30 14 14)"/>'
            f'<ellipse cx="14" cy="14" rx="10" ry="4.2" fill="none" stroke="{ESPRESSO}" stroke-width="1.5" transform="rotate(-30 14 14)"/>'
            f'<circle cx="14" cy="14" r="3" fill="{RUST}"/>'
        ),
        "strategic-agents-markets-and-collective-cascades": (
            f'<path d="M8.8 17.2L12.6 9.2M19.2 17.2L15.4 9.2M9.5 19h9" stroke="{ESPRESSO}" stroke-width="1.6"/>'
            f'<circle cx="7" cy="19" r="2.5" fill="{ESPRESSO}"/><circle cx="21" cy="19" r="2.5" fill="{ESPRESSO}"/>'
            f'<circle cx="14" cy="7" r="2.8" fill="{RUST}"/>'
        ),
        "information-convexity-causality-and-quorum-ops": (
            f'<path d="M10.8 12.7L17.2 9.8M10.8 15.3L17.2 18.2" stroke="{ESPRESSO}" stroke-width="1.6"/>'
            f'<circle cx="8" cy="14" r="3" fill="{RUST}"/>'
            f'<circle cx="20" cy="8.5" r="3" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1.8"/>'
            f'<circle cx="20" cy="19.5" r="3" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1.8"/>'
        ),
        "energy-grid-and-power-control": (
            f'<path d="M15.5 3.5L7.5 15h6l-1 9.5L20.5 13h-6l1-9.5z" fill="{RUST_SOFT}" stroke="{RUST}" stroke-width="1.9" stroke-linejoin="round"/>'
        ),
        "physical-sensing-and-new-senses": (
            f'<path d="M9.5 9.5a6.4 6.4 0 0 0 0 9M18.5 9.5a6.4 6.4 0 0 1 0 9M6.2 6.2a11 11 0 0 0 0 15.6M21.8 6.2a11 11 0 0 1 0 15.6" fill="none" stroke="{ESPRESSO}" stroke-width="1.5" stroke-linecap="round"/>'
            f'<circle cx="14" cy="14" r="2.8" fill="{RUST}"/>'
        ),
        "nature-climate-and-earth-systems": (
            f'<circle cx="14" cy="14" r="9.5" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1.8"/>'
            f'<path d="M4.8 14h18.4M14 4.5c2.8 2.6 4.2 5.8 4.2 9.5s-1.4 6.9-4.2 9.5M14 4.5c-2.8 2.6-4.2 5.8-4.2 9.5s1.4 6.9 4.2 9.5" fill="none" stroke="{ESPRESSO}" stroke-width="1.2"/>'
            f'<circle cx="18" cy="10" r="2.2" fill="{RUST}"/>'
        ),
    }
    inner = paths.get(area_id, f'<circle cx="14" cy="14" r="8" fill="{LATTE}" stroke="{ESPRESSO}" stroke-width="1.8"/>')
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 28 28" aria-hidden="true" '
        f'style="flex-shrink:0;vertical-align:middle;" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'
    )


def _iso_pt(x: float, y: float, z: float, ox: float, oy: float, sc: float) -> tuple[float, float]:
    return round(ox + (x - y) * COS30 * sc, 1), round(oy + (x + y) * SIN30 * sc - z * sc, 1)


def _pts(coords: list[tuple[float, float]]) -> str:
    return " ".join(f"{x},{y}" for x, y in coords)


def _iso_box(
    x: float, y: float, z: float, dx: float, dy: float, dz: float,
    top: str, left: str, right: str, ox: float, oy: float, sc: float, shadow: bool = True,
) -> str:
    parts = []
    if shadow and z >= 0:
        sh = [_iso_pt(x + 0.2, y + 0.2, 0, ox, oy, sc), _iso_pt(x + dx + 0.2, y + 0.2, 0, ox, oy, sc),
              _iso_pt(x + dx + 0.2, y + dy + 0.2, 0, ox, oy, sc), _iso_pt(x + 0.2, y + dy + 0.2, 0, ox, oy, sc)]
        parts.append(f'<polygon points="{_pts(sh)}" fill="rgba(38,27,21,0.13)"/>')
    f_top = [_iso_pt(x, y, z + dz, ox, oy, sc), _iso_pt(x + dx, y, z + dz, ox, oy, sc),
             _iso_pt(x + dx, y + dy, z + dz, ox, oy, sc), _iso_pt(x, y + dy, z + dz, ox, oy, sc)]
    f_left = [_iso_pt(x, y + dy, z, ox, oy, sc), _iso_pt(x + dx, y + dy, z, ox, oy, sc),
              _iso_pt(x + dx, y + dy, z + dz, ox, oy, sc), _iso_pt(x, y + dy, z + dz, ox, oy, sc)]
    f_right = [_iso_pt(x + dx, y, z, ox, oy, sc), _iso_pt(x + dx, y + dy, z, ox, oy, sc),
               _iso_pt(x + dx, y + dy, z + dz, ox, oy, sc), _iso_pt(x + dx, y, z + dz, ox, oy, sc)]
    st = 'stroke="rgba(38,27,21,0.45)" stroke-width="0.8"'
    parts.append(f'<polygon points="{_pts(f_left)}" fill="{left}" {st}/>')
    parts.append(f'<polygon points="{_pts(f_right)}" fill="{right}" {st}/>')
    parts.append(f'<polygon points="{_pts(f_top)}" fill="{top}" {st}/>')
    return "".join(parts)


def _iso_pipe(p1: tuple[float, float, float], p2: tuple[float, float, float], color: str, ox: float, oy: float, sc: float, dashed: bool = False) -> str:
    a = _iso_pt(*p1, ox, oy, sc)
    b = _iso_pt(*p2, ox, oy, sc)
    dash = ' stroke-dasharray="5 3"' if dashed else ""
    return f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{color}" stroke-width="2.2"{dash} stroke-linecap="round"/><circle cx="{b[0]}" cy="{b[1]}" r="3" fill="{color}"/>'


def _mini_coffee_25d(area_id: str) -> str:
    """Compact Coffee, Cream & Espresso (+ single Rust focal) 2.5D architectural diagram."""
    ox, oy, sc = 162.0, 152.0, 11.2
    x0, y0, nx, ny = -4.0, -3.0, 8, 6
    corners = [_iso_pt(x0, y0, 0, ox, oy, sc), _iso_pt(x0 + nx, y0, 0, ox, oy, sc),
               _iso_pt(x0 + nx, y0 + ny, 0, ox, oy, sc), _iso_pt(x0, y0 + ny, 0, ox, oy, sc)]
    grid = [f'<polygon points="{_pts(corners)}" fill="{LATTE}" stroke="{BORDER}" stroke-width="0.9"/>']
    for i in range(1, nx):
        p1, p2 = _iso_pt(x0 + i, y0, 0, ox, oy, sc), _iso_pt(x0 + i, y0 + ny, 0, ox, oy, sc)
        grid.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="rgba(38,27,21,0.09)" stroke-width="0.65"/>')
    for j in range(1, ny):
        p1, p2 = _iso_pt(x0, y0 + j, 0, ox, oy, sc), _iso_pt(x0 + nx, y0 + j, 0, ox, oy, sc)
        grid.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="rgba(38,27,21,0.09)" stroke-width="0.65"/>')

    C_LIGHT = ("#d7c5b0", "#bfa88e", "#9e856b")
    C_MID = ("#9c806b", "#7a614f", "#594437")
    C_DARK = ("#594437", "#3d2c22", "#261b15")
    C_RUST = ("#c45d39", "#9e4222", "#6e2a13")

    if area_id == "memory-bandwidth-serving-and-hardware-codesign":
        shapes = [
            _iso_box(-3.6, -1.6, 0, 1.6, 3.0, 3.4, *C_DARK, ox, oy, sc),
            _iso_box(-1.5, -1.0, 0.7, 2.6, 0.55, 0.35, *C_RUST, ox, oy, sc),
            _iso_box(-1.5, 0.3, 0.7, 2.6, 0.55, 0.35, *C_RUST, ox, oy, sc),
            _iso_box(1.5, -1.6, 0, 1.2, 1.3, 1.8, *C_MID, ox, oy, sc),
            _iso_box(1.5, 0.1, 0, 1.2, 1.3, 1.8, *C_MID, ox, oy, sc),
            _iso_pipe((-2.0, -0.7, 1.3), (1.5, -0.7, 1.3), RUST, ox, oy, sc),
        ]
        lbls = [("Stored Numbers", 68, 56), ("Compact Lanes", 162, 46), ("Busy Math Units", 254, 64)]
    elif area_id == "energy-grid-and-power-control":
        shapes = [
            _iso_box(-3.6, -1.6, 0, 1.5, 3.0, 3.5, *C_DARK, ox, oy, sc),
            _iso_box(-1.7, -0.9, 0.8, 2.5, 0.65, 0.4, *C_RUST, ox, oy, sc),
            _iso_box(-1.7, 0.4, 0.8, 2.5, 0.65, 0.4, *C_MID, ox, oy, sc),
            _iso_box(1.3, -1.6, 0, 1.3, 1.5, 2.7, *C_MID, ox, oy, sc),
            _iso_box(2.7, -1.4, 0, 1.1, 2.6, 2.0, *C_LIGHT, ox, oy, sc),
            _iso_pipe((-2.1, -0.5, 1.5), (1.3, -0.5, 1.5), RUST, ox, oy, sc),
        ]
        lbls = [("800V Power Rack", 68, 54), ("Fast Step-Down", 162, 44), ("Grid Buffer", 256, 62)]
    elif area_id == "physical-sensing-and-new-senses":
        shapes = [
            _iso_box(-3.6, -1.6, 0, 0.9, 0.9, 1.2, *C_MID, ox, oy, sc),
            _iso_box(-2.5, -1.6, 0, 0.9, 0.9, 1.9, *C_DARK, ox, oy, sc),
            _iso_box(-3.6, -0.5, 0, 0.9, 0.9, 1.8, *C_DARK, ox, oy, sc),
            _iso_box(-2.5, -0.5, 0, 0.9, 0.9, 1.3, *C_RUST, ox, oy, sc),
            _iso_box(-0.7, -1.3, 0, 1.6, 2.4, 2.3, *C_MID, ox, oy, sc),
            _iso_box(1.7, -1.2, 0, 1.6, 2.2, 2.0, *C_DARK, ox, oy, sc),
            _iso_pipe((-1.6, -0.8, 1.4), (-0.7, -0.2, 1.5), ESPRESSO, ox, oy, sc),
            _iso_pipe((0.9, -0.1, 1.5), (1.7, -0.1, 1.5), RUST, ox, oy, sc),
        ]
        lbls = [("Touch & Radar", 68, 56), ("Live Fusion", 162, 46), ("Fast Reflex", 252, 62)]
    elif area_id == "nature-climate-and-earth-systems":
        shapes = [
            _iso_box(-3.5, -1.4, 2.0, 1.0, 1.0, 0.6, *C_DARK, ox, oy, sc),
            _iso_box(-1.2, -1.6, 0, 2.2, 3.0, 0.85, *C_DARK, ox, oy, sc),
            _iso_box(-1.0, -1.3, 0.85, 1.8, 2.4, 0.85, *C_MID, ox, oy, sc, False),
            _iso_box(-0.8, -1.0, 1.7, 1.4, 1.8, 0.75, *C_LIGHT, ox, oy, sc, False),
            _iso_box(1.8, -1.2, 0, 1.5, 2.4, 2.7, *C_RUST, ox, oy, sc),
            _iso_pipe((-2.5, -0.9, 2.1), (-0.6, -0.4, 2.0), ESPRESSO, ox, oy, sc, True),
            _iso_pipe((1.0, -0.1, 1.6), (1.8, -0.1, 1.8), RUST, ox, oy, sc),
        ]
        lbls = [("Satellites", 64, 52), ("Earth Model", 162, 44), ("Early Alert", 254, 60)]
    elif area_id in ("world-models-and-embodied-physical-control", "ai-native-software-factories-and-vericoding", "alignment-interpretability-and-tool-safety"):
        shapes = [
            _iso_box(-3.6, -1.4, 0, 1.4, 2.6, 2.2, *C_MID, ox, oy, sc),
            _iso_box(-0.8, -2.0, 0, 0.65, 3.8, 3.5, *C_RUST, ox, oy, sc),
            _iso_box(1.4, -1.4, 0, 1.8, 2.6, 2.4, *C_DARK, ox, oy, sc),
            _iso_pipe((-2.2, -0.1, 1.5), (1.4, -0.1, 1.5), ESPRESSO, ox, oy, sc),
        ]
        lbls = [("Draft Action", 68, 56), ("Hard Safety Gate", 162, 44), ("Safe Live Action", 254, 62)]
    else:
        shapes = [
            _iso_box(-3.6, -1.8, 0, 1.2, 1.2, 2.0, *C_LIGHT, ox, oy, sc),
            _iso_box(-3.6, 0.4, 0, 1.2, 1.2, 2.6, *C_MID, ox, oy, sc),
            _iso_box(-0.9, -1.6, 0, 1.1, 3.2, 3.3, *C_RUST, ox, oy, sc),
            _iso_box(1.5, -1.6, 0, 1.9, 3.0, 1.3, *C_DARK, ox, oy, sc),
            _iso_box(1.9, -1.1, 1.3, 1.1, 2.0, 1.2, *C_MID, ox, oy, sc, False),
            _iso_pipe((-2.4, -1.2, 1.5), (-0.9, -1.0, 1.5), RUST, ox, oy, sc, True),
            _iso_pipe((-2.4, 1.0, 1.7), (1.5, 0.0, 1.7), ESPRESSO, ox, oy, sc),
        ]
        lbls = [("Raw Tries", 66, 54), ("Pass-Fail Gate", 162, 44), ("Checked Result", 254, 62)]

    callouts = "".join(
        f'<text x="{lx}" y="{ly}" text-anchor="middle" font-size="8.6" font-weight="700" fill="{RUST if i == 1 else ESPRESSO}" '
        f'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(lt)}</text>'
        for i, (lt, lx, ly) in enumerate(lbls)
    )
    return "".join(grid) + "".join(shapes) + callouts


def svg_area_infographic(area: dict[str, Any]) -> str:
    """Rich multi-part Coffee, Cream & Espresso (+ occasional Rust) visual plate with ZERO arbitrary /100 numbers."""
    w, h = 580, 326
    scene = _mini_coffee_25d(area["id"])

    # Right side: 3-Row Honest Visual Signal Meters (Low / Medium / High — 3 capsules each)
    c_lvl, c_txt = _level_from_score(int(area["crowding_score"]))
    g_lvl, g_txt = _level_from_score(int(area["white_space_value"]))
    p_lvl, p_txt = _level_from_score(int(area["ip_whitespace_score"]))

    meters = [
        ("Competition Today", c_lvl, c_txt, ROAST),
        ("Open Opportunity", g_lvl, g_txt, RUST),
        ("Open Patent Room", p_lvl, p_txt, ESPRESSO),
    ]
    meter_svg = []
    for i, (lbl, lvl, word, col) in enumerate(meters):
        my = 74 + i * 48
        segs = []
        for s in range(3):
            sx = 344 + s * 68
            fill = col if s < lvl else LATTE
            segs.append(f'<rect x="{sx}" y="{my + 8}" width="62" height="11" rx="5.5" fill="{fill}"/>')
        meter_svg.append(
            f'<text x="344" y="{my}" font-size="9.4" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">{lbl}</text>'
            f'<text x="546" y="{my}" text-anchor="end" font-size="9.2" font-weight="700" fill="{col}" font-family="-apple-system,sans-serif">{word}</text>'
            + "".join(segs)
        )

    # Bottom 3-step Direct Cause-and-Effect Flow (human labels, no numbering clutter)
    steps = [
        ("THE BOTTLENECK", area["wall_plain"], ESPRESSO),
        ("WHAT FIXES IT", area["fix_step"], ROAST_DARK),
        ("WHEN IT SCALES", f"Main wave around {area['horizon_year']}", RUST),
    ]
    step_boxes = []
    for i, (k, v, col) in enumerate(steps):
        sx = 16 + i * 186
        step_boxes.append(
            f'<rect x="{sx}" y="232" width="176" height="78" rx="7" fill="{PAPER}" stroke="{RUST if i == 2 else BORDER}" stroke-width="{1.3 if i == 2 else 1.0}"/>'
            f'<text x="{sx + 10}" y="250" font-size="8.0" font-weight="700" letter-spacing="0.06em" fill="{col}" font-family="-apple-system,sans-serif">{html.escape(k)}</text>'
            f'<foreignObject x="{sx + 10}" y="255" width="156" height="50">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" style="font-family:-apple-system,sans-serif;font-size:9.8px;line-height:1.32;color:{ESPRESSO};font-weight:600;">{html.escape(v)}</div>'
            f'</foreignObject>'
        )
        if i < 2:
            step_boxes.append(
                f'<path d="M{sx + 177} 271 L{sx + 185} 271" stroke="{ROAST}" stroke-width="1.8" stroke-linecap="round"/>'
            )

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(area['name'])} visual diagram" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(160deg,{PAPER} 0%,{CREAM} 65%,{LATTE} 100%);border:1px solid {BORDER};">
  <!-- Left: 2.5D Coffee/Cream/Espresso Architectural Scene -->
  <rect x="16" y="16" width="310" height="202" rx="8" fill="{PAPER}" stroke="{BORDER}" stroke-width="0.9"/>
  <g transform="translate(8, -2)">{scene}</g>

  <!-- Right: Honest Qualitative Signal Meters -->
  <rect x="334" y="16" width="230" height="202" rx="8" fill="{PAPER}" stroke="{BORDER}" stroke-width="0.9"/>
  <text x="344" y="38" font-size="9.4" font-weight="700" letter-spacing="0.05em" fill="{MUTED}" font-family="-apple-system,sans-serif">MARKET &amp; PATENT SIGNALS</text>
  <line x1="344" y1="47" x2="554" y2="47" stroke="{LATTE_DARK}" stroke-width="0.8"/>
  {"".join(meter_svg)}

  <!-- Bottom: 3-Step Direct Cause-and-Effect Strip -->
  {"".join(step_boxes)}
</svg>"""


def svg_whitespace_quadrant(areas: list[dict[str, Any]]) -> str:
    """2x2 Crowding vs. Open Opportunity Quadrant — clean human title, zero arbitrary numbers."""
    w, h = 580, 342
    left, top, plot_w, plot_h = 64, 50, 488, 224

    def sx(crowding: float) -> float:
        return round(left + max(0.0, min(1.0, (crowding - 20.0) / 80.0)) * plot_w, 1)

    def sy(val: float) -> float:
        return round(top + plot_h - max(0.0, min(1.0, (val - 70.0) / 30.0)) * plot_h, 1)

    mid_x = sx(60)
    mid_y = sy(85)

    label_nudges: dict[str, tuple[float, float, str]] = {
        "energy-grid-and-power-control": (-10, 3, "end"),
        "alignment-interpretability-and-tool-safety": (10, -4, "start"),
        "world-models-and-embodied-physical-control": (10, 3, "start"),
        "physical-sensing-and-new-senses": (10, 3, "start"),
        "geometry-invariants-and-scientific-discovery": (10, 4, "start"),
        "strategic-agents-markets-and-collective-cascades": (10, 3, "start"),
        "verifiable-reasoning-and-data-flywheels": (10, 11, "start"),
        "nature-climate-and-earth-systems": (10, 4, "start"),
        "information-convexity-causality-and-quorum-ops": (10, 11, "start"),
        "memory-bandwidth-serving-and-hardware-codesign": (-10, 3, "end"),
        "ai-native-software-factories-and-vericoding": (-10, 4, "end"),
    }

    dots = []
    for a in areas:
        cx = sx(a["crowding_score"])
        cy = sy(a["white_space_value"])
        is_prime = a["crowding_score"] < 65 and a["white_space_value"] >= 86
        fill = RUST if is_prime else (ESPRESSO if a["white_space_value"] >= 85 else ROAST)
        dx, dy, anchor = label_nudges.get(a["id"], (9, 3, "start"))
        dots.append(
            f'<circle cx="{cx}" cy="{cy}" r="6.5" fill="{fill}" stroke="{PAPER}" stroke-width="1.6"/>'
            f'<text x="{cx + dx:.1f}" y="{cy + dy:.1f}" text-anchor="{anchor}" font-size="9.5" font-weight="700" fill="{ESPRESSO}" '
            f'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(a["short_name"])}</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="Where Competitors Crowd Together vs Where Open Problems Remain" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,{PAPER} 0%,{CREAM} 60%,{LATTE} 100%);border:1px solid {BORDER};">
  <text x="18" y="32" font-size="13.5" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Where Competitors Crowd Together vs. Where Open Problems Remain</text>

  <rect x="{left}" y="{top}" width="{mid_x - left:.1f}" height="{mid_y - top:.1f}" fill="{RUST_SOFT}" fill-opacity="0.65"/>
  <rect x="{mid_x}" y="{top}" width="{left + plot_w - mid_x:.1f}" height="{mid_y - top:.1f}" fill="{PAPER}"/>
  <rect x="{left}" y="{mid_y}" width="{mid_x - left:.1f}" height="{top + plot_h - mid_y:.1f}" fill="{CREAM}"/>
  <rect x="{mid_x}" y="{mid_y}" width="{left + plot_w - mid_x:.1f}" height="{top + plot_h - mid_y:.1f}" fill="{LATTE}"/>
  <rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" fill="none" stroke="{BORDER}" stroke-width="1.1"/>
  <line x1="{mid_x}" y1="{top}" x2="{mid_x}" y2="{top + plot_h}" stroke="{ROAST_LIGHT}" stroke-dasharray="5 4" stroke-width="1"/>
  <line x1="{left}" y1="{mid_y}" x2="{left + plot_w}" y2="{mid_y}" stroke="{ROAST_LIGHT}" stroke-dasharray="5 4" stroke-width="1"/>

  <text x="{left + 8}" y="{top + 15}" font-size="8.8" font-weight="700" fill="{RUST}" font-family="-apple-system,sans-serif">WIDE-OPEN OPPORTUNITY</text>
  <text x="{left + plot_w - 8}" y="{top + 15}" text-anchor="end" font-size="8.8" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">ACTIVE BATTLEGROUND</text>
  <text x="{left + plot_w - 8}" y="{top + plot_h - 8}" text-anchor="end" font-size="8.8" font-weight="700" fill="{ROAST}" font-family="-apple-system,sans-serif">CROWDED MARKET</text>

  {"".join(dots)}

  <text x="{left + plot_w / 2:.1f}" y="{top + plot_h + 22}" text-anchor="middle" font-size="10" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Few Competitors → Many Competitors</text>
  <text x="20" y="{top + plot_h / 2:.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif" transform="rotate(-90 20 {top + plot_h / 2:.1f})">Unsolved Customer Need →</text>

  <line x1="16" y1="{h - 28}" x2="{w - 16}" y2="{h - 28}" stroke="{BORDER}" stroke-width="0.9"/>
  <circle cx="24" cy="{h - 14}" r="4.5" fill="{RUST}"/><text x="34" y="{h - 10.5}" font-size="9.2" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Wide-Open Opportunity</text>
  <circle cx="176" cy="{h - 14}" r="4.5" fill="{ESPRESSO}"/><text x="186" y="{h - 10.5}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Active Battleground</text>
  <circle cx="318" cy="{h - 14}" r="4.5" fill="{ROAST}"/><text x="328" y="{h - 10.5}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Crowded Market</text>
</svg>"""


def svg_patent_heatmap(areas: list[dict[str, Any]]) -> str:
    """Visual 5-block Coffee & Rust comparison of Existing Patent Walls vs. Open Filing Room — zero arbitrary numbers."""
    w = 580
    row_h = 23
    h = 84 + len(areas) * row_h
    rows = []
    for i, a in enumerate(areas):
        y = 58 + i * row_h
        pd_steps = _five_step(int(a["patent_density"]))
        ip_steps = _five_step(int(a["ip_whitespace_score"]))
        bg = CREAM if i % 2 == 0 else PAPER

        pd_blocks = "".join(
            f'<rect x="{180 + k * 28}" y="{y + 2}" width="23" height="10" rx="3" fill="{ROAST_DARK if k < pd_steps else LATTE}"/>'
            for k in range(5)
        )
        ip_blocks = "".join(
            f'<rect x="{378 + k * 28}" y="{y + 2}" width="23" height="10" rx="3" fill="{(RUST if ip_steps >= 4 else ROAST) if k < ip_steps else LATTE}"/>'
            for k in range(5)
        )
        rows.append(
            f'<rect x="16" y="{y - 4}" width="{w - 32}" height="{row_h - 1}" rx="3" fill="{bg}"/>'
            f'<text x="22" y="{y + 11}" font-size="9.8" font-weight="600" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">{html.escape(a["short_name"])}</text>'
            + pd_blocks + ip_blocks
        )

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="Where Patents Are Crowded vs Where New Filings Are Open" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,{PAPER} 0%,{CREAM} 60%,{LATTE} 100%);border:1px solid {BORDER};">
  <text x="18" y="30" font-size="13.2" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Where Patents Are Already Crowded vs. Where New Patents Are Open</text>

  <text x="22" y="48" font-size="8.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">FIELD</text>
  <text x="180" y="48" font-size="8.5" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">EXISTING PATENT WALL</text>
  <text x="378" y="48" font-size="8.5" font-weight="700" fill="{RUST}" font-family="-apple-system,sans-serif">OPEN PATENT ROOM</text>

  {"".join(rows)}

  <text x="18" y="{h - 8}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Chips, inverters, and drug molecules are heavily patented; live safety checks, locks, and power software remain open.</text>
</svg>"""


def svg_adoption_scurve(areas: list[dict[str, Any]]) -> str:
    """2026-2031 Research-to-Business Timing Curve with clean human headers."""
    w, h = 580, 318
    curve = "M 62,244 C 175,242 220,208 295,154 C 365,104 425,74 532,70"
    placements: dict[str, tuple[float, float, float, float, str]] = {
        "ai-native-software-factories-and-vericoding": (488, 72, 0, 16, "middle"),
        "memory-bandwidth-serving-and-hardware-codesign": (428, 82, 0, -10, "middle"),
        "alignment-interpretability-and-tool-safety": (382, 98, 10, 12, "start"),
        "verifiable-reasoning-and-data-flywheels": (346, 117, -10, -8, "end"),
        "energy-grid-and-power-control": (312, 141, 10, 4, "start"),
        "nature-climate-and-earth-systems": (278, 166, -10, -4, "end"),
        "information-convexity-causality-and-quorum-ops": (244, 191, 10, 12, "start"),
        "geometry-invariants-and-scientific-discovery": (208, 212, -10, -6, "end"),
        "world-models-and-embodied-physical-control": (172, 228, 8, 16, "start"),
        "physical-sensing-and-new-senses": (132, 238, 0, -11, "middle"),
        "strategic-agents-markets-and-collective-cascades": (92, 243, 0, 17, "middle"),
    }
    nodes = []
    for a in areas:
        if a["id"] not in placements:
            continue
        x, y, dx, dy, anc = placements[a["id"]]
        col = RUST if a["horizon_year"] <= 2027 else ESPRESSO
        nodes.append(
            f'<circle cx="{x}" cy="{y}" r="5.5" fill="{col}" stroke="{PAPER}" stroke-width="1.5"/>'
            f'<text x="{x + dx}" y="{y + dy}" text-anchor="{anc}" font-size="9" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">{html.escape(a["short_name"])}</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="When Each Field Moves From Lab Tests to Everyday Business Use" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,{PAPER} 0%,{CREAM} 60%,{LATTE} 100%);border:1px solid {BORDER};">
  <text x="18" y="32" font-size="13.2" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">When Each Field Moves From Lab Tests to Everyday Business Use</text>

  <line x1="175" y1="54" x2="175" y2="266" stroke="{BORDER}" stroke-dasharray="4 4"/>
  <line x1="310" y1="54" x2="310" y2="266" stroke="{BORDER}" stroke-dasharray="4 4"/>
  <line x1="435" y1="54" x2="435" y2="266" stroke="{BORDER}" stroke-dasharray="4 4"/>
  <text x="115" y="63" text-anchor="middle" font-size="8.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">EARLY PILOTS</text>
  <text x="242" y="63" text-anchor="middle" font-size="8.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">GROWING FAST</text>
  <text x="372" y="63" text-anchor="middle" font-size="8.5" font-weight="700" fill="{RUST}" font-family="-apple-system,sans-serif">SCALING NOW</text>
  <text x="492" y="63" text-anchor="middle" font-size="8.5" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">WIDELY USED</text>

  <path d="{curve}" fill="none" stroke="{LATTE_DARK}" stroke-width="6" stroke-linecap="round"/>
  <path d="{curve}" fill="none" stroke="{ESPRESSO}" stroke-width="2.2" stroke-linecap="round"/>

  {"".join(nodes)}

  <line x1="16" y1="{h - 28}" x2="{w - 16}" y2="{h - 28}" stroke="{BORDER}" stroke-width="0.9"/>
  <text x="18" y="{h - 11}" font-size="9.4" fill="{MUTED}" font-family="-apple-system,sans-serif">Rust dots = urgent budgets today. Espresso dots = physical and market waves over the next 3 to 5 years.</text>
</svg>"""


def svg_value_chain_flow() -> str:
    """Margin Shift Diagram in strict Coffee, Cream & Espresso + occasional Rust."""
    w, h = 580, 308
    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="Where Lasting Profit Moves" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,{PAPER} 0%,{CREAM} 60%,{LATTE} 100%);border:1px solid {BORDER};">
  <text x="18" y="32" font-size="13.2" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Prices Fall on Base Programs While Lasting Profit Moves to Checked Layers</text>

  <rect x="22" y="58" width="158" height="60" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.1"/>
  <text x="101" y="81" text-anchor="middle" font-size="10.5" font-weight="700" fill="{ROAST_DARK}" font-family="-apple-system,sans-serif">Thin Chat Wrappers</text>
  <text x="101" y="98" text-anchor="middle" font-size="9" fill="{MUTED}" font-family="-apple-system,sans-serif">Easy to copy · High churn</text>

  <rect x="22" y="132" width="158" height="60" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.1"/>
  <text x="101" y="155" text-anchor="middle" font-size="10.5" font-weight="700" fill="{ROAST_DARK}" font-family="-apple-system,sans-serif">Unchecked Base Models</text>
  <text x="101" y="172" text-anchor="middle" font-size="9" fill="{MUTED}" font-family="-apple-system,sans-serif">Fast price drops every year</text>

  <rect x="22" y="206" width="158" height="58" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.1"/>
  <text x="101" y="229" text-anchor="middle" font-size="10.5" font-weight="700" fill="{ROAST_DARK}" font-family="-apple-system,sans-serif">Plain Chip Rental</text>
  <text x="101" y="246" text-anchor="middle" font-size="9" fill="{MUTED}" font-family="-apple-system,sans-serif">Heavy hardware spend</text>

  <path d="M184 88 C218 88 218 88 252 88" fill="none" stroke="{RUST}" stroke-width="2.4"/>
  <path d="M184 162 C218 162 218 159 252 159" fill="none" stroke="{ESPRESSO}" stroke-width="2.2"/>
  <path d="M184 235 C218 235 218 228 252 228" fill="none" stroke="{ROAST}" stroke-width="2.2"/>

  <rect x="256" y="56" width="302" height="60" rx="8" fill="{PAPER}" stroke="{RUST}" stroke-width="1.8"/>
  <text x="270" y="78" font-size="11" font-weight="700" fill="{RUST}" font-family="-apple-system,sans-serif">Exact Pass-Fail Checks &amp; Tool Permission Locks</text>
  <text x="270" y="96" font-size="9.3" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Stops silent mistakes &amp; breaches · Hard to replace</text>

  <rect x="256" y="128" width="302" height="60" rx="8" fill="{PAPER}" stroke="{ESPRESSO}" stroke-width="1.5"/>
  <text x="270" y="150" font-size="11" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Memory-First Routing &amp; 800-Volt Power Control</text>
  <text x="270" y="168" font-size="9.3" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Cuts chip and power bills 3x–4x right away</text>

  <rect x="256" y="200" width="302" height="64" rx="8" fill="{PAPER}" stroke="{ROAST_DARK}" stroke-width="1.5"/>
  <text x="270" y="222" font-size="11" font-weight="700" fill="{ROAST_DARK}" font-family="-apple-system,sans-serif">Robot Safety Shields, Touch Skin &amp; Automated Labs</text>
  <text x="270" y="240" font-size="9.3" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Real-world sensor data + strong patent protection</text>

  <line x1="16" y1="{h - 26}" x2="{w - 16}" y2="{h - 26}" stroke="{BORDER}" stroke-width="0.9"/>
  <text x="18" y="{h - 10}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Build on the right side where every solved real-world limit deepens customer retention.</text>
</svg>"""


def svg_wall_breakdown_bars(areas: list[dict[str, Any]]) -> str:
    """Clean visual map of the real-world bottlenecks across these fields."""
    counts = Counter(a["wall_plain"] for a in areas)
    ordered = counts.most_common()
    w = 580
    h = 74 + len(ordered) * 30
    max_c = max(c for _, c in ordered) if ordered else 1
    rows = []
    for i, (label, cnt) in enumerate(ordered):
        y = 48 + i * 30
        bw = round((cnt / max_c) * 310, 1)
        fill = RUST if i == 0 else (ESPRESSO if i < 3 else ROAST)
        rows.append(
            f'<text x="20" y="{y + 13}" font-size="10.2" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">{html.escape(label)}</text>'
            f'<rect x="215" y="{y + 1}" width="320" height="16" rx="4" fill="{LATTE}"/>'
            f'<rect x="215" y="{y + 1}" width="{bw}" height="16" rx="4" fill="{fill}"/>'
        )
    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="Real-World Bottlenecks Across Modern Technology" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,{PAPER} 0%,{CREAM} 60%,{LATTE} 100%);border:1px solid {BORDER};">
  <text x="18" y="30" font-size="13.2" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">The Real-World Bottlenecks Holding Back Modern Technology</text>
  {"".join(rows)}
</svg>"""
