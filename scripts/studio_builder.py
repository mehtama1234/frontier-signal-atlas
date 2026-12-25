#!/usr/bin/env python3
"""Build the local-first, zero-CDN Interactive Practice & Review Studio (site/studio.html)."""
from __future__ import annotations

import json

from atlas_views import (
    LIMIT_LABELS,
    maturity_label,
    plain_english,
    repo_label,
    review_status_label,
)


def build_studio_page(taxonomy: dict, trends: dict[str, dict], graph: dict, shell_fn) -> str:
    theme_titles = {t["id"]: plain_english(t["title"]) for t in taxonomy["themes"]}

    trend_items = []
    for slug, t in sorted(trends.items()):
        l1 = t["mml"]["layer_1"]
        l2 = t["mml"]["layer_2"]
        wl = t["why_ladder"]
        tl = t["three_lenses"]
        tr = l2["transfer"]
        rub = tr["rubric"]
        lim = wl["fundamental_limit"]
        trend_items.append({
            "slug": slug,
            "title": plain_english(t["title"]),
            "theme_id": t["theme_id"],
            "theme_title": theme_titles.get(t["theme_id"], t["theme_id"]),
            "limit": lim,
            "limit_label": LIMIT_LABELS.get(lim, lim),
            "maturity": maturity_label(t.get("maturity", "")),
            "review_status": review_status_label(t.get("review_status", ""), t.get("claims_allowed")),
            "plain_answer": plain_english(l1["layer_1_plain_answer"]),
            "gap_diagnosis": plain_english(tl["gap_diagnosis"]),
            "disproof_test": plain_english(wl["disproof_test"]),
            "transfer_prompt": plain_english(tr["prompt"]),
            "strong": plain_english(rub["strong"]),
            "partial": plain_english(rub["partial"]),
            "misconception": plain_english(rub["misconception"]),
        })

    course_items = [
        {
            "id": e["id"],
            "repo": e["repo"],
            "repo_label": repo_label(e["repo"]),
            "title": plain_english(e["title"]),
            "limit": e["fundamental_limit"],
            "limit_label": LIMIT_LABELS.get(e["fundamental_limit"], e["fundamental_limit"]),
            "question": plain_english(e.get("question", "")),
            "url": e["packet_url"],
        }
        for e in graph["entries"]
    ]

    payload = json.dumps(
        {"trends": trend_items, "courses": course_items, "limitLabels": LIMIT_LABELS},
        ensure_ascii=False,
    ).replace("</", "<\\/")

    hero = """<p class="eyebrow">Practice Studio · Runs Locally in Your Browser</p>
<h1>Test Your Intuition on Unfamiliar Real-World Puzzles</h1>
<p class="lede">If you truly understand why a system hits a memory wire, wait-time, or score-gaming wall, you can predict what happens in a brand-new setting. Practice blind puzzles, check your own answers, and record human review decisions locally.</p>"""

    main = f"""<style>
.st-tabs {{ display:flex; gap:0.5rem; flex-wrap:wrap; margin-bottom:1.1rem; }}
.st-tab {{ padding:0.5rem 1rem; border-radius:8px; border:1px solid var(--rule, #d6ccc2); background:var(--surface, #fff); cursor:pointer; font-weight:600; color:inherit; }}
.st-tab.active {{ background:#b54524; color:#fff; border-color:#b54524; }}
.st-bar {{ display:flex; gap:0.75rem; flex-wrap:wrap; align-items:center; margin-bottom:1rem; }}
.st-bar select, .st-bar input {{ padding:0.45rem 0.7rem; border-radius:6px; border:1px solid var(--rule, #cfc4b8); background:var(--surface, #fff); color:inherit; font-size:0.92rem; }}
.st-metrics {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:0.75rem; margin-bottom:1.2rem; }}
.st-metric {{ padding:0.75rem 0.9rem; border-radius:8px; border:1px solid var(--rule, #d6ccc2); background:var(--surface, #fffdf9); }}
.st-metric strong {{ display:block; font-size:1.45rem; color:#b54524; }}
.st-card {{ padding:1.25rem; border-radius:10px; border:1px solid var(--rule, #d6ccc2); background:var(--surface, #fffdf9); margin-bottom:1rem; }}
.st-btn {{ padding:0.45rem 0.9rem; border-radius:6px; border:1px solid var(--rule, #cfc4b8); background:var(--surface, #fff); color:inherit; cursor:pointer; font-weight:600; margin-right:0.4rem; margin-top:0.4rem; }}
.st-btn.primary {{ background:#1f5f5b; color:#fff; border-color:#1f5f5b; }}
.st-btn.warn {{ background:#b87a24; color:#fff; border-color:#b87a24; }}
.st-btn.danger {{ background:#a64b2a; color:#fff; border-color:#a64b2a; }}
.st-textarea {{ width:100%; min-height:78px; padding:0.6rem; border-radius:6px; border:1px solid var(--rule, #cfc4b8); background:var(--bg, #faf6ef); color:inherit; font-family:inherit; margin:0.5rem 0; box-sizing:border-box; }}
.st-hidden {{ display:none; }}
.st-code {{ width:100%; min-height:110px; font-family:monospace; font-size:0.84rem; padding:0.65rem; border-radius:6px; border:1px solid var(--rule, #cfc4b8); background:#1d1916; color:#f2e8dc; box-sizing:border-box; }}
.st-list {{ list-style:none; padding:0; margin:0; }}
.st-list li {{ padding:0.6rem 0; border-bottom:1px solid var(--rule, #e5ddd4); }}
</style>

<div class="st-metrics" id="studioMetrics"></div>

<div class="st-tabs" role="tablist">
  <button class="st-tab active" data-tab="dojo" type="button">1. Practice Puzzles</button>
  <button class="st-tab" data-tab="review" type="button">2. Review Desk</button>
  <button class="st-tab" data-tab="revisit" type="button">3. Revisit Queue</button>
  <button class="st-tab" data-tab="explorer" type="button">4. Course Guides</button>
</div>

<section id="pane-dojo">
  <div class="st-bar">
    <select id="dojoLimit"><option value="">All Fundamental Limits</option></select>
    <select id="dojoTheme"><option value="">All Themes</option></select>
    <select id="dojoFilter">
      <option value="all">All Puzzles</option>
      <option value="unscored">Unscored Only</option>
      <option value="due">Needs Revisit / Partial</option>
    </select>
    <button class="st-btn" id="dojoPrev" type="button">&larr; Prev</button>
    <button class="st-btn" id="dojoNext" type="button">Next &rarr;</button>
    <span id="dojoCounter" style="font-size:0.9rem;opacity:0.8;"></span>
  </div>
  <div class="st-card" id="dojoCard"></div>
</section>

<section id="pane-review" class="st-hidden">
  <div class="st-bar">
    <select id="revLimit"><option value="">All Limits</option></select>
    <button class="st-btn" id="revPrev" type="button">&larr; Prev</button>
    <button class="st-btn" id="revNext" type="button">Next &rarr;</button>
    <span id="revCounter" style="font-size:0.9rem;opacity:0.8;"></span>
  </div>
  <div class="st-card" id="revCard"></div>
  <div class="st-card">
    <h3>Save Your Review Decisions Locally</h3>
    <p>Copy and run these commands in your local checkout to record your browser reviews and mark accepted guides as reviewed.</p>
    <textarea class="st-code" id="revExport" readonly></textarea>
  </div>
</section>

<section id="pane-revisit" class="st-hidden">
  <div class="st-card">
    <h3>Revisit Queue</h3>
    <p>Puzzles graded <strong>Partial</strong> or <strong>Needs Revisit</strong> appear here automatically so you can try them again later.</p>
    <ul class="st-list" id="revisitList"></ul>
  </div>
</section>

<section id="pane-explorer" class="st-hidden">
  <div class="st-bar">
    <input id="expQuery" type="search" placeholder="Search course guides, everyday ideas, or limits..." style="min-width:240px;">
    <select id="expLimit"><option value="">All Fundamental Limits</option></select>
    <select id="expRepo"><option value="">All Subjects</option></select>
    <span id="expCount" style="font-size:0.9rem;opacity:0.8;"></span>
  </div>
  <div class="st-card">
    <ul class="st-list" id="expList"></ul>
  </div>
</section>

<script id="studioData" type="application/json">{payload}</script>
<script>
(function () {{
  const DATA = JSON.parse(document.getElementById('studioData').textContent);
  const LIMIT_LABELS = DATA.limitLabels || {{}};
  const KEY = 'fsa-studio-v1';
  let state = {{ grades: {{}}, reviews: {{}} }};
  try {{
    const saved = JSON.parse(localStorage.getItem(KEY) || '{{}}');
    if (saved && typeof saved === 'object') state = Object.assign(state, saved);
  }} catch (_) {{}}
  function save() {{ try {{ localStorage.setItem(KEY, JSON.stringify(state)); }} catch (_) {{}} }}
  function esc(s) {{ return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }}

  const LIMITS = ['information','waiting_or_movement','feedback_or_delay','sample_support','boundary_constraint','incentive_or_proxy_gap'];
  const THEMES = Array.from(new Map(DATA.trends.map(t => [t.theme_id, t.theme_title])).entries());
  const REPOS = Array.from(new Map(DATA.courses.map(c => [c.repo, c.repo_label || c.repo])).entries()).sort((a, b) => a[1].localeCompare(b[1]));

  function fillSelect(id, opts) {{
    const sel = document.getElementById(id);
    opts.forEach(([v, l]) => {{ const o = document.createElement('option'); o.value = v; o.textContent = l; sel.appendChild(o); }});
  }}
  fillSelect('dojoLimit', LIMITS.map(x => [x, LIMIT_LABELS[x] || x]));
  fillSelect('revLimit', LIMITS.map(x => [x, LIMIT_LABELS[x] || x]));
  fillSelect('expLimit', LIMITS.map(x => [x, LIMIT_LABELS[x] || x]));
  fillSelect('dojoTheme', THEMES);
  fillSelect('expRepo', REPOS);

  function renderMetrics() {{
    const gvals = Object.values(state.grades);
    const strong = gvals.filter(g => g === 'strong').length;
    const due = gvals.filter(g => g === 'partial' || g === 'revisit').length;
    const revDone = Object.keys(state.reviews).length;
    document.getElementById('studioMetrics').innerHTML = `
      <div class="st-metric"><strong>${{strong}}</strong><span>Mastered (Strong)</span></div>
      <div class="st-metric"><strong>${{due}}</strong><span>Due to Revisit</span></div>
      <div class="st-metric"><strong>${{revDone}}</strong><span>Local Reviews Saved</span></div>`;
  }}

  // Tabs
  document.querySelectorAll('.st-tab').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('.st-tab').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      ['dojo','review','revisit','explorer'].forEach(p => {{
        document.getElementById('pane-' + p).classList.toggle('st-hidden', btn.dataset.tab !== p);
      }});
      if (btn.dataset.tab === 'revisit') renderRevisit();
      if (btn.dataset.tab === 'review') renderReview();
      if (btn.dataset.tab === 'explorer') renderExplorer();
    }});
  }});

  // 1. Practice Puzzles
  let dojoIdx = 0;
  function filteredDojo() {{
    const lim = document.getElementById('dojoLimit').value;
    const th = document.getElementById('dojoTheme').value;
    const fl = document.getElementById('dojoFilter').value;
    return DATA.trends.filter(t => {{
      if (lim && t.limit !== lim) return false;
      if (th && t.theme_id !== th) return false;
      const g = state.grades[t.slug];
      if (fl === 'unscored' && g) return false;
      if (fl === 'due' && g !== 'partial' && g !== 'revisit') return false;
      return true;
    }});
  }}
  function renderDojo() {{
    const list = filteredDojo();
    const card = document.getElementById('dojoCard');
    const ctr = document.getElementById('dojoCounter');
    if (!list.length) {{
      ctr.textContent = '0 / 0';
      card.innerHTML = '<p>No puzzles match this filter.</p>';
      return;
    }}
    if (dojoIdx >= list.length) dojoIdx = 0;
    if (dojoIdx < 0) dojoIdx = list.length - 1;
    const t = list[dojoIdx];
    const curGrade = state.grades[t.slug] || 'unscored';
    ctr.textContent = `${{dojoIdx + 1}} / ${{list.length}} (grade: ${{curGrade}})`;
    card.innerHTML = `
      <p style="font-size:0.82rem;text-transform:uppercase;letter-spacing:0.06em;color:#b54524;margin:0 0 0.3rem;">${{esc(t.limit_label || t.limit)}} · ${{esc(t.theme_title)}}</p>
      <h2 style="margin:0 0 0.6rem;">${{esc(t.title)}}</h2>
      <p><strong>Try to predict first:</strong> ${{esc(t.transfer_prompt)}}</p>
      <textarea class="st-textarea" placeholder="Write your prediction and reason before revealing the answer key..."></textarea>
      <div>
        <button class="st-btn primary" id="revealBtn" type="button">Reveal Answer Key</button>
        <a class="st-btn" href="trends/${{esc(t.slug)}}.html" style="text-decoration:none;">Read Full Guide &rarr;</a>
      </div>
      <div id="rubricBox" class="st-hidden" style="margin-top:1rem;padding-top:1rem;border-top:1px solid var(--rule,#d6ccc2);">
        <p><strong>Strong answer:</strong> ${{esc(t.strong)}}</p>
        <p><strong>Partial answer:</strong> ${{esc(t.partial)}}</p>
        <p><strong>Common trap:</strong> ${{esc(t.misconception)}}</p>
        <p><strong>Plain-English summary:</strong> ${{esc(t.plain_answer)}}</p>
        <p><strong>What would prove this wrong:</strong> ${{esc(t.disproof_test)}}</p>
        <div style="margin-top:0.75rem;">
          <strong>Self-Grade:</strong>
          <button class="st-btn primary" data-grade="strong" type="button">Strong (Mastered)</button>
          <button class="st-btn warn" data-grade="partial" type="button">Partial (Revisit)</button>
          <button class="st-btn danger" data-grade="revisit" type="button">Needs Revisit</button>
        </div>
      </div>`;
    document.getElementById('revealBtn').addEventListener('click', () => {{
      document.getElementById('rubricBox').classList.remove('st-hidden');
    }});
    card.querySelectorAll('[data-grade]').forEach(b => {{
      b.addEventListener('click', () => {{
        state.grades[t.slug] = b.dataset.grade;
        save(); renderMetrics(); renderDojo();
      }});
    }});
  }}
  ['dojoLimit','dojoTheme','dojoFilter'].forEach(id => document.getElementById(id).addEventListener('change', () => {{ dojoIdx = 0; renderDojo(); }}));
  document.getElementById('dojoPrev').addEventListener('click', () => {{ dojoIdx--; renderDojo(); }});
  document.getElementById('dojoNext').addEventListener('click', () => {{ dojoIdx++; renderDojo(); }});

  // 2. Review Desk
  let revIdx = 0;
  function filteredRev() {{
    const lim = document.getElementById('revLimit').value;
    return DATA.trends.filter(t => !lim || t.limit === lim);
  }}
  function renderRevExport() {{
    const lines = Object.entries(state.reviews).map(([slug, r]) =>
      `python3 scripts/review_ledger.py record --slug "${{slug}}" --decision "${{r.decision}}" --note "${{(r.note || 'Reviewed in Studio').replace(/"/g, "'")}}"`
    );
    document.getElementById('revExport').value = lines.length ? lines.join('\\n') : '# Record Accept / Revise / Reject decisions above to generate save commands.';
  }}
  function renderReview() {{
    const list = filteredRev();
    if (!list.length) return;
    if (revIdx >= list.length) revIdx = 0;
    if (revIdx < 0) revIdx = list.length - 1;
    const t = list[revIdx];
    const saved = state.reviews[t.slug] || {{ decision: 'unreviewed', note: '' }};
    document.getElementById('revCounter').textContent = `${{revIdx + 1}} / ${{list.length}} (decision: ${{saved.decision}})`;
    document.getElementById('revCard').innerHTML = `
      <p style="font-size:0.82rem;text-transform:uppercase;color:#b54524;margin:0 0 0.3rem;">${{esc(t.limit_label || t.limit)}} · ${{esc(t.review_status)}}</p>
      <h2 style="margin:0 0 0.6rem;">${{esc(t.title)}}</h2>
      <p><strong>Plain-English summary:</strong> ${{esc(t.plain_answer)}}</p>
      <p><strong>Where it breaks in real use:</strong> ${{esc(t.gap_diagnosis)}}</p>
      <p><strong>What would prove this wrong:</strong> ${{esc(t.disproof_test)}}</p>
      <textarea class="st-textarea" id="revNote" placeholder="Optional review note...">${{esc(saved.note)}}</textarea>
      <div>
        <button class="st-btn primary" data-dec="accept" type="button">Accept (mark as reviewed)</button>
        <button class="st-btn warn" data-dec="revise" type="button">Revise</button>
        <button class="st-btn danger" data-dec="reject" type="button">Reject</button>
      </div>`;
    document.querySelectorAll('[data-dec]').forEach(b => {{
      b.addEventListener('click', () => {{
        state.reviews[t.slug] = {{ decision: b.dataset.dec, note: document.getElementById('revNote').value.trim() }};
        save(); renderMetrics(); renderRevExport(); revIdx++; renderReview();
      }});
    }});
    renderRevExport();
  }}
  document.getElementById('revLimit').addEventListener('change', () => {{ revIdx = 0; renderReview(); }});
  document.getElementById('revPrev').addEventListener('click', () => {{ revIdx--; renderReview(); }});
  document.getElementById('revNext').addEventListener('click', () => {{ revIdx++; renderReview(); }});

  // 3. Revisit Queue
  function renderRevisit() {{
    const ul = document.getElementById('revisitList');
    const due = DATA.trends.filter(t => state.grades[t.slug] === 'partial' || state.grades[t.slug] === 'revisit');
    if (!due.length) {{
      ul.innerHTML = '<li>No puzzles queued yet. Grade any puzzle as Partial or Needs Revisit in Practice Puzzles to schedule it here.</li>';
      return;
    }}
    ul.innerHTML = due.map(t => `<li><strong>${{esc(t.title)}}</strong> (<span class="chip">${{esc(t.limit_label || t.limit)}}</span> · ${{esc(state.grades[t.slug])}}) — <a href="trends/${{esc(t.slug)}}.html">Read Guide</a></li>`).join('');
  }}

  // 4. Course Guides
  function renderExplorer() {{
    const q = document.getElementById('expQuery').value.trim().toLowerCase();
    const lim = document.getElementById('expLimit').value;
    const repo = document.getElementById('expRepo').value;
    const hits = DATA.courses.filter(c => {{
      if (lim && c.limit !== lim) return false;
      if (repo && c.repo !== repo) return false;
      if (q && !(c.title + ' ' + c.question + ' ' + (c.repo_label || c.repo)).toLowerCase().includes(q)) return false;
      return true;
    }});
    document.getElementById('expCount').textContent = (q || lim || repo)
      ? `${{hits.length}} matching guides`
      : 'All course guides';
    document.getElementById('expList').innerHTML = hits.slice(0, 80).map(c =>
      `<li><a href="${{esc(c.url)}}" target="_blank" rel="noopener"><strong>${{esc(c.title)}}</strong></a> <span class="chip">${{esc(c.repo_label || c.repo)}}</span> · <span class="chip limit">${{esc(c.limit_label || c.limit)}}</span><br><span style="opacity:0.85;font-size:0.92rem;">${{esc(c.question.slice(0, 180))}}</span></li>`
    ).join('') + (hits.length > 80 ? `<li><em>Showing first 80 matches — narrow your search or filter.</em></li>` : '');
  }}
  ['expQuery','expLimit','expRepo'].forEach(id => document.getElementById(id).addEventListener('input', renderExplorer));

  renderMetrics();
  renderDojo();
  renderRevExport();
}})();
</script>"""

    return shell_fn("Practice Studio", "studio", hero, main, depth=0)

