#!/usr/bin/env python3
"""House-style pages for the slide decks: the deck list (site/decks.html), one page per presenter deck
(site/decks/<slug>.html) and the shared pieces the Markdown deck pages use (scripts/deck_pages.py).

House rules kept here: warm paper and ink from site/house-kit/tokens.css, one rust mark per page (the focus
bar of the first slide's figure), no green, dark mode from the reader's system setting, text 14px or more,
44px tap targets, no sideways scroll at 390px, self-hosted fonts, no inline styles. Every chart is drawn to
scale from its values, names its source and carries one evidence label.

The pages read in full without script; site/house-site/decks.js adds the one-slide-at-a-time view.
Standard library only.
"""
from __future__ import annotations

import html
from typing import Any, Callable

LABELS_OK = ("Measured", "Simulated", "Planning estimate", "Assumed", "Not known", "Illustrative")

LIMIT_ORDER = (
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
)
# The repo's plain names for the six fundamental limits (as in scripts/build_conference_kit.py).
LIMIT_NAMES = {
    "information": "Information limit",
    "waiting_or_movement": "Waiting or movement limit",
    "feedback_or_delay": "Feedback or delay limit",
    "sample_support": "Sample support limit",
    "boundary_constraint": "Boundary constraint",
    "incentive_or_proxy_gap": "Incentive or proxy gap",
}
LIMIT_MEANINGS = {
    "information": "A fact that was never measured, or was lost, cannot be worked out later.",
    "waiting_or_movement": "Moving data through memory and wires takes time, even when the arithmetic is fast.",
    "feedback_or_delay": "Acting on late measurements pushes a system off course before a fix arrives.",
    "sample_support": "Too few real examples exist in rare or new cases to trust a guess there.",
    "boundary_constraint": "Hard physical, legal, safety or logic rules rule out every answer outside a safe zone.",
    "incentive_or_proxy_gap": "Chasing a cheap score that only stands in for the real goal finds shortcuts.",
}

# Each laptop lab compares a usual way (a) with a changed way (b). Both values share one unit, so the two
# bars are drawn to one scale. The words name what each run did; the unit says what the number counts.
LAB_PAIRS: dict[str, dict[str, str]] = {
    "lab01_verifiable_reasoning_flywheels": {
        "a": "Best of 64 tries, picked by a noisy judge", "ka": "best_of_64_noisy_proxy_true_score",
        "b": "Best of 64 tries, picked by a strict pass-fail check", "kb": "best_of_64_hard_verifier_true_score",
        "unit": "true quality score of the answer kept (higher is better)", "short": "",
    },
    "lab02_memory_bandwidth_roofline": {
        "a": "1 user, numbers stored with 16 bits", "ka": "batch1_fp16_ms",
        "b": "1 user, numbers stored with 4 bits", "kb": "batch1_int4_ms",
        "unit": "milliseconds to write each word (lower is better)", "short": " ms",
    },
    "lab03_vericoding_authority_gates": {
        "a": "People review the code alone", "ka": "human_only_escaped",
        "b": "Automatic checks, then people review", "kb": "gate_plus_human_escaped",
        "unit": "planted bugs that got through, out of 25 (lower is better)", "short": "",
    },
    "lab04_compliant_flow_mpc": {
        "a": "Stiff arm that holds its position", "ka": "rigid_jams_out_of_200",
        "b": "Arm that gives way above a set force", "kb": "compliant_jams_out_of_200",
        "unit": "jams in 200 contact trials (lower is better)", "short": "",
    },
    "lab05_coupled_agent_cascades": {
        "a": "Programs loosely linked to each other", "ka": "low_coupling_lag1_ac",
        "b": "Programs linked close to the critical level", "kb": "near_critical_lag1_ac",
        "unit": "how strongly each step repeats the last one (lag-1 autocorrelation, 0 to 1)", "short": "",
    },
    "lab06_equivariant_wetlab_funnel": {
        "a": "Pick runs using past successes only", "ka": "stability_only_hits_per_100",
        "b": "Pick runs using past successes and failures", "kb": "pass_fail_active_hits_per_100",
        "unit": "working materials found per 100 furnace runs (higher is better)", "short": "",
    },
    "lab07_tool_locks_vs_probes": {
        "a": "A written instruction in the prompt only", "ka": "prompt_only_bypass_pct",
        "b": "A hard lock on the tool itself", "kb": "hard_tool_lock_bypass_pct",
        "unit": "% of misuse attempts that got through (lower is better)", "short": "%",
    },
    "lab08_partial_pooling_quorum": {
        "a": "Plain retries after a network error", "ka": "naive_retry_duplicate_writes",
        "b": "Majority-vote record that runs each action once", "kb": "idempotent_quorum_duplicate_writes",
        "unit": "actions written twice by mistake (lower is better)", "short": "",
    },
}
LAB_SOURCE = "data/exports/lab-verification-results.json, written by labs/run_all_labs.py"
TREND_SOURCE = "analysis/trends/*.json, one file per trend"

REPO_URL = "https://github.com/mehtama1234/frontier-signal-atlas/blob/main/"


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def fmt(value: float) -> str:
    return f"{value:g}"


def kit_links(prefix: str) -> str:
    """The stylesheets and scripts a deck page needs, all self-hosted under site/."""
    return (
        f'<link rel="stylesheet" href="{prefix}house-kit/fonts.css" />\n'
        f'  <link rel="stylesheet" href="{prefix}house-kit/tokens.css" />\n'
        f'  <link rel="stylesheet" href="{prefix}house-site/site.css" />\n'
        f'  <link rel="stylesheet" href="{prefix}house-kit/components.css" />\n'
        f'  <link rel="stylesheet" href="{prefix}house-kit/premium.css" />\n'
        f'  <link rel="stylesheet" href="{prefix}house-kit/drawkit/drawkit.css" />\n'
        f'  <link rel="stylesheet" href="{prefix}house-site/decks.css" />\n'
        f'  <script src="{prefix}house-kit/premium.js" defer></script>\n'
        f'  <script src="{prefix}house-site/decks.js" defer></script>'
    )


# ---------------------------------------------------------------- figures


def bars(rows: list[tuple[str, float, str]], focus: int | None, unit: str, source: str, aria: str) -> str:
    """Horizontal bars drawn to one scale from their values. rows: (name, value, shown value).
    The focus row (if any) is the page's one rust mark."""
    top = max([v for _, v, _ in rows] + [0]) or 1
    items = []
    for i, (name, value, shown) in enumerate(rows):
        w = round(value / top * 100, 2)
        cls = "dv-bar dv-bar--focus" if i == focus else "dv-bar"
        if value:
            bar = f'<rect class="{cls}" x="0" y="0" width="{w}" height="10"/>'
        elif i == focus:
            # A zero has no length; a thin mark at zero keeps the focus row visible without faking a value.
            bar = f'<rect class="{cls} dv-bar--zero" x="0" y="0" width="1.2" height="10"/>'
        else:
            bar = ""
        items.append(
            f'<li><span class="dv-bars__k">{esc(name)}</span>'
            f'<svg class="dv-bars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true">'
            f'<rect class="dv-track" x="0" y="0" width="100" height="10"/>{bar}</svg>'
            f'<b class="dv-bars__n">{esc(shown)}</b></li>'
        )
    return (
        f'<div class="dv-bars" role="group" aria-label="{esc(aria)}">'
        f'<p class="dv-bars__u">{esc(unit)}</p><ul>{"".join(items)}</ul>'
        f'<p class="dv-bars__src">Source: {esc(source)}</p></div>'
    )


def figure(inner: str, n: int, caption: str, label: str) -> str:
    if label not in LABELS_OK:
        raise ValueError(f"evidence label {label!r} is not one of {LABELS_OK}")
    return (
        f'<figure class="hk-figure dv-fig">{inner}'
        f'<figcaption class="hk-figplate"><b class="hk-figplate__n">FIG. {n}</b>'
        f'<span class="hk-figplate__t">{esc(caption)}</span>'
        f'<span class="hk-pill hk-label" data-hk-label>{esc(label)}</span></figcaption></figure>'
    )


def limit_figure(limit_counts: dict[str, int], n: int, focus_limit: str | None, what: str = "trends",
                 source: str = TREND_SOURCE) -> str:
    rows = [(LIMIT_NAMES[k], float(limit_counts.get(k, 0)), str(int(limit_counts.get(k, 0)))) for k in LIMIT_ORDER]
    focus = LIMIT_ORDER.index(focus_limit) if focus_limit in LIMIT_ORDER else None
    total = sum(int(v) for v in limit_counts.values())
    inner = bars(rows, focus, f"Number of {what} under each fundamental limit ({total} in all)", source,
                 f"{what.capitalize()} per fundamental limit")
    cap = f"Which fundamental limit each of the {total} {what} rests on"
    if focus is not None:
        cap += f"; the {LIMIT_NAMES[focus_limit].lower()} is marked"
    return figure(inner, n, cap, "Measured")


def lab_figure(lab: dict[str, Any] | None, n: int, focus: bool) -> str:
    """One laptop lab's two runs, drawn to one scale. Returns "" when the lab has no known pair."""
    if not lab:
        return ""
    pair = LAB_PAIRS.get(lab.get("lab_id", ""))
    m = lab.get("metrics") or {}
    if not pair or pair["ka"] not in m or pair["kb"] not in m:
        return ""
    a, b = float(m[pair["ka"]]), float(m[pair["kb"]])
    rows = [(pair["a"], a, fmt(a) + pair["short"]), (pair["b"], b, fmt(b) + pair["short"])]
    inner = bars(rows, 1 if focus else None, pair["unit"], f"{LAB_SOURCE} ({lab['lab_id']})",
                 f"Laptop lab {lab['lab_id']}: two runs compared")
    caption = f"Laptop lab {lab['lab_id']}: the usual way against the changed way"
    if focus:
        caption += ", with the changed way marked"
    if focus and b == 0:
        caption += f". The changed way scored 0, so its bar is only a thin rust mark at zero"
    return figure(inner, n, caption, "Simulated")


def all_labs_figure(labs: list[dict[str, Any]], n: int) -> str:
    """Every laptop lab as its own small pair of bars; each pair has its own scale and unit."""
    blocks = []
    for lab in labs:
        pair = LAB_PAIRS.get(lab.get("lab_id", ""))
        m = lab.get("metrics") or {}
        if not pair or pair["ka"] not in m or pair["kb"] not in m:
            continue
        a, b = float(m[pair["ka"]]), float(m[pair["kb"]])
        rows = [(pair["a"], a, fmt(a) + pair["short"]), (pair["b"], b, fmt(b) + pair["short"])]
        blocks.append(
            f'<div class="dv-labpair"><p class="dv-labpair__t">{esc(lab["lab_id"])}</p>'
            + bars(rows, None, pair["unit"], f"{lab['lab_id']}", f"Laptop lab {lab['lab_id']}").replace(
                '<p class="dv-bars__src">Source: ' + esc(lab["lab_id"]) + "</p>", "")
            + "</div>"
        )
    inner = (
        f'<div class="dv-labgrid">{"".join(blocks)}</div>'
        f'<p class="dv-bars__src">Source: {esc(LAB_SOURCE)}. Each pair has its own scale and unit.</p>'
    )
    return figure(inner, n, f"All {len(blocks)} laptop labs: the usual way against the changed way", "Simulated")


def first_figure(deck: dict[str, Any], limit_counts: dict[str, int], labs: list[dict[str, Any]], n: int = 1) -> str:
    """The deck's own chart: its laptop lab's two runs, or the limit counts with the deck's limit marked."""
    lab = next((l for l in labs if l.get("lab_id") == deck.get("lab_id")), None)
    fig = lab_figure(lab, n, focus=True) if lab else ""
    return fig or limit_figure(limit_counts, n, deck.get("fundamental_limit"))


# ---------------------------------------------------------------- the presenter page


def wipo_patent_figure(n: int) -> str:
    """Measured WIPO July 2026 GenAI patent family growth drawn to exact scale."""
    rows = [
        ("2023 total GenAI patent families", 14000.0, "~14,000"),
        ("2025 total GenAI patent families", 37000.0, ">37,000"),
        ("2023 text-mode patent families", 3400.0, "3,400"),
        ("2025 text-mode patent families", 11800.0, "11,800"),
        ("2024–2025 combined new families", 56000.0, ">56,000"),
    ]
    inner = bars(
        rows, 1,
        "published patent families (WIPO global count)",
        "WIPO SPARK: Patent Trends Update in GenAI (July 2026); ~18-month filing-to-publication lag.",
        "Published generative AI patent families from 2023 to 2025",
    )
    return figure(inner, n, "Global GenAI patent families nearly tripled from 2023 to 2025", "Measured")


def capital_rotation_figure(n: int) -> str:
    """Measured Crunchbase Dec 2026 venture funding rotation."""
    rows = [
        ("2025 foundational AI funding (ex top 2 labs)", 29.0, "$29B"),
        ("2026 foundational AI funding (ex top 2 labs)", 97.0, "$97B"),
    ]
    inner = bars(
        rows, 1,
        "billions USD invested (Crunchbase global venture data)",
        "Crunchbase News (Dec 9, 2026); Physical AI and AI infrastructure both grew >100% YoY.",
        "Foundational AI venture funding outside the top two labs, 2025 vs 2026",
    )
    return figure(inner, n, "Capital rotated heavily into infrastructure, energy, and physical AI in 2026", "Measured")


def whitespace_quadrant_figure(n: int) -> str:
    """Handcrafted 2x2 Whitespace Map in house Coffee & Cream ink + rust style."""
    svg = """<svg viewBox="0 0 640 345" role="img" aria-label="2x2 Startup Whitespace Quadrant Map" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:8px;background:#faf6f0;border:1px solid #d5c7b4;">
  <rect x="336" y="20" width="286" height="142" rx="6" fill="#b85d3b" fill-opacity="0.10" stroke="#b85d3b" stroke-width="1.4" stroke-dasharray="5 4"/>
  <text x="479" y="37" text-anchor="middle" font-size="9.5" font-weight="700" fill="#a64b2a" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">UNCLAIMED WHITESPACE (HIGH MOAT)</text>
  <line x1="60" y1="172" x2="622" y2="172" stroke="#8b7d72" stroke-width="1.2"/>
  <line x1="330" y1="20" x2="330" y2="306" stroke="#8b7d72" stroke-width="1.2"/>
  <text x="330" y="330" text-anchor="middle" font-size="10.5" font-weight="700" fill="#2c221e" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">Thin Model Wrapper  ←   Hard Physical / Logical Wall Solved   →  Deep Technical Moat</text>
  <text x="20" y="172" text-anchor="middle" font-size="10.5" font-weight="700" fill="#2c221e" transform="rotate(-90 20 172)" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">Crowded  →  Unclaimed</text>
  <text x="192" y="196" text-anchor="middle" font-size="10" fill="#66584f" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">CROWDED COMMODITIES</text>
  <circle cx="114" cy="226" r="5.5" fill="#8b7d72"/><text x="126" y="230" font-size="11" fill="#4f433b" font-family="-apple-system,sans-serif">Generic Chat Wrappers</text>
  <circle cx="136" cy="254" r="5.5" fill="#8b7d72"/><text x="148" y="258" font-size="11" fill="#4f433b" font-family="-apple-system,sans-serif">Basic Prompt Filters</text>
  <circle cx="122" cy="282" r="5.5" fill="#8b7d72"/><text x="134" y="286" font-size="11" fill="#4f433b" font-family="-apple-system,sans-serif">Raw GPU Rental &amp; Autocomplete</text>
  <circle cx="354" cy="58" r="5.5" fill="#2c221e"/><text x="366" y="62" font-size="10.5" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">Failed-Run Lab Loops</text>
  <circle cx="354" cy="82" r="5.5" fill="#b85d3b"/><text x="366" y="86" font-size="10.5" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">Domain Pass-Fail Checkers</text>
  <circle cx="354" cy="106" r="5.5" fill="#b85d3b"/><text x="366" y="110" font-size="10.5" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">Change-Authority Maps</text>
  <circle cx="354" cy="130" r="5.5" fill="#b85d3b"/><text x="366" y="134" font-size="10.5" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">Contact-Safe Robots</text>
  <circle cx="498" cy="106" r="5.5" fill="#b85d3b"/><text x="510" y="110" font-size="10.5" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">Memory Routers</text>
  <circle cx="498" cy="144" r="5.5" fill="#b85d3b"/><text x="510" y="148" font-size="10.5" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">Tool Locks &amp; Audits</text>
</svg>"""
    return figure(svg, n, "Startup Whitespace Map: crowded commodities vs. unclaimed hard-wall moats", "Illustrative")


def horizon_timeline_figure(n: int) -> str:
    """Handcrafted 2026-2031 Multi-Horizon Research & Bottleneck Shift Roadmap SVG."""
    svg = """<svg viewBox="0 0 640 310" role="img" aria-label="2026 to 2031 Frontier AI Horizon Roadmap" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:8px;background:#faf6f0;border:1px solid #d5c7b4;">
  <rect x="20" y="18" width="190" height="32" rx="6" fill="#efe7dc" stroke="#d5c7b4"/>
  <text x="115" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="#2c221e" font-family="Georgia,serif">2026–2027 · Now</text>
  <rect x="225" y="18" width="190" height="32" rx="6" fill="#b85d3b" fill-opacity="0.14" stroke="#b85d3b"/>
  <text x="320" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="#a64b2a" font-family="Georgia,serif">2028–2029 · Next Wall</text>
  <rect x="430" y="18" width="190" height="32" rx="6" fill="#efe7dc" stroke="#d5c7b4"/>
  <text x="525" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="#2c221e" font-family="Georgia,serif">2030–2031 · Mature Stack</text>

  <rect x="20" y="66" width="190" height="68" rx="6" fill="#fffdf9" stroke="#d5c7b4"/>
  <text x="32" y="86" font-size="10.5" font-weight="700" fill="#a64b2a" font-family="-apple-system,sans-serif">COMPUTE &amp; ENERGY</text>
  <text x="32" y="104" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">4-bit serving &amp; split</text>
  <text x="32" y="120" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">prompt/word routing</text>

  <rect x="225" y="66" width="190" height="68" rx="6" fill="#fffdf9" stroke="#b85d3b"/>
  <text x="237" y="86" font-size="10.5" font-weight="700" fill="#a64b2a" font-family="-apple-system,sans-serif">COMPUTE &amp; ENERGY</text>
  <text x="237" y="104" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">Grid power, cooling &amp;</text>
  <text x="237" y="120" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">inter-chip wire limits</text>

  <rect x="430" y="66" width="190" height="68" rx="6" fill="#fffdf9" stroke="#d5c7b4"/>
  <text x="442" y="86" font-size="10.5" font-weight="700" fill="#a64b2a" font-family="-apple-system,sans-serif">COMPUTE &amp; ENERGY</text>
  <text x="442" y="104" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">Smart power-grid AI</text>
  <text x="442" y="120" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">routing per watt &amp; task</text>

  <rect x="20" y="148" width="190" height="68" rx="6" fill="#fffdf9" stroke="#d5c7b4"/>
  <text x="32" y="168" font-size="10.5" font-weight="700" fill="#4f433b" font-family="-apple-system,sans-serif">VERIFICATION &amp; AGENTS</text>
  <text x="32" y="186" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">Exact pass-fail checks</text>
  <text x="32" y="202" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">&amp; locked tool badges</text>

  <rect x="225" y="148" width="190" height="68" rx="6" fill="#fffdf9" stroke="#b85d3b"/>
  <text x="237" y="168" font-size="10.5" font-weight="700" fill="#4f433b" font-family="-apple-system,sans-serif">VERIFICATION &amp; AGENTS</text>
  <text x="237" y="186" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">Multi-agent handoffs &amp;</text>
  <text x="237" y="202" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">tamper-proof test specs</text>

  <rect x="430" y="148" width="190" height="68" rx="6" fill="#fffdf9" stroke="#d5c7b4"/>
  <text x="442" y="168" font-size="10.5" font-weight="700" fill="#4f433b" font-family="-apple-system,sans-serif">VERIFICATION &amp; AGENTS</text>
  <text x="442" y="186" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">Checked software OS &amp;</text>
  <text x="442" y="202" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">signed financial-grade logs</text>

  <rect x="20" y="230" width="190" height="68" rx="6" fill="#fffdf9" stroke="#d5c7b4"/>
  <text x="32" y="250" font-size="10.5" font-weight="700" fill="#4f433b" font-family="-apple-system,sans-serif">PHYSICAL, SENSING &amp; BIO</text>
  <text x="32" y="268" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">Soft-spring robots &amp;</text>
  <text x="32" y="284" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">symmetry bio predictors</text>

  <rect x="225" y="230" width="190" height="68" rx="6" fill="#fffdf9" stroke="#b85d3b"/>
  <text x="237" y="250" font-size="10.5" font-weight="700" fill="#4f433b" font-family="-apple-system,sans-serif">PHYSICAL, SENSING &amp; BIO</text>
  <text x="237" y="268" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">Rare physical contact &amp;</text>
  <text x="237" y="284" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">wet-lab bench throughput</text>

  <rect x="430" y="230" width="190" height="68" rx="6" fill="#fffdf9" stroke="#d5c7b4"/>
  <text x="442" y="250" font-size="10.5" font-weight="700" fill="#4f433b" font-family="-apple-system,sans-serif">PHYSICAL, SENSING &amp; BIO</text>
  <text x="442" y="268" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">Closed-loop labs &amp; field</text>
  <text x="442" y="284" font-size="11.5" fill="#2c221e" font-family="-apple-system,sans-serif">robots trained on failures</text>
</svg>"""
    return figure(svg, n, "Where Frontier AI Is Headed (2026–2031): bottleneck shifts across three layers", "Illustrative")


def moat_matrix_figure(n: int) -> str:
    """Handcrafted 6-Category Moat & Patent/IP Defensibility Matrix SVG."""
    rows = [
        ("Verification & Reasoning", 3, 1, 3, 2),
        ("Memory, Silicon & Energy", 2, 3, 1, 3),
        ("Checked Software Factories", 3, 1, 2, 2),
        ("Agent Safety & Tool Locks", 3, 1, 2, 2),
        ("Physical AI & Sensing", 2, 3, 3, 3),
        ("Autonomous Science & Bio", 2, 2, 3, 3),
    ]
    y_rows = []
    for idx, (name, v1, v2, v3, v4) in enumerate(rows):
        y = 74 + idx * 38
        bg = "#fffdf9" if idx % 2 == 0 else "#f6efe5"
        dots = []
        for col_i, score in enumerate((v1, v2, v3, v4)):
            cx = 272 + col_i * 96
            fill = "#b85d3b" if score == 3 else ("#4f433b" if score == 2 else "#d5c7b4")
            lbl = "Primary" if score == 3 else ("Support" if score == 2 else "Low")
            dots.append(f'<rect x="{cx - 34}" y="{y - 12}" width="68" height="22" rx="11" fill="{fill}" fill-opacity="0.18" stroke="{fill}"/><text x="{cx}" y="{y + 3}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">{lbl}</text>')
        y_rows.append(f'<rect x="16" y="{y - 20}" width="608" height="36" rx="4" fill="{bg}"/><text x="28" y="{y + 4}" font-size="11.5" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">{name}</text>{"".join(dots)}')
    svg = f"""<svg viewBox="0 0 640 315" role="img" aria-label="6-Category Moat and Patent Defensibility Matrix" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:8px;background:#faf6f0;border:1px solid #d5c7b4;">
  <text x="28" y="34" font-size="10.5" font-weight="700" fill="#66584f" font-family="-apple-system,sans-serif">STARTUP CATEGORY</text>
  <text x="272" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="#66584f" font-family="-apple-system,sans-serif">CHECKER</text>
  <text x="368" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="#66584f" font-family="-apple-system,sans-serif">HARDWARE</text>
  <text x="464" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="#66584f" font-family="-apple-system,sans-serif">FAIL DATA</text>
  <text x="560" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="#66584f" font-family="-apple-system,sans-serif">PATENT / IP</text>
  <line x1="16" y1="46" x2="624" y2="46" stroke="#d5c7b4" stroke-width="1"/>
  {"".join(y_rows)}
</svg>"""
    return figure(svg, n, "Defensibility Matrix: which moats protect each startup category from commoditization", "Illustrative")


def diligence_flow_figure(n: int) -> str:
    """Handcrafted 5-Step Buyer & Investor Check Flowchart SVG with icons."""
    steps = [
        ("1", "Which hard wall?", "Name the exact physical or logical limit removed"),
        ("2", "Exact pass-fail check?", "Verify real outputs without a noisy grader"),
        ("3", "10x cheaper base models?", "Check if margins survive when raw AI drops 10x"),
        ("4", "Real barrier to copy?", "Failed-run data, hardware lock, or patent claim"),
        ("5", "Clear stop test?", "Exact condition that proves the product wrong"),
    ]
    nodes = []
    for i, (num, title, desc) in enumerate(steps):
        y = 22 + i * 58
        accent = "#b85d3b" if i in (0, 3) else "#4f433b"
        conn = f'<line x1="42" y1="{y + 38}" x2="42" y2="{y + 56}" stroke="#8b7d72" stroke-width="1.5" stroke-dasharray="3 2"/>' if i < 4 else ""
        nodes.append(
            f'<circle cx="42" cy="{y + 20}" r="16" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-width="1.5"/>'
            f'<text x="42" y="{y + 24}" text-anchor="middle" font-size="12" font-weight="700" fill="{accent}" font-family="-apple-system,sans-serif">{num}</text>'
            f'<rect x="70" y="{y + 2}" width="546" height="40" rx="6" fill="#fffdf9" stroke="#d5c7b4"/>'
            f'<text x="84" y="{y + 19}" font-size="11.5" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">{title}</text>'
            f'<text x="84" y="{y + 34}" font-size="10.5" fill="#5c4e45" font-family="-apple-system,sans-serif">{desc}</text>'
            f'{conn}'
        )
    svg = f"""<svg viewBox="0 0 640 320" role="img" aria-label="Five-Step Diligence Check Flowchart" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:8px;background:#faf6f0;border:1px solid #d5c7b4;">
  {"".join(nodes)}
</svg>"""
    return figure(svg, n, "Five-step check to separate lasting deep-tech products from short-lived wrappers", "Illustrative")


def before_after_figure(n: int) -> str:
    """Handcrafted Old Way vs. Direct Fix split visual card."""
    svg = """<svg viewBox="0 0 640 250" role="img" aria-label="Old Way vs Direct Fix Comparison" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:8px;background:#faf6f0;border:1px solid #d5c7b4;">
  <rect x="20" y="20" width="286" height="210" rx="8" fill="#fffdf9" stroke="#8b7d72" stroke-width="1.2"/>
  <text x="36" y="46" font-size="11" font-weight="700" fill="#66584f" font-family="-apple-system,sans-serif">OLD WAY · FAILS QUIETLY</text>
  <line x1="36" y1="56" x2="290" y2="56" stroke="#e4d8c8"/>
  <text x="36" y="84" font-size="12" fill="#4f433b" font-family="-apple-system,sans-serif">✕  Buys bigger models for wire waits</text>
  <text x="36" y="118" font-size="12" fill="#4f433b" font-family="-apple-system,sans-serif">✕  Trusts loose judges &amp; polite prompts</text>
  <text x="36" y="152" font-size="12" fill="#4f433b" font-family="-apple-system,sans-serif">✕  Throws away failed lab &amp; field runs</text>
  <text x="36" y="186" font-size="12" fill="#4f433b" font-family="-apple-system,sans-serif">✕  No file hash, no disproof test</text>
  <rect x="334" y="20" width="286" height="210" rx="8" fill="#b85d3b" fill-opacity="0.09" stroke="#b85d3b" stroke-width="1.6"/>
  <text x="350" y="46" font-size="11" font-weight="700" fill="#a64b2a" font-family="-apple-system,sans-serif">DIRECT FIX · CHECKED &amp; SAFE</text>
  <line x1="350" y1="56" x2="604" y2="56" stroke="#d5c7b4"/>
  <text x="350" y="84" font-size="12" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">✓  Matches fix to the exact hard limit</text>
  <text x="350" y="118" font-size="12" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">✓  Uses pass-fail tests &amp; hard tool locks</text>
  <text x="350" y="152" font-size="12" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">✓  Logs both passes and failures</text>
  <text x="350" y="186" font-size="12" font-weight="700" fill="#2c221e" font-family="-apple-system,sans-serif">✓  Source-pinned &amp; human reviewed</text>
</svg>"""
    return figure(svg, n, "Why direct physical and logical fixes outlast blind model scaling", "Illustrative")


_PILLAR_TO_SCENE = {
    "verifiable-reasoning-and-data-flywheels": "reasoning",
    "memory-bandwidth-serving-and-hardware-codesign": "memory",
    "ai-native-software-factories-and-vericoding": "code_gate",
    "alignment-interpretability-and-tool-safety": "tool_lock",
    "world-models-and-embodied-physical-control": "robot_arm",
    "geometry-invariants-and-scientific-discovery": "furnace",
    "strategic-agents-markets-and-collective-cascades": "atlas_system",
    "information-convexity-causality-and-quorum-ops": "scope_gate",
}


def _slide_visual(slide: dict[str, Any], deck: dict[str, Any], limit_counts: dict[str, int],
                  labs: list[dict[str, Any]], n: int) -> str:
    vis = slide.get("visual") or {}
    kind = vis.get("kind", "")
    key = vis.get("key", "")
    if kind in ("limit_chart", "limit_bars"):
        return limit_figure(limit_counts, n, None)
    if kind == "lab_chart":
        lab = next((l for l in labs if l.get("lab_id") == deck.get("lab_id")), None)
        return lab_figure(lab, n, focus=False) if lab else all_labs_figure(labs, n)
    if kind == "wipo_patents":
        return wipo_patent_figure(n)
    if kind == "capital_rotation":
        return capital_rotation_figure(n)
    if kind == "whitespace_quadrant":
        return whitespace_quadrant_figure(n)
    if kind == "horizon_timeline":
        return horizon_timeline_figure(n)
    if kind == "moat_matrix":
        return moat_matrix_figure(n)
    if kind == "diligence_flow":
        return diligence_flow_figure(n)
    if kind == "before_after":
        return before_after_figure(n)
    if kind == "does_not_show":
        import deck_art
        return deck_art.scope_gate_scene(n, focus=False)
    if kind == "energy_sensing_scene":
        import deck_art
        return deck_art.energy_sensing_scene(n, focus=False)
    if kind == "iso25d_pillar":
        import deck_art
        scene_name = _PILLAR_TO_SCENE.get(key)
        if scene_name:
            return deck_art.illustration(scene_name, n, focus=False)
    if kind == "iso25d_limit":
        return limit_figure(limit_counts, n, key if key in LIMIT_ORDER else None)
    return ""


def _bullets(items: list[str]) -> str:
    if not items:
        return ""
    return '<ul class="dv-points">' + "".join(f"<li>{inline(b)}</li>" for b in items) + "</ul>"


def inline(text: str) -> str:
    """Escape a slide line and turn `code` spans into <code>."""
    parts = str(text or "").split("`")
    out = []
    for i, part in enumerate(parts):
        out.append(f"<code>{esc(part)}</code>" if i % 2 else esc(part))
    return "".join(out)


def next_step(deck: dict[str, Any], prefix: str) -> tuple[str, str]:
    """The one next move after a deck: (link, words)."""
    if deck.get("whitepaper_slug"):
        return (f"{prefix}whitepapers/{deck['whitepaper_slug']}.html",
                f"Read the full write-up, {deck.get('whitepaper_code', '')}")
    if deck.get("code") == "DECK-00":
        return (f"{prefix}decks.html#tracks", "Pick one of the five track talks")
    return (f"{prefix}workbench.html", "Open the Review Workbench and check a claim")


def build_presenter(deck: dict[str, Any], limit_counts: dict[str, int], labs: list[dict[str, Any]]) -> str:
    slides = deck["slides"]
    total = len(slides)
    prefix = "../"
    fig_n = 1
    first = slides[0]
    opening = deck.get("opening") or deck.get("subtitle", "")
    link, words = next_step(deck, prefix)
    minutes = deck.get("duration_min")
    meta = [f"{total} slides", f"about {minutes} minutes" if minutes else "", f"For: {deck.get('audience', '')}"]

    from deck_art import art_defs, deck_icon, deck_illustration

    art = deck_illustration(deck["code"], 1)
    chart = first_figure(deck, limit_counts, labs)
    first_fig = art or chart
    icon = deck_icon(deck["code"])
    blocks = [f"""<section class="dv-slide dv-slide--first" id="s1" aria-labelledby="s1-h" data-slide>
  <div class="dv-slide__text">
    <p class="hk-kicker"><span>{esc(deck['code'])}</span><span>Slide 1 of {total}</span></p>
    <h1 id="s1-h" class="dv-title">{inline(deck['title'])}</h1>
    <p class="dv-opening">{inline(opening)}</p>
    <p class="dv-meta">{' · '.join(esc(m) for m in meta if m)}</p>
    {_bullets(first.get('bullets', []))}
    <p class="dv-acts"><a class="dv-btn" href="#s2">Start with slide 2</a><button class="dv-btn dv-btn--line" type="button" data-present hidden>Present one slide at a time</button></p>
  </div>
  <div class="dv-slide__fig">{first_fig}</div>
  {_notes(first)}
</section>"""]
    for s in slides[1:]:
        num = s["number"]
        vis = ""
        fig_html = _slide_visual(s, deck, limit_counts, labs, fig_n + 1)
        if not fig_html and art and num == 2:
            # the illustration took slide 1, so the deck's own chart moves to slide 2
            fig_html = first_figure(deck, limit_counts, labs, n=fig_n + 1)
        if fig_html:
            fig_n += 1
            vis = f'<div class="dv-slide__fig">{fig_html}</div>'
        layout = s.get("layout", "")
        extra = " dv-slide--bounds" if layout == "does_not_show" else ""
        last = num == total
        step = (f'<p class="dv-acts"><a class="dv-btn" href="{esc(link)}">{esc(words)}</a>'
                f'<a class="dv-btn dv-btn--line" href="{prefix}decks.html">All decks</a></p>') if last else ""
        blocks.append(f"""<section class="dv-slide{extra}{' dv-slide--wide' if not vis else ''}" id="s{num}" aria-labelledby="s{num}-h" data-slide>
  <div class="dv-slide__text">
    <p class="hk-kicker"><span>{inline(s.get('kicker', ''))}</span><span>Slide {num} of {total}</span></p>
    <h2 id="s{num}-h" class="dv-h">{inline(s['title'])}</h2>
    <p class="dv-sub">{inline(s.get('subtitle', ''))}</p>
    {_bullets(s.get('bullets', []))}
    {step}
  </div>
  {vis}
  {_notes(s)}
</section>""")

    gate = ("Draft: no claim in this deck is approved yet (<code>claims_allowed = false</code>). "
            "A person must finish the Meaning Review first.")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(deck['code'])}: {esc(deck['title'])} · Slide deck</title>
  {kit_links(prefix)}
</head>
<body class="dv-page{' dv-page--art' if art else ''}">
  {art_defs() if art else ''}
  <a class="dv-skip" href="#s1">Skip to the first slide</a>
  <header class="dv-top">
    <a class="dv-top__back" href="{prefix}decks.html">&larr; All slide decks</a>
    <span class="dv-top__name">{f'<span class="dv-top__icon" aria-hidden="true">{icon}</span>' if icon else ''}<b>{esc(deck['code'])}</b> {esc(deck['title'])}</span>
    <span class="dv-top__end"><a class="dv-top__link" href="{prefix}pdf/decks/{esc(deck['slug'])}.pdf">PDF</a></span>
  </header>
  <div class="dv-controls" data-controls hidden>
    <button class="dv-btn dv-btn--line" type="button" data-prev>Previous slide</button>
    <span class="dv-pos" data-pos aria-live="polite">1 of {total}</span>
    <button class="dv-btn dv-btn--line" type="button" data-next>Next slide</button>
    <button class="dv-btn dv-btn--line" type="button" data-exit>Show all slides</button>
  </div>
  <main class="dv-deck" id="deck">
    {''.join(blocks)}
  </main>
  <footer class="dv-foot"><p>{gate}</p><p>Built from this repository's own files by <code>scripts/build_decks.py</code>. Plain words: <code>scripts/deck_words/decks/{esc(deck['slug'])}.json</code>. Script version: <a href="text/{esc(deck['slug'])}.html">read this deck as text</a>.</p></footer>
</body>
</html>
"""


def _notes(slide: dict[str, Any]) -> str:
    notes = slide.get("speaker_notes")
    if not notes:
        return ""
    return f'<details class="dv-notes"><summary>Speaker notes</summary><p>{inline(notes)}</p></details>'


# ---------------------------------------------------------------- the deck list


def build_index(decks: list[dict[str, Any]], earlier: list[dict[str, Any]], topics: list[dict[str, Any]],
                shell_fn: Callable[..., str]) -> str:
    """site/decks.html. topics: [{file, title, slides, href}] for the Markdown topic decks."""
    total_slides = sum(d["slide_count"] for d in decks)
    topic_slides = sum(t["slides"] for t in topics)
    rows = [(f"{d['code']}: {short_title(d['title'])}", float(d["slide_count"]), str(d["slide_count"])) for d in decks]
    from deck_art import art_defs, deck_icon, illustration

    fig = illustration("atlas_system", 1)
    chart = figure(
        bars(rows, 0, f"Slides in each presenter deck ({total_slides} in all)", "data/decks.json",
             "Slides per presenter deck"),
        2, "How many slides each deck holds; the keynote, the place to start, is marked in ink", "Measured")
    opening = f"""{art_defs()}<section class="hs-open" aria-labelledby="decks-h">
  <div class="hs-open__text">
    <p class="hk-kicker"><span>Slide decks</span><span>Plain words</span><span>Free to present</span></p>
    <h1 id="decks-h">Frontier AI, explained in slides <em>anyone can follow</em></h1>
    <p class="hs-lede">These are ready-to-present slide decks about where today's AI meets hard limits. They are for anyone who has to explain or judge AI work, with or without a technical background. Each deck says what a method does, why it works, where it stops working, and which test would prove it wrong.</p>
    <p class="dv-acts"><a class="dv-btn" href="decks/{esc(decks[0]['slug'])}.html">Start with the keynote</a></p>
  </div>
  {fig}
</section>
<div class="hs-counts">
  <dl class="hk-counts" aria-label="The decks in counts">
    <div><dt>Presenter decks</dt><dd><b class="hk-fig">{len(decks)}</b></dd></div>
    <div><dt>Slides in them</dt><dd><b class="hk-fig">{total_slides}</b></dd></div>
    <div><dt>Topic decks</dt><dd><b class="hk-fig">{len(topics)}</b></dd></div>
    <div><dt>Slides in those</dt><dd><b class="hk-fig">{topic_slides}</b></dd></div>
  </dl>
  <p class="hs-note"><span class="hk-pill">Measured</span> Counted from data/decks.json and the files in docs/decks when the page was built.</p>
</div>"""

    def card_icon(d: dict[str, Any]) -> str:
        ic = deck_icon(d["code"])
        return f'<span class="dv-card__icon" aria-hidden="true">{ic}</span>' if ic else ""

    def card(d: dict[str, Any]) -> str:
        return f"""<li class="dv-card">
  {card_icon(d)}<p class="hk-kicker"><span>{esc(d['code'])}</span><span>{d['slide_count']} slides</span><span>{d['duration_min']} min</span></p>
  <h3><a href="decks/{esc(d['slug'])}.html">{inline(d['title'])}</a></h3>
  <p>{inline(d.get('opening') or d.get('subtitle', ''))}</p>
  <p class="dv-card__links"><a href="decks/{esc(d['slug'])}.html">Open the slides</a><a href="decks/text/{esc(d['slug'])}.html">Read as text</a><a href="pdf/decks/{esc(d['slug'])}.pdf">PDF</a></p>
</li>"""

    keynote = [d for d in decks if d["code"] == "DECK-00"]
    tracks = [d for d in decks if d["code"] not in ("DECK-00", "DECK-06")]
    investor = [d for d in decks if d["code"] == "DECK-06"]
    earlier_items = "".join(
        f"""<li class="dv-card">
  {card_icon(d)}<p class="hk-kicker"><span>{esc(d['code'])}</span><span>Earlier version</span><span>{d['slide_count']} slides</span></p>
  <h3><a href="decks/{esc(d['slug'])}.html">{inline(d['title'])}</a></h3>
  <p>{inline(d.get('opening') or d.get('subtitle', ''))}</p>
  <p class="dv-card__links"><a href="decks/{esc(d['slug'])}.html">Open the slides</a><a href="decks/text/{esc(d['slug'])}.html">Read as text</a></p>
</li>""" for d in earlier)
    from topic_art import topic_icon_for

    def _topic_id(name: str) -> str:
        stem = name[:-3] if name.endswith(".md") else name
        stem = stem[:-5] if stem.endswith("-deck") else stem
        return "keynote" if stem.startswith("00-") else stem

    topic_rows = "".join(
        f'<tr><td><span class="dv-row__icon">{topic_icon_for(_topic_id(t["file"]))}</span><a href="{esc(t["href"])}">{esc(t["title"])}</a></td><td class="dv-num">{t["slides"]}</td></tr>'
        for t in topics
    )
    body = f"""<section class="dv-sec dv-chart-ink" aria-labelledby="size-h">
  <h2 id="size-h">The decks at a glance</h2>
  <div class="dv-chartwrap">{chart}</div>
</section>
<section class="dv-sec" aria-labelledby="start-h">
  <h2 id="start-h">Start here</h2>
  <ul class="dv-cards dv-cards--one">{''.join(card(d) for d in keynote)}</ul>
</section>
<section class="dv-sec" id="tracks" aria-labelledby="tracks-h">
  <h2 id="tracks-h">Five track talks</h2>
  <p class="dv-sec__lede">Each talk takes one area, follows one problem down to the limit underneath, and shows one laptop test.</p>
  <ul class="dv-cards">{''.join(card(d) for d in tracks)}</ul>
</section>
<section class="dv-sec" aria-labelledby="inv-h">
  <h2 id="inv-h">For investors and buyers</h2>
  <p class="dv-sec__lede">What the project has built, what it plans, and what it does not claim. Plans and forecasts are labelled as such.</p>
  <ul class="dv-cards">{''.join(card(d) for d in investor)}{earlier_items}</ul>
</section>
<section class="dv-sec" aria-labelledby="topics-h">
  <h2 id="topics-h">Topic decks</h2>
  <p class="dv-sec__lede">One deck per frontier topic, each with a slide per subtopic. They are written for presenting with the Marp slide tool, and shown here as pages. <a href="decks/topics/index.html">See the topic deck list</a>.</p>
  <div class="dv-tablewrap"><table class="dv-table"><thead><tr><th scope="col">Topic deck</th><th scope="col" class="dv-num">Slides</th></tr></thead><tbody>{topic_rows}</tbody></table></div>
</section>
<section class="dv-sec dv-next" aria-labelledby="next-h">
  <h2 id="next-h">Next step</h2>
  <p>Open the keynote and present it, or read it as text first. Each deck ends with one concrete thing to do.</p>
  <p class="dv-acts"><a class="dv-btn" href="decks/{esc(decks[0]['slug'])}.html">Open the keynote</a><a class="dv-btn dv-btn--line" href="decks/text/index.html">All decks as text</a></p>
</section>"""
    return shell_fn("Slide decks", "decks", "", body, depth=0,
                    extra_head='<link rel="stylesheet" href="house-kit/components.css" />\n  <link rel="stylesheet" href="house-kit/premium.css" />\n  <link rel="stylesheet" href="house-kit/drawkit/drawkit.css" />\n  <link rel="stylesheet" href="house-site/decks.css" />\n  <script src="house-kit/premium.js" defer></script>',
                    open_html=opening)


def short_title(title: str) -> str:
    """The part of a deck title before its first colon."""
    return title.split(":")[0].strip()
