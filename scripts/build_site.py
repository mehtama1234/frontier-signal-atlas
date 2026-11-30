#!/usr/bin/env python3
"""Phase 4: Build the static Signal Desk editorial site into site/."""
from __future__ import annotations

import html
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
TRENDS_DIR = ROOT / "analysis" / "trends"

LIMIT_LABELS = {
    "information": "Information",
    "incentive_or_proxy_gap": "Incentive / Proxy Gap",
    "feedback_or_delay": "Feedback / Delay",
    "sample_support": "Sample Support",
    "boundary_constraint": "Boundary Constraint",
    "waiting_or_movement": "Waiting / Movement",
}

STYLE_CSS = """\
:root {
  --espresso: #2c221e;
  --espresso-deep: #1f1714;
  --cream: #faf6f0;
  --paper: #ffffff;
  --sand: #efe7dc;
  --border: #ddd2c3;
  --ink: #261e1a;
  --muted: #66584f;
  --accent: #a64b2a;
  --accent-soft: #f6e7df;
  --teal: #1f5f5b;
  --teal-soft: #e3f0ef;
  --amber: #8a5a00;
  --amber-soft: #fbf0d9;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--cream);
  color: var(--ink);
  font-family: Georgia, "Iowan Old Style", "Times New Roman", serif;
  line-height: 1.6;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.topbar {
  background: var(--espresso-deep);
  color: var(--cream);
  border-bottom: 1px solid rgba(255,255,255,0.12);
  padding: 0.9rem 1.5rem;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.brand { font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase; font-size: 0.85rem; color: var(--cream); }
.nav { display: flex; gap: 1.2rem; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.04em; }
.nav a { color: #e8ddd0; }
.nav a.active { color: #fff; font-weight: 700; border-bottom: 2px solid var(--accent); padding-bottom: 2px; }
.hero {
  background: var(--espresso);
  color: var(--cream);
  padding: 2.8rem 1.5rem 2.4rem;
}
.hero-inner, .wrap { max-width: 1140px; margin: 0 auto; }
.eyebrow {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 0.74rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #d6b89c;
  margin: 0 0 0.5rem;
}
.card .eyebrow, .panel .eyebrow { color: var(--muted); }
h1 { font-size: clamp(1.9rem, 3.2vw, 2.7rem); line-height: 1.18; margin: 0 0 0.9rem; font-weight: 600; }
h2 { font-size: 1.45rem; margin: 2rem 0 0.6rem; color: var(--espresso); }
h3 { font-size: 1.12rem; margin: 0.6rem 0 0.4rem; color: var(--espresso); }
.lede { max-width: 72ch; color: #e8ddd0; font-size: 1.05rem; margin: 0 0 1.4rem; }
.stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 0.8rem;
  margin-top: 1.4rem;
}
.stat {
  background: rgba(255,255,255,0.07);
  border: 1px solid rgba(255,255,255,0.14);
  border-radius: 6px;
  padding: 0.85rem 1rem;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.stat strong { display: block; font-size: 1.45rem; color: #fff; }
.stat span { font-size: 0.8rem; color: #d6c8bc; }
main.wrap { padding: 2rem 1.5rem 3.5rem; }
.banner {
  background: var(--amber-soft);
  border-left: 4px solid var(--amber);
  padding: 0.85rem 1rem;
  border-radius: 4px;
  margin: 0 0 1.5rem;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 0.88rem;
}
.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin: 0 0 1.6rem;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.pill {
  background: var(--paper);
  border: 1px solid var(--border);
  color: var(--ink);
  padding: 0.35rem 0.75rem;
  border-radius: 999px;
  font-size: 0.8rem;
  cursor: pointer;
}
.pill.active { background: var(--espresso); color: var(--cream); border-color: var(--espresso); }
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
  gap: 1rem;
}
.card, .panel {
  background: var(--paper);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 1.15rem 1.25rem;
}
.panel { margin-bottom: 1.2rem; }
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin: 0.6rem 0 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.chip {
  display: inline-block;
  font-size: 0.75rem;
  padding: 0.2rem 0.55rem;
  border-radius: 4px;
  background: var(--sand);
  color: var(--ink);
}
.chip.limit { background: var(--teal-soft); color: var(--teal); font-weight: 600; }
.chip.maturity { background: var(--accent-soft); color: var(--accent); font-weight: 600; }
.lens-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 0.9rem;
  margin: 1rem 0;
}
.lens {
  background: var(--cream);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 0.9rem 1rem;
}
table {
  width: 100%;
  border-collapse: collapse;
  background: var(--paper);
  border: 1px solid var(--border);
  font-size: 0.9rem;
}
th, td {
  border-bottom: 1px solid var(--border);
  padding: 0.75rem 0.8rem;
  text-align: left;
  vertical-align: top;
}
th {
  background: var(--sand);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.84em;
  background: var(--sand);
  padding: 0.1rem 0.3rem;
  border-radius: 3px;
}
footer {
  border-top: 1px solid var(--border);
  padding: 1.5rem;
  text-align: center;
  color: var(--muted);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 0.82rem;
}
.hidden { display: none !important; }
"""


def esc(val: str) -> str:
    return html.escape(str(val), quote=True)


def shell(title: str, active: str, hero_html: str, main_html: str, depth: int = 0) -> str:
    prefix = "../" * depth
    nav_items = [
        ("index", f"{prefix}index.html", "Themes & Trends"),
        ("matrix", f"{prefix}matrix.html", "3-Lens Gap Matrix"),
        ("bridge", f"{prefix}course-bridge.html", "10-Repo Course Bridge"),
    ]
    nav_html = "".join(
        f'<a href="{href}" class="{"active" if key == active else ""}">{label}</a>'
        for key, href, label in nav_items
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)} · Frontier Signal Atlas</title>
  <link rel="stylesheet" href="{prefix}style.css" />
</head>
<body>
  <header class="topbar">
    <a class="brand" href="{prefix}index.html">Frontier Signal Atlas</a>
    <nav class="nav">{nav_html}</nav>
  </header>
  <section class="hero"><div class="hero-inner">{hero_html}</div></section>
  <main class="wrap">{main_html}</main>
  <footer>Frontier Signal Atlas · 3-Lens Triangulation (Academia · Industrial Lab · Industry) + 5-Rung Why-Ladder + 3-Layer MML · Drafts await human Meaning Review.</footer>
</body>
</html>
"""


def build_index(taxonomy: dict, trends: dict[str, dict], graph: dict) -> str:
    hero = f"""<p class="eyebrow">Academia · Industrial Labs · Production Industry · 10 First-Principles Courses</p>
<h1>Frontier Signal Atlas: Themes, Subthemes &amp; Live Trends</h1>
<p class="lede">Every major AI, market, control, and physics trend triangulated across academia, industrial labs, and industry deployment—and traced down to one of six fundamental limits and the exact course foundations that explain it.</p>
<div class="stats">
  <div class="stat"><strong>{len(taxonomy['themes'])}</strong><span>Cross-cutting themes</span></div>
  <div class="stat"><strong>{len(trends)}</strong><span>3-Lens trend briefs</span></div>
  <div class="stat"><strong>{graph['repo_count']}</strong><span>Course repos bridged</span></div>
  <div class="stat"><strong>{graph['total_packets']}</strong><span>First-principles packets</span></div>
</div>"""

    filter_pills = ['<button class="pill active" data-limit="all">All limits</button>'] + [
        f'<button class="pill" data-limit="{k}">{esc(v)}</button>' for k, v in LIMIT_LABELS.items()
    ]
    sections = [
        '<div class="banner"><strong>Review Gate:</strong> All 18 Wave-1 trend briefs are pinned to inspected course sources with verified SHA-256 digests and remain at <code>review_status: draft_awaiting_meaning_review</code> (<code>claims_allowed: false</code>) pending human Meaning Review.</div>',
        f'<div class="filters" id="limit-filters">{"".join(filter_pills)}</div>',
    ]

    for theme in taxonomy["themes"]:
        cards = []
        for sub in theme["subthemes"]:
            t = trends[sub["slug"]]
            lim = t["why_ladder"]["fundamental_limit"]
            l1 = t["mml"]["layer_1"]
            cards.append(f"""<article class="card trend-card" data-limit="{esc(lim)}">
  <p class="eyebrow">{esc(t['source_repo'])}</p>
  <h3><a href="trends/{esc(sub['slug'])}.html">{esc(t['title'])}</a></h3>
  <p>{esc(l1['question_and_purpose'])}</p>
  <p><strong>Gap diagnosis:</strong> {esc(t['three_lenses']['gap_diagnosis'])}</p>
  <div class="chips">
    <span class="chip limit">{esc(LIMIT_LABELS.get(lim, lim))}</span>
    <span class="chip maturity">{esc(t['maturity'])}</span>
    <a class="chip" href="trends/{esc(sub['slug'])}.html">Open 3-lens brief →</a>
  </div>
</article>""")
        sections.append(f"""<section class="theme-block" id="{esc(theme['id'])}">
  <h2>{esc(theme['title'])}</h2>
  <p>{esc(theme['plain_question'])}</p>
  <div class="grid">{"".join(cards)}</div>
</section>""")

    script = """<script>
document.querySelectorAll('#limit-filters .pill').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#limit-filters .pill').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const lim = btn.dataset.limit;
    document.querySelectorAll('.trend-card').forEach(c => {
      c.classList.toggle('hidden', lim !== 'all' && c.dataset.limit !== lim);
    });
  });
});
</script>"""
    return shell("Themes & Trends", "index", hero, "\n".join(sections) + script, depth=0)


def build_matrix(taxonomy: dict, trends: dict[str, dict]) -> str:
    hero = """<p class="eyebrow">Triangulation View</p>
<h1>Academia vs. Industrial Lab vs. Industry Gap Matrix</h1>
<p class="lede">Compare what theorems and benchmarks establish, what labs are scaling, where production systems hit walls, and what observable test would falsify each trend.</p>"""
    rows = []
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            t = trends[sub["slug"]]
            tl = t["three_lenses"]
            wl = t["why_ladder"]
            rows.append(f"""<tr>
  <td><strong><a href="trends/{esc(sub['slug'])}.html">{esc(t['title'])}</a></strong><br/><span class="chip limit">{esc(LIMIT_LABELS.get(wl['fundamental_limit'], wl['fundamental_limit']))}</span> <span class="chip maturity">{esc(t['maturity'])}</span></td>
  <td>{esc(tl['academia_signal'])}</td>
  <td>{esc(tl['industrial_lab_signal'])}</td>
  <td>{esc(tl['industry_signal'])}</td>
  <td>{esc(tl['gap_diagnosis'])}</td>
  <td>{esc(wl['disproof_test'])}</td>
</tr>""")
    table = f"""<table>
  <thead>
    <tr><th>Trend &amp; Limit</th><th>Academia</th><th>Industrial Lab</th><th>Industry Reality</th><th>Gap Diagnosis</th><th>Disproof / Plateau Test</th></tr>
  </thead>
  <tbody>{"".join(rows)}</tbody>
</table>"""
    return shell("3-Lens Gap Matrix", "matrix", hero, table, depth=0)


def build_course_bridge(graph: dict) -> str:
    hero = f"""<p class="eyebrow">Cross-Repo Knowledge Graph</p>
<h1>10-Repository First-Principles Bridge</h1>
<p class="lede">{graph['total_packets']} validated Why-Ladder &amp; MML packets harvested across {graph['repo_count']} course repositories, unified by the 6 fundamental limits.</p>"""
    repo_cards = "".join(
        f'<div class="card"><h3><a href="{esc(r["repo_url"])}" target="_blank" rel="noopener">{esc(r["repo"])}</a></h3><p><strong>{r["packets_harvested"]}</strong> first-principles packets indexed</p></div>'
        for r in graph["repos"]
    )
    by_limit: dict[str, list[dict]] = defaultdict(list)
    for e in graph["entries"]:
        by_limit[e["fundamental_limit"]].append(e)

    limit_sections = []
    for lim, label in LIMIT_LABELS.items():
        items = by_limit.get(lim, [])
        lis = "".join(
            f'<li><a href="{esc(e["packet_url"])}" target="_blank" rel="noopener"><strong>{esc(e["title"])}</strong></a> <code>{esc(e["repo"])}</code> — {esc(e["question"][:160])}</li>'
            for e in items[:30]
        )
        more = f"<p><em>Showing first 30 of {len(items)} packets in this limit; full list in <code>data/course-graph.json</code>.</em></p>" if len(items) > 30 else ""
        limit_sections.append(f'<section class="panel"><h2 id="limit-{esc(lim)}">{esc(label)} ({len(items)} packets)</h2><ul>{lis}</ul>{more}</section>')

    main = f'<h2>Connected Course Repositories ({graph["repo_count"]})</h2><div class="grid">{repo_cards}</div><h2>Packets Grouped by Fundamental Limit</h2>{"".join(limit_sections)}'
    return shell("10-Repo Course Bridge", "bridge", hero, main, depth=0)


def build_trend_page(theme: dict, t: dict) -> str:
    tl = t["three_lenses"]
    wl = t["why_ladder"]
    l1 = t["mml"]["layer_1"]
    l2 = t["mml"]["layer_2"]
    l3 = t["mml"]["layer_3"]
    lim = wl["fundamental_limit"]

    hero = f"""<p class="eyebrow">{esc(theme['title'])} · {esc(LIMIT_LABELS.get(lim, lim))} · {esc(t['maturity'])}</p>
<h1>{esc(t['title'])}</h1>
<p class="lede">{esc(l1['question_and_purpose'])}</p>"""

    everyday = "".join(f'<span class="chip">{esc(w)}</span>' for w in l1["everyday_words"])
    terms = "".join(
        f'<tr><td><code>{esc(item["term"])}</code></td><td>{esc(item["plain_anchor"])}</td><td>{esc(item["role"])}</td></tr>'
        for item in l3["precise_terms"]
    )
    anchors = "".join(
        f'<li><a href="https://github.com/mehtama1234/{esc(a["repo"])}/blob/HEAD/{esc(a["path"])}" target="_blank" rel="noopener"><code>{esc(a["repo"])}/{esc(a["path"])}</code></a> — {esc(a["why"])}</li>'
        for a in l3["course_anchors"]
    )

    main = f"""<div class="banner"><strong>Review Gate:</strong> <code>{esc(t['review_status'])}</code> · <code>claims_allowed: {str(t['claims_allowed']).lower()}</code> · Pinned source: <code>{esc(t['source_repo'])}/{esc(t['source_path'])}</code> (<code>sha256: {esc(t['source_sha256'][:12])}…</code>, {esc(t['inspection_scope'])})</div>

<section class="panel">
  <p class="eyebrow">Three-Lens Triangulation</p>
  <h2>Academia · Industrial Lab · Industry Reality</h2>
  <div class="lens-grid">
    <div class="lens"><h3>Academia Signal</h3><p>{esc(tl['academia_signal'])}</p></div>
    <div class="lens"><h3>Industrial Lab Signal</h3><p>{esc(tl['industrial_lab_signal'])}</p></div>
    <div class="lens"><h3>Industry Deployment Signal</h3><p>{esc(tl['industry_signal'])}</p></div>
  </div>
  <p><strong>Gap diagnosis:</strong> {esc(tl['gap_diagnosis'])}</p>
</section>

<section class="panel">
  <p class="eyebrow">5-Rung Why-Ladder</p>
  <h2>Down to the Fundamental Limit ({esc(LIMIT_LABELS.get(lim, lim))})</h2>
  <ol>
    <li><strong>What changed:</strong> {esc(wl['what_changed'])}</li>
    <li><strong>Why it helps:</strong> {esc(wl['why_it_helps'])}</li>
    <li><strong>Why that matters ({esc(lim)}):</strong> {esc(wl['why_that_matters'])}</li>
    <li><strong>Simple picture:</strong> {esc(wl['simple_picture'])}</li>
    <li><strong>Disproof / plateau test:</strong> {esc(wl['disproof_test'])}</li>
  </ol>
</section>

<section class="panel">
  <p class="eyebrow">MML 3-Layer Plain-Language Brief</p>
  <h2>Layer 1 — Everyday Words First</h2>
  <div class="chips">{everyday}</div>
  <p><strong>Plain answer:</strong> {esc(l1['layer_1_plain_answer'])}</p>
  <p><strong>What flips the answer:</strong> {esc(l1['answer_changing_condition'])}</p>
  <h3>Layer 2 — Familiar Analogy &amp; Transfer</h3>
  <p><strong>Familiar situation:</strong> {esc(l2['familiar_situation'])}</p>
  <p><strong>What the analogy does not preserve:</strong> {esc(l2['what_analogy_does_not_preserve'])}</p>
  <p><strong>Transfer puzzle:</strong> {esc(l2['transfer']['prompt'])}</p>
  <ul>
    <li><strong>Strong:</strong> {esc(l2['transfer']['rubric']['strong'])}</li>
    <li><strong>Partial:</strong> {esc(l2['transfer']['rubric']['partial'])}</li>
    <li><strong>Misconception:</strong> {esc(l2['transfer']['rubric']['misconception'])}</li>
  </ul>
  <h3>Layer 3 — Precise Terms, Course Anchors &amp; Scope Limits</h3>
  <table><thead><tr><th>Term</th><th>Plain Anchor</th><th>Technical Role</th></tr></thead><tbody>{terms}</tbody></table>
  <h4>Course-Repo Anchors</h4>
  <ul>{anchors}</ul>
  <p><strong>Scope limits:</strong> {esc(l3['evidence']['scope_limits'])}</p>
</section>"""
    return shell(t["title"], "index", hero, main, depth=1)


def main() -> int:
    taxonomy = json.loads((ROOT / "data" / "taxonomy.json").read_text(encoding="utf-8"))
    graph = json.loads((ROOT / "data" / "course-graph.json").read_text(encoding="utf-8"))
    trends: dict[str, dict] = {}
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            p = TRENDS_DIR / f"{sub['slug']}.json"
            trends[sub["slug"]] = json.loads(p.read_text(encoding="utf-8"))

    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / "trends").mkdir(parents=True, exist_ok=True)
    (SITE / "style.css").write_text(STYLE_CSS, encoding="utf-8")
    (SITE / "index.html").write_text(build_index(taxonomy, trends, graph), encoding="utf-8")
    (SITE / "matrix.html").write_text(build_matrix(taxonomy, trends), encoding="utf-8")
    (SITE / "course-bridge.html").write_text(build_course_bridge(graph), encoding="utf-8")
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            (SITE / "trends" / f"{sub['slug']}.html").write_text(
                build_trend_page(theme, trends[sub["slug"]]), encoding="utf-8"
            )
    print(f"built Signal Desk site -> {SITE} (3 hub pages + {len(trends)} trend pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
