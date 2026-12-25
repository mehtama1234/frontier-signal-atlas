#!/usr/bin/env python3
"""House-style figures for the atlas pages: drawn at build time with the house kit's drawkit (site/house-kit/drawkit).

Each figure carries exactly one evidence label from the approved set
(Measured, Simulated, Planning estimate, Assumed, Not known, Illustrative) and keeps the page's own words.
Standard library only.
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1] / "site" / "house-kit"
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from drawkit.scene import Scene, defs  # noqa: E402

LABELS_OK = ("Measured", "Simulated", "Planning estimate", "Assumed", "Not known", "Illustrative")

LIMIT_ORDER = [
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
]


def drawing_defs() -> str:
    """The shared hatch patterns: put once per page, before the first drawing."""
    return defs()


def atlas_system_figure(n: int = 1) -> str:
    """The atlas as a machine: three lenses feed one trend brief, which rests on the fundamental limits;
    the human Meaning Review gate after it has not run yet. Carries no numbers, so it is Illustrative."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 25, 17, .5, grid=2)
    S.shadow(0, 0, 4, 14, 1, 1)
    # three lenses: academia, industrial labs, industry (each a desk-like block with a slot)
    for i, (y, h) in enumerate(((0, 3.2), (5, 3.8), (10, 2.8))):
        S.sub(["academia", "industrial labs", "industry"][i])
        S.box(0, y, .5, 4, 3.5, h, key=10 + i)
        S.flat([(4.001, y + .8, .5 + h * .45), (4.001, y + 2.7, .5 + h * .45),
                (4.001, y + 2.7, .5 + h * .6), (4.001, y + .8, .5 + h * .6)], "fd", key=10.5 + i)
        S.line((4.2, y + 1.75, .5 + h * .5), (9.6, 7, 1.6), "dash", key=5)
    # the fundamental limits: one long footing the brief stands on, scored into equal parts
    S.sub("fundamental limits")
    S.box(8, 11.5, .5, 13, 3, 1.1, key=20)
    for k in range(1, 6):
        x = 8 + k * 13 / 6
        S.line((x, 11.5, 1.6), (x, 14.5, 1.6), "ln", key=21)
        S.line((x, 14.501, .5), (x, 14.501, 1.6), "ln", key=21)
    S.line((13, 7.6, .5), (13, 11.4, .5), "dash", key=19)
    # the 3-lens trend brief: the one thing in focus
    S.sub("trend brief")
    S.box(10, 4, .5, 6, 6, 2.2, cls="focus", key=30)
    for j in range(4):
        S.line((10.7, 4.8 + j * 1.2, 2.72), (15.3 - (j == 3) * 2.2, 4.8 + j * 1.2, 2.72), "ln", key=31)
    S.halo((13, 7, .5), 4.6, key=29)
    # the human Meaning Review gate: not run yet, drawn as a ghost
    S.ghost(19, 4, .5, 3.5, 6, 4, key=6)
    S.callout((2, 1.75, 3.7), -30, -56, "A", "University proof", side="above")
    S.callout((2, 6.75, 4.3), -96, -14, "B", "Research labs", side="left")
    S.callout((2, 11.75, 3.3), -40, 52, "C", "Real companies", side="below")
    S.callout((13, 7, 2.7), 96, -40, "1", "One real problem", state="focus", side="right")
    S.callout((14.5, 14.5, 1.1), 30, 50, "D", "Six hard limits", side="below")
    S.callout((20.7, 7, 4.5), 20, -120, "E", "Human check", "Pending", state="notrun", side="above")
    return S.figure(
        "University proof, research labs, and real companies feed one clear brief anchored in six hard limits, followed by a human check",
        "Illustrative",
        n=n,
        caption="How each insight is checked: university proof, lab build, real-world use, and the hard limit underneath",
        labels_ok=LABELS_OK,
    )


def limit_chart(limit_counts: dict[str, int], labels: dict[str, str], total_label: str) -> str:
    """The trend count per fundamental limit, drawn to scale in the house ink. The words are HTML, so they stay
    14px at any width; each bar is a small SVG stretched to its track. Text is the earlier chart's own wording."""
    max_val = max(list(limit_counts.values()) or [1]) or 1
    rows = []
    for lim in LIMIT_ORDER:
        cnt = int(limit_counts.get(lim, 0))
        w = round(cnt / max_val * 100, 2)
        bar = f'<rect class="hs-bar" x="0" y="0" width="{w}" height="10"/>' if cnt else ""
        rows.append(
            f'<li><span class="hs-hbars__k">{html.escape(labels.get(lim, lim))}</span>'
            f'<svg class="hs-hbars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true">'
            f'<rect class="hs-track" x="0" y="0" width="100" height="10"/>{bar}</svg>'
            f'<b class="hs-hbars__n">{cnt}</b></li>'
        )
    return (
        '<div class="hs-hbars" role="group" aria-label="Fundamental limit distribution chart">'
        f'<p class="hs-hbars__t">Where Modern AI Hits Walls ({html.escape(total_label)} by Fundamental Limit)</p>'
        f'<ul>{"".join(rows)}</ul>'
        '<p class="hs-hbars__src">Source: verified analysis/trends/*.json · Deterministic count, zero invented figures</p>'
        "</div>"
    )


def chart_figure(svg: str, n: int, caption: str, label: str) -> str:
    if label not in LABELS_OK:
        raise ValueError(f"evidence label {label!r} is not one of {LABELS_OK}")
    return (
        f'<figure class="hk-figure hs-chartfig">{svg}'
        f'<figcaption class="hk-figplate"><b class="hk-figplate__n">FIG. {n}</b>'
        f'<span class="hk-figplate__t">{html.escape(caption)}</span>'
        f'<span class="hk-pill hk-label" data-hk-label>{html.escape(label)}</span></figcaption></figure>'
    )


LABEL_HEAD = (
    '<link rel="stylesheet" href="{p}house-kit/components.css" />\n'
    '  <link rel="stylesheet" href="{p}house-kit/premium.css" />\n'
    '  <link rel="stylesheet" href="{p}house-kit/drawkit/drawkit.css" />\n'
    '  <script src="{p}house-kit/premium.js"></script>\n'
    '  <script src="{p}house-kit/components.js" defer></script>'
)


def kit_head(prefix: str = "") -> str:
    """The kit pieces a page with drawings needs (tokens and fonts come in through signal-desk-theme.css)."""
    return LABEL_HEAD.format(p=prefix)
