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
  <h3 style="color:#fff;margin:0 0 0.6rem;font-size:1.05rem;">What This Presentation Does NOT Claim</h3>
  <ul style="margin:0;padding-left:1.1rem;font-size:0.88rem;line-height:1.6;">
    <li>Zero-GPU simulations verify causal mechanisms, not cluster wall-clock speedups.</li>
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
    <div style="font-size:0.72rem;text-transform:uppercase;color:#5eead4;font-weight:700;">AFTER · FIRST-PRINCIPLES WALL MAP</div>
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
    hero = f"""<p class="eyebrow">First-Principles Publication Series · Zero Clichés · Zero Unanchored Jargon</p>
<h1>Plain-Language First-Principles Whitepapers ({len(whitepapers)} Guides)</h1>
<p class="lede">Every whitepaper starts in plain everyday words, explains why the problem is hard, climbs 5 explicit Whys down to one of the 6 fundamental limits, triangulates Academia vs. Industrial Lab vs. Industry, and pairs custom 2.5D isometric plates with deterministic Zero-GPU lab evidence.</p>
<div class="stats">
  <div class="stat"><strong>{len(whitepapers)}</strong><span>Complete whitepapers</span></div>
  <div class="stat"><strong>100%</strong><span>Coverage of 20 themes &amp; 94 trends</span></div>
  <div class="stat"><strong>5 Whys</strong><span>Explicit causal chain per topic</span></div>
  <div class="stat"><strong>2.5D Plates</strong><span>Custom isometric diagrams + charts</span></div>
</div>"""

    cards = []
    for wp in whitepapers:
        tcnt = len(wp.get("trends", [])) if wp["code"] != "WP-00" else wp.get("stats", {}).get("trends", 94)
        svg = (
            svg_limit_distribution_chart(limit_counts)
            if wp["code"] == "WP-00"
            else render_pillar_25d(wp["pillar_slug"])
        )
        cards.append(f"""<article class="card" style="display:flex;flex-direction:column;gap:0.65rem;">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
    <span class="chip maturity">{esc(wp['code'])}</span>
    <span class="chip limit">{esc(wp['fundamental_limit'].replace('_', ' '))}</span>
  </div>
  <h3 style="margin:0;"><a href="whitepapers/{esc(wp['slug'])}.html">{esc(wp['title'])}</a></h3>
  <p style="margin:0;font-size:0.88rem;color:var(--muted);">{esc(wp['question_and_purpose'])}</p>
  <div style="margin:0.2rem 0;">{svg}</div>
  <p style="margin:0;font-size:0.86rem;"><strong>Why it works:</strong> {esc(wp['why_sota_works'][:190])}</p>
  <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;font-size:0.8rem;padding-top:0.5rem;border-top:1px solid var(--border);font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;">
    <span>{tcnt} pinned trends · <a href="pdf/whitepapers/{esc(wp['slug'])}.pdf" target="_blank" rel="noopener"><strong>PDF</strong></a></span>
    <a href="whitepapers/{esc(wp['slug'])}.html"><strong>Read Whitepaper &rarr;</strong></a>
  </div>
</article>""")

    body = f"""<div class="panel" style="margin-bottom:1.2rem;border-left:4px solid var(--teal);">
  <p class="eyebrow">New Here? Start With Zero Background</p>
  <p style="margin:0.2rem 0 0;">You do not need an AI or math background to read any whitepaper below. Each paper begins with everyday words, explains why a problem happens, walks through 5 plain <em>Why?</em> questions down to a physical limit, shows a 2.5D diagram, and lists the exact test that could prove the claim wrong. Every draft stays marked <code>claims_allowed: false</code> until a human finishes checking it.</p>
</div>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:1rem;margin-bottom:1.6rem;">
  <div>{svg_limit_distribution_chart(limit_counts)}</div>
  <div>{svg_lab_verification_chart(labs)}</div>
</div>
<div class="grid">{"".join(cards)}</div>"""
    return shell_fn("First-Principles Whitepapers", "whitepapers", hero, body, depth=0)


def build_whitepaper_detail(
    wp: dict[str, Any],
    limit_counts: dict[str, int],
    labs: list[dict[str, Any]],
    shell_fn: Callable[..., str],
) -> str:
    hero = f"""<p class="eyebrow">{esc(wp['code'])} · Plain-Language Whitepaper · {esc(wp['fundamental_limit'].replace('_', ' ').title())}</p>
<h1>{esc(wp['title'])}</h1>
<p class="lede">{esc(wp['subtitle'])}</p>
<div style="display:flex;flex-wrap:wrap;gap:0.6rem;margin-top:0.8rem;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;">
  <a class="pill" style="background:#a64b2a;color:#fffdf9;border-color:#d6987a;font-weight:700;" href="../pdf/whitepapers/{esc(wp['slug'])}.pdf" target="_blank" rel="noopener">Download PDF</a>
  <button class="btn" style="background:transparent;color:#faf6f0;border:1px solid rgba(250,246,240,0.45);" onclick="window.print()">Print Page</button>
  <a class="pill" href="../whitepapers.html">&larr; All Whitepapers</a>
  <a class="pill" href="../decks.html">Conference Decks &rarr;</a>
</div>"""

    everyday = "".join(f'<span class="chip">{esc(w)}</span> ' for w in wp.get("everyday_words", []))
    five_whys_html = "".join(
        f"""<div class="panel" style="margin:0.55rem 0;border-left:4px solid var(--accent);">
  <div class="eyebrow">Rung {item['step']} of 5</div>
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
        lab_html = f"""<h2>5. Deterministic Zero-GPU Verification Evidence</h2>
<div class="panel">
  <p><strong>Lab:</strong> <code>{esc(lab.get('lab_id', ''))}</code> · <strong>Takeaway:</strong> {esc(lab.get('takeaway', ''))}</p>
  <div class="table-wrap"><table><thead><tr><th>Measured Metric</th><th>Verified Value</th></tr></thead><tbody>{m_rows}</tbody></table></div>
</div>"""

    trends_html = ""
    if wp.get("trends"):
        t_rows = "".join(
            f"""<tr>
  <td><strong><a href="../trends/{esc(t['slug'])}.html">{esc(t['title'])}</a></strong><br/><span class="chip limit">{esc(t['fundamental_limit'])}</span> <span class="chip maturity">{esc(t['maturity'])}</span></td>
  <td>{esc(t['academia_signal'])}</td>
  <td>{esc(t['industrial_lab_signal'])}</td>
  <td>{esc(t['industry_signal'])}</td>
  <td>{esc(t['gap_diagnosis'])}</td>
</tr>"""
            for t in wp["trends"]
        )
        trends_html = f"""<h2>6. Three-Angle Reality Check ({len(wp['trends'])} Source-Pinned Trends)</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Trend &amp; Limit</th><th>Academia</th><th>Industrial Lab</th><th>Industry Reality</th><th>Gap Between Research &amp; Real Systems</th></tr></thead>
  <tbody>{t_rows}</tbody>
</table></div>"""
    elif wp.get("pillar_summaries"):
        p_rows = "".join(
            f"""<tr>
  <td><strong>{esc(p['code'])}</strong></td>
  <td><a href="{esc(p['slug'])}.html"><strong>{esc(p['title'])}</strong></a></td>
  <td><span class="chip limit">{esc(p['fundamental_limit'])}</span></td>
  <td>{p['trend_count']}</td>
  <td>{esc(p['north_star_name'])}</td>
</tr>"""
            for p in wp["pillar_summaries"]
        )
        trends_html = f"""<h2>5. All 8 Pillar Whitepapers Covered in This Guide</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Code</th><th>Pillar Whitepaper</th><th>Binding Wall</th><th>Trends</th><th>Platform North Star</th></tr></thead>
  <tbody>{p_rows}</tbody>
</table></div>"""

    prov_rows = "".join(
        f"<tr><td><code>{esc(s['path'])}</code></td><td><code>{esc(s['sha256'][:16])}...</code></td><td><code>{esc(s['inspection_scope'])}</code></td></tr>"
        for s in wp.get("sources", [])
    )

    wl = wp["why_ladder"]
    body = f"""<div class="banner"><strong>Plain-Language Guide (Zero Background Needed):</strong> <code>review_status: {esc(wp['review_status'])}</code> · <code>claims_allowed: false</code> · Platform North Star: <strong>{esc(wp['north_star_name'])}</strong></div>
<div class="panel" style="background:#efe7dc;border-color:#c9b8a3;margin-bottom:1.1rem;">
  <div class="eyebrow">New Here? Plain-English Starting Guide (Zero Background Needed)</div>
  <p style="margin:0.35rem 0 0;font-size:0.93rem;">You do not need an AI or math background to read this paper. Section 1 explains the real-world puzzle in everyday words, Section 2 shows it as a 2.5D diagram, Section 4 asks <em>Why?</em> five times to reach the underlying physical or human wall, and Sections 5–6 show the verified tests and source hashes.</p>
</div>
<h2>1. Plain-Language Executive Brief (Everyday Words First)</h2>
<div class="panel">
  <p style="margin-top:0;"><strong>Everyday words:</strong> {everyday}</p>
  <p><strong>Core Question:</strong> {esc(wp['question_and_purpose'])}</p>
  <p style="margin-bottom:0;">{esc(wp['plain_language_brief'])}</p>
</div>

<h2>2. Custom 2.5D Diagrams &amp; Direct Mechanics</h2>
{plates}

<h2>3. First-Principles Diagnosis: Problem, Challenge &amp; Mechanism</h2>
<div class="grid">
  <div class="card"><div class="eyebrow">Why It Is a Problem</div><p>{esc(wp['why_it_is_a_problem'])}</p></div>
  <div class="card"><div class="eyebrow">Why It Is Challenging</div><p>{esc(wp['why_it_is_challenging'])}</p></div>
  <div class="card"><div class="eyebrow">Why the Modern Fix Works</div><p>{esc(wp['why_sota_works'])}</p></div>
</div>

<h2>4. Deep 5-Whys Chain (Down to the Hard Limit)</h2>
{five_whys_html}

<div class="grid" style="margin-top:1.2rem;">
  <div class="card">
    <div class="eyebrow">Exact Scope &amp; Where This Rule Stops (No Analogies)</div>
    <p><strong>Direct Physical Reality:</strong> {esc(wl['simple_picture'])}</p>
    <p><strong>Where This Rule Stops:</strong> {esc(wp.get('answer_changing_condition') or wl['disproof_test'])}</p>
  </div>
  <div class="card">
    <div class="eyebrow">What Would Prove This Wrong (Disproof Test)</div>
    <p><strong>Direct Cause:</strong> {esc(wl['why_it_helps'])}</p>
    <p><strong>Disproof Test:</strong> {esc(wl['disproof_test'])}</p>
  </div>
</div>"""

    fut = wp.get("future_3_to_5_years") or {}
    future_html = (
        f"""<h2>5. Where the Field Is Headed (Next 3 to 5 Years)</h2>
<div class="grid">
  <div class="card"><div class="eyebrow">Next 12 Months (Year 1)</div><p>{esc(fut.get('year_1', ''))}</p></div>
  <div class="card"><div class="eyebrow">By Year 3</div><p>{esc(fut.get('year_3', ''))}</p></div>
  <div class="card"><div class="eyebrow">By Year 5</div><p>{esc(fut.get('year_5', ''))}</p></div>
  <div class="card" style="border-left:4px solid var(--accent);"><div class="eyebrow">What Could Stall Progress</div><p>{esc(fut.get('what_could_stall_it', ''))}</p></div>
</div>"""
        if fut
        else ""
    )

    comm = wp.get("commercial_opportunities") or {}
    commercial_html = (
        f"""<h2>6. Commercial Opportunities &amp; Who Pays</h2>
<div class="grid">
  <div class="card"><div class="eyebrow">Who Pays</div><p>{esc(comm.get('who_pays', ''))}</p></div>
  <div class="card"><div class="eyebrow">Real Budget Pain</div><p>{esc(comm.get('budget_pain', ''))}</p></div>
  <div class="card" style="border-left:4px solid var(--teal);"><div class="eyebrow">Defensible Product Wedge</div><p>{esc(comm.get('defensible_wedge', ''))}</p></div>
  <div class="card"><div class="eyebrow">Build-vs-Buy Trap &amp; Business Model</div><p><strong>Trap:</strong> {esc(comm.get('build_vs_buy_trap', ''))}</p><p style="margin-bottom:0;"><strong>Model:</strong> {esc(comm.get('business_model', ''))}</p></div>
</div>"""
        if comm
        else ""
    )

    body = body + f"""

{future_html}
{commercial_html}
{lab_html}
{trends_html}
{f'''<h2>7. Where the Field Is Headed (Next 3–5 Years: 2026–2031)</h2>
<div class="grid">
  <div class="card"><div class="eyebrow">What Changes First (2027–2028)</div><p>{esc(wp["outlook_3_to_5_years"]["what_changes_2027_2028"])}</p></div>
  <div class="card"><div class="eyebrow">Next Bottleneck (2028–2030)</div><p>{esc(wp["outlook_3_to_5_years"]["next_bottleneck_2028_2030"])}</p></div>
  <div class="card"><div class="eyebrow">What Stays Hard Through 2031</div><p>{esc(wp["outlook_3_to_5_years"]["what_stays_hard_through_2031"])}</p></div>
  <div class="card"><div class="eyebrow">Everyday 2031 Picture</div><p>{esc(wp["outlook_3_to_5_years"]["horizon_2031_picture"])}</p></div>
</div>''' if wp.get("outlook_3_to_5_years") else ''}
{f'''<h2>8. Commercial Opportunities &amp; Market Map</h2>
<div class="grid">
  <div class="card"><div class="eyebrow">Who Buys</div><p>{esc(wp["commercial_opportunities"]["who_buys"])}</p></div>
  <div class="card"><div class="eyebrow">Winning Product Categories</div><p>{esc(wp["commercial_opportunities"]["winning_products"])}</p></div>
  <div class="card"><div class="eyebrow">Durable Moat vs. Commodity</div><p>{esc(wp["commercial_opportunities"]["moat_vs_commodity"])}</p></div>
  <div class="card"><div class="eyebrow">How Buyers Measure Value</div><p>{esc(wp["commercial_opportunities"]["value_driver"])}</p></div>
</div>''' if wp.get("commercial_opportunities") else ''}

<h2>Pinned Source Files (SHA-256 Fingerprints)</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Pinned Source</th><th>SHA-256</th><th>Inspection Scope</th></tr></thead>
  <tbody>{prov_rows}</tbody>
</table></div>"""
    return shell_fn(f"{wp['code']} · {wp['title']}", "whitepapers", hero, body, depth=1)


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
    north_stars = proto_data.get("north_stars_covered", [])
    hero = f"""<p class="eyebrow">Executable Collision Bet Reference Tools · Zero External API / GPU Dependencies</p>
<h1>Platform OS Reference Prototypes ({proto_data.get('passed', len(protos))}/{len(protos)} PASS · {len(north_stars)}/5 North Stars)</h1>
<p class="lede">Every Platform OS North Star ships with a real, runnable Python CLI reference tool backed by deterministic SHA-256 execution receipts and pytest verification. Run any tool locally on a laptop in under one second.</p>
<div class="stats">
  <div class="stat"><strong>{proto_data.get('passed', len(protos))} / {len(protos)}</strong><span>Passing standalone prototypes</span></div>
  <div class="stat"><strong>{len(north_stars)} / 5</strong><span>Platform OS North Stars</span></div>
  <div class="stat"><strong>SHA-256</strong><span>Sealed execution receipts</span></div>
  <div class="stat"><strong>Zero GPU</strong><span>Pure Python stdlib CLIs</span></div>
</div>"""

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
    <span class="chip maturity">{esc(p['north_star'])} · {esc(p['status'])}</span>
    <span class="chip limit">{esc(p['fundamental_limit'].replace('_', ' '))}</span>
  </div>
  <h3 style="margin:0;">{esc(p['prototype_id'].replace('_', ' ').title())}</h3>
  <p style="margin:0;font-size:0.88rem;">{esc(p['takeaway'])}</p>
  <div>{render_pillar_25d(pillar)}</div>
  <pre style="margin:0;padding:0.55rem 0.7rem;background:#131824;color:#7dd3fc;border-radius:6px;font-size:0.78rem;overflow-x:auto;"><code>{esc(p['cli_command'])}</code></pre>
  <div style="margin-top:auto;display:flex;justify-content:space-between;font-size:0.76rem;color:var(--muted);font-family:ui-monospace,monospace;">
    <span>bet: {esc(p['bet_slug'][:34])}</span>
    <span>sha256: {esc(p['receipt_sha256'])}</span>
  </div>
</article>""")

    body = f"""<div class="banner"><strong>Run All 7 Prototypes Locally:</strong> <code>python3 prototypes/run_all_prototypes.py</code> &amp; <code>pytest platform/backend/tests/test_prototypes.py</code>. All claims remain <code>draft_awaiting_meaning_review</code> (<code>claims_allowed: false</code>).</div>
<div class="panel" style="background:#efe7dc;border-color:#c9b8a3;margin-bottom:1.1rem;">
  <div class="eyebrow">New Here? Plain-English Starting Guide (Zero Background Needed)</div>
  <p style="margin:0.35rem 0 0;font-size:0.93rem;">Each card below is a small, self-contained Python program you can run on a normal laptop with no special AI chips. Each tool proves one real-world failure wall—like memory-wire slowdowns, unsafe tool permissions, or robot crashes—and prints a tamper-evident SHA-256 receipt you can verify yourself.</p>
</div>
<div class="grid">{"".join(cards)}</div>"""
    return shell_fn("Platform Prototypes", "prototypes", hero, body, depth=0)

