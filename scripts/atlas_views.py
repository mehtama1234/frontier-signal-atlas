#!/usr/bin/env python3
"""Modular interactive views for Frontier Signal Atlas:
- `search.html`: Cross-Atlas Instant Search across course guides, topics, stress tests, and evidence notes.
- `graph.html`: Interactive Concept Map & First-Principles Reading Order Generator.
"""
from __future__ import annotations

import html
import json
import re
from collections import defaultdict
from typing import Callable

from course_counts import harvest_note_html

LIMIT_LABELS = {
    "information": "Missing Facts",
    "waiting_or_movement": "Waiting on Wires",
    "feedback_or_delay": "Slow Feedback",
    "sample_support": "Missing Rare Cases",
    "boundary_constraint": "Hard Safety & Physics Rules",
    "incentive_or_proxy_gap": "Wrong Scorecard",
}

MATURITY_LABELS = {
    "inflecting": "Growing fast",
    "deploying": "Used in products",
    "bottlenecked": "Blocked by a hard limit",
    "emerging": "Early research",
}

LENS_LABELS = {
    "academia": "University research",
    "industrial_lab": "Research labs",
    "industry": "Real-world companies",
}

SCOPE_LABELS = {
    "complete_source_read": "full source read",
    "selected_sections_read": "key sections read",
}

DIRECTION_LABELS = {
    "strengthens": "Supports",
    "weakens": "Challenges",
    "contradicts": "Contradicts",
    "confirms": "Confirms",
    "mixed": "Mixed evidence",
}

REPO_LABELS = {
    "agent-os-platform": "AI Agent Systems",
    "agentic-engineering-and-harness-verification-concepts-research": "Automated Software Testing",
    "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research": "AI for Biology & Drug Discovery",
    "ai-for-systems-unified-concepts-research": "AI for Computing Systems",
    "ai-safety-mechanistic-interp-concepts-research": "AI Safety & Interpretability",
    "ammi-geometric-deep-learning-2022": "Geometric Deep Learning",
    "berkeley-ee290-scalable-ai-concepts-research": "Scalable AI Systems",
    "cmu-10714-deep-learning-systems-concepts-research": "Deep Learning Systems",
    "cmu-11768-ai-agents-concepts-research": "AI Agents",
    "cmu-mlip-ai-engineering-concepts-research": "AI Engineering in Production",
    "d2l-dive-into-deep-learning-concepts-research": "Deep Learning Foundations",
    "david-mackay-information-theory-concepts-research": "Information Theory",
    "eigensteve-concepts-research": "Dynamical Systems",
    "frontier-signal-atlas": "Frontier Signal Atlas",
    "gravity-light-course-concepts-research": "Physics & Relativity",
    "jax-ml-scaling-book-concepts-research": "AI Scaling & Hardware",
    "llm-architecture-and-reasoning-concepts-research": "Language Models & Reasoning",
    "lmu-physics-course-concepts-research": "Physics & Geometry",
    "mit-64210-robotic-manipulation-concepts-research": "Robotic Manipulation",
    "mit-65840-distributed-systems-concepts-research": "Distributed Systems",
    "mit-65940-efficient-ai-concepts-research": "Efficient AI",
    "mit-68210-underactuated-robotics-concepts-research": "Robotics & Motion Control",
    "mit-6s184-flow-matching-diffusion-concepts-research": "Generative AI & Diffusion",
    "mit-game-theory-concepts-research": "Game Theory",
    "mit-mmai-concepts-research": "Multimodal AI",
    "oxford-aics-ai-cognition-society-concepts-research": "AI, Cognition & Society",
    "rl-first-principles": "Reinforcement Learning",
    "stanford-aa203-optimal-learning-control-concepts-research": "Optimal Control",
    "stanford-course-concepts-research": "Stanford AI Foundations",
    "stanford-cs146s-modern-software-dev-concepts-research": "Modern Software Engineering",
    "stanford-cs149-parallel-computing-concepts-research": "Parallel Computing",
    "stanford-cs329a-self-improving-ai-agents-concepts-research": "Self-Improving AI Agents",
    "stanford-cs329h-human-preferences-concepts-research": "Human Preferences & Alignment",
    "stanford-cs336-lm-from-scratch-concepts-research": "Language Models from Scratch",
    "stanford-ee364a-convex-optimization-concepts-research": "Convex Optimization",
    "statistical-rethinking-2026-concepts-research": "Causal & Statistical Reasoning",
    "topology-geometry-course-concepts-research": "Topology & Geometry",
    "upenn-cis6280-world-models-concepts-research": "World Models",
}

_PLAIN_REPLACEMENTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bdraft_awaiting_meaning_review\b"), "Draft — awaiting human review"),
    (re.compile(r"\bclaims_allowed\s*[:=]\s*false\b", re.I), "Draft — awaiting human review"),
    (re.compile(r"\bclaims_allowed\s*[:=]\s*true\b", re.I), "Reviewed"),
    (re.compile(r"\bclaims_allowed\b", re.I), "review status"),
    (re.compile(r"\bhigh-bandwidth memory\s*\(HBM\)", re.I), "main chip memory"),
    (re.compile(r"\bmemory[- ]bandwidth\b", re.I), "memory wire speed"),
    (re.compile(r"\bon-chip SRAM\b", re.I), "on-chip scratchpad"),
    (re.compile(r"\bprefill[- /]decode\b", re.I), "prompt-reading and word-writing"),
    (re.compile(r"\bSHA-256\b", re.I), "source fingerprint"),
    (re.compile(r"\bsha256:", re.I), "source fingerprint: "),
    (re.compile(r"\bnorth[- ]stars\b", re.I), "product goals"),
    (re.compile(r"\bnorth[- ]star\b", re.I), "product goal"),
    (re.compile(r"\bdeterministic\b", re.I), "repeatable"),
    (re.compile(r"\blatency\b", re.I), "wait time"),
    (re.compile(r"\bbandwidth\b", re.I), "memory wire speed"),
    (re.compile(r"\binference\b", re.I), "running a trained model"),
    (re.compile(r"\bthroughput\b", re.I), "work per second"),
    (re.compile(r"\bagentic\b", re.I), "multi-step automated"),
    (re.compile(r"\bprovenance\b", re.I), "source record"),
    (re.compile(r"\btelemetry\b", re.I), "live readings"),
    (re.compile(r"\bmoats\b", re.I), "lasting edges"),
    (re.compile(r"\bmoat\b", re.I), "lasting edge"),
    (re.compile(r"\bpipelines\b", re.I), "workflows"),
    (re.compile(r"\bpipeline\b", re.I), "workflow"),
    (re.compile(r"\brooflines\b", re.I), "speed ceilings"),
    (re.compile(r"\broofline\b", re.I), "speed ceiling"),
    (re.compile(r"\bvericoding\b", re.I), "test-checked coding"),
    (re.compile(r"\bquorums\b", re.I), "majority votes"),
    (re.compile(r"\bquorum\b", re.I), "majority vote"),
    (re.compile(r"\bprefill\b", re.I), "reading the prompt"),
    (re.compile(r"\bdecode\b", re.I), "writing one word at a time"),
    (re.compile(r"\bHBM\b"), "main chip memory"),
    (re.compile(r"\bSRAM\b"), "on-chip scratchpad"),
    (re.compile(r"\bRLVR\b"), "self-checking practice"),
]

_REPO_SLUG_RE = re.compile(
    r"\b(" + "|".join(re.escape(k) for k in sorted(REPO_LABELS.keys(), key=len, reverse=True)) + r")\b"
)


def repo_label(slug: str) -> str:
    if not slug:
        return ""
    if slug in REPO_LABELS:
        return REPO_LABELS[slug]
    cleaned = re.sub(r"-concepts-research$", "", str(slug))
    return cleaned.replace("-", " ").title()


def maturity_label(val: str) -> str:
    return MATURITY_LABELS.get(str(val).strip().lower(), str(val).replace("_", " ").capitalize())


def review_status_label(status: str, claims_allowed: bool | None = None) -> str:
    if claims_allowed is True or str(status).strip().lower() in {"accepted", "reviewed"}:
        return "Reviewed"
    return "Draft — awaiting human review"


def lens_label(val: str) -> str:
    return LENS_LABELS.get(str(val).strip().lower(), str(val).replace("_", " ").title())


def scope_label(val: str) -> str:
    return SCOPE_LABELS.get(str(val).strip().lower(), str(val).replace("_", " "))


def direction_label(val: str) -> str:
    return DIRECTION_LABELS.get(str(val).strip().lower(), str(val).replace("_", " ").capitalize())


def plain_english(text: str) -> str:
    out = str(text or "")
    out = _REPO_SLUG_RE.sub(lambda m: REPO_LABELS[m.group(1)], out)
    for pat, repl in _PLAIN_REPLACEMENTS:
        def _sub(m: re.Match[str], r: str = repl) -> str:
            tok = m.group(0)
            if tok and tok[0].isupper() and not tok.isupper() and r and r[0].islower():
                return r[0].upper() + r[1:]
            return r
        out = pat.sub(_sub, out)
    return out


def _esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def esc_plain(text: str) -> str:
    return html.escape(plain_english(str(text)), quote=True)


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
            mat_lbl = maturity_label(t["maturity"])
            r_lbl = repo_label(t["source_repo"])
            records.append(
                {
                    "kind": "trend",
                    "kind_label": "Topic Guide",
                    "title": plain_english(t["title"]),
                    "subtitle": f"{plain_english(theme['title'])} · {mat_lbl}",
                    "limit": lim,
                    "repo": r_lbl,
                    "verdict": "",
                    "snippet": plain_english(t["three_lenses"]["gap_diagnosis"]),
                    "url": f"trends/{slug}.html",
                    "external": False,
                    "hay": " ".join(
                        [
                            t["title"],
                            plain_english(t["title"]),
                            theme["title"],
                            r_lbl,
                            mat_lbl,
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
        records.append(
            {
                "kind": "bet",
                "kind_label": "Stress Test",
                "title": plain_english(b["title"]),
                "subtitle": f"Stress Test · {LIMIT_LABELS.get(lim0, lim0)} × {LIMIT_LABELS.get(lim1, lim1)}",
                "limit": lim0,
                "limit2": lim1,
                "repo": ", ".join(sorted({repo_label(m["repo"]) for m in b["course_theorems_bounding_it"]})),
                "verdict": verdict,
                "snippet": plain_english(res.get("summary") or b["hypothesis"]),
                "url": f"opportunities.html#{b['slug']}",
                "external": False,
                "hay": " ".join(
                    [
                        b["title"],
                        plain_english(b["title"]),
                        b["hypothesis"],
                        b["kill_criteria"],
                        verdict,
                        LIMIT_LABELS.get(lim0, lim0),
                        LIMIT_LABELS.get(lim1, lim1),
                    ]
                ).lower(),
            }
        )

    for s in signal_data.get("signals", []):
        slug = s["trend_slug"]
        t = trends.get(slug, {})
        lim = t.get("why_ladder", {}).get("fundamental_limit", "")
        inst_lbl = lens_label(s["institution_type"])
        dir_lbl = direction_label(s["direction"])
        records.append(
            {
                "kind": "signal",
                "kind_label": "Evidence Note",
                "title": f"{s['date']} · {dir_lbl} ({inst_lbl})",
                "subtitle": plain_english(t.get("title", slug)),
                "limit": lim,
                "repo": inst_lbl,
                "verdict": "",
                "snippet": plain_english(s["summary"]),
                "url": f"trends/{slug}.html",
                "external": False,
                "hay": " ".join([s["date"], dir_lbl, inst_lbl, s["summary"], t.get("title", "")]).lower(),
            }
        )

    for e in graph.get("entries", []):
        r_lbl = repo_label(e["repo"])
        records.append(
            {
                "kind": "packet",
                "kind_label": "Course Guide",
                "title": plain_english(e["title"]),
                "subtitle": f"Course Guide · {r_lbl}",
                "limit": e["fundamental_limit"],
                "repo": r_lbl,
                "verdict": "",
                "snippet": plain_english(e["question"]),
                "url": e["packet_url"],
                "external": True,
                "hay": " ".join([e["title"], r_lbl, LIMIT_LABELS.get(e["fundamental_limit"], ""), e["question"]]).lower(),
            }
        )

    hero = """<p class="eyebrow">Search the Entire Atlas</p>
<h1>Find Any Bottleneck, Idea, or Failure Test</h1>
<p class="lede">Look up any topic — from memory wire limits and score gaming to slow feedback, rare edge cases, and physical safety rules — across all guides, stress tests, evidence notes, and course explainers. Press <code>/</code> or <code>⌘K</code> anytime to jump to search.</p>"""

    limit_pills = ['<button class="pill active" data-slim="all">All limits</button>'] + [
        f'<button class="pill" data-slim="{k}">{_esc(v)}</button>' for k, v in LIMIT_LABELS.items()
    ]

    main = f"""<section class="panel" id="search-controls">
  <div style="display:flex;flex-wrap:wrap;gap:0.6rem;align-items:center;margin-bottom:0.85rem">
    <input id="atlasSearchInput" type="search" placeholder="Search topics, stress tests, evidence notes, or subjects (e.g. memory, robots, coding, safety)..."
      style="flex:1 1 320px;padding:0.65rem 0.9rem;border:1px solid var(--border);border-radius:6px;font-size:0.95rem;background:#fff;color:var(--ink)" />
    <span id="atlasSearchCount" class="chip" style="font-size:0.82rem;padding:0.35rem 0.7rem">All matching entries</span>
  </div>
  <div class="filters" id="kind-filters" style="margin-bottom:0.6rem">
    <button class="pill active" data-kind="all">All</button>
    <button class="pill" data-kind="trend">Topic Guides</button>
    <button class="pill" data-kind="bet">Stress Tests</button>
    <button class="pill" data-kind="signal">Evidence Notes</button>
    <button class="pill" data-kind="packet">Course Guides</button>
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
    countEl.textContent = (q || activeKind !== 'all' || activeLim !== 'all')
      ? (matched.length + (matched.length === 1 ? ' match' : ' matches'))
      : 'All matching entries';
    const shown = matched.slice(0, 60);
    if (!shown.length) {{
      grid.innerHTML = '<div class="panel"><p>No matching items. Try a broader word or reset filters.</p></div>';
      return;
    }}
    grid.innerHTML = shown.map(it => {{
      const ext = it.external ? ' target="_blank" rel="noopener"' : '';
      const badge = it.verdict ? '<span class="verdict-badge verdict-' + escHtml(it.verdict) + '">' + escHtml(it.verdict) + '</span>' : '';
      const limChip = it.limit ? '<span class="chip limit">' + escHtml(LIMIT_NAMES[it.limit] || it.limit) + '</span>' : '';
      return `<article class="card">
        <p class="eyebrow">${{escHtml(it.kind_label || it.kind)}} · ${{escHtml(it.subtitle)}}</p>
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

    return shell_fn("Search", "search", hero, main, depth=0)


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

    # Aggregate guides per limit
    packets_by_limit: dict[str, list[dict]] = defaultdict(list)
    repos_by_limit: dict[str, set[str]] = defaultdict(set)
    for e in graph.get("entries", []):
        lim = e["fundamental_limit"]
        r_lbl = repo_label(e["repo"])
        packets_by_limit[lim].append(
            {
                "title": plain_english(e["title"]),
                "repo": e["repo"],
                "repo_label": r_lbl,
                "url": e["packet_url"],
                "question": plain_english(e["question"][:140]),
            }
        )
        repos_by_limit[lim].add(r_lbl)

    trends_by_limit: dict[str, list[dict]] = defaultdict(list)
    trend_paths: dict[str, dict] = {}
    bets_by_trend: dict[str, list[dict]] = defaultdict(list)
    bets_by_limit: dict[str, list[dict]] = defaultdict(list)

    for b in bets:
        v = by_slug_res.get(b["slug"], {}).get("verdict", "UNBENCHED")
        b_item = {
            "slug": b["slug"],
            "title": plain_english(b["title"]),
            "verdict": v,
            "limits": b["colliding_limits"],
            "summary": plain_english(by_slug_res.get(b["slug"], {}).get("summary", b["hypothesis"])),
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
            mat_lbl = maturity_label(t["maturity"])
            trends_by_limit[lim].append(
                {
                    "slug": slug,
                    "title": plain_english(t["title"]),
                    "theme": plain_english(theme["title"]),
                    "maturity": mat_lbl,
                    "gap": plain_english(t["three_lenses"]["gap_diagnosis"]),
                }
            )
            anchors = [
                {
                    "repo": a["repo"],
                    "repo_label": repo_label(a["repo"]),
                    "path": a["path"],
                    "why": plain_english(a["why"]),
                }
                for a in t["mml"]["layer_3"].get("course_anchors", [])
            ]
            anchor_repos = {a["repo"] for a in anchors}
            related_pkts = [
                p for p in packets_by_limit.get(lim, []) if p["repo"] in anchor_repos
            ][:6]
            if not related_pkts:
                related_pkts = packets_by_limit.get(lim, [])[:4]
            trend_paths[slug] = {
                "slug": slug,
                "title": plain_english(t["title"]),
                "theme": plain_english(theme["title"]),
                "limit": LIMIT_LABELS.get(lim, lim),
                "maturity": mat_lbl,
                "question": plain_english(t["mml"]["layer_1"]["question_and_purpose"]),
                "gap": plain_english(t["three_lenses"]["gap_diagnosis"]),
                "disproof": plain_english(t["why_ladder"]["disproof_test"]),
                "anchors": anchors,
                "packets": related_pkts,
                "bets": bets_by_trend.get(slug, []),
            }

    # Build interactive 3-column SVG (Course Guides -> 6 Fundamental Limits -> Stress Tests)
    svg_h = 460
    svg_parts = [
        f'<svg id="conceptFlowSvg" viewBox="0 0 980 {svg_h}" role="img" aria-label="How course foundations connect to real-world bottlenecks" style="width:100%;height:auto;display:block;background:#fbf8f3;border:1px solid var(--border);border-radius:8px">'
    ]
    # Column headers
    svg_parts.append('<text x="115" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#6b5b4b" font-family="-apple-system,sans-serif">UNIVERSITY FOUNDATIONS</text>')
    svg_parts.append('<text x="490" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#1f5f5b" font-family="-apple-system,sans-serif">SIX FUNDAMENTAL LIMITS (CLICK TO INSPECT)</text>')
    svg_parts.append('<text x="860" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#b54524" font-family="-apple-system,sans-serif">REAL-WORLD GAPS &amp; STRESS TESTS</text>')

    for idx, lim in enumerate(lim_keys):
        y = 58 + idx * 66
        svg_parts.append(
            f'<path class="g-edge" data-lim="{lim}" d="M 220 {y+22} C 295 {y+22}, 305 {y+22}, 365 {y+22}" fill="none" stroke="#c8bfb2" stroke-width="2.2"/>'
        )
        svg_parts.append(
            f'<path class="g-edge" data-lim="{lim}" d="M 615 {y+22} C 680 {y+22}, 690 {y+22}, 750 {y+22}" fill="none" stroke="#c8bfb2" stroke-width="2.2"/>'
        )
        svg_parts.append(
            f'<g class="g-node" data-lim="{lim}" style="cursor:pointer">'
            f'<rect x="20" y="{y}" width="200" height="44" rx="6" fill="#fff" stroke="#d8cfc2" stroke-width="1.5"/>'
            f'<text x="120" y="{y+19}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#2c241e" font-family="-apple-system,sans-serif">Course Guides</text>'
            f'<text x="120" y="{y+35}" text-anchor="middle" font-size="10.5" fill="#6b5b4b" font-family="-apple-system,sans-serif">Plain-English explainers</text>'
            f'</g>'
        )
        svg_parts.append(
            f'<g class="g-node g-hub" data-lim="{lim}" style="cursor:pointer">'
            f'<rect x="365" y="{y}" width="250" height="44" rx="8" fill="#e3f0ef" stroke="#1f5f5b" stroke-width="2"/>'
            f'<text x="490" y="{y+26}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1f5f5b" font-family="-apple-system,sans-serif">{_esc(LIMIT_LABELS[lim])}</text>'
            f'</g>'
        )
        svg_parts.append(
            f'<g class="g-node" data-lim="{lim}" style="cursor:pointer">'
            f'<rect x="750" y="{y}" width="210" height="44" rx="6" fill="#fff" stroke="#d8cfc2" stroke-width="1.5"/>'
            f'<text x="855" y="{y+19}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#2c241e" font-family="-apple-system,sans-serif">Real-World Stress Tests</text>'
            f'<text x="855" y="{y+35}" text-anchor="middle" font-size="10.5" fill="#b54524" font-family="-apple-system,sans-serif">Gaps &amp; pass-fail checks</text>'
            f'</g>'
        )
    svg_parts.append("</svg>")

    limit_data = {
        lim: {
            "label": LIMIT_LABELS[lim],
            "repos": sorted(repos_by_limit[lim]),
            "packets": packets_by_limit[lim][:12],
            "trends": trends_by_limit[lim],
            "bets": bets_by_limit[lim],
        }
        for lim in lim_keys
    }

    trend_options = "".join(
        f'<option value="{_esc(slug)}">{esc_plain(t["title"])} ({_esc(LIMIT_LABELS.get(t["why_ladder"]["fundamental_limit"], ""))})</option>'
        for slug, t in sorted(trends.items(), key=lambda kv: kv[1]["title"])
    )

    hero = """<p class="eyebrow">First-Principles Topic Map</p>
<h1>How Six Physical &amp; Human Limits Connect Theory to Real Products</h1>
<p class="lede">Every major failure in modern AI — slow answers, gamed scores, clumsy robots, or missed rare cases — traces back to one of six enduring limits. Click any limit below to follow the chain from university foundations to real-world gaps.</p>"""

    main = f"""<section class="panel">
  <p class="eyebrow">Interactive Flow Map</p>
  <h2>Click Any Fundamental Limit to Follow the Chain From Theory to Real Use</h2>
  {"".join(svg_parts)}
  <div id="limitInspector" style="margin-top:1.1rem"></div>
</section>

<section class="panel" id="learning-path-panel">
  <p class="eyebrow">Reading Order Builder</p>
  <h2>Shortest Reading Order From Course Foundations to Any Topic</h2>
  <div style="display:flex;flex-wrap:wrap;gap:0.7rem;align-items:center;margin-bottom:1rem">
    <label for="pathTrendSelect" style="font-family:-apple-system,sans-serif;font-size:0.88rem;font-weight:600">Choose a Topic:</label>
    <select id="pathTrendSelect" style="flex:1 1 320px;padding:0.55rem 0.8rem;border:1px solid var(--border);border-radius:6px;background:#fff;color:var(--ink);font-size:0.92rem">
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
      el.setAttribute('fill', active ? '#ffffff' : '#1f5f5b');
    }});

    const repoChips = d.repos.map(r => '<span class="chip">' + escHtml(r) + '</span>').join('');
    const trendLis = d.trends.map(t =>
      `<li><a href="trends/${{escHtml(t.slug)}}.html"><strong>${{escHtml(t.title)}}</strong></a> <span class="chip maturity">${{escHtml(t.maturity)}}</span></li>`
    ).join('');
    const betLis = d.bets.map(b =>
      `<li><a href="opportunities.html#${{escHtml(b.slug)}}"><strong>${{escHtml(b.title)}}</strong></a> <span class="verdict-badge verdict-${{escHtml(b.verdict)}}">${{escHtml(b.verdict)}}</span></li>`
    ).join('');
    const pktLis = d.packets.map(p =>
      `<li><a href="${{escHtml(p.url)}}" target="_blank" rel="noopener"><strong>${{escHtml(p.title)}}</strong></a> <span class="chip">${{escHtml(p.repo_label || p.repo)}}</span></li>`
    ).join('');

    document.getElementById('limitInspector').innerHTML =
      `<div class="banner"><strong>Active Limit: ${{escHtml(d.label)}}</strong> — Foundational course guides, topic guides, and stress tests shaped by this wall.</div>` +
      `<div class="grid">` +
        `<div class="card"><h3>Course Foundations</h3><div class="chips" style="margin-bottom:0.6rem">${{repoChips}}</div><ul>${{pktLis}}</ul></div>` +
        `<div class="card"><h3>Topic Guides</h3><ul>${{trendLis}}</ul></div>` +
        `<div class="card"><h3>Stress Tests</h3><ul>${{betLis}}</ul></div>` +
      `</div>`;
  }}

  function renderPath(slug) {{
    const p = TREND_PATHS[slug];
    if (!p) return;
    const anchorLis = p.anchors.map(a =>
      `<li><a href="https://github.com/mehtama1234/${{escHtml(a.repo)}}/blob/HEAD/${{escHtml(a.path)}}" target="_blank" rel="noopener"><strong>${{escHtml(a.repo_label || a.repo)}}</strong></a> — ${{escHtml(a.why)}}</li>`
    ).join('');
    const pktLis = p.packets.map(k =>
      `<li><a href="${{escHtml(k.url)}}" target="_blank" rel="noopener"><strong>${{escHtml(k.title)}}</strong></a> <span class="chip">${{escHtml(k.repo_label || k.repo)}}</span></li>`
    ).join('');
    const betLis = p.bets.length
      ? p.bets.map(b => `<li><a href="opportunities.html#${{escHtml(b.slug)}}"><strong>${{escHtml(b.title)}}</strong></a> <span class="verdict-badge verdict-${{escHtml(b.verdict)}}">${{escHtml(b.verdict)}}</span><br/><small>${{escHtml(b.summary)}}</small></li>`).join('')
      : `<li>No direct stress test linked yet — open area to explore under <strong>${{escHtml(p.limit)}}</strong>.</li>`;

    document.getElementById('learningPathOut').innerHTML =
      `<div class="grid">` +
        `<div class="card"><p class="eyebrow">Step 1 · Course Foundations</p><h3>Background Reading</h3><ul>${{anchorLis}}${{pktLis}}</ul></div>` +
        `<div class="card"><p class="eyebrow">Step 2 · Topic Guide</p><h3><a href="trends/${{escHtml(p.slug)}}.html">${{escHtml(p.title)}}</a></h3><p>${{escHtml(p.question)}}</p><p><strong>Where it breaks in real use:</strong> ${{escHtml(p.gap)}}</p><p><strong>What would prove this wrong:</strong> ${{escHtml(p.disproof)}}</p></div>` +
        `<div class="card"><p class="eyebrow">Step 3 · Stress Tests</p><h3>Testable Demos</h3><ul>${{betLis}}</ul></div>` +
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

    return shell_fn("Topic Map & Reading Paths", "graph", hero, main, depth=0)


def build_papers_page(
    papers: list[dict],
    trends: dict[str, dict],
    bets: list[dict],
    vision_map: dict,
    shell_fn: Callable[..., str],
) -> str:
    bets_by_slug = {b["slug"]: b for b in bets}
    ns_names = {ns["id"]: plain_english(ns["name"].split(" — ")[0]) for ns in vision_map.get("north_stars", [])}

    hero = """<p class="eyebrow">Evidence-Checked Research Library</p>
<h1>What Landmark Papers Actually Prove — and What They Do Not</h1>
<p class="lede">Every primary paper summarized into what changed, what it actually proves, and what it means for real products — separating real causes from benchmark hype. All drafts stay marked as awaiting human review until checked.</p>"""

    lens_pills = ['<button class="pill active" data-plens="all">All views</button>'] + [
        f'<button class="pill" data-plens="{l}">{_esc(lens_label(l))}</button>' for l in ("academia", "industrial_lab", "industry")
    ]
    ns_pills = ['<button class="pill active" data-pns="all">All Product Goals</button>'] + [
        f'<button class="pill" data-pns="{ns["id"]}">{_esc(plain_english(ns["name"].split(" — ")[0]))}</button>'
        for ns in vision_map.get("north_stars", [])
    ]

    cards = []
    for p in papers:
        lim = p["fundamental_limit"]
        vvu = p["verified_vs_unverified"]
        ns_attr = " ".join(p.get("north_star_ids", []))
        tlinks = "".join(
            f'<a class="chip" href="trends/{_esc(ts)}.html">{esc_plain(trends[ts]["title"])}</a>'
            for ts in p.get("trend_slugs", [])
            if ts in trends
        )
        blinks = "".join(
            f'<a class="chip maturity" href="opportunities.html#{_esc(bs)}">Stress test: {esc_plain(bets_by_slug[bs]["title"])}</a>'
            for bs in p.get("bet_slugs", [])
            if bs in bets_by_slug
        )
        ns_chips = "".join(
            f'<a class="chip limit" href="vision.html#{_esc(nid)}">{_esc(ns_names.get(nid, nid))}</a>'
            for nid in p.get("north_star_ids", [])
        )
        status_txt = review_status_label(p.get("review_status", ""), p.get("claims_allowed"))
        cards.append(f"""<article class="panel paper-card" data-plens="{_esc(p['lens'])}" data-pns="{_esc(ns_attr)}">
  <p class="eyebrow">{_esc(lens_label(p['lens']))} · {_esc(p.get('year', ''))} · {esc_plain(p['venue_or_source'])} · {_esc(status_txt)}</p>
  <h3>{esc_plain(p['title'])}</h3>
  <p><strong>Core claim:</strong> {esc_plain(p['core_claim'])}</p>
  <p><strong>What changed:</strong> {esc_plain(p['mechanism_delta'])}</p>
  <div class="grid" style="margin:0.6rem 0">
    <div class="card"><p class="eyebrow">What It Proves</p><p>{esc_plain(vvu['establishes'])}</p></div>
    <div class="card"><p class="eyebrow">What It Does Not Prove</p><p>{esc_plain(vvu['does_not_establish'])}</p></div>
  </div>
  <p><strong>What this means for products:</strong> {esc_plain(p['product_implication'])}</p>
  <div class="chips"><span class="chip limit">{_esc(LIMIT_LABELS.get(lim, lim))}</span>{ns_chips}{tlinks}{blinks}</div>
</article>""")

    script = """<script>
(function() {
  let activeLens = 'all';
  let activeNs = 'all';
  function apply() {
    let shown = 0;
    document.querySelectorAll('.paper-card').forEach(c => {
      const okLens = activeLens === 'all' || c.dataset.plens === activeLens;
      const okNs = activeNs === 'all' || (c.dataset.pns || '').split(' ').includes(activeNs);
      const vis = okLens && okNs;
      c.classList.toggle('hidden', !vis);
      if (vis) shown++;
    });
    const el = document.getElementById('paperFilterCount');
    if (el) el.textContent = (activeLens === 'all' && activeNs === 'all') ? 'All findings' : (shown + (shown === 1 ? ' match' : ' matches'));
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
        f'<div class="filters" id="paper-lens-filters">{"".join(lens_pills)}<span id="paperFilterCount" class="chip">All findings</span></div>'
        f'<div class="filters" id="paper-ns-filters">{"".join(ns_pills)}</div>'
        f'{"".join(cards)}{script}'
    )
    return shell_fn("Papers", "papers", hero, main, depth=0)


def build_vision_page(vision_map: dict, trends: dict[str, dict], shell_fn: Callable[..., str]) -> str:
    nstars = vision_map.get("north_stars", [])

    hero = """<p class="eyebrow">Product Vision &amp; Long-Term Goals</p>
<h1>Where Lasting Systems Win When Raw AI Models Become Cheap</h1>
<p class="lede">As open AI models get cheaper every month, lasting engineering value moves to the layers around the model — faster memory movement, automatic checking, safety rules, and real-world feedback loops.</p>"""

    pills = "".join(
        f'<button class="pill" data-vns="{_esc(ns["id"])}">{esc_plain(ns["name"].split(" — ")[0])}</button>'
        for ns in nstars
    )

    sections = []
    for ns in nstars:
        limits = "".join(f'<span class="chip limit">{_esc(LIMIT_LABELS.get(l, l))}</span>' for l in ns["binding_limits"])
        charters = "".join(f'<li>{esc_plain(c)}</li>' for c in ns["charter_docs"])
        ui_mods = "".join(f'<li>{esc_plain(m)}</li>' for m in ns["signal_desk_ui_modules"])
        antis = "".join(f'<li>{esc_plain(a)}</li>' for a in ns["anti_patterns"])
        paper_lis = "".join(
            f'<li><a href="papers.html"><strong>{esc_plain(p["title"])}</strong></a> ({_esc(lens_label(p["lens"]))}) — {esc_plain(p["core_claim"])}</li>'
            for p in ns["papers"]
        )
        bet_lis = "".join(
            f'<li><a href="opportunities.html#{_esc(b["slug"])}"><strong>{esc_plain(b["title"])}</strong></a> '
            f'<span class="verdict-badge verdict-{_esc(b["verdict"])}">{_esc(b["verdict"])}</span> — {esc_plain(b["summary"])}</li>'
            for b in ns["bets"]
        )
        trend_chips = "".join(
            f'<a class="chip" href="trends/{_esc(ts)}.html">{esc_plain(trends[ts]["title"])}</a>'
            for ts in ns["trend_slugs"][:10]
            if ts in trends
        )
        rm = ns["roadmap"]
        sections.append(f"""<section class="panel vision-card" id="{_esc(ns['id'])}" data-vns="{_esc(ns['id'])}">
  <p class="eyebrow">{esc_plain(ns['category'])}</p>
  <h2>{esc_plain(ns['name'])}</h2>
  <div class="chips" style="margin-bottom:0.75rem">{limits}</div>
  <p><strong>Core Product Goal:</strong> {esc_plain(ns['thesis'])}</p>
  <div class="grid" style="margin:0.85rem 0">
    <div class="card">
      <h3>Building Blocks &amp; Design Docs</h3>
      <p class="eyebrow">Interface Building Blocks</p>
      <ul>{ui_mods}</ul>
      <p class="eyebrow" style="margin-top:0.6rem">Design Plans</p>
      <ul>{charters}</ul>
    </div>
    <div class="card">
      <h3>Staged Roadmap &amp; Stop Rules</h3>
      <ul>
        <li><strong>Now (2 Weeks):</strong> {esc_plain(rm['now_2w'])}</li>
        <li><strong>Next (90 Days):</strong> {esc_plain(rm['next_90d'])}</li>
        <li><strong>Long-Term Goal (12 Months):</strong> {esc_plain(rm['north_star_12m'])}</li>
      </ul>
      <p><strong>When to stop:</strong> {esc_plain(ns['kill_gates'])}</p>
    </div>
    <div class="card">
      <h3>Common Traps (What Breaks Simple Competitors)</h3>
      <ul>{antis}</ul>
    </div>
  </div>
  <h3>Supporting Research Papers</h3>
  <ul>{paper_lis}</ul>
  <h3>Testable Stress Tests</h3>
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
        f'<div class="filters" id="vision-filters"><button class="pill active" data-vns="all">All Product Layers</button>{pills}</div>'
        f'{"".join(sections)}{script}'
    )
    return shell_fn("Product Vision", "vision", hero, main, depth=0)


