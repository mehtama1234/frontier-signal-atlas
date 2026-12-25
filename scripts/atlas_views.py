#!/usr/bin/env python3
"""Modular interactive views for Frontier Signal Desk v2:
- `search.html`: Cross-Atlas Instant Search across 487 course packets, 80 trends, 20 bets, and 92 signals.
- `graph.html`: Interactive 3-Tier Concept Flow Graph & First-Principles Learning Path Generator.
"""
from __future__ import annotations

import html
import json
from collections import defaultdict
from typing import Callable

from course_counts import harvest_note_html

LIMIT_LABELS = {
    "information": "Information",
    "waiting_or_movement": "Waiting / Movement",
    "feedback_or_delay": "Feedback / Delay",
    "sample_support": "Sample Support",
    "boundary_constraint": "Boundary Constraint",
    "incentive_or_proxy_gap": "Incentive / Proxy Gap",
}


REPO_DISPLAY_NAMES = {
    "mit-65940-efficient-ai-concepts-research": "MIT 6.5940 — Efficient AI",
    "berkeley-ee290-scalable-ai-concepts-research": "UC Berkeley EE290 — Scalable AI",
    "rl-first-principles": "Reinforcement Learning from First Principles",
    "upenn-cis6280-world-models-concepts-research": "UPenn CIS 6280 — World Models",
    "ai-for-systems-unified-concepts-research": "AI for Systems — Unified Foundations",
    "llm-architecture-and-reasoning-concepts-research": "LLM Architecture & Reasoning",
    "agentic-engineering-and-harness-verification-concepts-research": "Agentic Engineering & Harness Verification",
    "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research": "AI for Biology & Virtual Cells",
    "oxford-aics-ai-cognition-society-concepts-research": "Oxford AICS — AI, Cognition & Society",
}


def _humanize_repo_title(slug: str) -> str:
    if slug in REPO_DISPLAY_NAMES:
        return REPO_DISPLAY_NAMES[slug]
    title = slug.removesuffix("-concepts-research").replace("-", " ").title()
    for abbr, repl in (
        ("Ai", "AI"), ("Llm", "LLM"), ("Mit", "MIT"), ("Mcp", "MCP"),
        ("Rlvr", "RLVR"), ("Cmu", "CMU"), ("Upenn", "UPenn"), ("Lmu", "LMU"),
        ("Aics", "AICS"), ("Rl", "RL"), ("Gpu", "GPU"), ("Jax", "JAX"),
        ("Ee290", "EE290"), ("Cs", "CS"), ("65940", "6.5940"), ("64210", "6.4210"),
        ("65840", "6.5840"), ("68210", "6.8210"), ("6s184", "6.S184"),
    ):
        title = f" {title} ".replace(f" {abbr} ", f" {repl} ").strip()
    return title


def _clean_public_text(val: str) -> str:
    s = str(val)
    for old, new in (
        ("Zero-GPU", "Laptop simulation"),
        ("zero-GPU", "laptop simulation"),
        ("zero-gpu", "laptop simulation"),
        ("Kill criteria", "When this breaks"),
        ("kill criteria", "when this breaks"),
        ("Signal Ledger", "Source Checks"),
        ("review ledger", "verified source checks"),
        ("Review Ledger", "Verified Source Checks"),
        ("Dual-Ledger", "Dual-State"),
        ("dual-ledger", "dual-state"),
        ("Dual Ledgers", "Dual State Logs"),
        ("Task Ledger", "Task Log"),
        ("Progress Ledger", "Progress Log"),
        ("Ledger", "Measured Evidence"),
        ("ledger", "source checks"),
        ("rl-first-principles", "Reinforcement Learning from First Principles"),
        ("stanford-cs329a-self-improving-ai-agents-concepts-research", "Stanford CS329A — Self-Improving AI Agents"),
        ("berkeley-ee290-scalable-ai-concepts-research", "UC Berkeley EE290 — Scalable AI"),
        ("upenn-cis6280-world-models-concepts-research", "UPenn CIS 6280 — World Models"),
        ("mit-65940-efficient-ai-concepts-research", "MIT 6.5940 — Efficient AI"),
    ):
        s = s.replace(old, new)
    return s


def _esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def _safe_json(obj: object) -> str:
    from plain_text_rewriter import rewrite_json_strings

    return json.dumps(rewrite_json_strings(obj), ensure_ascii=False).replace("</", "<\\/")


def build_search_page(
    taxonomy: dict,
    trends: dict[str, dict],
    graph: dict,
    bets: list[dict],
    bet_results: dict,
    signal_data: dict,
    shell_fn: Callable[..., str],
) -> str:
    by_slug_res = bet_results.get("by_slug", {})
    records: list[dict] = []

    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            slug = sub["slug"]
            t = trends[slug]
            lim = t["why_ladder"]["fundamental_limit"]
            repo_label = _humanize_repo_title(t["source_repo"])
            records.append(
                {
                    "kind": "trend",
                    "title": t["title"],
                    "subtitle": f"{theme['title']} · {t['maturity']}",
                    "limit": lim,
                    "repo": repo_label,
                    "verdict": "",
                    "snippet": _clean_public_text(t["three_lenses"]["gap_diagnosis"]),
                    "url": f"trends/{slug}.html",
                    "external": False,
                    "hay": " ".join(
                        [
                            t["title"],
                            theme["title"],
                            repo_label,
                            t["maturity"],
                            t["mml"]["layer_1"]["question_and_purpose"],
                            t["three_lenses"]["gap_diagnosis"],
                            " ".join(t["mml"]["layer_1"]["everyday_words"]),
                        ]
                    ).lower(),
                }
            )

    for b in bets:
        res = by_slug_res.get(b["slug"], {})
        verdict = res.get("verdict", "")
        lim0, lim1 = b["colliding_limits"]
        repo_labels = ", ".join(sorted({_humanize_repo_title(m["repo"]) for m in b["course_theorems_bounding_it"]}))
        records.append(
            {
                "kind": "bet",
                "title": b["title"],
                "subtitle": f"Collision Bet · {LIMIT_LABELS.get(lim0, lim0)} × {LIMIT_LABELS.get(lim1, lim1)}",
                "limit": lim0,
                "limit2": lim1,
                "repo": repo_labels,
                "verdict": verdict,
                "snippet": _clean_public_text(res.get("summary") or b["hypothesis"]),
                "url": f"opportunities.html#{b['slug']}",
                "external": False,
                "hay": " ".join(
                    [
                        b["title"],
                        b["slug"],
                        b["hypothesis"],
                        b["kill_criteria"],
                        verdict,
                        lim0,
                        lim1,
                    ]
                ).lower(),
            }
        )

    for s in signal_data.get("signals", []):
        slug = s["trend_slug"]
        t = trends.get(slug, {})
        lim = t.get("why_ladder", {}).get("fundamental_limit", "")
        records.append(
            {
                "kind": "signal",
                "title": f"{s['date']} · {s['direction']} ({s['institution_type']})",
                "subtitle": t.get("title", slug),
                "limit": lim,
                "repo": s["institution_type"],
                "verdict": "",
                "snippet": _clean_public_text(s["summary"]),
                "url": f"trends/{slug}.html",
                "external": False,
                "hay": " ".join([s["date"], s["direction"], s["institution_type"], s["summary"], slug, t.get("title", "")]).lower(),
            }
        )

    for e in graph.get("entries", []):
        repo_label = _humanize_repo_title(e["repo"])
        records.append(
            {
                "kind": "packet",
                "title": e["title"],
                "subtitle": f"Course Lesson · {repo_label}",
                "limit": e["fundamental_limit"],
                "repo": repo_label,
                "verdict": "",
                "snippet": _clean_public_text(e["question"]),
                "url": e["packet_url"],
                "external": True,
                "hay": " ".join([e["title"], repo_label, e["fundamental_limit"], e["question"]]).lower(),
            }
        )

    hero = f"""<p class="eyebrow">Cross-Atlas Instant Search</p>
<h1>Instant Search</h1>
<p class="lede">Search across frontier analyses, engineering bets, measured evidence, and university course lessons. Press <code>/</code> or <code>⌘K</code> anytime to focus.</p>
<p class="hs-note">{harvest_note_html(graph)}</p>"""

    limit_pills = ['<button class="pill active" data-slim="all">All limits</button>'] + [
        f'<button class="pill" data-slim="{k}">{_esc(v)}</button>' for k, v in LIMIT_LABELS.items()
    ]

    main = f"""<section class="panel" id="search-controls">
  <div style="display:flex;flex-wrap:wrap;gap:0.6rem;align-items:center;margin-bottom:0.85rem">
    <input id="atlasSearchInput" type="search" placeholder="Search theorems, trends, bets, signals, or courses (e.g. roofline, Koopman, RLVR, Raft, Goodhart)..."
      style="flex:1 1 320px;padding:0.65rem 0.9rem;border:1px solid var(--border);border-radius:6px;font-size:0.95rem;background:#fbf8f2;color:var(--ink)" />
    <span id="atlasSearchCount" class="chip" style="font-size:0.82rem;padding:0.35rem 0.7rem">Showing top matches</span>
  </div>
  <div class="filters" id="kind-filters" style="margin-bottom:0.6rem">
    <button class="pill active" data-kind="all">All</button>
    <button class="pill" data-kind="trend">Trends</button>
    <button class="pill" data-kind="bet">Collision Bets</button>
    <button class="pill" data-kind="signal">Measured Evidence</button>
    <button class="pill" data-kind="packet">Course Lessons</button>
  </div>
  <div class="filters" id="slim-filters" style="margin-bottom:0">{"".join(limit_pills)}</div>
</section>
<div id="atlasSearchResults" class="grid"></div>
<script>
const ATLAS_INDEX = {_safe_json(records)};
const LIMIT_NAMES = {_safe_json(LIMIT_LABELS)};
(function() {{
  let activeKind = 'all';
  let activeLim = 'all';
  const input = document.getElementById('atlasSearchInput');
  const countEl = document.getElementById('atlasSearchCount');
  const grid = document.getElementById('atlasSearchResults');

  function escHtml(s) {{
    return String(s || '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
  }}

  function render() {{
    const q = (input.value || '').trim().toLowerCase();
    const terms = q ? q.split(/\\s+/).filter(Boolean) : [];
    const matched = ATLAS_INDEX.filter(item => {{
      if (activeKind !== 'all' && item.kind !== activeKind) return false;
      if (activeLim !== 'all' && item.limit !== activeLim && item.limit2 !== activeLim) return false;
      for (const t of terms) {{
        if (!item.hay.includes(t)) return false;
      }}
      return true;
    }});
    countEl.textContent = q || activeKind !== 'all' || activeLim !== 'all'
      ? (matched.length + ' matching items')
      : 'Showing top matches';
    const shown = matched.slice(0, 60);
    if (!shown.length) {{
      grid.innerHTML = '<div class="panel"><p>No matching items. Try a broader term or reset filters.</p></div>';
      return;
    }}
    grid.innerHTML = shown.map(it => {{
      const ext = it.external ? ' target="_blank" rel="noopener"' : '';
      const badge = it.verdict ? '<span class="verdict-badge verdict-' + escHtml(it.verdict) + '">' + escHtml(it.verdict) + '</span>' : '';
      const limChip = it.limit ? '<span class="chip limit">' + escHtml(LIMIT_NAMES[it.limit] || it.limit) + '</span>' : '';
      return `<article class="card">
        <p class="eyebrow">${{escHtml(it.kind.toUpperCase())}} · ${{escHtml(it.subtitle)}}</p>
        <h3><a href="${{escHtml(it.url)}}"${{ext}}>${{escHtml(it.title)}}</a></h3>
        <p>${{escHtml(it.snippet)}}</p>
        <div class="chips">${{limChip}}${{badge}}</div>
      </article>`;
    }}).join('');
  }}

  input.addEventListener('input', render);
  document.querySelectorAll('#kind-filters .pill').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('#kind-filters .pill').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeKind = btn.dataset.kind;
      render();
    }});
  }});
  document.querySelectorAll('#slim-filters .pill').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('#slim-filters .pill').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeLim = btn.dataset.slim;
      render();
    }});
  }});
  document.addEventListener('keydown', e => {{
    if ((e.key === '/' && document.activeElement !== input) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) {{
      e.preventDefault();
      input.focus();
    }}
  }});
  render();
}})();
</script>"""

    return shell_fn("Cross-Atlas Search", "search", hero, main, depth=0)


def build_graph_page(
    taxonomy: dict,
    trends: dict[str, dict],
    graph: dict,
    bets: list[dict],
    bet_results: dict,
    shell_fn: Callable[..., str],
) -> str:
    by_slug_res = bet_results.get("by_slug", {})
    lim_keys = list(LIMIT_LABELS.keys())

    # Aggregate counts per limit
    packets_by_limit: dict[str, list[dict]] = defaultdict(list)
    repos_by_limit: dict[str, set[str]] = defaultdict(set)
    for e in graph.get("entries", []):
        lim = e["fundamental_limit"]
        packets_by_limit[lim].append(
            {"title": e["title"], "repo": e["repo"], "url": e["packet_url"], "question": e["question"][:140]}
        )
        repos_by_limit[lim].add(e["repo"])

    trends_by_limit: dict[str, list[dict]] = defaultdict(list)
    trend_paths: dict[str, dict] = {}
    bets_by_trend: dict[str, list[dict]] = defaultdict(list)
    bets_by_limit: dict[str, list[dict]] = defaultdict(list)

    for b in bets:
        v = by_slug_res.get(b["slug"], {}).get("verdict", "UNBENCHED")
        b_item = {
            "slug": b["slug"],
            "title": b["title"],
            "verdict": v,
            "limits": b["colliding_limits"],
            "summary": by_slug_res.get(b["slug"], {}).get("summary", b["hypothesis"]),
        }
        for lim in b["colliding_limits"]:
            bets_by_limit[lim].append(b_item)
        for ts in b.get("related_trends", []):
            bets_by_trend[ts].append(b_item)

    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            slug = sub["slug"]
            t = trends[slug]
            lim = t["why_ladder"]["fundamental_limit"]
            trends_by_limit[lim].append(
                {
                    "slug": slug,
                    "title": t["title"],
                    "theme": theme["title"],
                    "maturity": t["maturity"],
                    "gap": t["three_lenses"]["gap_diagnosis"],
                }
            )
            anchors = [
                {**a, "repo_label": _humanize_repo_title(a["repo"])}
                for a in t["mml"]["layer_3"].get("course_anchors", [])
            ]
            anchor_repos = {a["repo"] for a in anchors}
            related_pkts = [
                {**p, "repo": _humanize_repo_title(p["repo"])}
                for p in packets_by_limit.get(lim, []) if p["repo"] in anchor_repos
            ][:6]
            if not related_pkts:
                related_pkts = [
                    {**p, "repo": _humanize_repo_title(p["repo"])}
                    for p in packets_by_limit.get(lim, [])[:4]
                ]
            trend_paths[slug] = {
                "slug": slug,
                "title": t["title"],
                "theme": theme["title"],
                "limit": lim,
                "maturity": t["maturity"],
                "question": _clean_public_text(t["mml"]["layer_1"]["question_and_purpose"]),
                "gap": _clean_public_text(t["three_lenses"]["gap_diagnosis"]),
                "disproof": _clean_public_text(t["why_ladder"]["disproof_test"]),
                "anchors": anchors,
                "packets": related_pkts,
                "bets": bets_by_trend.get(slug, []),
            }

    # Build interactive 3-tier SVG (Course Repos -> 6 Fundamental Limits -> Collision Bets)
    svg_h = 460
    svg_parts = [
        f'<svg id="conceptFlowSvg" viewBox="0 0 980 {svg_h}" role="img" aria-label="Cross-course first-principles concept flow graph" style="width:100%;height:auto;display:block;background:#fbf8f3;border:1px solid var(--border);border-radius:8px">'
    ]
    # Column headers
    svg_parts.append('<text x="115" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#6b5b4b" font-family="-apple-system,sans-serif">UNIVERSITY COURSES</text>')
    svg_parts.append('<text x="490" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#1f5f5b" font-family="-apple-system,sans-serif">6 FUNDAMENTAL LIMITS (CLICK TO INSPECT)</text>')
    svg_parts.append('<text x="860" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#b54524" font-family="-apple-system,sans-serif">TRENDS &amp; COLLISION BETS</text>')

    for idx, lim in enumerate(lim_keys):
        y = 58 + idx * 66
        # Connecting curves
        svg_parts.append(
            f'<path class="g-edge" data-lim="{lim}" d="M 220 {y+22} C 295 {y+22}, 305 {y+22}, 365 {y+22}" fill="none" stroke="#c8bfb2" stroke-width="2.2"/>'
        )
        svg_parts.append(
            f'<path class="g-edge" data-lim="{lim}" d="M 615 {y+22} C 680 {y+22}, 690 {y+22}, 750 {y+22}" fill="none" stroke="#c8bfb2" stroke-width="2.2"/>'
        )
        # Left box (Repos + packets)
        svg_parts.append(
            f'<g class="g-node" data-lim="{lim}" style="cursor:pointer">'
            f'<rect x="20" y="{y}" width="200" height="44" rx="6" fill="#fbf8f2" stroke="#d8cfc2" stroke-width="1.5"/>'
            f'<text x="120" y="{y+19}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#2c241e" font-family="-apple-system,sans-serif">University Foundations</text>'
            f'<text x="120" y="{y+35}" text-anchor="middle" font-size="10.5" fill="#6b5b4b" font-family="-apple-system,sans-serif">First-principles proofs</text>'
            f'</g>'
        )
        # Center box (Fundamental Limit hub)
        svg_parts.append(
            f'<g class="g-node g-hub" data-lim="{lim}" style="cursor:pointer">'
            f'<rect x="365" y="{y}" width="250" height="44" rx="8" fill="#e3f0ef" stroke="#1f5f5b" stroke-width="2"/>'
            f'<text x="490" y="{y+26}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1f5f5b" font-family="-apple-system,sans-serif">{_esc(LIMIT_LABELS[lim])}</text>'
            f'</g>'
        )
        # Right box (Trends + Collision Bets)
        svg_parts.append(
            f'<g class="g-node" data-lim="{lim}" style="cursor:pointer">'
            f'<rect x="750" y="{y}" width="210" height="44" rx="6" fill="#fbf8f2" stroke="#d8cfc2" stroke-width="1.5"/>'
            f'<text x="855" y="{y+19}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#2c241e" font-family="-apple-system,sans-serif">Frontier Research</text>'
            f'<text x="855" y="{y+35}" text-anchor="middle" font-size="10.5" fill="#b54524" font-family="-apple-system,sans-serif">Engineering Bets</text>'
            f'</g>'
        )
    svg_parts.append("</svg>")

    limit_data = {
        lim: {
            "label": LIMIT_LABELS[lim],
            "repos": sorted({_humanize_repo_title(r) for r in repos_by_limit[lim]}),
            "packets": [{**p, "repo": _humanize_repo_title(p["repo"])} for p in packets_by_limit[lim][:12]],
            "total_packets": len(packets_by_limit[lim]),
            "trends": trends_by_limit[lim],
            "bets": bets_by_limit[lim],
        }
        for lim in lim_keys
    }

    trend_options = "".join(
        f'<option value="{_esc(slug)}">{_esc(t["title"])} ({_esc(LIMIT_LABELS.get(t["why_ladder"]["fundamental_limit"], ""))})</option>'
        for slug, t in sorted(trends.items(), key=lambda kv: kv[1]["title"])
    )

    hero = f"""<p class="eyebrow">Cross-Course Knowledge Graph</p>
<h1>How Course Foundations Flow Into Frontier Trends and Bets</h1>
<p class="lede">Trace how foundational lessons from leading university courses flow through six hard limits into real-world trends and engineering bets.</p>
<p class="hs-note">{harvest_note_html(graph)}</p>"""

    main = f"""<section class="panel">
  <p class="eyebrow">Interactive 3-Tier Flow Map</p>
  <h2>Click Any Fundamental Limit to Highlight Connected Courses, Trends &amp; Bets</h2>
  {"".join(svg_parts)}
  <div id="limitInspector" style="margin-top:1.1rem"></div>
</section>

<section class="panel" id="learning-path-panel">
  <p class="eyebrow">First-Principles Learning Path Generator</p>
  <h2>Minimal Reading Order From Course Foundations to Any Frontier Trend</h2>
  <div style="display:flex;flex-wrap:wrap;gap:0.7rem;align-items:center;margin-bottom:1rem">
    <label for="pathTrendSelect" style="font-family:-apple-system,sans-serif;font-size:0.88rem;font-weight:600">Target Frontier Trend:</label>
    <select id="pathTrendSelect" style="flex:1 1 320px;padding:0.55rem 0.8rem;border:1px solid var(--border);border-radius:6px;background:#fbf8f2;color:var(--ink);font-size:0.92rem">
      {trend_options}
    </select>
  </div>
  <div id="learningPathOut"></div>
</section>

<script>
const LIMIT_GRAPH = {_safe_json(limit_data)};
const TREND_PATHS = {_safe_json(trend_paths)};
(function() {{
  function escHtml(s) {{
    return String(s || '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
  }}

  function selectLimit(lim) {{
    const d = LIMIT_GRAPH[lim];
    if (!d) return;
    document.querySelectorAll('#conceptFlowSvg .g-edge').forEach(el => {{
      const active = el.dataset.lim === lim;
      el.setAttribute('stroke', active ? '#1f5f5b' : '#d8cfc2');
      el.setAttribute('stroke-width', active ? '3.5' : '1.6');
    }});
    document.querySelectorAll('#conceptFlowSvg .g-hub rect').forEach(el => {{
      const active = el.parentElement.dataset.lim === lim;
      el.setAttribute('fill', active ? '#1f5f5b' : '#e3f0ef');
    }});
    document.querySelectorAll('#conceptFlowSvg .g-hub text').forEach(el => {{
      const active = el.parentElement.dataset.lim === lim;
      el.setAttribute('fill', active ? '#fbf8f2' : '#1f5f5b');
    }});

    const repoChips = d.repos.map(r => '<span class="chip">' + escHtml(r) + '</span>').join('');
    const trendLis = d.trends.map(t =>
      `<li><a href="trends/${{escHtml(t.slug)}}.html"><strong>${{escHtml(t.title)}}</strong></a> <span class="chip maturity">${{escHtml(t.maturity)}}</span></li>`
    ).join('');
    const betLis = d.bets.map(b =>
      `<li><a href="opportunities.html#${{escHtml(b.slug)}}"><strong>${{escHtml(b.title)}}</strong></a> <span class="verdict-badge verdict-${{escHtml(b.verdict)}}">${{escHtml(b.verdict)}}</span></li>`
    ).join('');
    const pktLis = d.packets.map(p =>
      `<li><a href="${{escHtml(p.url)}}" target="_blank" rel="noopener"><strong>${{escHtml(p.title)}}</strong></a> <code>${{escHtml(p.repo)}}</code></li>`
    ).join('');

    document.getElementById('limitInspector').innerHTML =
      `<div class="banner"><strong>Active Limit: ${{escHtml(d.label)}}</strong> — University foundations, frontier research, and engineering bets constrained by this limit</div>` +
      `<div class="grid">` +
        `<div class="card"><h3>Course Foundations That Explain This Limit</h3><div class="chips" style="margin-bottom:0.6rem">${{repoChips}}</div><ul>${{pktLis}}</ul></div>` +
        `<div class="card"><h3>Frontier Trends Hit by This Limit</h3><ul>${{trendLis}}</ul></div>` +
        `<div class="card"><h3>Engineering Bets Testing This Limit</h3><ul>${{betLis}}</ul></div>` +
      `</div>`;
  }}

  function renderPath(slug) {{
    const p = TREND_PATHS[slug];
    if (!p) return;
    const anchorLis = p.anchors.map(a =>
      `<li><a href="https://github.com/mehtama1234/${{escHtml(a.repo)}}/blob/HEAD/${{escHtml(a.path)}}" target="_blank" rel="noopener">${{escHtml(a.repo_label || a.repo)}} · <code>${{escHtml(a.path)}}</code></a> — ${{escHtml(a.why)}}</li>`
    ).join('');
    const pktLis = p.packets.map(k =>
      `<li><a href="${{escHtml(k.url)}}" target="_blank" rel="noopener"><strong>${{escHtml(k.title)}}</strong></a> <code>${{escHtml(k.repo)}}</code></li>`
    ).join('');
    const betLis = p.bets.length
      ? p.bets.map(b => `<li><a href="opportunities.html#${{escHtml(b.slug)}}"><strong>${{escHtml(b.title)}}</strong></a> <span class="verdict-badge verdict-${{escHtml(b.verdict)}}">${{escHtml(b.verdict)}}</span><br/><small>${{escHtml(b.summary)}}</small></li>`).join('')
      : `<li>No direct collision bet linked yet — open white-space opportunity in <code>${{escHtml(p.limit)}}</code>.</li>`;

    document.getElementById('learningPathOut').innerHTML =
      `<div class="grid">` +
        `<div class="card"><p class="eyebrow">Step 1 · Course Foundations</p><h3>Core Course Lessons &amp; Proofs</h3><ul>${{anchorLis}}${{pktLis}}</ul></div>` +
        `<div class="card"><p class="eyebrow">Step 2 · Frontier 3-Lens Brief</p><h3><a href="trends/${{escHtml(p.slug)}}.html">${{escHtml(p.title)}}</a></h3><p>${{escHtml(p.question)}}</p><p><strong>Gap diagnosis:</strong> ${{escHtml(p.gap)}}</p><p><strong>Disproof test:</strong> ${{escHtml(p.disproof)}}</p></div>` +
        `<div class="card"><p class="eyebrow">Step 3 · Actionable Engineering Bets</p><h3>Benchmarked Engineering Bets</h3><ul>${{betLis}}</ul></div>` +
      `</div>`;
  }}

  document.querySelectorAll('#conceptFlowSvg .g-node').forEach(node => {{
    node.addEventListener('click', () => selectLimit(node.dataset.lim));
  }});
  const sel = document.getElementById('pathTrendSelect');
  sel.addEventListener('change', () => renderPath(sel.value));
  selectLimit('information');
  renderPath(sel.value);
}})();
</script>"""

    return shell_fn("Concept Graph & Learning Paths", "graph", hero, main, depth=0)


def build_papers_page(
    papers: list[dict],
    trends: dict[str, dict],
    bets: list[dict],
    vision_map: dict,
    shell_fn: Callable[..., str],
) -> str:
    bets_by_slug = {b["slug"]: b for b in bets}
    ns_names = {ns["id"]: ns["name"].split(" — ")[0] for ns in vision_map.get("north_stars", [])}

    hero = """<p class="eyebrow">Primary Research Distilled</p>
<h1>What Landmark Research Actually Proved — and What It Did Not Prove</h1>
<p class="lede">Every major paper separated cleanly into what changed, what the evidence genuinely proves, what it leaves unproven, and what it means for real systems.</p>"""

    lens_pills = ['<button class="pill active" data-plens="all">All views</button>'] + [
        f'<button class="pill" data-plens="{l}">{_esc(l.replace("_", " ").title())}</button>' for l in ("academia", "industrial_lab", "industry")
    ]
    ns_pills = ['<button class="pill active" data-pns="all">All areas</button>'] + [
        f'<button class="pill" data-pns="{ns["id"]}">{_esc(ns["name"].split(" — ")[0])}</button>'
        for ns in vision_map.get("north_stars", [])
    ]

    cards = []
    for p in papers:
        lim = p["fundamental_limit"]
        vvu = p["verified_vs_unverified"]
        ns_attr = " ".join(p.get("north_star_ids", []))
        tlinks = "".join(
            f'<a class="chip" href="trends/{_esc(ts)}.html">{_esc(trends[ts]["title"])}</a>'
            for ts in p.get("trend_slugs", [])
            if ts in trends
        )
        blinks = "".join(
            f'<a class="chip maturity" href="opportunities.html#{_esc(bs)}">{_esc(bets_by_slug[bs]["slug"].replace("-", " ").title())}</a>'
            for bs in p.get("bet_slugs", [])
            if bs in bets_by_slug
        )
        ns_chips = "".join(
            f'<a class="chip limit" href="vision.html#{_esc(nid)}">{_esc(ns_names.get(nid, nid))}</a>'
            for nid in p.get("north_star_ids", [])
        )
        cards.append(f"""<article class="panel paper-card" data-plens="{_esc(p['lens'])}" data-pns="{_esc(ns_attr)}">
  <p class="eyebrow">{_esc(_clean_public_text(p['venue_or_source']))} · {_esc(p.get('year', ''))}</p>
  <h3>{_esc(p['title'])}</h3>
  <p><strong>The Finding:</strong> {_esc(_clean_public_text(p['core_claim']))}</p>
  <p><strong>What Changed:</strong> {_esc(_clean_public_text(p['mechanism_delta']))}</p>
  <div class="grid" style="margin:0.6rem 0">
    <div class="card"><p class="eyebrow">What This Proves</p><p>{_esc(_clean_public_text(vvu['establishes']))}</p></div>
    <div class="card"><p class="eyebrow">What This Does Not Prove</p><p>{_esc(_clean_public_text(vvu['does_not_establish']))}</p></div>
  </div>
  <p><strong>Why It Matters in Practice:</strong> {_esc(_clean_public_text(p['product_implication']))}</p>
  <div class="chips"><span class="chip limit">{_esc(LIMIT_LABELS.get(lim, lim))}</span>{ns_chips}{tlinks}{blinks}</div>
</article>""")

    script = """<script>
(function() {
  let activeLens = 'all';
  let activeNs = 'all';
  function apply() {
    document.querySelectorAll('.paper-card').forEach(c => {
      const okLens = activeLens === 'all' || c.dataset.plens === activeLens;
      const okNs = activeNs === 'all' || (c.dataset.pns || '').split(' ').includes(activeNs);
      c.classList.toggle('hidden', !(okLens && okNs));
    });
  }
  document.querySelectorAll('#paper-lens-filters .pill').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('#paper-lens-filters .pill').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeLens = btn.dataset.plens;
      apply();
    });
  });
  document.querySelectorAll('#paper-ns-filters .pill').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('#paper-ns-filters .pill').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeNs = btn.dataset.pns;
      apply();
    });
  });
})();
</script>"""

    main = (
        f'<div class="filters" id="paper-lens-filters">{"".join(lens_pills)}</div>'
        f'<div class="filters" id="paper-ns-filters">{"".join(ns_pills)}</div>'
        f'{"".join(cards)}{script}'
    )
    return shell_fn("Research Findings", "papers", hero, main, depth=0)


def build_vision_page(vision_map: dict, trends: dict[str, dict], shell_fn: Callable[..., str]) -> str:
    nstars = vision_map.get("north_stars", [])

    hero = """<p class="eyebrow">Systems Architecture</p>
<h1>Five Architecture Shifts That Turn Fragile AI Demos Into Reliable Products</h1>
<p class="lede">Bigger models alone do not fix slow memory wires, fooled scorecards, unsafe tool access, or robot jams. Each architecture below solves one hard physical or logical wall directly.</p>"""

    pills = "".join(
        f'<button class="pill" data-vns="{_esc(ns["id"])}">{_esc(ns["name"].split(" — ")[0])}</button>'
        for ns in nstars
    )

    sections = []
    for ns in nstars:
        limits = "".join(f'<span class="chip limit">{_esc(LIMIT_LABELS.get(l, l))}</span>' for l in ns["binding_limits"])
        charters = "".join(f'<li><code>{_esc(c)}</code></li>' for c in ns["charter_docs"])
        ui_mods = "".join(f'<li><code>{_esc(m)}</code></li>' for m in ns["signal_desk_ui_modules"])
        antis = "".join(f'<li>{_esc(_clean_public_text(a))}</li>' for a in ns["anti_patterns"])
        paper_lis = "".join(
            f'<li><a href="papers.html"><strong>{_esc(p["title"])}</strong></a> — {_esc(_clean_public_text(p["core_claim"]))}</li>'
            for p in ns["papers"]
        )
        bet_lis = "".join(
            f'<li><a href="opportunities.html#{_esc(b["slug"])}"><strong>{_esc(b["title"])}</strong></a> — {_esc(_clean_public_text(b["summary"]))}</li>'
            for b in ns["bets"]
        )
        trend_chips = "".join(
            f'<a class="chip" href="trends/{_esc(ts)}.html">{_esc(trends[ts]["title"])}</a>'
            for ts in ns["trend_slugs"][:10]
            if ts in trends
        )
        rm = ns["roadmap"]
        sections.append(f"""<section class="panel vision-card" id="{_esc(ns['id'])}" data-vns="{_esc(ns['id'])}">
  <p class="eyebrow">{_esc(ns['category'])}</p>
  <h2>{_esc(ns['name'])}</h2>
  <div class="chips" style="margin-bottom:0.75rem">{limits}</div>
  <p><strong>Core Thesis:</strong> {_esc(_clean_public_text(ns['thesis']))}</p>
  <div class="grid" style="margin:0.85rem 0">
    <div class="card">
      <h3>Why Naive Approaches Fail</h3>
      <ul>{antis}</ul>
    </div>
    <div class="card">
      <h3>What to Build &amp; When to Stop</h3>
      <ul>
        <li><strong>First Step:</strong> {_esc(_clean_public_text(rm['now_2w']))}</li>
        <li><strong>Next Quarter:</strong> {_esc(_clean_public_text(rm['next_90d']))}</li>
        <li><strong>Long-Term Goal:</strong> {_esc(_clean_public_text(rm['north_star_12m']))}</li>
      </ul>
      <p><strong>Stop Rule:</strong> {_esc(_clean_public_text(ns['kill_gates']))}</p>
    </div>
    <div class="card">
      <h3>Supporting Modules &amp; Specs</h3>
      <ul>{ui_mods}</ul>
      <ul>{charters}</ul>
    </div>
  </div>
  <h3>Supporting Research Findings</h3>
  <ul>{paper_lis}</ul>
  <h3>Benchmarked Engineering Bets</h3>
  <ul>{bet_lis}</ul>
  <div class="chips" style="margin-top:0.75rem">{trend_chips}</div>
</section>""")

    script = """<script>
document.querySelectorAll('#vision-filters .pill').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#vision-filters .pill').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const id = btn.dataset.vns;
    document.querySelectorAll('.vision-card').forEach(c => {
      c.classList.toggle('hidden', id !== 'all' && c.dataset.vns !== id);
    });
  });
});
</script>"""

    main = (
        f'<div class="filters" id="vision-filters"><button class="pill active" data-vns="all">All Architecture Shifts</button>{pills}</div>'
        f'{"".join(sections)}{script}'
    )
    return shell_fn("Systems Architecture Shifts", "vision", hero, main, depth=0)

