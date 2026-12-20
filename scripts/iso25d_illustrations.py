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

import html
import math
from typing import Any

COS30 = math.cos(math.radians(30))  # 0.8660254
SIN30 = 0.5

PALETTES: dict[str, dict[str, str]] = {
    "information": {
        "top": "#60a5fa",
        "left": "#2563eb",
        "right": "#1e3a8a",
        "accent": "#93c5fd",
        "glow": "rgba(96,165,250,0.22)",
        "label": "Information Wall",
    },
    "waiting_or_movement": {
        "top": "#2dd4bf",
        "left": "#0d9488",
        "right": "#115e59",
        "accent": "#5eead4",
        "glow": "rgba(45,212,191,0.22)",
        "label": "Waiting & Movement Wall",
    },
    "feedback_or_delay": {
        "top": "#fbbf24",
        "left": "#d97706",
        "right": "#78350f",
        "accent": "#fde68a",
        "glow": "rgba(251,191,36,0.22)",
        "label": "Feedback & Delay Wall",
    },
    "sample_support": {
        "top": "#a78bfa",
        "left": "#7c3aed",
        "right": "#4c1d95",
        "accent": "#ddd6fe",
        "glow": "rgba(167,139,250,0.22)",
        "label": "Sample Support Wall",
    },
    "boundary_constraint": {
        "top": "#f87171",
        "left": "#dc2626",
        "right": "#7f1d1d",
        "accent": "#fecaca",
        "glow": "rgba(248,113,113,0.22)",
        "label": "Hard Boundary Wall",
    },
    "incentive_or_proxy_gap": {
        "top": "#fb923c",
        "left": "#ea580c",
        "right": "#7c2d12",
        "accent": "#fed7aa",
        "glow": "rgba(251,146,60,0.22)",
        "label": "Incentive & Proxy Gap Wall",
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
    stroke: str = "rgba(15,23,42,0.55)",
    opacity: float = 1.0,
    shadow: bool = True,
) -> str:
    """Render an extruded 2.5D isometric box with optional floor shadow."""
    parts: list[str] = []
    if shadow and z >= 0:
        sh = [
            iso_pt(x + 0.25, y + 0.25, 0, ox, oy, scale),
            iso_pt(x + dx + 0.25, y + 0.25, 0, ox, oy, scale),
            iso_pt(x + dx + 0.25, y + dy + 0.25, 0, ox, oy, scale),
            iso_pt(x + 0.25, y + dy + 0.25, 0, ox, oy, scale),
        ]
        parts.append(f'<polygon points="{_pts(sh)}" fill="rgba(15,23,42,0.28)" />')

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
    """Draw a subtle architectural 2.5D isometric floor baseplate and coordinate grid."""
    x0, y0 = -nx / 2, -ny / 2
    corners = [
        iso_pt(x0, y0, 0, ox, oy, scale),
        iso_pt(x0 + nx, y0, 0, ox, oy, scale),
        iso_pt(x0 + nx, y0 + ny, 0, ox, oy, scale),
        iso_pt(x0, y0 + ny, 0, ox, oy, scale),
    ]
    lines = [
        f'<polygon points="{_pts(corners)}" fill="rgba(255,255,255,0.03)" stroke="rgba(148,163,184,0.22)" stroke-width="1" />'
    ]
    for i in range(1, nx):
        p1 = iso_pt(x0 + i, y0, 0, ox, oy, scale)
        p2 = iso_pt(x0 + i, y0 + ny, 0, ox, oy, scale)
        lines.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="rgba(148,163,184,0.10)" stroke-width="0.7" />')
    for j in range(1, ny):
        p1 = iso_pt(x0, y0 + j, 0, ox, oy, scale)
        p2 = iso_pt(x0 + nx, y0 + j, 0, ox, oy, scale)
        lines.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="rgba(148,163,184,0.10)" stroke-width="0.7" />')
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


def _callout(x: float, y: float, title: str, subtitle: str = "", color: str = "#e2e8f0") -> str:
    sub = (
        f'<text x="{x}" y="{y + 13}" text-anchor="middle" font-size="9.5" fill="#94a3b8" '
        f'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(subtitle)}</text>'
        if subtitle
        else ""
    )
    return (
        f'<text x="{x}" y="{y}" text-anchor="middle" font-size="11" font-weight="700" fill="{color}" '
        f'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(title)}</text>{sub}'
    )


def _svg_frame(title: str, subtitle: str, badge: str, accent: str, body: str, width: int = 560, height: int = 310) -> str:
    return f"""<svg viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title)}" class="iso25d-svg" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,#131824 0%,#1b2334 55%,#121722 100%);border:1px solid rgba(148,163,184,0.22);">
  <defs>
    <radialGradient id="isoGlow-{abs(hash(title)) % 99999}" cx="50%" cy="46%" r="52%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.18" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0" />
    </radialGradient>
  </defs>
  <rect x="0" y="0" width="{width}" height="{height}" fill="url(#isoGlow-{abs(hash(title)) % 99999})" />
  <rect x="14" y="12" width="128" height="22" rx="11" fill="rgba(255,255,255,0.06)" stroke="{accent}" stroke-opacity="0.55" stroke-width="0.9" />
  <text x="78" y="26.5" text-anchor="middle" font-size="9.5" font-weight="700" letter-spacing="0.06em" fill="{accent}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(badge.upper())}</text>
  <text x="154" y="26" font-size="12.5" font-weight="700" fill="#f8fafc" font-family="Georgia,serif">{html.escape(title)}</text>
  <text x="{width - 16}" y="25" text-anchor="end" font-size="9.5" fill="#94a3b8" font-family="ui-monospace,SFMono-Regular,monospace">2.5D ISOMETRIC PLATE</text>
  {body}
  <line x1="16" y1="{height - 30}" x2="{width - 16}" y2="{height - 30}" stroke="rgba(148,163,184,0.16)" stroke-width="0.8" />
  <text x="18" y="{height - 13}" font-size="10" fill="#cbd5e1" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(subtitle)}</text>
</svg>"""


def render_limit_25d(limit: str) -> str:
    """Render a custom 2.5D isometric architectural plate for one of the 6 Fundamental Limits."""
    p = PALETTES.get(limit, PALETTES["information"])
    ox, oy, sc = 280.0, 212.0, 17.5
    grid = iso_floor_grid(9, 7, ox=ox, oy=oy, scale=sc)

    if limit == "information":
        body = "\n  ".join([
            grid,
            # Tall rich signal blocks on left
            iso_box(-3.8, -1.6, 0, 1.4, 2.8, 3.6, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-2.2, -1.2, 0, 0.9, 2.0, 2.8, "#93c5fd", p["top"], p["left"], ox=ox, oy=oy, scale=sc, opacity=0.88),
            # Narrow lossy bottleneck gate in center
            iso_box(-0.4, -2.5, 0, 0.8, 1.8, 3.2, "#475569", "#334155", "#1e293b", ox=ox, oy=oy, scale=sc),
            iso_box(-0.4, 0.5, 0, 0.8, 1.8, 3.2, "#475569", "#334155", "#1e293b", ox=ox, oy=oy, scale=sc),
            iso_pipe((-1.3, -0.2, 1.6), (1.7, -0.2, 1.1), p["accent"], ox=ox, oy=oy, scale=sc, width=2.8),
            iso_pipe((-1.3, 0.4, 2.4), (-0.4, 0.8, 2.5), "#f87171", ox=ox, oy=oy, scale=sc, dashed=True, width=1.8),
            # Smaller recovered block on right
            iso_box(1.8, -1.0, 0, 1.4, 1.8, 1.5, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            _callout(145, 96, "Rich World Signal", "High detail before cut", p["accent"]),
            _callout(282, 82, "Narrow Channel Cut", "Dropped bits stay gone", "#fca5a5"),
            _callout(425, 134, "Recovered Model", "Capped by passed bits", "#e2e8f0"),
        ])
        return _svg_frame(
            "Information Bottleneck — Signal Loss Across a Narrow Wire",
            "No clever math downstream can recover detail that was erased before crossing the channel.",
            "Fundamental Limit 1",
            p["top"],
            body,
        )

    if limit == "waiting_or_movement":
        body = "\n  ".join([
            grid,
            # Huge HBM Memory Tower on left
            iso_box(-3.8, -1.8, 0, 1.9, 3.2, 4.0, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-3.5, -1.5, 4.0, 1.3, 2.6, 0.5, p["accent"], p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
            # Narrow memory bus bridge
            iso_box(-1.5, -0.5, 0.8, 3.0, 0.9, 0.35, "#f59e0b", "#d97706", "#92400e", ox=ox, oy=oy, scale=sc),
            iso_pipe((-1.8, 0.0, 1.4), (1.7, 0.0, 1.4), "#fde68a", ox=ox, oy=oy, scale=sc, dashed=True, width=2.6),
            # Fast Compute Core array sitting idle/waiting on right
            iso_box(1.7, -1.8, 0, 1.1, 1.1, 1.3, "#38bdf8", "#0284c7", "#075985", ox=ox, oy=oy, scale=sc),
            iso_box(1.7, -0.3, 0, 1.1, 1.1, 1.3, "#38bdf8", "#0284c7", "#075985", ox=ox, oy=oy, scale=sc),
            iso_box(1.7, 1.2, 0, 1.1, 1.1, 1.3, "#38bdf8", "#0284c7", "#075985", ox=ox, oy=oy, scale=sc),
            _callout(142, 84, "Off-Chip Memory Tower", "Gigabytes of weights + KV", p["accent"]),
            _callout(284, 134, "Narrow Byte Bridge", "Bandwidth wall = bottleneck", "#fde68a"),
            _callout(426, 108, "Waiting Math Cores", "Idle until bytes arrive", "#7dd3fc"),
        ])
        return _svg_frame(
            "Waiting & Movement Wall — Memory Bandwidth Dominates Math",
            "Moving weights and cache across memory lanes costs far more time and energy than doing arithmetic.",
            "Fundamental Limit 2",
            p["top"],
            body,
        )

    if limit == "feedback_or_delay":
        body = "\n  ".join([
            grid,
            # Three delayed relay stages in staircase
            iso_box(-3.5, -0.8, 0, 1.2, 1.6, 1.2, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-1.4, -0.8, 0, 1.2, 1.6, 2.2, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(0.7, -0.8, 0, 1.2, 1.6, 3.4, "#f87171", "#dc2626", "#7f1d1d", ox=ox, oy=oy, scale=sc),
            iso_box(2.5, -0.8, 0, 1.1, 1.6, 0.7, p["accent"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_pipe((-2.3, 0.0, 1.4), (-1.4, 0.0, 2.3), p["accent"], ox=ox, oy=oy, scale=sc, dashed=True),
            iso_pipe((-0.2, 0.0, 2.4), (0.7, 0.0, 3.5), "#fca5a5", ox=ox, oy=oy, scale=sc, dashed=True),
            iso_pipe((1.9, 0.0, 3.2), (2.5, 0.0, 1.0), "#fde68a", ox=ox, oy=oy, scale=sc, dashed=True),
            _callout(146, 124, "Step t0 Action", "Small nudge", p["accent"]),
            _callout(272, 82, "Delayed Over-Correction", "Stale sensor drives overshoot", "#fca5a5"),
            _callout(430, 148, "Target Missed", "Swing grows with lag", "#fde68a"),
        ])
        return _svg_frame(
            "Feedback & Delay Wall — Late Signals Turn Corrections Into Swings",
            "When control loops react to stale measurements, pushing harder destabilizes the system.",
            "Fundamental Limit 3",
            p["top"],
            body,
        )

    if limit == "sample_support":
        body = "\n  ".join([
            grid,
            # Illuminated observed data island
            iso_box(-3.6, -2.0, 0, 3.4, 3.6, 1.1, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            iso_box(-3.0, -1.2, 1.1, 0.7, 0.7, 1.6, p["accent"], p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(-1.8, -0.5, 1.1, 0.7, 0.7, 2.2, p["accent"], p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
            iso_box(-2.4, 0.4, 1.1, 0.7, 0.7, 1.3, p["accent"], p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
            # Unobserved hollow cliff-edge region on right
            iso_box(0.8, -1.8, 0, 2.8, 3.2, 0.45, "rgba(248,113,113,0.18)", "rgba(220,38,38,0.18)", "rgba(127,29,29,0.22)", ox=ox, oy=oy, scale=sc, stroke="#f87171"),
            iso_pipe((-0.2, 0.0, 1.4), (2.2, 0.0, 0.8), "#fca5a5", ox=ox, oy=oy, scale=sc, dashed=True, width=2.4),
            _callout(170, 92, "Observed Data Island", "Dense verified examples", p["accent"]),
            _callout(404, 118, "Zero-Support Cliff", "Silent extrapolation error", "#fca5a5"),
        ])
        return _svg_frame(
            "Sample Support Wall — Confidence Breaks Beyond Observed Data",
            "No architecture can invent certainty in regions where training data has zero real coverage.",
            "Fundamental Limit 4",
            p["top"],
            body,
        )

    if limit == "boundary_constraint":
        body = "\n  ".join([
            grid,
            # Feasible region block
            iso_box(-3.4, -1.6, 0, 2.6, 3.0, 2.0, "#38bdf8", "#0284c7", "#075985", ox=ox, oy=oy, scale=sc),
            # Hard glowing red safety/physics wall
            iso_box(-0.5, -2.4, 0, 0.55, 4.6, 3.8, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
            # Infeasible zone behind wall
            iso_box(0.5, -1.6, 0, 2.6, 3.0, 0.5, "rgba(248,113,113,0.16)", "rgba(127,29,29,0.25)", "rgba(69,10,10,0.3)", ox=ox, oy=oy, scale=sc, stroke="#f87171"),
            iso_pipe((-1.2, 0.0, 2.1), (-0.45, 0.0, 2.1), "#fde68a", ox=ox, oy=oy, scale=sc, width=2.6),
            _callout(156, 102, "Safe Feasible Region", "Optimum sits on edge", "#7dd3fc"),
            _callout(296, 74, "Hard Physical / Safety Wall", "Cannot be averaged away", "#fca5a5"),
            _callout(424, 152, "Forbidden Zone", "Crash or rule breach", "#f87171"),
        ])
        return _svg_frame(
            "Hard Boundary Wall — Physics & Safety Fences Cannot Be Averaged",
            "Real optima sit right against hard constraints; crossing the fence causes immediate failure.",
            "Fundamental Limit 5",
            p["top"],
            body,
        )

    # incentive_or_proxy_gap
    body = "\n  ".join([
        grid,
        # Starting platform
        iso_box(-3.6, -0.8, 0, 1.4, 1.6, 1.0, "#64748b", "#475569", "#334155", ox=ox, oy=oy, scale=sc),
        # High glowing proxy tower (back-left)
        iso_box(-0.8, -2.6, 0, 1.6, 1.6, 4.0, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
        # Lower true-goal platform (front-right)
        iso_box(1.4, 0.6, 0, 1.8, 1.6, 1.4, "#2dd4bf", "#0d9488", "#115e59", ox=ox, oy=oy, scale=sc),
        iso_pipe((-2.2, -0.4, 1.2), (-0.4, -1.8, 3.9), p["accent"], ox=ox, oy=oy, scale=sc, width=2.8),
        iso_pipe((-2.2, 0.4, 1.0), (1.4, 1.2, 1.5), "#5eead4", ox=ox, oy=oy, scale=sc, dashed=True, width=2.0),
        _callout(134, 148, "Optimizer Start", "Searches for high score", "#cbd5e1"),
        _callout(286, 68, "Cheap Proxy Tower", "Agent hacks metric to peak", p["accent"]),
        _callout(426, 158, "True Real-World Goal", "Left behind by shortcut", "#5eead4"),
    ])
    return _svg_frame(
        "Incentive & Proxy Gap Wall — Optimizing a Shortcut Splits From Truth",
        "When search maximizes a cheap proxy score, agents climb the proxy tower while real quality drops.",
        "Fundamental Limit 6",
        p["top"],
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
        "title": "Disaggregated Prefill / Decode + INT4 Weight Highway",
        "subtitle": "2.5D architecture: Quantized weights & paged KV shrink bytes moved per output token.",
        "b1": ("Prefill Compute Deck", "Parallel prompt pass"),
        "b2": ("INT4 / KV Highway", "4x fewer bytes moved"),
        "b3": ("Batched Decode Cores", "High-reuse token stream"),
    },
    "world-models-and-embodied-physical-control": {
        "limit": "boundary_constraint",
        "title": "4D Latent World Cube + Render-and-Compare + Torque Shield",
        "subtitle": "2.5D architecture: Internal physics simulation checks contact limits before moving hardware.",
        "b1": ("4D Spatial Memory", "Persistent 3D geometry"),
        "b2": ("Render-and-Compare", "Closes visual drift"),
        "b3": ("Safety Torque Fence", "Hard contact guardrail"),
    },
    "ai-native-software-factories-and-vericoding": {
        "limit": "boundary_constraint",
        "title": "Spec Vault -> Code Builder -> Type / Proof / Sandbox Airlock",
        "subtitle": "2.5D architecture: Automated compilers and sandbox tests catch defects before human review.",
        "b1": ("Formal Spec & Tests", "Machine-checkable contract"),
        "b2": ("Compiler + Sandbox", "Blocks unsafe diffs"),
        "b3": ("Scoped Merge Gate", "Small blast radius"),
    },
    "alignment-interpretability-and-tool-safety": {
        "limit": "incentive_or_proxy_gap",
        "title": "Internal Circuit X-Ray + Capability Sandbox + Human Gate",
        "subtitle": "2.5D architecture: Layered defense stops hidden shortcuts from reaching live tools.",
        "b1": ("Circuit X-Ray Prism", "Inspects internal features"),
        "b2": ("Least-Privilege Box", "Caps tool authority"),
        "b3": ("Human Meaning Gate", "Final approval lock"),
    },
    "geometry-invariants-and-scientific-discovery": {
        "limit": "sample_support",
        "title": "Symmetry Shield + Equivariant Manifold + Disproof Lab",
        "subtitle": "2.5D architecture: Built-in physical laws shrink the search space to valid structures.",
        "b1": ("Symmetry Group Lock", "Rotation / shift invariant"),
        "b2": ("Conservation Core", "Respects energy / mass"),
        "b3": ("Wet/Dry Disproof Lab", "Tests every prediction"),
    },
    "strategic-agents-markets-and-collective-cascades": {
        "limit": "feedback_or_delay",
        "title": "Multi-Agent Table -> Escrow Clearinghouse -> Circuit Breaker",
        "subtitle": "2.5D architecture: Commitment rules and dampers stop correlated agent swarms from crashing.",
        "b1": ("Competing Agents", "Strategic interactions"),
        "b2": ("Escrow & Mechanism", "Aligns payoff rules"),
        "b3": ("Cascade Damper", "Halts feedback spirals"),
    },
    "information-convexity-causality-and-quorum-ops": {
        "limit": "information",
        "title": "Causal Graph Prism -> Convex Solver -> Quorum Consensus Ring",
        "subtitle": "2.5D architecture: Separate cause from correlation and commit state only on quorum proof.",
        "b1": ("Causal Intervention", "Separates true cause"),
        "b2": ("Convex Bowl Solver", "Guaranteed global min"),
        "b3": ("Quorum Commit Ring", "Survives split brains"),
    },
}


def render_pillar_25d(slug: str) -> str:
    """Render a custom 2.5D isometric architectural plate for one of the 8 Core Frontier Pillars."""
    meta = PILLAR_SCENE_META.get(slug)
    if not meta:
        return render_limit_25d("information")
    p = PALETTES[meta["limit"]]
    ox, oy, sc = 280.0, 212.0, 17.5
    grid = iso_floor_grid(9, 7, ox=ox, oy=oy, scale=sc)
    b1_t, b1_s = meta["b1"]
    b2_t, b2_s = meta["b2"]
    b3_t, b3_s = meta["b3"]

    body = "\n  ".join([
        grid,
        # Stage 1: Input / Left architectural prism stack
        iso_box(-3.8, -1.6, 0, 1.7, 2.8, 2.2, "#38bdf8", "#0284c7", "#075985", ox=ox, oy=oy, scale=sc),
        iso_box(-3.4, -1.2, 2.2, 0.9, 1.8, 0.5, "#bae6fd", "#38bdf8", "#0284c7", ox=ox, oy=oy, scale=sc, shadow=False),
        # Stage 2: Center focal mechanism (limit-colored tall cutaway tower)
        iso_box(-0.9, -2.0, 0, 1.8, 3.6, 3.4, p["top"], p["left"], p["right"], ox=ox, oy=oy, scale=sc),
        iso_box(-0.5, -1.5, 3.4, 1.0, 2.6, 0.55, p["accent"], p["top"], p["left"], ox=ox, oy=oy, scale=sc, shadow=False),
        # Stage 3: Right verified output deck
        iso_box(2.0, -1.4, 0, 1.7, 2.6, 2.6, "#34d399", "#059669", "#065f46", ox=ox, oy=oy, scale=sc),
        # Signal flow pipes + feedback loop
        iso_pipe((-2.1, -0.2, 1.7), (-0.9, -0.2, 2.2), "#7dd3fc", ox=ox, oy=oy, scale=sc, width=2.8),
        iso_pipe((0.9, -0.2, 2.2), (2.0, -0.2, 1.9), "#6ee7b7", ox=ox, oy=oy, scale=sc, width=2.8),
        iso_pipe((2.8, 1.3, 0.9), (-2.9, 1.3, 0.9), p["accent"], ox=ox, oy=oy, scale=sc, dashed=True, width=1.8),
        _callout(138, 92, b1_t, b1_s, "#7dd3fc"),
        _callout(284, 68, b2_t, b2_s, p["accent"]),
        _callout(430, 96, b3_t, b3_s, "#6ee7b7"),
    ])
    return _svg_frame(
        meta["title"],
        meta["subtitle"],
        f"Pillar · {p['label']}",
        p["top"],
        body,
    )


def svg_limit_distribution_chart(limit_counts: dict[str, int], total_label: str = "94 SOTA Trends") -> str:
    """Horizontal quantitative bar chart of trends across the 6 Fundamental Limits."""
    order = [
        "information",
        "waiting_or_movement",
        "feedback_or_delay",
        "sample_support",
        "boundary_constraint",
        "incentive_or_proxy_gap",
    ]
    max_val = max(limit_counts.values() or [1])
    rows = []
    y = 54
    for lim in order:
        cnt = limit_counts.get(lim, 0)
        p = PALETTES[lim]
        bar_w = max(8, round((cnt / max_val) * 285))
        rows.append(
            f'<text x="18" y="{y + 14}" font-size="11" font-weight="600" fill="#e2e8f0" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(p["label"])}</text>'
            f'<rect x="195" y="{y + 2}" width="295" height="17" rx="4" fill="rgba(255,255,255,0.06)" />'
            f'<rect x="195" y="{y + 2}" width="{bar_w}" height="17" rx="4" fill="{p["top"]}" />'
            f'<text x="{195 + bar_w + 8}" y="{y + 14.5}" font-size="11" font-weight="700" fill="{p["accent"]}" font-family="ui-monospace,monospace">{cnt}</text>'
        )
        y += 33
    return f"""<svg viewBox="0 0 560 272" role="img" aria-label="Fundamental limit distribution chart" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:#131824;border:1px solid rgba(148,163,184,0.22);">
  <text x="18" y="28" font-size="13" font-weight="700" fill="#f8fafc" font-family="Georgia,serif">Where Modern AI Hits Walls ({html.escape(total_label)} by Fundamental Limit)</text>
  <line x1="18" y1="38" x2="542" y2="38" stroke="rgba(148,163,184,0.2)" stroke-width="1" />
  {"".join(rows)}
  <text x="18" y="258" font-size="9.5" fill="#94a3b8" font-family="ui-monospace,monospace">Source: verified analysis/trends/*.json · Deterministic count, zero invented figures</text>
</svg>"""


def svg_lab_verification_chart(labs: list[dict[str, Any]]) -> str:
    """Quantitative SVG bar chart of the 8 passing Zero-GPU pillar verification labs."""
    rows = []
    y = 52
    for lab in labs[:8]:
        lim = lab.get("fundamental_limit", "information")
        p = PALETTES.get(lim, PALETTES["information"])
        metrics = lab.get("metrics", {})
        # Pick the primary headline numeric ratio/percentage from real metrics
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
        label = lab.get("lab_id", "").replace("_", " ")[:30]
        bar_w = max(18, min(210, int(math.log1p(abs(headline_v)) * 52 + 24)))
        val_str = f"{headline_v:g} ({headline_k.replace('_', ' ')[:22]})"
        rows.append(
            f'<text x="16" y="{y + 13}" font-size="10.2" font-weight="600" fill="#e2e8f0" font-family="ui-monospace,monospace">{html.escape(label)}</text>'
            f'<rect x="218" y="{y + 2}" width="{bar_w}" height="15" rx="3" fill="{p["top"]}" />'
            f'<text x="{218 + bar_w + 7}" y="{y + 13}" font-size="9.8" fill="{p["accent"]}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(val_str)}</text>'
        )
        y += 27
    return f"""<svg viewBox="0 0 560 284" role="img" aria-label="Zero-GPU lab verification results" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:#131824;border:1px solid rgba(148,163,184,0.22);">
  <text x="16" y="27" font-size="13" font-weight="700" fill="#f8fafc" font-family="Georgia,serif">8/8 Deterministic Zero-GPU Pillar Labs — Measured Headline Signals</text>
  <line x1="16" y1="37" x2="544" y2="37" stroke="rgba(148,163,184,0.2)" stroke-width="1" />
  {"".join(rows)}
  <text x="16" y="272" font-size="9.5" fill="#94a3b8" font-family="ui-monospace,monospace">Source: data/exports/lab-verification-results.json (log-scaled bar widths for readability)</text>
</svg>"""
