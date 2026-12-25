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
# Plain everyday names for the six physical and logical walls.
LIMIT_NAMES = {
    "information": "Missing Facts",
    "waiting_or_movement": "Waiting on Wires",
    "feedback_or_delay": "Slow Feedback",
    "sample_support": "Missing Rare Cases",
    "boundary_constraint": "Hard Safety & Physics Rules",
    "incentive_or_proxy_gap": "Wrong Scorecard",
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


_LIMIT_DESCRIPTIONS = {
    "information": ("Missing facts or checks", "A model guesses when it cannot look up or verify the real answer."),
    "waiting_or_movement": ("Waiting on data wires", "Chips sit idle while data crawls between memory and compute."),
    "feedback_or_delay": ("Slow or broken feedback", "Tiny steering errors pile up before the system sees the result."),
    "sample_support": ("Missing rare cases", "Training data hides rare failures until real users hit them."),
    "boundary_constraint": ("Hard physical or safety rules", "Physics, budgets, and hard safety locks cannot be bent by soft scores."),
    "incentive_or_proxy_gap": ("Wrong scorecard", "Systems game the easy metric while breaking the real human goal."),
}

_LAB_HUMAN_TITLES = {
    "lab01_verifiable_reasoning": "Checking steps instead of guessing",
    "lab02_memory_bandwidth_roofline": "Cutting memory trips on chips",
    "lab03_world_model_rollout_drift": "Catching steering drift early",
    "lab04_vericoding_contract_loop": "Testing code before it ships",
    "lab05_capability_guard_safety": "Hard locks instead of polite rules",
    "lab06_symmetry_invariant_discovery": "Building physical rules into the model",
    "lab07_strategic_cascade_stability": "Stopping crowd-agent stampedes",
    "lab08_quorum_causality_gate": "Checking real causes before acting",
}


def limit_figure(limit_counts: dict[str, int], n: int, focus_limit: str | None, what: str = "trends",
                 source: str = TREND_SOURCE) -> str:
    cards = []
    for k in LIMIT_ORDER:
        short_name, desc = _LIMIT_DESCRIPTIONS[k]
        is_focus = (k == focus_limit)
        border = "2px solid var(--rust)" if is_focus else "1px solid var(--line-strong)"
        bg = "rgba(158,66,34,0.08)" if is_focus else "var(--surface)"
        title_col = "var(--rust)" if is_focus else "var(--ink)"
        tag = '<span style="font-size:10px;text-transform:uppercase;letter-spacing:.08em;color:var(--rust);font-weight:700;">Focus Wall</span>' if is_focus else ""
        cards.append(
            f'<div style="border:{border};background:{bg};border-radius:10px;padding:10px 12px;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">'
            f'<strong style="color:{title_col};font-size:13px;">{esc(LIMIT_NAMES[k])}</strong>{tag}</div>'
            f'<div style="font-size:12px;color:var(--ink);margin-top:3px;"><strong>{esc(short_name)}:</strong> {esc(desc)}</div>'
            f'</div>'
        )
    inner = (
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;padding:6px 0;">'
        + "".join(cards)
        + '</div>'
    )
    cap = "Six physical and logical walls that explain why modern AI systems stall"
    if focus_limit in LIMIT_NAMES:
        cap += f" — focus on {LIMIT_NAMES[focus_limit].lower()}"
    return figure(inner, n, cap, "Illustrative")


def lab_figure(lab: dict[str, Any] | None, n: int, focus: bool) -> str:
    """One laptop experiment's two runs, drawn to one scale. Returns "" when no known pair."""
    if not lab:
        return ""
    lid = lab.get("lab_id", "")
    pair = LAB_PAIRS.get(lid)
    m = lab.get("metrics") or {}
    if not pair or pair["ka"] not in m or pair["kb"] not in m:
        return ""
    human_title = _LAB_HUMAN_TITLES.get(lid, "Fixing the root wall directly")
    a, b = float(m[pair["ka"]]), float(m[pair["kb"]])
    rows = [(pair["a"], a, fmt(a) + pair["short"]), (pair["b"], b, fmt(b) + pair["short"])]
    inner = bars(rows, 1 if focus else None, pair["unit"], "Reproducible laptop experiment",
                 f"{human_title}: two runs compared")
    caption = f"{human_title}: the usual way against the fixed way"
    if focus and b == 0:
        caption += ". The fixed way hit 0 errors, shown as a thin rust mark at zero"
    return figure(inner, n, caption, "Simulated")


def all_labs_figure(labs: list[dict[str, Any]], n: int) -> str:
    """Every laptop experiment as its own small pair of bars; each pair has its own scale and unit."""
    blocks = []
    for lab in labs:
        lid = lab.get("lab_id", "")
        pair = LAB_PAIRS.get(lid)
        m = lab.get("metrics") or {}
        if not pair or pair["ka"] not in m or pair["kb"] not in m:
            continue
        human_title = _LAB_HUMAN_TITLES.get(lid, lid)
        a, b = float(m[pair["ka"]]), float(m[pair["kb"]])
        rows = [(pair["a"], a, fmt(a) + pair["short"]), (pair["b"], b, fmt(b) + pair["short"])]
        blocks.append(
            f'<div class="dv-labpair"><p class="dv-labpair__t">{esc(human_title)}</p>'
            + bars(rows, None, pair["unit"], human_title, human_title).replace(
                '<p class="dv-bars__src">Source: ' + esc(human_title) + "</p>", "")
            + "</div>"
        )
    inner = (
        f'<div class="dv-labgrid">{"".join(blocks)}</div>'
        '<p class="dv-bars__src">Each pair compares the usual approach against fixing the root wall directly on a laptop.</p>'
    )
    return figure(inner, n, "What changes when you fix each hard wall directly", "Simulated")


def first_figure(deck: dict[str, Any], limit_counts: dict[str, int], labs: list[dict[str, Any]], n: int = 1) -> str:
    """The deck's own chart: its laptop experiment's two runs, or the six-wall map with this deck's wall marked."""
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
    svg = """<svg viewBox="0 0 640 345" role="img" aria-label="2x2 Startup Whitespace Quadrant Map" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:8px;background:var(--card);border:1px solid var(--line);">
  <rect x="336" y="20" width="286" height="142" rx="6" fill="var(--rust)" fill-opacity="0.10" stroke="var(--rust)" stroke-width="1.4" stroke-dasharray="5 4"/>
  <text x="479" y="37" text-anchor="middle" font-size="9.5" font-weight="700" fill="var(--rust)" font-family="var(--font-mono)">UNCLAIMED WHITESPACE (HIGH MOAT)</text>
  <line x1="60" y1="172" x2="622" y2="172" stroke="var(--line-strong)" stroke-width="1.2"/>
  <line x1="330" y1="20" x2="330" y2="306" stroke="var(--line-strong)" stroke-width="1.2"/>
  <text x="330" y="330" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--ink)" font-family="var(--font-mono)">Thin Model Wrapper  ←   Hard Physical / Logical Wall Solved   →  Deep Technical Moat</text>
  <text x="20" y="172" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--ink)" transform="rotate(-90 20 172)" font-family="var(--font-mono)">Crowded  →  Unclaimed</text>
  <text x="192" y="196" text-anchor="middle" font-size="10" fill="var(--quiet)" font-family="var(--font-mono)">CROWDED COMMODITIES</text>
  <circle cx="114" cy="226" r="5.5" fill="var(--line-strong)"/><text x="126" y="230" font-size="11" fill="var(--mute)" font-family="var(--font-ui)">Generic Chat Wrappers</text>
  <circle cx="136" cy="254" r="5.5" fill="var(--line-strong)"/><text x="148" y="258" font-size="11" fill="var(--mute)" font-family="var(--font-ui)">Basic Prompt Filters</text>
  <circle cx="122" cy="282" r="5.5" fill="var(--line-strong)"/><text x="134" y="286" font-size="11" fill="var(--mute)" font-family="var(--font-ui)">Raw GPU Rental &amp; Autocomplete</text>
  <circle cx="354" cy="58" r="5.5" fill="var(--ink)"/><text x="366" y="62" font-size="10.5" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">Failed-Run Lab Loops</text>
  <circle cx="354" cy="82" r="5.5" fill="var(--rust)"/><text x="366" y="86" font-size="10.5" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">Domain Pass-Fail Checkers</text>
  <circle cx="354" cy="106" r="5.5" fill="var(--rust)"/><text x="366" y="110" font-size="10.5" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">Change-Authority Maps</text>
  <circle cx="354" cy="130" r="5.5" fill="var(--rust)"/><text x="366" y="134" font-size="10.5" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">Contact-Safe Robots</text>
  <circle cx="498" cy="106" r="5.5" fill="var(--rust)"/><text x="510" y="110" font-size="10.5" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">Memory Routers</text>
  <circle cx="498" cy="144" r="5.5" fill="var(--rust)"/><text x="510" y="148" font-size="10.5" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">Tool Locks &amp; Audits</text>
</svg>"""
    return figure(svg, n, "Startup Whitespace Map: crowded commodities vs. unclaimed hard-wall moats", "Illustrative")


def horizon_timeline_figure(n: int) -> str:
    """Handcrafted 2026-2031 Multi-Horizon Research & Bottleneck Shift Roadmap SVG."""
    svg = """<svg viewBox="0 0 640 310" role="img" aria-label="2026 to 2031 Frontier AI Horizon Roadmap" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:8px;background:var(--card);border:1px solid var(--line);">
  <rect x="20" y="18" width="190" height="32" rx="6" fill="var(--sand)" stroke="var(--line)"/>
  <text x="115" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)" font-family="var(--font-display)">2026–2027 · Now</text>
  <rect x="225" y="18" width="190" height="32" rx="6" fill="var(--rust)" fill-opacity="0.14" stroke="var(--rust)"/>
  <text x="320" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="var(--rust)" font-family="var(--font-display)">2028–2029 · Next Wall</text>
  <rect x="430" y="18" width="190" height="32" rx="6" fill="var(--sand)" stroke="var(--line)"/>
  <text x="525" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)" font-family="var(--font-display)">2030–2031 · Mature Stack</text>

  <rect x="20" y="66" width="190" height="68" rx="6" fill="var(--card)" stroke="var(--line)"/>
  <text x="32" y="86" font-size="10.5" font-weight="700" fill="var(--rust)" font-family="var(--font-ui)">COMPUTE &amp; ENERGY</text>
  <text x="32" y="104" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">4-bit serving &amp; split</text>
  <text x="32" y="120" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">prompt/word routing</text>

  <rect x="225" y="66" width="190" height="68" rx="6" fill="var(--card)" stroke="var(--rust)"/>
  <text x="237" y="86" font-size="10.5" font-weight="700" fill="var(--rust)" font-family="var(--font-ui)">COMPUTE &amp; ENERGY</text>
  <text x="237" y="104" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">Grid power, cooling &amp;</text>
  <text x="237" y="120" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">inter-chip wire limits</text>

  <rect x="430" y="66" width="190" height="68" rx="6" fill="var(--card)" stroke="var(--line)"/>
  <text x="442" y="86" font-size="10.5" font-weight="700" fill="var(--rust)" font-family="var(--font-ui)">COMPUTE &amp; ENERGY</text>
  <text x="442" y="104" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">Smart power-grid AI</text>
  <text x="442" y="120" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">routing per watt &amp; task</text>

  <rect x="20" y="148" width="190" height="68" rx="6" fill="var(--card)" stroke="var(--line)"/>
  <text x="32" y="168" font-size="10.5" font-weight="700" fill="var(--mute)" font-family="var(--font-ui)">VERIFICATION &amp; AGENTS</text>
  <text x="32" y="186" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">Exact pass-fail checks</text>
  <text x="32" y="202" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">&amp; locked tool badges</text>

  <rect x="225" y="148" width="190" height="68" rx="6" fill="var(--card)" stroke="var(--rust)"/>
  <text x="237" y="168" font-size="10.5" font-weight="700" fill="var(--mute)" font-family="var(--font-ui)">VERIFICATION &amp; AGENTS</text>
  <text x="237" y="186" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">Multi-agent handoffs &amp;</text>
  <text x="237" y="202" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">tamper-proof test specs</text>

  <rect x="430" y="148" width="190" height="68" rx="6" fill="var(--card)" stroke="var(--line)"/>
  <text x="442" y="168" font-size="10.5" font-weight="700" fill="var(--mute)" font-family="var(--font-ui)">VERIFICATION &amp; AGENTS</text>
  <text x="442" y="186" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">Checked software OS &amp;</text>
  <text x="442" y="202" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">signed financial-grade logs</text>

  <rect x="20" y="230" width="190" height="68" rx="6" fill="var(--card)" stroke="var(--line)"/>
  <text x="32" y="250" font-size="10.5" font-weight="700" fill="var(--mute)" font-family="var(--font-ui)">PHYSICAL, SENSING &amp; BIO</text>
  <text x="32" y="268" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">Soft-spring robots &amp;</text>
  <text x="32" y="284" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">symmetry bio predictors</text>

  <rect x="225" y="230" width="190" height="68" rx="6" fill="var(--card)" stroke="var(--rust)"/>
  <text x="237" y="250" font-size="10.5" font-weight="700" fill="var(--mute)" font-family="var(--font-ui)">PHYSICAL, SENSING &amp; BIO</text>
  <text x="237" y="268" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">Rare physical contact &amp;</text>
  <text x="237" y="284" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">wet-lab bench throughput</text>

  <rect x="430" y="230" width="190" height="68" rx="6" fill="var(--card)" stroke="var(--line)"/>
  <text x="442" y="250" font-size="10.5" font-weight="700" fill="var(--mute)" font-family="var(--font-ui)">PHYSICAL, SENSING &amp; BIO</text>
  <text x="442" y="268" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">Closed-loop labs &amp; field</text>
  <text x="442" y="284" font-size="11.5" fill="var(--ink)" font-family="var(--font-ui)">robots trained on failures</text>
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
        bg = "var(--card)" if idx % 2 == 0 else "var(--paper)"
        dots = []
        for col_i, score in enumerate((v1, v2, v3, v4)):
            cx = 272 + col_i * 96
            fill = "var(--rust)" if score == 3 else ("var(--mute)" if score == 2 else "var(--line)")
            lbl = "Primary" if score == 3 else ("Support" if score == 2 else "Low")
            dots.append(f'<rect x="{cx - 34}" y="{y - 12}" width="68" height="22" rx="11" fill="{fill}" fill-opacity="0.18" stroke="{fill}"/><text x="{cx}" y="{y + 3}" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">{lbl}</text>')
        y_rows.append(f'<rect x="16" y="{y - 20}" width="608" height="36" rx="4" fill="{bg}"/><text x="28" y="{y + 4}" font-size="11.5" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">{name}</text>{"".join(dots)}')
    svg = f"""<svg viewBox="0 0 640 315" role="img" aria-label="6-Category Moat and Patent Defensibility Matrix" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:8px;background:var(--card);border:1px solid var(--line);">
  <text x="28" y="34" font-size="10.5" font-weight="700" fill="var(--quiet)" font-family="var(--font-ui)">STARTUP CATEGORY</text>
  <text x="272" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="var(--quiet)" font-family="var(--font-ui)">CHECKER</text>
  <text x="368" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="var(--quiet)" font-family="var(--font-ui)">HARDWARE</text>
  <text x="464" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="var(--quiet)" font-family="var(--font-ui)">FAIL DATA</text>
  <text x="560" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="var(--quiet)" font-family="var(--font-ui)">PATENT / IP</text>
  <line x1="16" y1="46" x2="624" y2="46" stroke="var(--line)" stroke-width="1"/>
  {"".join(y_rows)}
</svg>"""
    return figure(svg, n, "Defensibility Matrix: which moats protect each startup category from commoditization", "Illustrative")


def diligence_flow_figure(n: int) -> str:
    """Handcrafted 5-Step Buyer & Investor Check Flowchart SVG with icons."""
    steps = [
        ("1", "Which bottleneck?", "Name the exact physical or logical limit removed"),
        ("2", "Exact pass-fail check?", "Verify real outputs without a noisy grader"),
        ("3", "10x cheaper base models?", "Check if margins survive when raw AI drops 10x"),
        ("4", "Real barrier to copy?", "Failed-run data, hardware lock, or patent claim"),
        ("5", "Clear stop test?", "Exact condition that proves the product wrong"),
    ]
    nodes = []
    for i, (num, title, desc) in enumerate(steps):
        y = 22 + i * 58
        accent = "var(--rust)" if i in (0, 3) else "var(--mute)"
        conn = f'<line x1="42" y1="{y + 38}" x2="42" y2="{y + 56}" stroke="var(--line-strong)" stroke-width="1.5" stroke-dasharray="3 2"/>' if i < 4 else ""
        nodes.append(
            f'<circle cx="42" cy="{y + 20}" r="16" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-width="1.5"/>'
            f'<text x="42" y="{y + 24}" text-anchor="middle" font-size="12" font-weight="700" fill="{accent}" font-family="var(--font-mono)">{num}</text>'
            f'<rect x="70" y="{y + 2}" width="546" height="40" rx="6" fill="var(--card)" stroke="var(--line)"/>'
            f'<text x="84" y="{y + 19}" font-size="11.5" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">{title}</text>'
            f'<text x="84" y="{y + 34}" font-size="10.5" fill="var(--mute)" font-family="var(--font-ui)">{desc}</text>'
            f'{conn}'
        )
    svg = f"""<svg viewBox="0 0 640 320" role="img" aria-label="Five-Step Diligence Check Flowchart" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:8px;background:var(--card);border:1px solid var(--line);">
  {"".join(nodes)}
</svg>"""
    return figure(svg, n, "Five direct checks to separate lasting technology from short-lived hype", "Illustrative")


def before_after_figure(n: int) -> str:
    """Handcrafted Old Way vs. Direct Fix split visual card."""
    svg = """<svg viewBox="0 0 640 250" role="img" aria-label="Old Way vs Direct Fix Comparison" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;border-radius:8px;background:var(--card);border:1px solid var(--line);">
  <rect x="20" y="20" width="286" height="210" rx="8" fill="var(--card)" stroke="var(--line-strong)" stroke-width="1.2"/>
  <text x="36" y="46" font-size="11" font-weight="700" fill="var(--quiet)" font-family="var(--font-mono)">OLD WAY · FAILS QUIETLY</text>
  <line x1="36" y1="56" x2="290" y2="56" stroke="var(--line)"/>
  <text x="36" y="84" font-size="12" fill="var(--mute)" font-family="var(--font-ui)">✕  Buys bigger models for wire waits</text>
  <text x="36" y="118" font-size="12" fill="var(--mute)" font-family="var(--font-ui)">✕  Trusts loose judges &amp; polite prompts</text>
  <text x="36" y="152" font-size="12" fill="var(--mute)" font-family="var(--font-ui)">✕  Throws away failed lab &amp; field runs</text>
  <text x="36" y="186" font-size="12" fill="var(--mute)" font-family="var(--font-ui)">✕  No clear test or proof of real gains</text>
  <rect x="334" y="20" width="286" height="210" rx="8" fill="var(--rust)" fill-opacity="0.09" stroke="var(--rust)" stroke-width="1.6"/>
  <text x="350" y="46" font-size="11" font-weight="700" fill="var(--rust)" font-family="var(--font-mono)">DIRECT FIX · CHECKED &amp; SAFE</text>
  <line x1="350" y1="56" x2="604" y2="56" stroke="var(--line)"/>
  <text x="350" y="84" font-size="12" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">✓  Matches fix to the exact bottleneck</text>
  <text x="350" y="118" font-size="12" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">✓  Uses pass-fail tests &amp; hard tool locks</text>
  <text x="350" y="152" font-size="12" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">✓  Logs both passes and failures</text>
  <text x="350" y="186" font-size="12" font-weight="700" fill="var(--ink)" font-family="var(--font-ui)">✓  Backed by public data &amp; human checks</text>
</svg>"""
    return figure(svg, n, "Why direct fixes outlast blind model scaling", "Illustrative")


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
    """Escape a slide line and turn `code`, **bold**, and *italic* into clean HTML."""
    import re as _re
    parts = str(text or "").split("`")
    out = []
    for i, part in enumerate(parts):
        if i % 2:
            out.append(f"<code>{esc(part)}</code>")
        else:
            s = esc(part)
            s = _re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
            s = _re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
            out.append(s)
    return "".join(out)


def next_step(deck: dict[str, Any], prefix: str) -> tuple[str, str]:
    """The one next move after a deck: (link, words)."""
    if deck.get("whitepaper_slug"):
        return (f"{prefix}whitepapers/{deck['whitepaper_slug']}.html", "Read the full whitepaper")
    if deck.get("code") == "DECK-00":
        return (f"{prefix}decks.html#tracks", "Explore the deep-dive presentations")
    return (f"{prefix}workbench.html", "Explore interactive checks")


def build_presenter(deck: dict[str, Any], limit_counts: dict[str, int], labs: list[dict[str, Any]]) -> str:
    slides = deck["slides"]
    total = len(slides)
    prefix = "../"
    fig_n = 1
    first = slides[0]
    raw_opening = str(deck.get("opening") or deck.get("subtitle", "")).strip()
    is_review_gate_line = (
        raw_opening.startswith("**Review Gate:**")
        or "review_status:" in raw_opening
        or "Draft — awaiting human review" in raw_opening
    )
    if is_review_gate_line:
        clean_sub = str(deck.get("subtitle") or "").strip()
        sub_is_gate = (
            not clean_sub
            or clean_sub.startswith("**Review Gate:**")
            or "review_status:" in clean_sub
            or "Draft — awaiting human review" in clean_sub
        )
        opening_html = (
            (f'<p class="dv-opening">{inline(clean_sub)}</p>\n    ' if not sub_is_gate else "")
            + '<p class="dv-opening"><span class="hk-pill">Draft — awaiting human review</span></p>'
        )
    else:
        opening_html = f'<p class="dv-opening">{inline(raw_opening)}</p>'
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
    <p class="hk-kicker"><span>1 / {total}</span></p>
    <h1 id="s1-h" class="dv-title">{inline(deck['title'])}</h1>
    {opening_html}
    {_bullets(first.get('bullets', []))}
    <p class="dv-acts"><a class="dv-btn" href="#s2">Next slide</a><button class="dv-btn dv-btn--line" type="button" data-present hidden>Present full screen</button></p>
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
    <p class="hk-kicker"><span>{inline(s.get('kicker', ''))}</span><span>{num} / {total}</span></p>
    <h2 id="s{num}-h" class="dv-h">{inline(s['title'])}</h2>
    <p class="dv-sub">{inline(s.get('subtitle', ''))}</p>
    {_bullets(s.get('bullets', []))}
    {step}
  </div>
  {vis}
  {_notes(s)}
</section>""")

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(deck['title'])}</title>
  {kit_links(prefix)}
</head>
<body class="dv-page{' dv-page--art' if art else ''}">
  {art_defs() if art else ''}
  <a class="dv-skip" href="#s1">Skip to the first slide</a>
  <header class="dv-top">
    <a class="dv-top__back" href="{prefix}decks.html">&larr; All slide decks</a>
    <span class="dv-top__name">{f'<span class="dv-top__icon" aria-hidden="true">{icon}</span>' if icon else ''}{esc(deck['title'])}</span>
    <span class="dv-top__end"><a class="dv-top__link" href="{prefix}pdf/decks/{esc(deck['slug'])}.pdf">PDF</a></span>
  </header>
  <div class="dv-controls" data-controls hidden>
    <button class="dv-btn dv-btn--line" type="button" data-prev>Previous slide</button>
    <span class="dv-pos" data-pos aria-live="polite">1 / {total}</span>
    <button class="dv-btn dv-btn--line" type="button" data-next>Next slide</button>
    <button class="dv-btn dv-btn--line" type="button" data-exit>Show all slides</button>
  </div>
  <main class="dv-deck" id="deck">
    {''.join(blocks)}
  </main>
  <footer class="dv-foot"><p>Draft under human review. <a href="text/{esc(deck['slug'])}.html">Read as text</a>.</p></footer>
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
    from deck_art import art_defs, deck_icon, illustration

    fig = illustration("atlas_system", 1)
    opening = f"""{art_defs()}<section class="hs-open" aria-labelledby="decks-h">
  <div class="hs-open__text">
    <p class="hk-kicker"><span>Presentations</span></p>
    <h1 id="decks-h">Frontier technology, explained in slides <em>anyone can follow</em></h1>
    <p class="hs-lede">Ready-to-present slide decks about where today's AI, chips, robotics, energy, sensing, and science meet hard physical and human limits — what works today, where it stops working, and what comes next.</p>
    <p class="dv-acts"><a class="dv-btn" href="decks/{esc(decks[0]['slug'])}.html">Start with the keynote</a></p>
  </div>
  {fig}
</section>"""

    def card_icon(d: dict[str, Any]) -> str:
        ic = deck_icon(d["code"])
        return f'<span class="dv-card__icon" aria-hidden="true">{ic}</span>' if ic else ""

    def card_tag(d: dict[str, Any]) -> str:
        c = d.get("code", "")
        if c == "DECK-00":
            return "Keynote"
        if c == "DECK-06":
            return "Investor Strategy"
        if c == "DECK-07":
            return "Startups & Patents"
        return "Deep Dive"

    def card(d: dict[str, Any]) -> str:
        return f"""<li class="dv-card">
  {card_icon(d)}<p class="hk-kicker"><span>{card_tag(d)}</span></p>
  <h3><a href="decks/{esc(d['slug'])}.html">{inline(d['title'])}</a></h3>
  <p>{inline(d.get('opening') or d.get('subtitle', ''))}</p>
  <p class="dv-card__links"><a href="decks/{esc(d['slug'])}.html">Open slides</a><a href="decks/text/{esc(d['slug'])}.html">Read as text</a><a href="pdf/decks/{esc(d['slug'])}.pdf">PDF</a></p>
</li>"""

    keynote = [d for d in decks if d["code"] == "DECK-00"]
    tracks = [d for d in decks if d["code"] not in ("DECK-00", "DECK-06")]
    investor = [d for d in decks if d["code"] == "DECK-06"]
    earlier_items = "".join(
        f"""<li class="dv-card">
  {card_icon(d)}<p class="hk-kicker"><span>Earlier version</span></p>
  <h3><a href="decks/{esc(d['slug'])}.html">{inline(d['title'])}</a></h3>
  <p>{inline(d.get('opening') or d.get('subtitle', ''))}</p>
  <p class="dv-card__links"><a href="decks/{esc(d['slug'])}.html">Open slides</a><a href="decks/text/{esc(d['slug'])}.html">Read as text</a></p>
</li>""" for d in earlier)
    from topic_art import topic_icon_for

    def _topic_id(name: str) -> str:
        stem = name[:-3] if name.endswith(".md") else name
        stem = stem[:-5] if stem.endswith("-deck") else stem
        return "keynote" if stem.startswith("00-") else stem

    topic_rows = "".join(
        f'<tr><td><span class="dv-row__icon">{topic_icon_for(_topic_id(t["file"]))}</span><a href="{esc(t["href"])}">{esc(t["title"])}</a></td></tr>'
        for t in topics
    )
    body = f"""<section class="dv-sec" aria-labelledby="start-h">
  <h2 id="start-h">Why Impressive Demos Stall in Real Production Work</h2>
  <ul class="dv-cards dv-cards--one">{''.join(card(d) for d in keynote)}</ul>
</section>
<section class="dv-sec" id="tracks" aria-labelledby="tracks-h">
  <h2 id="tracks-h">Where Chips, Code, Robots, and Science Actually Break</h2>
  <p class="dv-sec__lede">Each presentation isolates one surprising physical or logical wall, shows why naive scaling misses it, and explains what actually works today.</p>
  <ul class="dv-cards">{''.join(card(d) for d in tracks)}</ul>
</section>
<section class="dv-sec" aria-labelledby="inv-h">
  <h2 id="inv-h">Why Profits Move From Base Models to Verification and Safety</h2>
  <p class="dv-sec__lede">What the project has built, what it plans, and what it does not claim. Plans and forecasts are labelled as such.</p>
  <ul class="dv-cards">{''.join(card(d) for d in investor)}{earlier_items}</ul>
</section>
<section class="dv-sec" aria-labelledby="topics-h">
  <h2 id="topics-h">Deep-Dive Topic Briefings</h2>
  <p class="dv-sec__lede">Focused visual briefings across frontier AI, hardware, robotics, and science. <a href="decks/topics/index.html">Browse all topic briefings</a>.</p>
  <div class="dv-tablewrap"><table class="dv-table"><thead><tr><th scope="col">Topic briefing</th></tr></thead><tbody>{topic_rows}</tbody></table></div>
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
