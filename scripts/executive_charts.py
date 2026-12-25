#!/usr/bin/env python3
"""Handcrafted Coffee & Cream Executive Visual & Chart Engine.

Generates zero-dependency, publication-grade SVG data visualizations & custom vector icons:
  1. svg_whitespace_quadrant(areas)   — 2x2 Startup Crowding vs. White-Space Value Quadrant
  2. svg_patent_heatmap(areas)        — 11-Area Patent Density vs. Open IP White-Space Heatmap
  3. svg_adoption_scurve(areas)       — 2026-2031 Research-to-Commercial S-Curve
  4. svg_value_chain_flow()           — Value-Chain Margin Shift Diagram (Commodity -> Verified Layers)
  5. svg_domain_icon(area_id)         — 11 Handcrafted Minimalist Coffee & Cream Vector Icons

Palette: Coffee & Cream Editorial (#faf6f0, #efe7dc, #2c221e, #a64b2a, #1f5f5b, #2b4d6e, #8a5a00).
"""
from __future__ import annotations

import html
from typing import Any

ESPRESSO = "#2c221e"
MUTED = "#66584f"
CREAM = "#faf6f0"
SAND = "#efe7dc"
BORDER = "#d5c7b4"
TERRACOTTA = "#a64b2a"
TEAL = "#1f5f5b"
SLATE = "#2b4d6e"
OCHRE = "#8a5a00"
PLUM = "#5f416d"


def svg_domain_icon(area_id: str, size: int = 28) -> str:
    """Return a handcrafted minimalist Coffee & Cream vector icon for each of the 11 frontier areas."""
    paths: dict[str, tuple[str, str]] = {
        "verifiable-reasoning-and-data-flywheels": (
            TEAL,
            '<circle cx="14" cy="14" r="9.5" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            '<path d="M9.5 14.3 L12.7 17.5 L18.8 10.8" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>',
        ),
        "memory-bandwidth-serving-and-hardware-codesign": (
            SLATE,
            '<rect x="7" y="7" width="14" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            '<rect x="10.5" y="10.5" width="7" height="7" rx="1" fill="currentColor" opacity="0.25"/>'
            '<path d="M10 4v3M14 4v3M18 4v3M10 21v3M14 21v3M18 21v3M4 10h3M4 14h3M4 18h3M21 10h3M21 14h3M21 18h3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>',
        ),
        "world-models-and-embodied-physical-control": (
            TERRACOTTA,
            '<polygon points="14,4 23,9 23,19 14,24 5,19 5,9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>'
            '<path d="M14 4v10M14 14l9-5M14 14L5 9" stroke="currentColor" stroke-width="1.5"/>',
        ),
        "ai-native-software-factories-and-vericoding": (
            ESPRESSO,
            '<path d="M9.5 9.5L5 14l4.5 4.5M18.5 9.5L23 14l-4.5 4.5M15.5 7.5l-3 13" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>',
        ),
        "alignment-interpretability-and-tool-safety": (
            TERRACOTTA,
            '<path d="M14 4L22 7.5V14c0 4.6-3.2 8.2-8 10-4.8-1.8-8-5.4-8-10V7.5L14 4z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>'
            '<rect x="11" y="12.5" width="6" height="5" rx="1" fill="currentColor"/>'
            '<path d="M12.2 12.5v-1.6a1.8 1.8 0 0 1 3.6 0v1.6" fill="none" stroke="currentColor" stroke-width="1.5"/>',
        ),
        "geometry-invariants-and-scientific-discovery": (
            PLUM,
            '<circle cx="14" cy="14" r="3" fill="currentColor"/>'
            '<ellipse cx="14" cy="14" rx="10" ry="4.2" fill="none" stroke="currentColor" stroke-width="1.5" transform="rotate(30 14 14)"/>'
            '<ellipse cx="14" cy="14" rx="10" ry="4.2" fill="none" stroke="currentColor" stroke-width="1.5" transform="rotate(-30 14 14)"/>',
        ),
        "strategic-agents-markets-and-collective-cascades": (
            OCHRE,
            '<circle cx="7" cy="19" r="2.5" fill="currentColor"/><circle cx="21" cy="19" r="2.5" fill="currentColor"/><circle cx="14" cy="7" r="2.5" fill="currentColor"/>'
            '<path d="M8.8 17.2L12.6 9.2M19.2 17.2L15.4 9.2M9.5 19h9" stroke="currentColor" stroke-width="1.6"/>',
        ),
        "information-convexity-causality-and-quorum-ops": (
            SLATE,
            '<circle cx="8" cy="14" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            '<circle cx="20" cy="8.5" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            '<circle cx="20" cy="19.5" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            '<path d="M10.8 12.7L17.2 9.8M10.8 15.3L17.2 18.2" stroke="currentColor" stroke-width="1.6"/>',
        ),
        "energy-grid-and-power-control": (
            OCHRE,
            '<path d="M15.5 3.5L7.5 15h6l-1 9.5L20.5 13h-6l1-9.5z" fill="currentColor" fill-opacity="0.2" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
        ),
        "physical-sensing-and-new-senses": (
            TEAL,
            '<circle cx="14" cy="14" r="2.5" fill="currentColor"/>'
            '<path d="M9.5 9.5a6.4 6.4 0 0 0 0 9M18.5 9.5a6.4 6.4 0 0 1 0 9M6.2 6.2a11 11 0 0 0 0 15.6M21.8 6.2a11 11 0 0 1 0 15.6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        ),
        "nature-climate-and-earth-systems": (
            TEAL,
            '<circle cx="14" cy="14" r="9.5" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            '<path d="M4.8 14h18.4M14 4.5c2.8 2.6 4.2 5.8 4.2 9.5s-1.4 6.9-4.2 9.5M14 4.5c-2.8 2.6-4.2 5.8-4.2 9.5s1.4 6.9 4.2 9.5" fill="none" stroke="currentColor" stroke-width="1.3"/>',
        ),
    }
    color, inner = paths.get(area_id, (ESPRESSO, '<circle cx="14" cy="14" r="8" fill="none" stroke="currentColor" stroke-width="1.8"/>'))
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 28 28" aria-hidden="true" '
        f'style="color:{color};flex-shrink:0;vertical-align:middle;" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'
    )


def svg_whitespace_quadrant(areas: list[dict[str, Any]]) -> str:
    """Render a handcrafted 2x2 Startup Crowding vs. White-Space Value Quadrant."""
    w, h = 580, 350
    left, top, plot_w, plot_h = 64, 62, 488, 224

    def sx(crowding: float) -> float:
        # 20..100 -> left..left+plot_w
        return round(left + max(0.0, min(1.0, (crowding - 20.0) / 80.0)) * plot_w, 1)

    def sy(val: float) -> float:
        # 70..100 -> top+plot_h..top
        return round(top + plot_h - max(0.0, min(1.0, (val - 70.0) / 30.0)) * plot_h, 1)

    mid_x = sx(60)
    mid_y = sy(85)

    # Tuned label offsets to guarantee zero label overlap across all 11 points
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
        is_phys = a["category"] == "Physical Vertical"
        fill = TEAL if is_phys else (TERRACOTTA if a["crowding_score"] < 65 else SLATE)
        dx, dy, anchor = label_nudges.get(a["id"], (9, 3, "start"))
        dots.append(
            f'<circle cx="{cx}" cy="{cy}" r="6.5" fill="{fill}" stroke="#fffdf9" stroke-width="1.6" />'
            f'<text x="{cx + dx:.1f}" y="{cy + dy:.1f}" text-anchor="{anchor}" font-size="9.5" font-weight="700" fill="{ESPRESSO}" '
            f'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">{html.escape(a["short_name"])}</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="2x2 Startup Crowding vs White-Space Value Quadrant" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,#fffdf9 0%,#faf6f0 60%,#f2e8da 100%);border:1px solid {BORDER};">
  <rect x="16" y="12" width="196" height="20" rx="10" fill="{SAND}" stroke="{TEAL}" stroke-width="0.9" />
  <text x="114" y="25.2" text-anchor="middle" font-size="8.6" font-weight="700" letter-spacing="0.05em" fill="{TEAL}" font-family="-apple-system,sans-serif">STARTUP &amp; WHITE-SPACE MAP</text>
  <text x="{w - 16}" y="25" text-anchor="end" font-size="8.6" fill="{MUTED}" font-family="ui-monospace,monospace">11 FRONTIER AREAS</text>
  <text x="18" y="49" font-size="13.2" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Where Startups Are Crowded vs. Where High-Value White Spaces Sit</text>

  <!-- Quadrant Zones -->
  <rect x="{left}" y="{top}" width="{mid_x - left:.1f}" height="{mid_y - top:.1f}" fill="rgba(31,95,91,0.09)" />
  <rect x="{mid_x}" y="{top}" width="{left + plot_w - mid_x:.1f}" height="{mid_y - top:.1f}" fill="rgba(138,90,0,0.06)" />
  <rect x="{left}" y="{mid_y}" width="{mid_x - left:.1f}" height="{top + plot_h - mid_y:.1f}" fill="rgba(43,77,110,0.04)" />
  <rect x="{mid_x}" y="{mid_y}" width="{left + plot_w - mid_x:.1f}" height="{top + plot_h - mid_y:.1f}" fill="rgba(166,75,42,0.08)" />
  <rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" fill="none" stroke="{BORDER}" stroke-width="1.1" />
  <line x1="{mid_x}" y1="{top}" x2="{mid_x}" y2="{top + plot_h}" stroke="{BORDER}" stroke-dasharray="5 4" stroke-width="1" />
  <line x1="{left}" y1="{mid_y}" x2="{left + plot_w}" y2="{mid_y}" stroke="{BORDER}" stroke-dasharray="5 4" stroke-width="1" />

  <text x="{left + 8}" y="{top + 15}" font-size="8.8" font-weight="700" fill="{TEAL}" font-family="-apple-system,sans-serif">PRIME WHITE SPACE (Low Crowding · High Value)</text>
  <text x="{left + plot_w - 8}" y="{top + 15}" text-anchor="end" font-size="8.8" font-weight="700" fill="{OCHRE}" font-family="-apple-system,sans-serif">HIGH-VALUE BATTLEGROUND</text>
  <text x="{left + plot_w - 8}" y="{top + plot_h - 8}" text-anchor="end" font-size="8.8" font-weight="700" fill="{TERRACOTTA}" font-family="-apple-system,sans-serif">CROWDED RED OCEAN</text>

  {"".join(dots)}

  <text x="{left + plot_w / 2:.1f}" y="{top + plot_h + 22}" text-anchor="middle" font-size="10" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Startup &amp; Incumbent Crowding (Low → High) →</text>
  <text x="20" y="{top + plot_h / 2:.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif" transform="rotate(-90 20 {top + plot_h / 2:.1f})">White-Space Value →</text>

  <line x1="16" y1="{h - 28}" x2="{w - 16}" y2="{h - 28}" stroke="{BORDER}" stroke-width="0.9" />
  <circle cx="24" cy="{h - 14}" r="4.5" fill="{TEAL}" /><text x="34" y="{h - 10.5}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Physical Vertical (Energy, Sensing, Nature)</text>
  <circle cx="244" cy="{h - 14}" r="4.5" fill="{TERRACOTTA}" /><text x="254" y="{h - 10.5}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Under-Crowded AI Wedge</text>
  <circle cx="394" cy="{h - 14}" r="4.5" fill="{SLATE}" /><text x="404" y="{h - 10.5}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Crowded AI Battleground</text>
</svg>"""


def svg_patent_heatmap(areas: list[dict[str, Any]]) -> str:
    """Render an 11-row Patent Density vs. Open IP White-Space Heatmap."""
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
        bg = "#f7f1e7" if i % 2 == 0 else "#fffdf9"
        rows.append(
            f'<rect x="16" y="{y - 4}" width="{w - 32}" height="{row_h - 1}" rx="3" fill="{bg}" />'
            f'<text x="22" y="{y + 11}" font-size="9.8" font-weight="600" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">{html.escape(a["short_name"])}</text>'
            f'<rect x="182" y="{y + 1}" width="135" height="12" rx="3" fill="{SAND}" />'
            f'<rect x="182" y="{y + 1}" width="{pd_w}" height="12" rx="3" fill="{TERRACOTTA}" />'
            f'<text x="323" y="{y + 10.5}" font-size="9" font-weight="700" fill="{TERRACOTTA}" font-family="ui-monospace,monospace">{pd}</text>'
            f'<rect x="372" y="{y + 1}" width="135" height="12" rx="3" fill="{SAND}" />'
            f'<rect x="372" y="{y + 1}" width="{ip_w}" height="12" rx="3" fill="{TEAL}" />'
            f'<text x="513" y="{y + 10.5}" font-size="9" font-weight="700" fill="{TEAL}" font-family="ui-monospace,monospace">{ip}</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="Patent Density vs Open IP White-Space Heatmap" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,#fffdf9 0%,#faf6f0 60%,#f2e8da 100%);border:1px solid {BORDER};">
  <rect x="16" y="10" width="190" height="20" rx="10" fill="{SAND}" stroke="{TERRACOTTA}" stroke-width="0.9" />
  <text x="111" y="23.2" text-anchor="middle" font-size="8.6" font-weight="700" letter-spacing="0.05em" fill="{TERRACOTTA}" font-family="-apple-system,sans-serif">PATENT &amp; IP LANDSCAPE</text>
  <text x="{w - 16}" y="23" text-anchor="end" font-size="8.6" fill="{MUTED}" font-family="ui-monospace,monospace">USPTO · WIPO · PATSNAP 2026</text>
  <text x="18" y="46" font-size="13" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Incumbent Patent Density vs. Open Defensible IP White Space</text>

  <text x="22" y="63" font-size="8.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">FRONTIER AREA</text>
  <text x="182" y="63" font-size="8.5" font-weight="700" fill="{TERRACOTTA}" font-family="-apple-system,sans-serif">INCUMBENT PATENT LOCK (0–100)</text>
  <text x="372" y="63" font-size="8.5" font-weight="700" fill="{TEAL}" font-family="-apple-system,sans-serif">OPEN IP WHITE SPACE (0–100)</text>

  {"".join(rows)}

  <text x="18" y="{h - 8}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Takeaway: Hardware &amp; molecules are heavily patented; runtime verification, safety shields &amp; causal/escrow control planes are wide open.</text>
</svg>"""


def svg_adoption_scurve(areas: list[dict[str, Any]]) -> str:
    """Render a handcrafted 2026-2031 Research-to-Commercial S-Curve across all 11 areas."""
    w, h = 580, 330
    # S-curve path from (62, 260) -> (530, 82)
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
        col = TEAL if a["category"] == "Physical Vertical" else TERRACOTTA
        nodes.append(
            f'<circle cx="{x}" cy="{y}" r="5.5" fill="{col}" stroke="#fffdf9" stroke-width="1.5" />'
            f'<text x="{x + dx}" y="{y + dy}" text-anchor="{anc}" font-size="9" font-weight="700" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">{html.escape(a["short_name"])}</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="2026 to 2031 Research to Commercial S-Curve" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,#fffdf9 0%,#faf6f0 60%,#f2e8da 100%);border:1px solid {BORDER};">
  <rect x="16" y="12" width="186" height="20" rx="10" fill="{SAND}" stroke="{OCHRE}" stroke-width="0.9" />
  <text x="109" y="25.2" text-anchor="middle" font-size="8.6" font-weight="700" letter-spacing="0.05em" fill="{OCHRE}" font-family="-apple-system,sans-serif">2026–2031 ADOPTION S-CURVE</text>
  <text x="{w - 16}" y="25" text-anchor="end" font-size="8.6" fill="{MUTED}" font-family="ui-monospace,monospace">RESEARCH → ENTERPRISE</text>
  <text x="18" y="49" font-size="13.2" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Where Each Frontier Area Sits on the 2026–2031 Commercial Curve</text>

  <!-- Vertical stage bands -->
  <line x1="175" y1="66" x2="175" y2="278" stroke="{BORDER}" stroke-dasharray="4 4" />
  <line x1="310" y1="66" x2="310" y2="278" stroke="{BORDER}" stroke-dasharray="4 4" />
  <line x1="435" y1="66" x2="435" y2="278" stroke="{BORDER}" stroke-dasharray="4 4" />
  <text x="115" y="75" text-anchor="middle" font-size="8.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">LAB &amp; EARLY PILOTS (2029–31)</text>
  <text x="242" y="75" text-anchor="middle" font-size="8.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">INFLECTION (2028–29)</text>
  <text x="372" y="75" text-anchor="middle" font-size="8.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">URGENT SCALE (2027)</text>
  <text x="492" y="75" text-anchor="middle" font-size="8.5" font-weight="700" fill="{TEAL}" font-family="-apple-system,sans-serif">STANDARD (NOW)</text>

  <path d="{curve}" fill="none" stroke="{ESPRESSO}" stroke-width="3" stroke-linecap="round" opacity="0.25" />
  <path d="{curve}" fill="none" stroke="{OCHRE}" stroke-width="2.2" stroke-linecap="round" />

  {"".join(nodes)}

  <line x1="16" y1="{h - 28}" x2="{w - 16}" y2="{h - 28}" stroke="{BORDER}" stroke-width="0.9" />
  <text x="18" y="{h - 11}" font-size="9.4" fill="{MUTED}" font-family="-apple-system,sans-serif">Every area moves right only when its binding physical, memory, safety, or verification wall is solved.</text>
</svg>"""


def svg_value_chain_flow() -> str:
    """Render a handcrafted Value-Chain & Margin Shift Diagram (2024 vs 2026-2031)."""
    w, h = 580, 320
    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-label="AI Value Chain Margin Shift 2026 to 2031" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:10px;background:linear-gradient(155deg,#fffdf9 0%,#faf6f0 60%,#f2e8da 100%);border:1px solid {BORDER};">
  <rect x="16" y="12" width="190" height="20" rx="10" fill="{SAND}" stroke="{SLATE}" stroke-width="0.9" />
  <text x="111" y="25.2" text-anchor="middle" font-size="8.6" font-weight="700" letter-spacing="0.05em" fill="{SLATE}" font-family="-apple-system,sans-serif">VALUE-CHAIN MARGIN SHIFT</text>
  <text x="{w - 16}" y="25" text-anchor="end" font-size="8.6" fill="{MUTED}" font-family="ui-monospace,monospace">WHERE DURABLE VALUE ACCRUES</text>
  <text x="18" y="49" font-size="13.2" font-weight="700" fill="{ESPRESSO}" font-family="Georgia,serif">Margin Compresses at Base Models &amp; Compounds at Verified Operating Layers</text>

  <!-- Left Column: Commoditizing Layers -->
  <rect x="22" y="72" width="155" height="62" rx="8" fill="#efe7dc" stroke="{BORDER}" stroke-width="1.2" />
  <text x="99.5" y="95" text-anchor="middle" font-size="10.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">Generic Chat Wrappers</text>
  <text x="99.5" y="112" text-anchor="middle" font-size="9" fill="{TERRACOTTA}" font-family="-apple-system,sans-serif">High churn · Zero moat</text>

  <rect x="22" y="148" width="155" height="62" rx="8" fill="#efe7dc" stroke="{BORDER}" stroke-width="1.2" />
  <text x="99.5" y="171" text-anchor="middle" font-size="10.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">Unverified Base Models</text>
  <text x="99.5" y="188" text-anchor="middle" font-size="9" fill="{TERRACOTTA}" font-family="-apple-system,sans-serif">Price war · Fast decay</text>

  <rect x="22" y="224" width="155" height="54" rx="8" fill="#efe7dc" stroke="{BORDER}" stroke-width="1.2" />
  <text x="99.5" y="246" text-anchor="middle" font-size="10.5" font-weight="700" fill="{MUTED}" font-family="-apple-system,sans-serif">Raw GPU Rental</text>
  <text x="99.5" y="262" text-anchor="middle" font-size="9" fill="{OCHRE}" font-family="-apple-system,sans-serif">Capex heavy · Utility margin</text>

  <!-- Flow Arrows -->
  <path d="M182 103 C220 103 220 112 252 112" fill="none" stroke="{TERRACOTTA}" stroke-width="2.2" stroke-dasharray="4 3" />
  <path d="M182 179 C220 179 220 175 252 175" fill="none" stroke="{TEAL}" stroke-width="2.6" />
  <path d="M182 251 C220 251 220 238 252 238" fill="none" stroke="{OCHRE}" stroke-width="2.4" />

  <!-- Right Column: High-Moat Compounding Layers -->
  <rect x="256" y="70" width="302" height="58" rx="8" fill="#fffdf9" stroke="{TEAL}" stroke-width="1.8" />
  <text x="270" y="92" font-size="11" font-weight="700" fill="{TEAL}" font-family="-apple-system,sans-serif">1. Exact Verification &amp; Tool-Permission Airlocks</text>
  <text x="270" y="110" font-size="9.3" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Locks out silent errors &amp; agent breaches · High switching cost</text>

  <rect x="256" y="140" width="302" height="58" rx="8" fill="#fffdf9" stroke="{SLATE}" stroke-width="1.8" />
  <text x="270" y="162" font-size="11" font-weight="700" fill="{SLATE}" font-family="-apple-system,sans-serif">2. Memory-First Serving &amp; 800 VDC Power Orchestration</text>
  <text x="270" y="180" font-size="9.3" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Cuts serving &amp; energy bills 3x–4x · Direct ROI in Quarter 1</text>

  <rect x="256" y="210" width="302" height="68" rx="8" fill="#fffdf9" stroke="{TERRACOTTA}" stroke-width="1.8" />
  <text x="270" y="232" font-size="11" font-weight="700" fill="{TERRACOTTA}" font-family="-apple-system,sans-serif">3. Physical Safety Shields, Tactile Sensing &amp; Wet-Lab Loops</text>
  <text x="270" y="250" font-size="9.3" fill="{ESPRESSO}" font-family="-apple-system,sans-serif">Proprietary physical data + patentable IP · Insurable autonomy</text>
  <text x="270" y="266" font-size="8.8" fill="{MUTED}" font-family="-apple-system,sans-serif">Spans Robotics, Bio/Materials, Energy Grids &amp; Earth Systems</text>

  <line x1="16" y1="{h - 26}" x2="{w - 16}" y2="{h - 26}" stroke="{BORDER}" stroke-width="0.9" />
  <text x="18" y="{h - 10}" font-size="9.2" fill="{MUTED}" font-family="-apple-system,sans-serif">Strategic rule: build on the right side of the chart where every solved wall compounds into an enterprise moat.</text>
</svg>"""
