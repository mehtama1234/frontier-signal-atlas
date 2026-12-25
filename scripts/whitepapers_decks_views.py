#!/usr/bin/env python3
"""Static GitHub Pages builders for First-Principles Whitepapers and Conference Slide Decks.

Zero external CDN dependencies. Embeds custom 2.5D isometric SVG plates and
verified quantitative SVG charts directly into HTML with print-to-PDF support.
"""
from __future__ import annotations

import html
import json
from typing import Any, Callable

from iso25d_illustrations import (
    render_limit_25d,
    render_pillar_25d,
    svg_lab_verification_chart,
    svg_limit_distribution_chart,
)


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _visual_svg(
    visual: dict[str, str],
    limit_counts: dict[str, int],
    labs: list[dict[str, Any]],
) -> str:
    kind = visual.get("kind", "")
    key = visual.get("key", "")
    if kind == "iso25d_limit":
        return render_limit_25d(key)
    if kind == "iso25d_pillar":
        return render_pillar_25d(key)
    if kind == "limit_chart":
        return svg_limit_distribution_chart(limit_counts)
    if kind == "lab_chart":
        return svg_lab_verification_chart(labs)
    if kind == "does_not_show":
        return """<div style="background:#1c1614;border:1px solid rgba(248,113,113,0.45);border-radius:10px;padding:1.25rem;color:#fde8e8;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;">
  <div style="font-size:0.74rem;text-transform:uppercase;letter-spacing:0.08em;color:#fca5a5;font-weight:700;margin-bottom:0.5rem;">HONEST BOUNDARY · SIGNAL-DESK GATE</div>
  <h3 style="color:#fbf8f2;margin:0 0 0.6rem;font-size:1.05rem;">What This Presentation Does NOT Claim</h3>
  <ul style="margin:0;padding-left:1.1rem;font-size:0.88rem;line-height:1.6;">
    <li>Standalone laptop simulations verify causal mechanisms, not cluster wall-clock speedups.</li>
    <li>All drafts stay at <code>claims_allowed: false</code> until Human Meaning Review.</li>
    <li>No unverified numbers, private benchmarks, or hidden future claims.</li>
  </ul>
</div>"""
    if kind == "before_after":
        return """<div style="display:grid;grid-template-columns:1fr 1fr;gap:0.75rem;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;">
  <div style="background:#261b18;border:1px solid rgba(248,113,113,0.38);border-radius:10px;padding:1rem;color:#f8fafc;">
    <div style="font-size:0.72rem;text-transform:uppercase;color:#fca5a5;font-weight:700;">BEFORE · SURFACE GUESSING</div>
    <p style="font-size:0.86rem;line-height:1.5;margin:0.5rem 0 0;">Throw bigger models at vague symptoms, trust soft proxy scores, and discover silent failures in live production.</p>
  </div>
  <div style="background:#112322;border:1px solid rgba(45,212,191,0.45);border-radius:10px;padding:1rem;color:#f8fafc;">
    <div style="font-size:0.72rem;text-transform:uppercase;color:#d6c3ae;font-weight:700;">AFTER · FIRST-PRINCIPLES WALL MAP</div>
    <p style="font-size:0.86rem;line-height:1.5;margin:0.5rem 0 0;">Name the binding wall, pair with a hard verifier / byte cut / safety fence, and test every claim against an explicit disproof rule.</p>
  </div>
</div>"""
    return render_pillar_25d(key if key != "master" else "verifiable-reasoning-and-data-flywheels")


def build_whitepapers_index(
    whitepapers: list[dict[str, Any]],
    limit_counts: dict[str, int],
    labs: list[dict[str, Any]],
    shell_fn: Callable[..., str],
) -> str:
    hero = """<p class="eyebrow">Deep Field Guides</p>
<h1>Six Hard Limits That Explain Why Modern AI Breaks — and What Actually Fixes Them</h1>
<p class="lede">Why fast chips sit idle, why extra thinking time backfires under loose judges, why polite assistants still leak data, and where real value moves over the next five years.</p>"""

    cards = []
    for wp in whitepapers:
        svg = (
            svg_limit_distribution_chart(limit_counts)
            if wp["code"] == "WP-00"
            else render_pillar_25d(wp["pillar_slug"])
        )
        cards.append(f"""<article class="card" style="display:flex;flex-direction:column;gap:0.65rem;">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
    <span class="chip limit">{esc(wp['fundamental_limit'].replace('_', ' '))}</span>
  </div>
  <h3 style="margin:0;"><a href="whitepapers/{esc(wp['slug'])}.html">{esc(wp['title'])}</a></h3>
  <p style="margin:0;font-size:0.88rem;color:var(--muted);">{esc(wp['question_and_purpose'])}</p>
  <div style="margin:0.2rem 0;">{svg}</div>
  <p style="margin:0;font-size:0.86rem;"><strong>What works today:</strong> {esc(wp['why_sota_works'][:190])}</p>
  <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;font-size:0.8rem;padding-top:0.5rem;border-top:1px solid var(--border);font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;">
    <a href="pdf/whitepapers/{esc(wp['slug'])}.pdf" target="_blank" rel="noopener"><strong>Download PDF</strong></a>
    <a href="whitepapers/{esc(wp['slug'])}.html"><strong>Read &rarr;</strong></a>
  </div>
</article>""")

    body = f"""<div class="grid">{"".join(cards)}</div>"""
    return shell_fn("Whitepapers", "whitepapers", hero, body, depth=0)


def build_whitepaper_detail(
    wp: dict[str, Any],
    limit_counts: dict[str, int],
    labs: list[dict[str, Any]],
    shell_fn: Callable[..., str],
) -> str:
    from editorial_headers import get_wp_sections

    sec = get_wp_sections(wp.get("pillar_slug", "master-six-walls"))

    def sec_hdr(key: str) -> str:
        h, sub = sec[key]
        return f"""<h2 style="margin-top:2rem;margin-bottom:0.25rem;">{esc(h)}</h2>
<p style="margin:0 0 0.85rem;color:var(--muted);font-size:0.95rem;">{esc(sub)}</p>"""

    hero = f"""<p class="eyebrow">Whitepaper · {esc(wp['fundamental_limit'].replace('_', ' ').title())}</p>
<h1>{esc(wp['title'])}</h1>
<p class="lede">{esc(wp['subtitle'])}</p>
<div style="display:flex;flex-wrap:wrap;gap:0.6rem;margin-top:0.8rem;font-family:var(--font-ui,Inter,system-ui,sans-serif);">
  <a class="pill" style="background:#9b4019;color:#fbf8f2;border-color:#9b4019;font-weight:700;" href="../pdf/whitepapers/{esc(wp['slug'])}.pdf" target="_blank" rel="noopener">Download PDF</a>
  <button class="pill" style="background:#fbf8f2;color:#211a16;border:1px solid #dccfba;cursor:pointer;" onclick="window.print()">Print Page</button>
  <a class="pill" href="../whitepapers.html">&larr; All Whitepapers</a>
  <a class="pill" href="../decks.html">Slide Decks &rarr;</a>
</div>"""

    five_whys_html = "".join(
        f"""<div class="panel" style="margin:0.55rem 0;border-left:4px solid var(--accent);">
  <div class="eyebrow">Why {item['step']}</div>
  <strong>{esc(item['question'])}</strong>
  <p style="margin:0.35rem 0 0;">{esc(item['answer'])}</p>
</div>"""
        for item in wp.get("five_whys", [])
    )

    plates = (
        f"""<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:1rem;margin:1rem 0;">
  <div>{svg_limit_distribution_chart(limit_counts)}</div>
  <div>{svg_lab_verification_chart(labs)}</div>
</div>"""
        if wp["code"] == "WP-00"
        else f"""<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:1rem;margin:1rem 0;">
  <div>{render_pillar_25d(wp['pillar_slug'])}</div>
  <div>{render_limit_25d(wp['fundamental_limit'])}</div>
</div>"""
    )

    lab_html = ""
    if wp.get("lab_verification"):
        lab = wp["lab_verification"]
        m_rows = "".join(
            f"<tr><td><code>{esc(k)}</code></td><td><strong>{esc(v)}</strong></td></tr>"
            for k, v in (lab.get("metrics") or {}).items()
        )
        lab_html = f"""{sec_hdr('verification')}
<div class="panel">
  <p><strong>Takeaway:</strong> {esc(lab.get('takeaway', ''))}</p>
  <div class="table-wrap"><table><thead><tr><th>Metric</th><th>Result</th></tr></thead><tbody>{m_rows}</tbody></table></div>
</div>"""

    trends_html = ""
    if wp.get("trends"):
        t_rows = "".join(
            f"""<tr>
  <td><strong><a href="../trends/{esc(t['slug'])}.html">{esc(t['title'])}</a></strong></td>
  <td>{esc(t['academia_signal'])}</td>
  <td>{esc(t['industrial_lab_signal'])}</td>
  <td>{esc(t['industry_signal'])}</td>
  <td>{esc(t['gap_diagnosis'])}</td>
</tr>"""
            for t in wp["trends"]
        )
        trends_html = f"""{sec_hdr('reality')}
<div class="table-wrap"><table>
  <thead><tr><th>Topic</th><th>Academia</th><th>Industrial Lab</th><th>Real-World Deployment</th><th>Open Gap</th></tr></thead>
  <tbody>{t_rows}</tbody>
</table></div>"""
    elif wp.get("pillar_summaries"):
        p_rows = "".join(
            f"""<tr>
  <td><a href="{esc(p['slug'])}.html"><strong>{esc(p['title'])}</strong></a></td>
  <td><span class="chip limit">{esc(p['fundamental_limit'].replace('_', ' '))}</span></td>
</tr>"""
            for p in wp["pillar_summaries"]
        )
        trends_html = f"""{sec_hdr('reality')}
<div class="table-wrap"><table>
  <thead><tr><th>Whitepaper</th><th>Core Bottleneck</th></tr></thead>
  <tbody>{p_rows}</tbody>
</table></div>"""

    prov_rows = "".join(
        f"<tr><td><code>{esc(s['path'])}</code></td><td><code>{esc(s['sha256'][:16])}...</code></td></tr>"
        for s in wp.get("sources", [])
    )

    wl = wp["why_ladder"]
    body = f"""{sec_hdr('core')}
<div class="panel">
  <p style="margin-top:0;"><strong>The Question:</strong> {esc(wp['question_and_purpose'])}</p>
  <p style="margin-bottom:0;">{esc(wp['plain_language_brief'])}</p>
</div>

{sec_hdr('visual')}
{plates}

{sec_hdr('diagnosis')}
<div class="grid">
  <div class="card"><div class="eyebrow">Why It Is a Problem</div><p>{esc(wp['why_it_is_a_problem'])}</p></div>
  <div class="card"><div class="eyebrow">Why It Is Hard</div><p>{esc(wp['why_it_is_challenging'])}</p></div>
  <div class="card"><div class="eyebrow">What Works Today</div><p>{esc(wp['why_sota_works'])}</p></div>
</div>

{sec_hdr('whys')}
{five_whys_html}

{sec_hdr('boundary')}
<div class="grid" style="margin-top:0.8rem;">
  <div class="card">
    <div class="eyebrow">Where This Rule Stops</div>
    <p><strong>Physical Reality:</strong> {esc(wl['simple_picture'])}</p>
    <p><strong>Boundary:</strong> {esc(wp.get('answer_changing_condition') or wl['disproof_test'])}</p>
  </div>
  <div class="card">
    <div class="eyebrow">What Would Prove This Wrong</div>
    <p><strong>Direct Cause:</strong> {esc(wl['why_it_helps'])}</p>
    <p><strong>Test:</strong> {esc(wl['disproof_test'])}</p>
  </div>
</div>"""

    fut = wp.get("future_3_to_5_years") or {}
    future_html = (
        f"""{sec_hdr('outlook')}
<div class="grid">
  <div class="card"><div class="eyebrow">Year 1</div><p>{esc(fut.get('year_1', ''))}</p></div>
  <div class="card"><div class="eyebrow">By Year 3</div><p>{esc(fut.get('year_3', ''))}</p></div>
  <div class="card"><div class="eyebrow">By Year 5</div><p>{esc(fut.get('year_5', ''))}</p></div>
  <div class="card" style="border-left:4px solid var(--accent);"><div class="eyebrow">What Could Stall Progress</div><p>{esc(fut.get('what_could_stall_it', ''))}</p></div>
</div>"""
        if fut
        else ""
    )

    comm = wp.get("commercial_opportunities") or {}
    commercial_html = (
        f"""{sec_hdr('commercial')}
<div class="grid">
  <div class="card"><div class="eyebrow">Who Pays</div><p>{esc(comm.get('who_pays', ''))}</p></div>
  <div class="card"><div class="eyebrow">Budget Pain</div><p>{esc(comm.get('budget_pain', ''))}</p></div>
  <div class="card" style="border-left:4px solid #9e4222;"><div class="eyebrow">Product Wedge</div><p>{esc(comm.get('defensible_wedge', ''))}</p></div>
  <div class="card"><div class="eyebrow">Business Model</div><p><strong>Trap:</strong> {esc(comm.get('build_vs_buy_trap', ''))}</p><p style="margin-bottom:0;"><strong>Model:</strong> {esc(comm.get('business_model', ''))}</p></div>
</div>"""
        if comm
        else ""
    )

    body = body + f"""

{future_html}
{commercial_html}
{lab_html}
{trends_html}
{f'''{sec_hdr('outlook')}
<div class="grid">
  <div class="card"><div class="eyebrow">What Changes First (2027–2028)</div><p>{esc(wp["outlook_3_to_5_years"]["what_changes_2027_2028"])}</p></div>
  <div class="card"><div class="eyebrow">Next Bottleneck (2028–2030)</div><p>{esc(wp["outlook_3_to_5_years"]["next_bottleneck_2028_2030"])}</p></div>
  <div class="card"><div class="eyebrow">What Stays Hard Through 2031</div><p>{esc(wp["outlook_3_to_5_years"]["what_stays_hard_through_2031"])}</p></div>
  <div class="card"><div class="eyebrow">Everyday 2031 Picture</div><p>{esc(wp["outlook_3_to_5_years"]["horizon_2031_picture"])}</p></div>
</div>''' if wp.get("outlook_3_to_5_years") else ''}
{f'''{sec_hdr('commercial')}
<div class="grid">
  <div class="card"><div class="eyebrow">Who Buys</div><p>{esc(wp["commercial_opportunities"]["who_buys"])}</p></div>
  <div class="card"><div class="eyebrow">Winning Product Categories</div><p>{esc(wp["commercial_opportunities"]["winning_products"])}</p></div>
  <div class="card"><div class="eyebrow">Lasting Advantage vs. Commodity</div><p>{esc(wp["commercial_opportunities"]["moat_vs_commodity"])}</p></div>
  <div class="card"><div class="eyebrow">How Buyers Measure Value</div><p>{esc(wp["commercial_opportunities"]["value_driver"])}</p></div>
</div>''' if wp.get("commercial_opportunities") else ''}

<h2>Sources</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Source File</th><th>Fingerprint</th></tr></thead>
  <tbody>{prov_rows}</tbody>
</table></div>
<p style="font-size:0.84rem;color:var(--muted);margin-top:0.8rem;">Draft under human review.</p>"""
    return shell_fn(wp["title"], "whitepapers", hero, body, depth=1)


def build_decks_index(
    decks: list[dict[str, Any]],
    limit_counts: dict[str, int],
    shell_fn: Callable[..., str],
) -> str:
    """site/decks.html, drawn in the house style by scripts/deck_views.py."""
    from deck_pages import earlier_decks, topic_deck_list
    from deck_views import build_index

    return build_index(decks, earlier_decks(), topic_deck_list(prefix="decks/topics/"), shell_fn)


def build_deck_presenter(
    deck: dict[str, Any],
    limit_counts: dict[str, int],
    labs: list[dict[str, Any]],
) -> str:
    """One presenter deck page (site/decks/<slug>.html), drawn in the house style by scripts/deck_views.py."""
    from deck_views import build_presenter

    return build_presenter(deck, limit_counts, labs)


def build_prototypes_page(
    proto_data: dict[str, Any],
    shell_fn: Callable[..., str],
) -> str:
    protos = proto_data.get("prototypes", [])
    hero = """<p class="eyebrow">Interactive Proof</p>
<h1>See Each Failure Happen Yourself on Any Laptop</h1>
<p class="lede">Small, standalone Python programs that reproduce the exact bottlenecks — memory wire slowdowns, bypassed prompt defenses, contact robot jams, and false statistical alarms — right in front of you.</p>"""

    ns_to_pillar = {
        "atlas-os": "information-convexity-causality-and-quorum-ops",
        "fabric-os": "memory-bandwidth-serving-and-hardware-codesign",
        "agent-os": "ai-native-software-factories-and-vericoding",
        "world-action-os": "world-models-and-embodied-physical-control",
        "autonomous-science-os": "geometry-invariants-and-scientific-discovery",
    }

    cards = []
    for p in protos:
        pillar = ns_to_pillar.get(p["north_star"], "verifiable-reasoning-and-data-flywheels")
        cards.append(f"""<article class="card" style="display:flex;flex-direction:column;gap:0.65rem;">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
    <span class="chip limit">{esc(p['fundamental_limit'].replace('_', ' '))}</span>
  </div>
  <h3 style="margin:0;">{esc(p['prototype_id'].replace('_', ' ').title())}</h3>
  <p style="margin:0;font-size:0.88rem;">{esc(p['takeaway'])}</p>
  <div>{render_pillar_25d(pillar)}</div>
  <pre style="margin:0;padding:0.55rem 0.7rem;background:#261a14;color:#f5ede0;border-radius:6px;font-size:0.78rem;overflow-x:auto;"><code>{esc(p['cli_command'])}</code></pre>
</article>""")

    body = f"""<div class="grid">{"".join(cards)}</div>
<p style="font-size:0.84rem;color:var(--muted);margin-top:1.2rem;">Run locally with <code>python3 prototypes/run_all_prototypes.py</code>. Drafts under human review.</p>"""
    return shell_fn("Prototypes", "prototypes", hero, body, depth=0)

