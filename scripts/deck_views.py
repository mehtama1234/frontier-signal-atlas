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


def _slide_visual(slide: dict[str, Any], deck: dict[str, Any], limit_counts: dict[str, int],
                  labs: list[dict[str, Any]], n: int) -> str:
    kind = (slide.get("visual") or {}).get("kind", "")
    if kind in ("limit_chart", "limit_bars"):
        return limit_figure(limit_counts, n, None)
    if kind == "lab_chart":
        lab = next((l for l in labs if l.get("lab_id") == deck.get("lab_id")), None)
        return lab_figure(lab, n, focus=False) if lab else all_labs_figure(labs, n)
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
