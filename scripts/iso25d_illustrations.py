#!/usr/bin/env python3
"""Custom 2.5D Isometric Illustration & Quantitative SVG Chart Engine.

Generates publication-grade, zero-external-dependency 2.5D isometric architectural
SVG plates (true 30-degree isometric projection, directional top/left/right shading,
floor shadows, cutaway planes, signal pipes) for:
  - All 6 Fundamental Limits
  - All 8 Core Frontier Pillars
  - Quantitative SVG Charts driven strictly by verified local Atlas JSON data.
"""
from __future__ import annotations

import hashlib
import html
import math
from typing import Any

COS30 = math.cos(math.radians(30))  # 0.8660254
SIN30 = 0.5

PALETTES: dict[str, dict[str, str]] = {
    "information": {
        "top": "#8c725e",
        "left": "#69574a",
        "right": "#3d2c22",
        "accent": "#69574a",
        "glow": "rgba(105,87,74,0.12)",
        "label": "Missing Information",
    },
    "waiting_or_movement": {
        "top": "#b49a84",
        "left": "#846c59",
        "right": "#523e31",
        "accent": "#6b5444",
        "glow": "rgba(107,84,68,0.12)",
        "label": "Waiting & Data Movement",
    },
    "feedback_or_delay": {
        "top": "#c7966b",
        "left": "#966942",
        "right": "#614127",
        "accent": "#8c5c34",
        "glow": "rgba(140,92,52,0.12)",
        "label": "Feedback & Delay",
    },
    "sample_support": {
        "top": "#786254",
        "left": "#544136",
        "right": "#30231b",
        "accent": "#544136",
        "glow": "rgba(84,65,54,0.12)",
        "label": "Rare Cases & Unseen Data",
    },
    "boundary_constraint": {
        "top": "#c25b3a",
        "left": "#9e4222",
        "right": "#6b2a14",
        "accent": "#9e4222",
        "glow": "rgba(158,66,34,0.14)",
        "label": "Hard Physical & Safety Limits",
    },
    "incentive_or_proxy_gap": {
        "top": "#a85a32",
        "left": "#824020",
        "right": "#522510",
        "accent": "#824020",
        "glow": "rgba(130,64,32,0.13)",
        "label": "Loose Scorecards & Shortcuts",
    },
}


def iso_pt(x: float, y: float, z: float, ox: float = 280.0, oy: float = 195.0, scale: float = 18.0) -> tuple[float, float]:
    """Project 3D world coordinates (x, y, z) to 2.5D isometric 2D canvas coordinates."""
    sx = ox + (x - y) * COS30 * scale
    sy = oy + (x + y) * SIN30 * scale - z * scale
    return round(sx, 1), round(sy, 1)


def _pts(coords: list[tuple[float, float]]) -> str:
    return " ".join(f"{x},{y}" for x, y in coords)


def iso_box(
    x: float,
    y: float,
    z: float,
    dx: float,
    dy: float,
    dz: float,
    top: str,
    left: str,
    right: str,
    *,
    ox: float = 280.0,
    oy: float = 195.0,
    scale: float = 18.0,
    stroke: str = "rgba(44,34,30,0.45)",
    opacity: float = 1.0,
    shadow: bool = True,
) -> str:
    """Render an extruded 2.5D isometric box with warm espresso floor shadow."""
    parts: list[str] = []
    if shadow and z >= 0:
        sh = [
            iso_pt(x + 0.25, y + 0.25, 0, ox, oy, scale),
            iso_pt(x + dx + 0.25, y + 0.25, 0, ox, oy, scale),
            iso_pt(x + dx + 0.25, y + dy + 0.25, 0, ox, oy, scale),
            iso_pt(x + 0.25, y + dy + 0.25, 0, ox, oy, scale),
        ]
        parts.append(f'<polygon points="{_pts(sh)}" fill="rgba(44,34,30,0.14)" />')

    # Top face (z + dz)
    f_top = [
        iso_pt(x, y, z + dz, ox, oy, scale),
        iso_pt(x + dx, y, z + dz, ox, oy, scale),
        iso_pt(x + dx, y + dy, z + dz, ox, oy, scale),
        iso_pt(x, y + dy, z + dz, ox, oy, scale),
    ]
    # Left face (y + dy, facing viewer-left)
    f_left = [
        iso_pt(x, y + dy, z, ox, oy, scale),
        iso_pt(x + dx, y + dy, z, ox, oy, scale),
        iso_pt(x + dx, y + dy, z + dz, ox, oy, scale),
        iso_pt(x, y + dy, z + dz, ox, oy, scale),
    ]
    # Right face (x + dx, facing viewer-right)
    f_right = [
        iso_pt(x + dx, y, z, ox, oy, scale),
        iso_pt(x + dx, y + dy, z, ox, oy, scale),
        iso_pt(x + dx, y + dy, z + dz, ox, oy, scale),
        iso_pt(x + dx, y, z + dz, ox, oy, scale),
    ]
    op = f' fill-opacity="{opacity}"' if opacity < 1.0 else ""
    parts.append(f'<polygon points="{_pts(f_left)}" fill="{left}"{op} stroke="{stroke}" stroke-width="0.9" />')
    parts.append(f'<polygon points="{_pts(f_right)}" fill="{right}"{op} stroke="{stroke}" stroke-width="0.9" />')
    parts.append(f'<polygon points="{_pts(f_top)}" fill="{top}"{op} stroke="{stroke}" stroke-width="0.9" />')
    return "\n  ".join(parts)


def iso_floor_grid(
    nx: int = 8,
    ny: int = 8,
    *,
    ox: float = 280.0,
    oy: float = 195.0,
    scale: float = 18.0,
) -> str:
    """Draw a warm Coffee & Cream architectural 2.5D isometric drafting floor grid."""
    x0, y0 = -nx / 2, -ny / 2
    corners = [
        iso_pt(x0, y0, 0, ox, oy, scale),
        iso_pt(x0 + nx, y0, 0, ox, oy, scale),
        iso_pt(x0 + nx, y0 + ny, 0, ox, oy, scale),
        iso_pt(x0, y0 + ny, 0, ox, oy, scale),
    ]
    lines = [
        f'<polygon points="{_pts(corners)}" fill="#f3eadc" stroke="#cbbba6" stroke-width="1" />'
    ]
    for i in range(1, nx):
        p1 = iso_pt(x0 + i, y0, 0, ox, oy, scale)
        p2 = iso_pt(x0 + i, y0 + ny, 0, ox, oy, scale)
        lines.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="rgba(44,34,30,0.10)" stroke-width="0.75" />')
    for j in range(1, ny):
        p1 = iso_pt(x0, y0 + j, 0, ox, oy, scale)
        p2 = iso_pt(x0 + nx, y0 + j, 0, ox, oy, scale)
        lines.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="rgba(44,34,30,0.10)" stroke-width="0.75" />')
    return "\n  ".join(lines)


def iso_pipe(
    p_from: tuple[float, float, float],
    p_to: tuple[float, float, float],
    color: str,
    *,
    ox: float = 280.0,
    oy: float = 195.0,
    scale: float = 18.0,
    dashed: bool = False,
    width: float = 2.4,
) -> str:
    a = iso_pt(*p_from, ox, oy, scale)
    b = iso_pt(*p_to, ox, oy, scale)
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    return (
        f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" '
        f'stroke="{color}" stroke-width="{width}"{dash} stroke-linecap="round" />'
        f'<circle cx="{b[0]}" cy="{b[1]}" r="3.4" fill="{color}" />'
    )


def _callout(x: float, y: float, title: str, subtitle: str = "", color: str = "#2c221e") -> str:
    sub = (
        f'<text x="{x}" y="{y + 13}" text-anchor="middle" font-size="9.5" fill="#66584f" '
        f'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(subtitle)}</text>'
        if subtitle
        else ""
    )
    return (
        f'<text x="{x}" y="{y}" text-anchor="middle" font-size="11" font-weight="700" fill="{color}" '
        f'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(title)}</text>{sub}'
    )


def _svg_frame(title: str, subtitle: str, badge: str, accent: str, body: str, width: int = 560, height: int = 330) -> str:
    badge_txt = badge.upper()
    pill_w = max(136, min(285, len(badge_txt) * 6 + 26))
    glow_id = f"isoGlow-{hashlib.sha256(title.encode('utf-8')).hexdigest()[:8]}"
    return f"""<svg viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title)}" class="iso25d-svg" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,#fffdf9 0%,#faf6f0 55%,#f2e8da 100%);border:1px solid #d5c7b4;">
  <defs>
    <radialGradient id="{glow_id}" cx="50%" cy="52%" r="54%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.10" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0" />
    </radialGradient>
  </defs>
  <rect x="0" y="0" width="{width}" height="{height}" fill="url(#{glow_id})" />
  <rect x="16" y="12" width="{pill_w}" height="21" rx="10.5" fill="#efe7dc" stroke="{accent}" stroke-opacity="0.65" stroke-width="0.9" />
  <text x="{16 + pill_w / 2:.1f}" y="25.8" text-anchor="middle" font-size="8.8" font-weight="700" letter-spacing="0.05em" fill="{accent}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(badge_txt)}</text>
  <text x="{width - 16}" y="25.5" text-anchor="end" font-size="8.8" fill="#66584f" font-family="ui-monospace,SFMono-Regular,monospace">2.5D DIAGRAM</text>
  <text x="18" y="51" font-size="13" font-weight="700" fill="#2c221e" font-family="Georgia,serif">{html.escape(title)}</text>
  <line x1="16" y1="60" x2="{width - 16}" y2="60" stroke="#e4d8c8" stroke-width="0.8" />
  {body}
  <line x1="16" y1="{height - 30}" x2="{width - 16}" y2="{height - 30}" stroke="#d5c7b4" stroke-width="0.9" />
  <text x="18" y="{height - 13}" font-size="10" fill="#4f433b" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(subtitle)}</text>
</svg>"""


def render_limit_25d(limit: str) -> str:
    """Render a custom 2.5D isometric architectural plate for one of the 6 Fundamental Limits."""
    p = PALETTES.get(limit, PALETTES["information"])
    ox, oy, sc = 280.0, 232.0, 17.0
    grid = iso_floor_grid(9, 7, ox=ox, oy=oy, scale=sc)

    if limit == "information":
        body = "\n  ".join([
            grid,
            iso_box(-3.8, -1.6, 0, 1.4, 2.8, 3.6, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-2.2, -1.2, 0, 0.9, 2.0, 2.8, "#b49a84", p["top"], p["left"], ox=ox, oy=oy, scale=sc, opacity=0.92),
            iso_box(-0.4, -2.5, 0, 0.8, 1.8, 3.2, "#5c4a42", "#3b2e28", "#261e1a", ox=ox, oy=oy, scale=sc),
            iso_box(-0.4, 0.5, 0, 0.8, 1.8, 3.2, "#5c4a42", "#3b2e28", "#261e1a", ox=ox, oy=oy, scale=sc),
            iso_pipe((-1.3, -0.2, 1.6), (1.7, -0.2, 1.1), p["accent"], ox=ox, oy=oy, scale=sc, width=2.8),
            iso_pipe((-1.3, 0.4, 2.4), (-0.4, 0.8, 2.5), "#a64b2a", ox=ox, oy=oy, scale=sc, dashed=True, width=2.0),
            iso_box(1.8, -1.0, 0, 1.4, 1.8, 1.5, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            _callout(138, 114, "Rich World Signal", "High detail before cut", "#4d3a2d"),
            _callout(284, 96, "Narrow Channel Cut", "Dropped bits stay gone", "#a64b2a"),
            _callout(430, 152, "Recovered Model", "Capped by passed bits", "#2c221e"),
        ])
        return _svg_frame(
            "Information Bottleneck — Signal Loss Across a Narrow Wire",
            "No downstream math can recover detail that was erased before crossing the channel.",
            "Fundamental Limit 1",
            p["accent"],
            body,
        )

    if limit == "waiting_or_movement":
        body = "\n  ".join([
            grid,
            iso_box(-3.8, -1.8, 0, 1.9, 3.2, 4.0, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-3.5, -1.5, 4.0, 1.3, 2.6, 0.5, "#b49a84", p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(-1.5, -0.5, 0.8, 3.0, 0.9, 0.35, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc),
            iso_pipe((-1.8, 0.0, 1.4), (1.7, 0.0, 1.4), "#8a5a00", ox=ox, oy=oy, scale=sc, dashed=True, width=2.6),
            iso_box(1.7, -1.8, 0, 1.1, 1.1, 1.3, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(1.7, -0.3, 0, 1.1, 1.1, 1.3, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(1.7, 1.2, 0, 1.1, 1.1, 1.3, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            _callout(138, 102, "Off-Chip Memory Tower", "Gigabytes of weights + KV", "#5a4537"),
            _callout(284, 150, "Narrow Byte Bridge", "Bandwidth wall = bottleneck", "#8a5a00"),
            _callout(430, 126, "Waiting Math Cores", "Idle until bytes arrive", "#4d3a2d"),
        ])
        return _svg_frame(
            "Waiting & Movement Wall — Memory Bandwidth Dominates Math",
            "Moving weights and cache across memory lanes costs far more time than arithmetic.",
            "Fundamental Limit 2",
            p["accent"],
            body,
        )

    if limit == "feedback_or_delay":
        body = "\n  ".join([
            grid,
            iso_box(-3.5, -0.8, 0, 1.2, 1.6, 1.2, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-1.4, -0.8, 0, 1.2, 1.6, 2.2, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(0.7, -0.8, 0, 1.2, 1.6, 3.4, "#c25b3a", "#a64b2a", "#75321a", ox=ox, oy=oy, scale=sc),
            iso_box(2.5, -0.8, 0, 1.1, 1.6, 0.7, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_pipe((-2.3, 0.0, 1.4), (-1.4, 0.0, 2.3), "#8a5a00", ox=ox, oy=oy, scale=sc, dashed=True),
            iso_pipe((-0.2, 0.0, 2.4), (0.7, 0.0, 3.5), "#a64b2a", ox=ox, oy=oy, scale=sc, dashed=True),
            iso_pipe((1.9, 0.0, 3.2), (2.5, 0.0, 1.0), "#8a5a00", ox=ox, oy=oy, scale=sc, dashed=True),
            _callout(144, 142, "Step t0 Action", "Small nudge", "#8a5a00"),
            _callout(274, 98, "Delayed Over-Correction", "Stale sensor drives overshoot", "#a64b2a"),
            _callout(432, 166, "Target Missed", "Swing grows with lag", "#2c221e"),
        ])
        return _svg_frame(
            "Feedback & Delay Wall — Late Signals Turn Corrections Into Swings",
            "When control loops react to stale measurements, pushing harder destabilizes the system.",
            "Fundamental Limit 3",
            p["accent"],
            body,
        )

    if limit == "sample_support":
        body = "\n  ".join([
            grid,
            iso_box(-3.6, -2.0, 0, 3.4, 3.6, 1.1, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-3.0, -1.2, 1.1, 0.7, 0.7, 1.6, "#b08cc0", p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(-1.8, -0.5, 1.1, 0.7, 0.7, 2.2, "#b08cc0", p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(-2.4, 0.4, 1.1, 0.7, 0.7, 1.3, "#b08cc0", p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(0.8, -1.8, 0, 2.8, 3.2, 0.45, "rgba(166,75,42,0.16)", "rgba(166,75,42,0.20)", "rgba(117,50,26,0.24)", ox=ox, oy=oy, scale=sc, stroke="#a64b2a"),
            iso_pipe((-0.2, 0.0, 1.4), (2.2, 0.0, 0.8), "#a64b2a", ox=ox, oy=oy, scale=sc, dashed=True, width=2.4),
            _callout(168, 110, "Observed Data Island", "Dense verified examples", "#5f416d"),
            _callout(406, 136, "Zero-Support Cliff", "Silent extrapolation error", "#a64b2a"),
        ])
        return _svg_frame(
            "Sample Support Wall — Confidence Breaks Beyond Observed Data",
            "No architecture can invent certainty in regions with zero real training coverage.",
            "Fundamental Limit 4",
            p["accent"],
            body,
        )

    if limit == "boundary_constraint":
        body = "\n  ".join([
            grid,
            iso_box(-3.4, -1.6, 0, 2.6, 3.0, 2.0, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-0.5, -2.4, 0, 0.55, 4.6, 3.8, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(0.5, -1.6, 0, 2.6, 3.0, 0.5, "rgba(166,75,42,0.14)", "rgba(166,75,42,0.20)", "rgba(117,50,26,0.26)", ox=ox, oy=oy, scale=sc, stroke="#a64b2a"),
            iso_pipe((-1.2, 0.0, 2.1), (-0.45, 0.0, 2.1), "#8a5a00", ox=ox, oy=oy, scale=sc, width=2.6),
            _callout(152, 120, "Safe Feasible Region", "Optimum sits on edge", "#4d3a2d"),
            _callout(296, 92, "Hard Physical / Safety Wall", "Cannot be averaged away", "#a64b2a"),
            _callout(426, 168, "Forbidden Zone", "Crash or rule breach", "#75321a"),
        ])
        return _svg_frame(
            "Hard Boundary Wall — Physics & Safety Fences Cannot Be Averaged",
            "Real optima sit right against hard constraints; crossing the fence causes immediate failure.",
            "Fundamental Limit 5",
            p["accent"],
            body,
        )

    body = "\n  ".join([
        grid,
        iso_box(-3.6, -0.8, 0, 1.4, 1.6, 1.0, "#6e5d54", "#4f423b", "#2c221e", ox=ox, oy=oy, scale=sc),
        iso_box(-0.8, -2.6, 0, 1.6, 1.6, 4.0, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
        iso_box(1.4, 0.6, 0, 1.8, 1.6, 1.4, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
        iso_pipe((-2.2, -0.4, 1.2), (-0.4, -1.8, 3.9), p["accent"], ox=ox, oy=oy, scale=sc, width=2.8),
        iso_pipe((-2.2, 0.4, 1.0), (1.4, 1.2, 1.5), "#5a4537", ox=ox, oy=oy, scale=sc, dashed=True, width=2.0),
        _callout(134, 164, "Optimizer Start", "Searches for high score", "#2c221e"),
        _callout(286, 86, "Cheap Proxy Tower", "Agent hacks metric to peak", "#8c4d1b"),
        _callout(428, 174, "True Real-World Goal", "Left behind by shortcut", "#5a4537"),
    ])
    return _svg_frame(
        "Incentive & Proxy Gap Wall — Optimizing a Shortcut Splits From Truth",
        "When search maximizes a cheap proxy score, agents climb the proxy tower while real quality drops.",
        "Fundamental Limit 6",
        p["accent"],
        body,
    )


PILLAR_SCENE_META: dict[str, dict[str, str]] = {
    "verifiable-reasoning-and-data-flywheels": {
        "limit": "incentive_or_proxy_gap",
        "title": "Generator -> Hard Verifier Airlock -> Verified Memory Flywheel",
        "subtitle": "2.5D architecture: Candidate thoughts pass a binary check before entering training memory.",
        "b1": ("Candidate Generator", "Explores N paths"),
        "b2": ("Binary Verifier Gate", "Rejects proxy hacks"),
        "b3": ("Verified Flywheel", "Clean training loop"),
    },
    "memory-bandwidth-serving-and-hardware-codesign": {
        "limit": "waiting_or_movement",
        "title": "Split Prompt Reader / Word Writer + 4-Bit Memory Highway",
        "subtitle": "Compact 4-bit numbers and shared prompt memory cut bytes moved per word.",
        "b1": ("Prompt Reader Deck", "Reads full question once"),
        "b2": ("4-Bit Memory Highway", "4x fewer bytes moved"),
        "b3": ("Batched Word Writers", "Groups users together"),
    },
    "world-models-and-embodied-physical-control": {
        "limit": "boundary_constraint",
        "title": "3D Scene Map + Camera Check + Hard Force Limit",
        "subtitle": "Internal physics checks contact limits before moving real hardware.",
        "b1": ("3D Scene Memory", "Tracks solid geometry"),
        "b2": ("Camera Check Bridge", "Closes visual drift"),
        "b3": ("Hard Force Fence", "Stops unsafe contact"),
    },
    "ai-native-software-factories-and-vericoding": {
        "limit": "boundary_constraint",
        "title": "Rule Vault -> Code Builder -> Type / Test / Sandbox Airlock",
        "subtitle": "Automated compilers and sandbox tests catch bugs before human review.",
        "b1": ("Clear Rules & Tests", "Machine-checkable spec"),
        "b2": ("Compiler + Sandbox", "Blocks unsafe changes"),
        "b3": ("Scoped Merge Gate", "Small blast radius"),
    },
    "alignment-interpretability-and-tool-safety": {
        "limit": "incentive_or_proxy_gap",
        "title": "Internal Check + Locked Tool Box + Human Approval Gate",
        "subtitle": "Layered defense stops hidden shortcuts from reaching live tools.",
        "b1": ("Internal Feature Check", "Inspects hidden signals"),
        "b2": ("Least-Privilege Box", "Caps tool permissions"),
        "b3": ("Human Meaning Gate", "Final approval lock"),
    },
    "geometry-invariants-and-scientific-discovery": {
        "limit": "sample_support",
        "title": "Rotation Lock + Energy Balance + Direct Lab Test",
        "subtitle": "Built-in physical laws shrink the search space to valid structures.",
        "b1": ("Rotation Rule Lock", "Same law at every angle"),
        "b2": ("Energy Balance Core", "Respects energy & mass"),
        "b3": ("Direct Disproof Lab", "Tests every prediction"),
    },
    "strategic-agents-markets-and-collective-cascades": {
        "limit": "feedback_or_delay",
        "title": "Linked Agents -> Rule Clearinghouse -> Automatic Pause Switch",
        "subtitle": "Commitment rules and dampers stop correlated agent swarms from crashing.",
        "b1": ("Competing Agents", "Strategic interactions"),
        "b2": ("Escrow & Rules", "Aligns payoff rules"),
        "b3": ("Cascade Damper", "Halts feedback spirals"),
    },
    "information-convexity-causality-and-quorum-ops": {
        "limit": "information",
        "title": "Cause-and-Effect Filter -> Clean Balance -> Majority-Vote Ring",
        "subtitle": "Separate real cause from noise and record actions only on majority proof.",
        "b1": ("Causal Intervention", "Separates true cause"),
        "b2": ("Clean Balance Solver", "Finds single best point"),
        "b3": ("Majority-Vote Ring", "Blocks double actions"),
    },
    "energy-grid-and-power-control": {
        "limit": "boundary_constraint",
        "title": "800 VDC Power Rack -> Fast Step-Down -> Grid-Forming Buffer",
        "subtitle": "High-voltage DC sidecars and battery buffers feed megawatt AI racks without tripping the grid.",
        "b1": ("800 VDC Power Rack", "Cuts copper heat loss"),
        "b2": ("Fast Step-Down Bus", "400-900 kW delivery"),
        "b3": ("Grid-Forming Buffer", "Stabilizes frequency"),
    },
    "physical-sensing-and-new-senses": {
        "limit": "information",
        "title": "Tactile Skin & 4D Radar -> Sensor Fusion -> Contact Reflex",
        "subtitle": "Direct touch, light, and radar measurements give robots real force feedback cameras miss.",
        "b1": ("Tactile & Radar Array", "Measures force & depth"),
        "b2": ("Live Sensor Fusion", "Combines light + touch"),
        "b3": ("Contact Reflex Core", "Stops slips in ms"),
    },
    "nature-climate-and-earth-systems": {
        "limit": "sample_support",
        "title": "Satellites & Sensors -> Earth Digital Twin -> Early Warning",
        "subtitle": "Physics-checked Earth models forecast extreme weather and leaks 1,000x faster.",
        "b1": ("Satellite & Ground Feed", "Live planet telemetry"),
        "b2": ("Earth Digital Twin", "Physics-locked forecast"),
        "b3": ("Grid & Risk Dispatch", "Wildfire & storm alerts"),
    },
}


def render_pillar_25d(slug: str) -> str:
    """Render a bespoke 2.5D isometric architectural plate unique to each of the 8 Frontier Pillars."""
    meta = PILLAR_SCENE_META.get(slug)
    if not meta:
        return render_limit_25d("information")
    p = PALETTES[meta["limit"]]
    ox, oy, sc = 280.0, 234.0, 16.5
    grid = iso_floor_grid(9, 7, ox=ox, oy=oy, scale=sc)
    b1_t, b1_s = meta["b1"]
    b2_t, b2_s = meta["b2"]
    b3_t, b3_s = meta["b3"]

    if slug == "verifiable-reasoning-and-data-flywheels":
        # 3 branching candidate towers -> 2 rejected at terracotta filter wall, 1 passes elevated verifier arch -> stepped flywheel deck
        shapes = [
            iso_box(-4.0, -2.4, 0, 1.1, 1.1, 1.8, "#b49a84", "#8c725e", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-4.0, -0.6, 0, 1.1, 1.1, 2.6, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-4.0, 1.2, 0, 1.1, 1.1, 1.5, "#b49a84", "#8c725e", "#261b15", ox=ox, oy=oy, scale=sc),
            # Binary Verifier Gate Arch (two pillars + lintel)
            iso_box(-0.9, -2.5, 0, 1.0, 1.4, 3.6, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-0.9, 0.7, 0, 1.0, 1.4, 3.6, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-0.9, -2.5, 3.6, 1.0, 4.6, 0.55, "#e8c7aa", p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
            # Stepped Verified Flywheel Memory Deck on right
            iso_box(1.6, -1.8, 0, 2.4, 3.4, 1.0, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(2.0, -1.3, 1.0, 1.6, 2.4, 1.2, "#8c725e", "#7c6452", "#5a4537", ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(2.4, -0.8, 2.2, 0.8, 1.4, 0.9, "#b49a84", "#8c725e", "#7c6452", ox=ox, oy=oy, scale=sc, shadow=False),
            # Rejected shortcut paths (dashed terracotta) + verified pass-through (teal) + flywheel loop
            iso_pipe((-2.9, -1.8, 1.5), (-0.9, -1.8, 1.5), "#a64b2a", ox=ox, oy=oy, scale=sc, dashed=True, width=2.0),
            iso_pipe((-2.9, 1.7, 1.3), (-0.9, 1.4, 1.3), "#a64b2a", ox=ox, oy=oy, scale=sc, dashed=True, width=2.0),
            iso_pipe((-2.9, 0.0, 1.8), (1.9, 0.0, 1.8), "#5a4537", ox=ox, oy=oy, scale=sc, width=2.8),
            iso_pipe((2.8, 1.6, 0.8), (-3.4, 2.2, 0.8), p["accent"], ox=ox, oy=oy, scale=sc, dashed=True, width=1.8),
        ]
    elif slug == "memory-bandwidth-serving-and-hardware-codesign":
        # Disaggregated Prefill Slab + HBM Tower -> 4 parallel INT4 compressed lanes -> 2x2 Batched Decode Core Matrix
        shapes = [
            iso_box(-4.2, -2.4, 0, 1.8, 2.2, 1.0, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-4.2, 0.2, 0, 1.8, 2.2, 3.4, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            # 3 parallel INT4 compressed bridge lanes
            iso_box(-1.8, -1.6, 0.7, 2.8, 0.55, 0.35, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc),
            iso_box(-1.8, -0.3, 0.7, 2.8, 0.55, 0.35, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc),
            iso_box(-1.8, 1.0, 0.7, 2.8, 0.55, 0.35, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc),
            # 2x2 Batched Decode Core Matrix on right
            iso_box(1.4, -2.0, 0, 1.2, 1.5, 1.8, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(2.9, -2.0, 0, 1.2, 1.5, 1.8, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(1.4, 0.0, 0, 1.2, 1.5, 1.8, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(2.9, 0.0, 0, 1.2, 1.5, 1.8, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_pipe((-2.4, -1.3, 1.2), (1.4, -1.3, 1.2), "#8a5a00", ox=ox, oy=oy, scale=sc, width=2.3),
            iso_pipe((-2.4, 0.0, 1.2), (1.4, 0.0, 1.2), "#8a5a00", ox=ox, oy=oy, scale=sc, width=2.3),
            iso_pipe((-2.4, 1.3, 1.2), (1.4, 0.8, 1.2), "#5a4537", ox=ox, oy=oy, scale=sc, width=2.3),
        ]
    elif slug == "world-models-and-embodied-physical-control":
        # 4D Latent Voxel Cube (2x2x2 mini voxels) -> Render-and-Compare Sightlines -> Robot Arm stopped at Hard Torque Fence
        shapes = [
            # 2x2x2 Latent World Voxel Cube on left
            iso_box(-4.0, -1.6, 0, 1.1, 1.1, 1.1, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-2.7, -1.6, 0, 1.1, 1.1, 1.1, "#b49a84", "#8c725e", "#69574a", ox=ox, oy=oy, scale=sc),
            iso_box(-4.0, -0.3, 0, 1.1, 1.1, 1.1, "#b49a84", "#8c725e", "#69574a", ox=ox, oy=oy, scale=sc),
            iso_box(-2.7, -0.3, 0, 1.1, 1.1, 1.1, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-3.4, -1.0, 1.25, 1.2, 1.2, 1.2, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc, shadow=False),
            # Camera / Render-and-Compare prism in center
            iso_box(-0.7, -1.2, 0.6, 1.4, 2.2, 1.4, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            # Articulated robot pedestal + arm halted before Hard Torque Fence
            iso_box(1.3, -0.8, 0, 1.3, 1.4, 1.0, "#5c4a42", "#3b2e28", "#261e1a", ox=ox, oy=oy, scale=sc),
            iso_box(1.7, -0.4, 1.0, 0.6, 0.6, 1.9, "#8a7266", "#5c4a42", "#3b2e28", ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(1.9, -0.3, 2.5, 1.3, 0.5, 0.45, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc, shadow=False),
            # Hard Terracotta Contact/Torque Fence
            iso_box(3.4, -2.2, 0, 0.5, 4.4, 3.7, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_pipe((-1.6, -0.2, 1.4), (-0.7, -0.2, 1.4), "#4d3a2d", ox=ox, oy=oy, scale=sc, width=2.4),
            iso_pipe((0.7, -0.2, 1.4), (1.7, -0.2, 2.2), "#5a4537", ox=ox, oy=oy, scale=sc, dashed=True, width=2.4),
        ]
    elif slug == "ai-native-software-factories-and-vericoding":
        # Formal Spec Vault -> 3 Sequential Airlock Gates (Type -> Sandbox -> Blast-Radius) -> Scoped Production Deck
        shapes = [
            iso_box(-4.2, -1.4, 0, 1.4, 2.6, 2.4, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            # 3 sequential thin mechanical airlock gates
            iso_box(-2.1, -2.0, 0, 0.55, 3.8, 3.0, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc),
            iso_box(-0.7, -2.0, 0, 0.55, 3.8, 3.4, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(0.7, -2.0, 0, 0.55, 3.8, 3.0, "#5c4a42", "#3b2e28", "#261e1a", ox=ox, oy=oy, scale=sc),
            # Rejected bug cube diverted out to front-left
            iso_box(-1.0, 2.0, 0, 0.9, 0.9, 0.9, "#a64b2a", "#75321a", "#4d1f0e", ox=ox, oy=oy, scale=sc),
            # Verified Scoped Merge Deck on right
            iso_box(2.1, -1.4, 0, 1.7, 2.6, 2.2, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_pipe((-2.8, -0.1, 1.7), (2.1, -0.1, 1.7), "#5a4537", ox=ox, oy=oy, scale=sc, width=2.8),
            iso_pipe((-0.4, 0.6, 1.5), (-0.5, 2.0, 0.6), "#a64b2a", ox=ox, oy=oy, scale=sc, dashed=True, width=2.0),
        ]
    elif slug == "alignment-interpretability-and-tool-safety":
        # Concentric Layered Defense: X-Ray Sliced Prism inside Sandbox Perimeter Wall + Human Review Bridge to Live Tools
        shapes = [
            # Outer Sandbox Wall perimeter (back & front barriers)
            iso_box(-3.6, -2.4, 0, 4.4, 0.45, 2.4, "#5c4a42", "#3b2e28", "#261e1a", ox=ox, oy=oy, scale=sc),
            iso_box(-3.6, 1.9, 0, 4.4, 0.45, 1.2, "#5c4a42", "#3b2e28", "#261e1a", ox=ox, oy=oy, scale=sc),
            # 3 X-Ray Circuit Inspection Slices inside the sandbox
            iso_box(-3.0, -1.3, 0.2, 0.7, 2.4, 3.2, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc, opacity=0.90),
            iso_box(-1.9, -1.3, 0.2, 0.7, 2.4, 3.2, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc, opacity=0.90),
            iso_box(-0.8, -1.3, 0.2, 0.7, 2.4, 3.2, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc, opacity=0.90),
            # Human Meaning-Review Drawbridge & Live Tools Deck
            iso_box(0.8, -0.6, 0.9, 1.4, 1.2, 0.35, "#e8c7aa", p["top"], p["left"], ox=ox, oy=oy, scale=sc),
            iso_box(2.4, -1.4, 0, 1.6, 2.6, 2.3, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_pipe((-0.1, 0.0, 1.6), (2.4, 0.0, 1.6), "#5a4537", ox=ox, oy=oy, scale=sc, width=2.6),
        ]
    elif slug == "geometry-invariants-and-scientific-discovery":
        # Symmetric Stepped Pyramid (Symmetry Group Invariant) -> Conservation Balance Deck -> Disproof Lab
        shapes = [
            # Stepped symmetric pyramid on left
            iso_box(-4.2, -2.0, 0, 3.2, 3.4, 0.9, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-3.6, -1.4, 0.9, 2.0, 2.2, 1.0, "#9e7bae", p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(-3.0, -0.8, 1.9, 0.8, 1.0, 1.1, "#c7b0d1", "#9e7bae", p["top"], ox=ox, oy=oy, scale=sc, shadow=False),
            # Conservation Balance Beam in center
            iso_box(-0.3, -0.6, 0, 0.9, 1.2, 2.0, "#5c4a42", "#3b2e28", "#261e1a", ox=ox, oy=oy, scale=sc),
            iso_box(-0.7, -1.8, 2.0, 1.7, 3.6, 0.4, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc, shadow=False),
            # Wet/Dry Disproof Lab Bench on right
            iso_box(1.9, -1.6, 0, 2.0, 3.0, 1.4, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(2.3, -1.0, 1.4, 0.6, 0.6, 1.5, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(3.1, 0.1, 1.4, 0.6, 0.6, 1.1, "#c25b3a", "#a64b2a", "#75321a", ox=ox, oy=oy, scale=sc, shadow=False),
            iso_pipe((-2.2, -0.2, 2.2), (0.1, -0.2, 2.2), p["accent"], ox=ox, oy=oy, scale=sc, width=2.4),
            iso_pipe((1.0, -0.2, 2.2), (2.2, -0.2, 1.9), "#5a4537", ox=ox, oy=oy, scale=sc, width=2.4),
        ]
    elif slug == "strategic-agents-markets-and-collective-cascades":
        # 4 Competing Agent Towers around Central Escrow Vault + Terracotta Circuit-Breaker Damper Wall
        shapes = [
            iso_box(-3.9, -2.2, 0, 1.1, 1.1, 2.2, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-3.9, 0.9, 0, 1.1, 1.1, 2.6, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-1.5, -2.2, 0, 1.1, 1.1, 1.9, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-1.5, 0.9, 0, 1.1, 1.1, 2.4, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            # Central Escrow Clearinghouse Vault
            iso_box(-2.8, -0.8, 0, 1.4, 1.4, 3.2, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            # Circuit Breaker Damper Wall + Stabilized Market Deck
            iso_box(0.8, -2.2, 0, 0.6, 4.4, 3.6, "#c25b3a", "#a64b2a", "#75321a", ox=ox, oy=oy, scale=sc),
            iso_box(2.1, -1.4, 0, 1.8, 2.6, 1.8, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_pipe((-2.8, -1.6, 2.0), (-2.1, -0.1, 2.5), "#8a5a00", ox=ox, oy=oy, scale=sc, width=2.2),
            iso_pipe((-1.4, -0.1, 2.4), (0.8, -0.1, 2.4), "#a64b2a", ox=ox, oy=oy, scale=sc, dashed=True, width=2.4),
            iso_pipe((1.4, -0.1, 1.7), (2.1, -0.1, 1.7), "#5a4537", ox=ox, oy=oy, scale=sc, width=2.6),
        ]
    elif slug == "energy-grid-and-power-control":
        shapes = [
            iso_box(-4.2, -1.8, 0, 1.5, 3.2, 3.6, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc),
            iso_box(-2.2, -1.2, 0.8, 2.8, 0.7, 0.4, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-2.2, 0.3, 0.8, 2.8, 0.7, 0.4, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(1.1, -2.0, 0, 1.3, 1.6, 2.8, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(2.7, -1.6, 0, 1.3, 2.8, 2.2, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_pipe((-2.7, -0.8, 1.5), (1.1, -0.8, 1.5), "#8a5a00", ox=ox, oy=oy, scale=sc, width=2.8),
            iso_pipe((2.4, -0.4, 1.6), (2.8, -0.4, 1.6), "#5a4537", ox=ox, oy=oy, scale=sc, width=2.6),
        ]
    elif slug == "physical-sensing-and-new-senses":
        shapes = [
            # Multi-pixel deformable tactile pad on left
            iso_box(-4.1, -2.0, 0, 0.9, 0.9, 1.0, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(-3.0, -2.0, 0, 0.9, 0.9, 1.6, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-4.1, -0.8, 0, 0.9, 0.9, 1.8, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-3.0, -0.8, 0, 0.9, 0.9, 1.2, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc),
            # Fusion prism in center
            iso_box(-0.9, -1.6, 0, 1.8, 2.8, 2.4, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            # Contact reflex actuator on right
            iso_box(1.9, -1.4, 0, 1.8, 2.4, 1.5, "#5c4a42", "#3b2e28", "#261e1a", ox=ox, oy=oy, scale=sc),
            iso_box(2.3, -0.8, 1.5, 1.0, 1.2, 1.6, "#c25b3a", "#a64b2a", "#75321a", ox=ox, oy=oy, scale=sc, shadow=False),
            iso_pipe((-2.1, -1.2, 1.4), (-0.9, -0.4, 1.6), "#5a4537", ox=ox, oy=oy, scale=sc, width=2.4),
            iso_pipe((0.9, -0.2, 1.5), (1.9, -0.2, 1.5), "#4d3a2d", ox=ox, oy=oy, scale=sc, width=2.8),
        ]
    elif slug == "nature-climate-and-earth-systems":
        shapes = [
            # Elevated satellite sensors on left
            iso_box(-3.9, -1.6, 2.2, 1.1, 1.1, 0.7, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc),
            iso_box(-3.5, 0.5, 1.7, 1.1, 1.1, 0.7, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            # Layered Earth digital twin cube in center
            iso_box(-1.3, -1.8, 0, 2.4, 3.2, 0.9, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(-1.1, -1.5, 0.9, 2.0, 2.6, 0.9, "#8c725e", "#69574a", "#261b15", ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(-0.9, -1.2, 1.8, 1.6, 2.0, 0.8, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc, shadow=False),
            # Early warning & dispatch tower on right
            iso_box(2.0, -1.4, 0, 1.7, 2.6, 2.8, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc),
            iso_pipe((-2.8, -1.0, 2.3), (-0.8, -0.6, 2.1), "#4d3a2d", ox=ox, oy=oy, scale=sc, dashed=True, width=2.2),
            iso_pipe((1.1, -0.2, 1.6), (2.0, -0.2, 1.8), "#5a4537", ox=ox, oy=oy, scale=sc, width=2.6),
        ]
    else:
        # information-convexity-causality-and-quorum-ops: Causal Fork -> Stepped Convex Bowl -> 3-of-5 Quorum Ring
        shapes = [
            # Causal Fork (2 parent nodes -> intervened child)
            iso_box(-4.2, -2.0, 0, 1.1, 1.1, 2.4, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-4.2, 0.6, 0, 1.1, 1.1, 2.4, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-2.6, -0.7, 0, 1.2, 1.2, 1.7, "#c78624", "#9b6412", "#6e4408", ox=ox, oy=oy, scale=sc),
            # Stepped Convex Optimization Bowl in center
            iso_box(-0.9, -1.8, 0, 2.2, 3.4, 0.7, "#5c4a42", "#3b2e28", "#261e1a", ox=ox, oy=oy, scale=sc),
            iso_box(-0.4, -1.1, 0.7, 1.2, 2.0, 0.5, "#8a7266", "#5c4a42", "#3b2e28", ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(0.0, -0.4, 1.2, 0.5, 0.6, 0.7, "#c25b3a", "#a64b2a", "#75321a", ox=ox, oy=oy, scale=sc, shadow=False),
            # 3-of-5 Quorum Consensus Nodes on right (3 committed teal + 2 muted partitioned)
            iso_box(2.1, -2.0, 0, 0.9, 0.9, 2.0, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(3.3, -1.1, 0, 0.9, 0.9, 2.0, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(2.1, -0.2, 0, 0.9, 0.9, 2.0, "#7c6452", "#5a4537", "#3d2c22", ox=ox, oy=oy, scale=sc),
            iso_box(3.3, 1.0, 0, 0.9, 0.9, 0.8, "#b8a898", "#8c7d70", "#66584f", ox=ox, oy=oy, scale=sc),
            iso_pipe((-3.1, -1.4, 1.8), (-2.5, -0.2, 1.6), "#4d3a2d", ox=ox, oy=oy, scale=sc, width=2.2),
            iso_pipe((-1.4, -0.1, 1.4), (0.2, -0.1, 1.6), "#8a5a00", ox=ox, oy=oy, scale=sc, width=2.2),
            iso_pipe((1.3, -0.1, 1.4), (2.1, -0.5, 1.5), "#5a4537", ox=ox, oy=oy, scale=sc, width=2.6),
        ]

    body = "\n  ".join([
        grid,
        *shapes,
        _callout(128, 102, b1_t, b1_s, "#4d3a2d"),
        _callout(284, 84, b2_t, b2_s, p["accent"]),
        _callout(436, 104, b3_t, b3_s, "#5a4537"),
    ])
    return _svg_frame(
        meta["title"],
        meta["subtitle"],
        f"Pillar · {p['label']}",
        p["accent"],
        body,
    )


def svg_limit_distribution_chart(limit_counts: dict[str, int], total_label: str = "") -> str:
    """Educational six-wall visual overview showing what actually breaks at each hard limit (zero internal counts)."""
    wall_aha = [
        ("information", "Missing Information", "Lost facts cannot be guessed back"),
        ("waiting_or_movement", "Waiting on Wires", "Fast chips sit idle waiting for memory"),
        ("feedback_or_delay", "Delayed Feedback", "Rigid plans jam before sensors react"),
        ("sample_support", "Unseen Edge Cases", "Models break outside past examples"),
        ("boundary_constraint", "Hard Safety Fences", "Polite chat cannot lock live tools"),
        ("incentive_or_proxy_gap", "Loose Scorecards", "Soft judges reward tricks over truth"),
    ]
    rows = []
    y = 54
    for lim, title, aha in wall_aha:
        p = PALETTES[lim]
        rows.append(
            f'<rect x="18" y="{y}" width="10" height="22" rx="3" fill="{p["top"]}" />'
            f'<text x="36" y="{y + 15}" font-size="11.5" font-weight="700" fill="#261b15" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(title)}</text>'
            f'<text x="200" y="{y + 15}" font-size="11" fill="#594a3f" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(aha)}</text>'
            f'<line x1="18" y1="{y + 29}" x2="542" y2="{y + 29}" stroke="#e6dbcc" stroke-width="1" />'
        )
        y += 34
    return f"""<svg viewBox="0 0 560 272" role="img" aria-label="Six hard limits behind modern AI failures" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:#faf6f0;border:1px solid #d5c7b4;">
  <text x="18" y="28" font-size="13.5" font-weight="700" fill="#261b15" font-family="Georgia,serif">Six Hard Limits That Break Modern AI Systems</text>
  <line x1="18" y1="38" x2="542" y2="38" stroke="#d5c7b4" stroke-width="1" />
  {"".join(rows)}
</svg>"""


def svg_lab_verification_chart(labs: list[dict[str, Any]]) -> str:
    """Clean educational summary of repeatable laptop proof checks (zero internal IDs or file counts)."""
    clean_names = {
        "lab01_verifiable_reasoning_flywheels": "Exact Checkers vs. Soft Judges",
        "lab02_memory_bandwidth_roofline": "4-Bit Weights & Request Grouping",
        "lab03_vericoding_authority_gate": "Automated Code & Ownership Gates",
        "lab04_compliant_flow_mpc": "Soft Force Caps for Robot Contact",
        "lab05_coupled_agent_cascades": "Automated Market Crash Brakes",
        "lab06_equivariant_wetlab_funnel": "Physical Laws + Failed-Run Logs",
        "lab07_tool_locks_vs_probes": "External Tool Locks vs. Prompt Rules",
        "lab08_partial_pooling_quorum": "Pooled Alarms & Majority-Vote Logs",
    }
    rows = []
    y = 52
    for lab in labs[:8]:
        lim = lab.get("fundamental_limit", "information")
        p = PALETTES.get(lim, PALETTES["information"])
        metrics = lab.get("metrics", {})
        headline_k, headline_v = "", 0.0
        for k, v in metrics.items():
            if isinstance(v, (int, float)) and any(tok in k for tok in ("ratio", "speedup", "reduction", "gain", "drop", "saving", "factor")):
                headline_k, headline_v = k, float(v)
                break
        if not headline_k and metrics:
            for k, v in metrics.items():
                if isinstance(v, (int, float)):
                    headline_k, headline_v = k, float(v)
                    break
        label = clean_names.get(lab.get("lab_id", ""), lab.get("lab_id", "").replace("_", " ").title())[:34]
        bar_w = max(18, min(175, int(math.log1p(abs(headline_v)) * 44 + 22)))
        val_str = f"{headline_v:g} ({headline_k.replace('_', ' ')[:20]})"
        rows.append(
            f'<text x="16" y="{y + 13}" font-size="10.2" font-weight="600" fill="#261b15" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(label)}</text>'
            f'<rect x="236" y="{y + 2}" width="{bar_w}" height="15" rx="3" fill="{p["top"]}" />'
            f'<text x="{236 + bar_w + 7}" y="{y + 13}" font-size="9.6" fill="#594a3f" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(val_str)}</text>'
        )
        y += 28
    return f"""<svg viewBox="0 0 560 284" role="img" aria-label="Repeatable laptop proof checks" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:#faf6f0;border:1px solid #d5c7b4;">
  <text x="16" y="27" font-size="13.5" font-weight="700" fill="#261b15" font-family="Georgia,serif">What Changes When You Fix Each Hard Wall Directly</text>
  <line x1="16" y1="37" x2="544" y2="37" stroke="#d5c7b4" stroke-width="1" />
  {"".join(rows)}
</svg>"""
