#!/usr/bin/env python3
"""Handcrafted Coffee, Cream & Espresso (+ Occasional Rust) Visual Communication Engine.

Strict Palette Discipline:
  - Cream Canvas:    #faf6f0 / #fffdf9
  - Warm Latte:      #efe7dc / #dfd3c2
  - Medium Roast:    #8c7361 / #634d3e
  - Deep Espresso:   #261b15 / #3d2c22
  - Occasional Rust: #9e4222 (used sparingly for the single focal callout/open gap only)
  - ZERO blue, ZERO teal, ZERO purple, ZERO green.

Visual Components:
  1. svg_domain_icon(area_id)         — 11 handcrafted minimalist Espresso + Rust vector icons
  2. svg_whitespace_quadrant(areas)   — 2x2 Crowding vs. Open Business Gap Quadrant
  3. svg_patent_heatmap(areas)        — 11-Area Patents Held vs. Open Patent Room Bar Matrix
  4. svg_adoption_scurve(areas)       — 2026-2031 Research-to-Business S-Curve
  5. svg_value_chain_flow()           — Margin Shift Diagram (Crowded Base -> Verified Layers)
  6. svg_wall_breakdown_bars(areas)   — How All 11 Areas Map Onto the 6 Real-World Walls
  7. svg_area_infographic(area)       — Rich multi-part visual plate per area:
                                         custom isometric coffee/espresso scene + 3-bar scorecard
                                         + 3-step direct cause-and-effect strip
"""
from __future__ import annotations

import html
import math
from collections import Counter
from typing import Any

# Strict Coffee, Cream & Espresso Palette + Occasional Rust ONLY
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


def svg_domain_icon(area_id: str, size: int = 28) -> str:
    """Return a handcrafted Espresso vector icon with a subtle Rust focal mark."""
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
    """Render a compact, strict Coffee/Cream/Espresso (+ occasional Rust) 2.5D architectural diagram."""
    ox, oy, sc = 162.0, 152.0, 11.2
    # Floor grid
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

    # Espresso/Coffee/Cream tones + 1 Rust focal element per scene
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
        lbls = [("Raw Tries", 66, 54), ("Pass-Fail Gate", 162, 44), ("Verified Result", 254, 62)]

    callouts = "".join(
        f'<text x="{lx}" y="{ly}" text-anchor="middle" font-size="8.6" font-weight="700" fill="{RUST if i == 1 else ESPRESSO}" '
        f'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(lt)}</text>'
        for i, (lt, lx, ly) in enumerate(lbls)
    )
    return "".join(grid) + "".join(shapes) + callouts


def svg_area_infographic(area: dict[str, Any]) -> str:
    """Rich multi-part Coffee, Cream & Espresso (+ occasional Rust) infographic plate for one frontier area."""
    w, h = 580, 336
    scene = _mini_coffee_25d(area["id"])

    # Right side: 3-Bar Visual Scorecard
    metrics = [
        ("Startup Crowding", int(area["crowding_score"]), ROAST),
        ("Open Business Gap", int(area["white_space_value"]), RUST),
        ("Open Patent Room", int(area["ip_whitespace_score"]), ESPRESSO),
    ]
    bars = []
    for i, (lbl, val, col) in enumerate(metrics):
        by = 86 + i * 44
        bw = round((val / 100.0) * 195, 1)
        bars.append(
            f'<text x="342" y="{by}" font-size="9.2" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">{lbl}</text>'
            f'<text x="556" y="{by}" text-anchor="end" font-size="9.6" font-weight="700" fill="{col}" font-family="ui-monospace,monospace">{val}/100</text>'
            f'<rect x="342" y="{by + 6}" width="214" height="12" rx="4" fill="{LATTE}" stroke="{BORDER}" stroke-width="0.6"/>'
            f'<rect x="342" y="{by + 6}" width="{bw}" height="12" rx="4" fill="{col}"/>'
        )

    # Bottom 3-step Direct Cause-and-Effect Flow strip
    steps = [
        ("1. HARD WALL", area["wall_plain"], ESPRESSO),
        ("2. DIRECT FIX", area["fix_step"][:46] + ("..." if len(area["fix_step"]) > 46 else ""), ROAST_DARK),
        ("3. HORIZON", f"Main wave by {area['horizon_year']} · {area['maturity_stage']}", RUST),
    ]
    step_boxes = []
    for i, (k, v, col) in enumerate(steps):
        sx = 16 + i * 186
        step_boxes.append(
            f'<rect x="{sx}" y="246" width="176" height="72" rx="7" fill="{PAPER}" stroke="{RUST if i == 2 else BORDER}" stroke-width="{1.3 if i == 2 else 1.0}"/>'
            f'<text x="{sx + 10}" y="264" font-size="8.2" font-weight="700" letter-spacing="0.06em" fill="{col}" font-family="-apple-system,sans-serif">{html.escape(k)}</text>'
            f'<foreignObject x="{sx + 10}" y="269" width="156" height="44">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" style="font-family:-apple-system,sans-serif;font-size:10px;line-height:1.3;color:{ESPRESSO};font-weight:600;">{html.escape(v)}</div>'
            f'</foreignObject>'
        )
        if i < 2:
            step_boxes.append(
                f'<path d="M{sx + 177} 282 L{sx + 185} 282" stroke="{ROAST}" stroke-width="1.8" stroke-linecap="round"/>'
            )

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(area['name'])} visual diagram" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(160deg,{PAPER} 0%,{CREAM} 65%,{LATTE} 100%);border:1px solid {BORDER};">
  <rect x="16" y="10" width="178" height="20" rx="10" fill="{LATTE}" stroke="{ESPRESSO}" stroke-opacity="0.45" stroke-width="0.9"/>
  <text x="105" y="23.2" text-anchor="middle" font-size="8.4" font-weight="700" letter-spacing="0.05em" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">{html.escape(area['code'])} · {html.escape(area['category'].upper())}</text>
  <text x="{w - 16}" y="23" text-anchor="end" font-size="8.4" fill="{MUTED}" font-family="ui-monospace,monospace">2.5D DIAGRAM + SCORECARD</text>

  <!-- Left: 2.5D Coffee/Cream/Espresso Architectural Scene -->
  <rect x="16" y="38" width="310" height="196" rx="8" fill="{PAPER}" stroke="{BORDER}" stroke-width="0.9"/>
  <g transform="translate(8, 8)">{scene}</g>

  <!-- Right: Visual Scorecard -->
  <rect x="334" y="38" width="230" height="196" rx="8" fill="{PAPER}" stroke="{BORDER}" stroke-width="0.9"/>
  <text x="342" y="58" font-size="9.2" font-weight="700" letter-spacing="0.05em" fill="{MUTED}" font-family="-apple-system,sans-serif">OPPORTUNITY SCORECARD</text>
  <line x1="342" y1="66" x2="556" y2="66" stroke="{LATTE_DARK}" stroke-width="0.8"/>
  {"".join(bars)}
  <text x="342" y="222" font-size="8.5" fill="{MUTED}" font-family="-apple-system,sans-serif">Rust bar = highest open commercial gap.</text>

  <!-- Bottom: 3-Step Direct Cause-and-Effect Strip -->
  {"".join(step_boxes)}
</svg>"""


def svg_whitespace_quadrant(areas: list[dict[str, Any]]) -> str:
    """2x2 Crowding vs. Open Business Gap Quadrant in strict Coffee, Cream & Espresso + occasional Rust."""
    w, h = 580, 350
    left, top, plot_w, plot_h = 64, 62, 488, 224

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

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="2x2 Startup Crowding vs Open Business Gap Quadrant" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,{PAPER} 0%,{CREAM} 60%,{LATTE} 100%);border:1px solid {BORDER};">
  <rect x="16" y="12" width="196" height="20" rx="10" fill="{LATTE}" stroke="{ESPRESSO}" stroke-opacity="0.45" stroke-width="0.9"/>
  <text x="114" y="25.2" text-anchor="middle" font-size="8.6" font-weight="700" letter-spacing="0.05em" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">STARTUP &amp; OPEN-GAP MAP</text>
  <text x="{w - 16}" y="25" text-anchor="end" font-size="8.6" fill="{MUTED}" font-family="ui-monospace,monospace">11 FRONTIER AREAS</text>
  <text x="18" y="49" font-size="13.2" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Where Companies Are Crowded vs. Where Open Business Gaps Sit</text>

  <!-- Strict Coffee/Cream Quadrant Tints -->
  <rect x="{left}" y="{top}" width="{mid_x - left:.1f}" height="{mid_y - top:.1f}" fill="{RUST_SOFT}" fill-opacity="0.65"/>
  <rect x="{mid_x}" y="{top}" width="{left + plot_w - mid_x:.1f}" height="{mid_y - top:.1f}" fill="{PAPER}"/>
  <rect x="{left}" y="{mid_y}" width="{mid_x - left:.1f}" height="{top + plot_h - mid_y:.1f}" fill="{CREAM}"/>
  <rect x="{mid_x}" y="{mid_y}" width="{left + plot_w - mid_x:.1f}" height="{top + plot_h - mid_y:.1f}" fill="{LATTE}"/>
  <rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" fill="none" stroke="{BORDER}" stroke-width="1.1"/>
  <line x1="{mid_x}" y1="{top}" x2="{mid_x}" y2="{top + plot_h}" stroke="{ROAST_LIGHT}" stroke-dasharray="5 4" stroke-width="1"/>
  <line x1="{left}" y1="{mid_y}" x2="{left + plot_w}" y2="{mid_y}" stroke="{ROAST_LIGHT}" stroke-dasharray="5 4" stroke-width="1"/>

  <text x="{left + 8}" y="{top + 15}" font-size="8.8" font-weight="700" fill="{RUST}" font-family="-apple-system,sans-serif">OPEN BUSINESS GAP (Low Crowding · High Value)</text>
  <text x="{left + plot_w - 8}" y="{top + 15}" text-anchor="end" font-size="8.8" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">HIGH-VALUE BATTLEGROUND</text>
  <text x="{left + plot_w - 8}" y="{top + plot_h - 8}" text-anchor="end" font-size="8.8" font-weight="700" fill="{ROAST}" font-family="-apple-system,sans-serif">CROWDED MARKET</text>

  {"".join(dots)}

  <text x="{left + plot_w / 2:.1f}" y="{top + plot_h + 22}" text-anchor="middle" font-size="10" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Company Crowding (Low → High) →</text>
  <text x="20" y="{top + plot_h / 2:.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif" transform="rotate(-90 20 {top + plot_h / 2:.1f})">Open Business Value →</text>

  <line x1="16" y1="{h - 28}" x2="{w - 16}" y2="{h - 28}" stroke="{BORDER}" stroke-width="0.9"/>
  <circle cx="24" cy="{h - 14}" r="4.5" fill="{RUST}"/><text x="34" y="{h - 10.5}" font-size="9.2" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Top Open Gap (Low Crowding)</text>
  <circle cx="204" cy="{h - 14}" r="4.5" fill="{ESPRESSO}"/><text x="214" y="{h - 10.5}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">High-Value Battleground</text>
  <circle cx="364" cy="{h - 14}" r="4.5" fill="{ROAST}"/><text x="374" y="{h - 10.5}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Crowded Market</text>
</svg>"""


def svg_patent_heatmap(areas: list[dict[str, Any]]) -> str:
    """11-row Patents Held (Espresso) vs. Open Patent Room (Rust) Bar Matrix."""
    w = 580
    row_h = 23
    h = 98 + len(areas) * row_h
    rows = []
    for i, a in enumerate(areas):
        y = 72 + i * row_h
        pd = int(a["patent_density"])
        ip = int(a["ip_whitespace_score"])
        pd_w = round(pd * 1.35, 1)
        ip_w = round(ip * 1.35, 1)
        bg = CREAM if i % 2 == 0 else PAPER
        rows.append(
            f'<rect x="16" y="{y - 4}" width="{w - 32}" height="{row_h - 1}" rx="3" fill="{bg}"/>'
            f'<text x="22" y="{y + 11}" font-size="9.8" font-weight="600" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">{html.escape(a["short_name"])}</text>'
            f'<rect x="174" y="{y + 1}" width="135" height="12" rx="3" fill="{LATTE}"/>'
            f'<rect x="174" y="{y + 1}" width="{pd_w}" height="12" rx="3" fill="{ROAST_DARK}"/>'
            f'<text x="315" y="{y + 10.5}" font-size="9" font-weight="700" fill="{ESPRESSO}" font-family="ui-monospace,monospace">{pd}</text>'
            f'<rect x="366" y="{y + 1}" width="135" height="12" rx="3" fill="{LATTE}"/>'
            f'<rect x="366" y="{y + 1}" width="{ip_w}" height="12" rx="3" fill="{RUST if ip >= 75 else ROAST}"/>'
            f'<text x="507" y="{y + 10.5}" font-size="9" font-weight="700" fill="{RUST if ip >= 75 else ROAST}" font-family="ui-monospace,monospace">{ip}</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="Patents Already Held vs Open Patent Room" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,{PAPER} 0%,{CREAM} 60%,{LATTE} 100%);border:1px solid {BORDER};">
  <rect x="16" y="10" width="176" height="20" rx="10" fill="{LATTE}" stroke="{ESPRESSO}" stroke-opacity="0.45" stroke-width="0.9"/>
  <text x="104" y="23.2" text-anchor="middle" font-size="8.6" font-weight="700" letter-spacing="0.05em" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">PATENT &amp; PROTECTION MAP</text>
  <text x="{w - 16}" y="23" text-anchor="end" font-size="8.6" fill="{MUTED}" font-family="ui-monospace,monospace">PUBLIC FILINGS · 2026</text>
  <text x="18" y="46" font-size="13" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Where Patents Are Already Crowded vs. Where New Patents Are Open</text>

  <text x="22" y="63" font-size="8.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">AREA</text>
  <text x="174" y="63" font-size="8.5" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">PATENTS ALREADY HELD (0–100)</text>
  <text x="366" y="63" font-size="8.5" font-weight="700" fill="{RUST}" font-family="-apple-system,sans-serif">OPEN PATENT ROOM (0–100)</text>

  {"".join(rows)}

  <text x="18" y="{h - 8}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Plain takeaway: Chips, inverters, and molecules are heavily patented; live safety checks, locks, and power control are open.</text>
</svg>"""


def svg_adoption_scurve(areas: list[dict[str, Any]]) -> str:
    """2026-2031 Research-to-Business S-Curve in Coffee, Cream & Espresso + occasional Rust."""
    w, h = 580, 330
    curve = "M 62,256 C 175,254 220,220 295,166 C 365,116 425,86 532,82"
    placements: dict[str, tuple[float, float, float, float, str]] = {
        "ai-native-software-factories-and-vericoding": (488, 84, 0, 16, "middle"),
        "memory-bandwidth-serving-and-hardware-codesign": (428, 94, 0, -10, "middle"),
        "alignment-interpretability-and-tool-safety": (382, 110, 10, 12, "start"),
        "verifiable-reasoning-and-data-flywheels": (346, 129, -10, -8, "end"),
        "energy-grid-and-power-control": (312, 153, 10, 4, "start"),
        "nature-climate-and-earth-systems": (278, 178, -10, -4, "end"),
        "information-convexity-causality-and-quorum-ops": (244, 203, 10, 12, "start"),
        "geometry-invariants-and-scientific-discovery": (208, 224, -10, -6, "end"),
        "world-models-and-embodied-physical-control": (172, 240, 8, 16, "start"),
        "physical-sensing-and-new-senses": (132, 250, 0, -11, "middle"),
        "strategic-agents-markets-and-collective-cascades": (92, 255, 0, 17, "middle"),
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

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="2026 to 2031 Research to Business Curve" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,{PAPER} 0%,{CREAM} 60%,{LATTE} 100%);border:1px solid {BORDER};">
  <rect x="16" y="12" width="186" height="20" rx="10" fill="{LATTE}" stroke="{ESPRESSO}" stroke-opacity="0.45" stroke-width="0.9"/>
  <text x="109" y="25.2" text-anchor="middle" font-size="8.6" font-weight="700" letter-spacing="0.05em" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">2026–2031 TIMING CURVE</text>
  <text x="{w - 16}" y="25" text-anchor="end" font-size="8.6" fill="{MUTED}" font-family="ui-monospace,monospace">LAB → EVERYDAY USE</text>
  <text x="18" y="49" font-size="13.2" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">When Each Area Moves From Early Lab Tests to Everyday Business Use</text>

  <line x1="175" y1="66" x2="175" y2="278" stroke="{BORDER}" stroke-dasharray="4 4"/>
  <line x1="310" y1="66" x2="310" y2="278" stroke="{BORDER}" stroke-dasharray="4 4"/>
  <line x1="435" y1="66" x2="435" y2="278" stroke="{BORDER}" stroke-dasharray="4 4"/>
  <text x="115" y="75" text-anchor="middle" font-size="8.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">EARLY PILOTS (2029–31)</text>
  <text x="242" y="75" text-anchor="middle" font-size="8.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">GROWING FAST (2028–29)</text>
  <text x="372" y="75" text-anchor="middle" font-size="8.5" font-weight="700" fill="{RUST}" font-family="-apple-system,sans-serif">URGENT NOW (2027)</text>
  <text x="492" y="75" text-anchor="middle" font-size="8.5" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">STANDARD (NOW)</text>

  <path d="{curve}" fill="none" stroke="{LATTE_DARK}" stroke-width="6" stroke-linecap="round"/>
  <path d="{curve}" fill="none" stroke="{ESPRESSO}" stroke-width="2.2" stroke-linecap="round"/>

  {"".join(nodes)}

  <line x1="16" y1="{h - 28}" x2="{w - 16}" y2="{h - 28}" stroke="{BORDER}" stroke-width="0.9"/>
  <text x="18" y="{h - 11}" font-size="9.4" fill="{MUTED}" font-family="-apple-system,sans-serif">Rust dots = urgent 2026–2027 budgets. Espresso dots = 2028–2031 physical and market waves.</text>
</svg>"""


def svg_value_chain_flow() -> str:
    """Margin Shift Diagram in strict Coffee, Cream & Espresso + occasional Rust."""
    w, h = 580, 320
    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="Where Business Profit Moves 2026 to 2031" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,{PAPER} 0%,{CREAM} 60%,{LATTE} 100%);border:1px solid {BORDER};">
  <rect x="16" y="12" width="190" height="20" rx="10" fill="{LATTE}" stroke="{ESPRESSO}" stroke-opacity="0.45" stroke-width="0.9"/>
  <text x="111" y="25.2" text-anchor="middle" font-size="8.6" font-weight="700" letter-spacing="0.05em" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">WHERE LASTING PROFIT MOVES</text>
  <text x="{w - 16}" y="25" text-anchor="end" font-size="8.6" fill="{MUTED}" font-family="ui-monospace,monospace">2026–2031 ECONOMICS</text>
  <text x="18" y="49" font-size="13.2" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Prices Fall on Base Programs While Lasting Profit Moves to Checked Layers</text>

  <!-- Left Column: Shrinking-Margin Layers -->
  <rect x="22" y="72" width="158" height="60" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.1"/>
  <text x="101" y="95" text-anchor="middle" font-size="10.5" font-weight="700" fill="{ROAST_DARK}" font-family="-apple-system,sans-serif">Thin Chat Wrappers</text>
  <text x="101" y="112" text-anchor="middle" font-size="9" fill="{MUTED}" font-family="-apple-system,sans-serif">Easy to copy · High churn</text>

  <rect x="22" y="146" width="158" height="60" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.1"/>
  <text x="101" y="169" text-anchor="middle" font-size="10.5" font-weight="700" fill="{ROAST_DARK}" font-family="-apple-system,sans-serif">Unchecked Base Models</text>
  <text x="101" y="186" text-anchor="middle" font-size="9" fill="{MUTED}" font-family="-apple-system,sans-serif">Fast price drops every year</text>

  <rect x="22" y="220" width="158" height="58" rx="8" fill="{LATTE}" stroke="{BORDER}" stroke-width="1.1"/>
  <text x="101" y="243" text-anchor="middle" font-size="10.5" font-weight="700" fill="{ROAST_DARK}" font-family="-apple-system,sans-serif">Plain Chip Rental</text>
  <text x="101" y="260" text-anchor="middle" font-size="9" fill="{MUTED}" font-family="-apple-system,sans-serif">Heavy hardware spend</text>

  <!-- Flow Arrows -->
  <path d="M184 102 C218 102 218 102 252 102" fill="none" stroke="{RUST}" stroke-width="2.4"/>
  <path d="M184 176 C218 176 218 173 252 173" fill="none" stroke="{ESPRESSO}" stroke-width="2.2"/>
  <path d="M184 249 C218 249 218 242 252 242" fill="none" stroke="{ROAST}" stroke-width="2.2"/>

  <!-- Right Column: Compounding Layers -->
  <rect x="256" y="70" width="302" height="60" rx="8" fill="{PAPER}" stroke="{RUST}" stroke-width="1.8"/>
  <text x="270" y="92" font-size="11" font-weight="700" fill="{RUST}" font-family="-apple-system,sans-serif">1. Exact Pass-Fail Checks &amp; Tool Permission Locks</text>
  <text x="270" y="110" font-size="9.3" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Stops silent mistakes &amp; breaches · Hard to rip out</text>

  <rect x="256" y="142" width="302" height="60" rx="8" fill="{PAPER}" stroke="{ESPRESSO}" stroke-width="1.5"/>
  <text x="270" y="164" font-size="11" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">2. Memory-First Routing &amp; 800-Volt Power Control</text>
  <text x="270" y="182" font-size="9.3" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Cuts chip and power bills 3x–4x in the first quarter</text>

  <rect x="256" y="214" width="302" height="64" rx="8" fill="{PAPER}" stroke="{ROAST_DARK}" stroke-width="1.5"/>
  <text x="270" y="236" font-size="11" font-weight="700" fill="{ROAST_DARK}" font-family="-apple-system,sans-serif">3. Physical Safety Shields, Touch Skin &amp; Automated Labs</text>
  <text x="270" y="254" font-size="9.3" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Real-world sensor data + strong patent protection</text>

  <line x1="16" y1="{h - 26}" x2="{w - 16}" y2="{h - 26}" stroke="{BORDER}" stroke-width="0.9"/>
  <text x="18" y="{h - 10}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Direct rule: build on the right side where every solved real-world limit deepens customer lock-in.</text>
</svg>"""


def svg_wall_breakdown_bars(areas: list[dict[str, Any]]) -> str:
    """Horizontal bar graph showing how all 11 areas map onto the 6 Hard Real-World Limits."""
    counts = Counter(a["wall_plain"] for a in areas)
    ordered = counts.most_common()
    w = 580
    h = 92 + len(ordered) * 30
    max_c = max(c for _, c in ordered) if ordered else 1
    rows = []
    for i, (label, cnt) in enumerate(ordered):
        y = 64 + i * 30
        bw = round((cnt / max_c) * 280, 1)
        fill = RUST if i == 0 else (ESPRESSO if i < 3 else ROAST)
        rows.append(
            f'<text x="20" y="{y + 13}" font-size="10.2" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">{html.escape(label)}</text>'
            f'<rect x="210" y="{y + 1}" width="290" height="16" rx="4" fill="{LATTE}"/>'
            f'<rect x="210" y="{y + 1}" width="{bw}" height="16" rx="4" fill="{fill}"/>'
            f'<text x="{210 + bw + 8:.1f}" y="{y + 13}" font-size="10" font-weight="700" fill="{fill}" font-family="ui-monospace,monospace">{cnt} areas</text>'
        )
    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="11 Areas Mapped to 6 Real-World Limits" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,{PAPER} 0%,{CREAM} 60%,{LATTE} 100%);border:1px solid {BORDER};">
  <rect x="16" y="10" width="176" height="20" rx="10" fill="{LATTE}" stroke="{ESPRESSO}" stroke-opacity="0.45" stroke-width="0.9"/>
  <text x="104" y="23.2" text-anchor="middle" font-size="8.5" font-weight="700" letter-spacing="0.05em" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">SIX HARD LIMITS COUNT</text>
  <text x="18" y="47" font-size="13" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Which Real-World Limits Block These 11 Frontier Areas</text>
  {"".join(rows)}
</svg>"""
