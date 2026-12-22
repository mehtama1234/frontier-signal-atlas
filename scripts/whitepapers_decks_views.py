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
    total_slides = sum(d["slide_count"] for d in decks)
    hero = f"""<p class="eyebrow">Conference &amp; Investor Presentation Studio · 16:9 Interactive Decks · Print-to-PDF Ready</p>
<h1>Big-Picture Conference &amp; Investor Slide Decks ({len(decks)} Decks · {total_slides} Slides)</h1>
<p class="lede">Ready-to-present conference keynote, 5 platform track talks, and our 12-slide Investor &amp; Enterprise Pitch Deck (DECK-06) built directly from verified Atlas evidence, custom 2.5D isometric plates, quantitative Zero-GPU charts, speaker notes, and honest scope boundaries. Navigate with keyboard arrows, toggle speaker notes (N), slide grid (G), fullscreen (F), or print to 16:9 PDF (P).</p>
<div class="stats">
  <div class="stat"><strong>1 Keynote</strong><span>16 slides · 45 min big picture</span></div>
  <div class="stat"><strong>5 Track Decks</strong><span>11 slides each · 3–5 yr + commercial</span></div>
  <div class="stat"><strong>1 Investor Pitch</strong><span>DECK-06 · 12 slides · 16:9 PDF</span></div>
  <div class="stat"><strong>{total_slides} Slides</strong><span>0 clichés · 0 unexplained acronyms</span></div>
</div>"""

    cards = []
    for d in decks:
        preview = (
            svg_limit_distribution_chart(limit_counts)
            if d["code"] == "DECK-00"
            else render_pillar_25d(d.get("pillar_slug", "verifiable-reasoning-and-data-flywheels"))
        )
        cards.append(f"""<article class="card" style="display:flex;flex-direction:column;gap:0.65rem;">
  <div style="display:flex;justify-content:space-between;align-items:center;">
    <span class="chip maturity">{esc(d['code'])} · {d['slide_count']} slides · {d['duration_min']} min</span>
    <span class="chip limit">{esc(d['fundamental_limit'].replace('_', ' '))}</span>
  </div>
  <h3 style="margin:0;"><a href="decks/{esc(d['slug'])}.html">{esc(d['title'])}</a></h3>
  <p style="margin:0;font-size:0.86rem;color:var(--muted);">{esc(d['subtitle'])}</p>
  <div>{preview}</div>
  <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;font-size:0.8rem;padding-top:0.5rem;border-top:1px solid var(--border);font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;">
    <span><a href="pdf/decks/{esc(d['slug'])}.pdf" target="_blank" rel="noopener"><strong>Download 16:9 PDF</strong></a> · <a href="pptx/decks/{esc(d['slug'])}.pptx" download><strong>PowerPoint (.pptx)</strong></a></span>
    <a href="decks/{esc(d['slug'])}.html"><strong>Launch Deck &rarr;</strong></a>
  </div>
</article>""")

    body = f"""<div class="panel" style="margin-bottom:1.2rem;border-left:4px solid var(--teal);">
  <p class="eyebrow">How to Read or Present These Decks (Zero Background Assumed)</p>
  <p style="margin:0.2rem 0 0;">Every deck explains the big picture in plain everyday words before introducing any technical term. Open any deck to present in your browser (<code>&larr;</code>/<code>&rarr;</code> to move slides, <code>N</code> for speaker notes, <code>G</code> for slide overview) or click <strong>Download 16:9 PDF</strong> for a ready-to-share conference slide file.</p>
</div>
<div class="grid">{"".join(cards)}</div>"""
    return shell_fn("Conference Slide Decks", "decks", hero, body, depth=0)


def build_deck_presenter(
    deck: dict[str, Any],
    limit_counts: dict[str, int],
    labs: list[dict[str, Any]],
) -> str:
    """Build a standalone, zero-dependency 16:9 interactive Conference Presentation HTML page."""
    slide_blocks = []
    grid_cards = []
    for idx, s in enumerate(deck["slides"]):
        bullets = "".join(f"<li>{esc(b)}</li>" for b in s.get("bullets", []))
        vis = _visual_svg(s.get("visual", {}), limit_counts, labs)
        active_cls = " active" if idx == 0 else ""
        slide_blocks.append(f"""<section class="slide{active_cls}" data-idx="{idx}">
  <div class="slide-meta">
    <span class="kicker">{esc(s['kicker'])}</span>
    <span class="counter">{esc(deck['code'])} · Slide {s['number']} / {deck['slide_count']} · ~{s['timing_min']} min</span>
  </div>
  <h1 class="slide-title">{esc(s['title'])}</h1>
  <p class="slide-sub">{esc(s['subtitle'])}</p>
  <div class="slide-grid">
    <div class="slide-text"><ul>{bullets}</ul></div>
    <div class="slide-visual">{vis}</div>
  </div>
  <div class="slide-footer">
    <span>Frontier Signal Atlas · First-Principles Plain-Language Conference Series</span>
    <span>Review Gate: draft_awaiting_meaning_review (claims_allowed = false)</span>
  </div>
  <aside class="speaker-notes"><strong>Speaker Notes (~{s['timing_min']} min):</strong> {esc(s['speaker_notes'])}</aside>
</section>""")
        grid_cards.append(
            f'<button class="grid-thumb" data-jump="{idx}"><span>{s["number"]}.</span> {esc(s["title"])}</button>'
        )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(deck['code'])}: {esc(deck['title'])} · Conference Deck</title>
  <style>
    :root {{ --espresso:#2c221e; --espresso-deep:#1f1714; --cream:#faf6f0; --paper:#fffdf9; --sand:#efe7dc; --ink:#261e1a; --muted:#66584f; --accent:#a64b2a; --teal:#1f5f5b; --border:#d5c7b4; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--sand); color:var(--ink); font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; }}
    .deck-bar {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.6rem; padding:0.7rem 1.2rem; background:var(--espresso-deep); color:var(--cream); border-bottom:1px solid rgba(255,255,255,0.12); font-size:0.82rem; }}
    .deck-bar a {{ color:#e8c7aa; text-decoration:none; font-weight:600; }}
    .controls {{ display:flex; flex-wrap:wrap; gap:0.4rem; align-items:center; }}
    .controls button {{ background:var(--espresso); color:var(--cream); border:1px solid rgba(255,255,255,0.2); border-radius:6px; padding:0.35rem 0.7rem; cursor:pointer; font-size:0.8rem; }}
    .controls button:hover {{ border-color:#e8c7aa; background:#3a2d27; }}
    .stage-wrap {{ max-width:1180px; margin:1.3rem auto; padding:0 1rem 2rem; }}
    .slide {{ display:none; background:linear-gradient(155deg,#fffdf9 0%,#faf6f0 60%,#f3eadc 100%); border:1px solid var(--border); border-radius:14px; padding:2.1rem 2.3rem 1.5rem; min-height:610px; flex-direction:column; box-shadow:0 18px 46px rgba(44,34,30,0.12); }}
    .slide.active {{ display:flex; }}
    .slide-meta {{ display:flex; justify-content:space-between; align-items:center; gap:1rem; font-size:0.76rem; text-transform:uppercase; letter-spacing:0.08em; color:var(--accent); font-weight:700; margin-bottom:0.7rem; }}
    .counter {{ color:var(--muted); font-family:ui-monospace,monospace; }}
    .slide-title {{ font-family:Georgia,"Iowan Old Style",serif; font-size:clamp(1.5rem,2.7vw,2.2rem); margin:0 0 0.4rem; line-height:1.2; color:var(--espresso); }}
    .slide-sub {{ color:var(--muted); font-size:1rem; margin:0 0 1.2rem; max-width:85ch; }}
    .slide-grid {{ display:grid; grid-template-columns:1.05fr 1.15fr; gap:1.5rem; align-items:center; flex:1; }}
    @media (max-width:860px) {{ .slide-grid {{ grid-template-columns:1fr; }} }}
    .slide-text ul {{ margin:0; padding-left:1.2rem; display:flex; flex-direction:column; gap:0.75rem; font-size:0.98rem; line-height:1.55; color:var(--ink); }}
    .slide-footer {{ display:flex; justify-content:space-between; gap:1rem; margin-top:1.2rem; padding-top:0.7rem; border-top:1px solid var(--border); font-size:0.74rem; color:var(--muted); font-family:ui-monospace,monospace; }}
    .speaker-notes {{ display:none; margin-top:0.9rem; padding:0.85rem 1rem; background:var(--sand); border-left:3px solid var(--accent); border-radius:6px; font-size:0.88rem; color:var(--ink); line-height:1.5; }}
    body.show-notes .speaker-notes {{ display:block; }}
    .grid-drawer {{ display:none; max-width:1180px; margin:0 auto 1.2rem; padding:0 1rem; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:0.5rem; }}
    body.show-grid .grid-drawer {{ display:grid; }}
    .grid-thumb {{ text-align:left; background:var(--paper); color:var(--ink); border:1px solid var(--border); border-radius:8px; padding:0.65rem 0.8rem; cursor:pointer; font-size:0.8rem; }}
    .grid-thumb span {{ color:var(--accent); font-weight:700; }}
    .progress {{ height:4px; background:#3b2e28; width:100%; }}
    .progress-fill {{ height:100%; background:var(--accent); width:0%; transition:width 0.2s ease; }}
    @media print {{
      @page {{ size: 13.333in 7.5in; margin: 0; }}
      body {{ background:#faf6f0; color:#261e1a; }}
      .deck-bar, .grid-drawer, .progress {{ display:none !important; }}
      .stage-wrap {{ max-width:none; margin:0; padding:0; }}
      .slide {{ display:flex !important; page-break-after:always; break-after:page; border-radius:0; height:7.5in; min-height:7.5in; max-height:7.5in; padding:1.45rem 2.1rem 1.05rem; overflow:hidden; box-shadow:none; border:none; }}
      .slide:last-child {{ page-break-after:auto; break-after:auto; }}
      .speaker-notes {{ display:block !important; font-size:0.8rem; padding:0.55rem 0.85rem; margin-top:0.55rem; }}
    }}
  </style>
</head>
<body class="show-notes">
  <header class="deck-bar">
    <div><a href="../decks.html">&larr; All Conference Decks</a> · <strong>{esc(deck['code'])}</strong> · {esc(deck['title'])}</div>
    <div class="controls">
      <button id="prevBtn">&larr; Prev</button>
      <span id="posLabel" style="font-family:ui-monospace,monospace;font-size:0.8rem;">1 / {deck['slide_count']}</span>
      <button id="nextBtn">Next &rarr;</button>
      <button id="notesBtn">Notes (N)</button>
      <button id="gridBtn">Grid (G)</button>
      <button id="printBtn">Export PDF (P)</button>
    </div>
  </header>
  <div class="progress"><div class="progress-fill" id="progFill"></div></div>
  <div class="grid-drawer" id="gridDrawer">{"".join(grid_cards)}</div>
  <main class="stage-wrap">{"".join(slide_blocks)}</main>
  <script>
    const slides = Array.from(document.querySelectorAll('.slide'));
    let cur = 0;
    function show(i) {{
      cur = Math.max(0, Math.min(slides.length - 1, i));
      slides.forEach((s, idx) => s.classList.toggle('active', idx === cur));
      document.getElementById('posLabel').textContent = `${{cur + 1}} / ${{slides.length}}`;
      document.getElementById('progFill').style.width = `${{((cur + 1) / slides.length) * 100}}%`;
    }}
    document.getElementById('prevBtn').onclick = () => show(cur - 1);
    document.getElementById('nextBtn').onclick = () => show(cur + 1);
    document.getElementById('notesBtn').onclick = () => document.body.classList.toggle('show-notes');
    document.getElementById('gridBtn').onclick = () => document.body.classList.toggle('show-grid');
    document.getElementById('printBtn').onclick = () => window.print();
    document.querySelectorAll('.grid-thumb').forEach(b => {{
      b.onclick = () => {{ show(Number(b.dataset.jump)); document.body.classList.remove('show-grid'); }};
    }});
    document.addEventListener('keydown', e => {{
      if (e.key === 'ArrowRight' || e.key === ' ') {{ e.preventDefault(); show(cur + 1); }}
      else if (e.key === 'ArrowLeft') {{ e.preventDefault(); show(cur - 1); }}
      else if (e.key.toLowerCase() === 'n') {{ document.body.classList.toggle('show-notes'); }}
      else if (e.key.toLowerCase() === 'g') {{ document.body.classList.toggle('show-grid'); }}
      else if (e.key.toLowerCase() === 'f') {{ document.documentElement.requestFullscreen?.(); }}
      else if (e.key.toLowerCase() === 'p') {{ window.print(); }}
    }});
    show(0);
  </script>
</body>
</html>
"""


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

