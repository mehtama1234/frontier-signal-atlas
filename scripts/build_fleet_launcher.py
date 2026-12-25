#!/usr/bin/env python3
"""Build the unified Signal-Desk OS Fleet Launcher (site/fleet.html).

Reads all mounted sibling course repositories (with signal-desk.json or
*-concepts-research naming) and generates a responsive, coffee-cream-espresso
dashboard linking directly to each repo's Portal, Whitepaper, Keynote Deck,
Active Learning Workbench, GitHub repository, verified lab count, MML packet
count, and mined LinkedIn post count.
"""
from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ORG_ROOT = ROOT.parent


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def scan_repo(repo_dir: Path) -> dict[str, Any]:
    slug = repo_dir.name
    manifest = load_json(repo_dir / "signal-desk.json") or {}
    li_idx = load_json(repo_dir / "raw-material" / "uploaded" / "linkedin" / "index.json") or {}
    fs_idx = load_json(repo_dir / "raw-material" / "frontier-sources" / "index.json") or {}
    lab_res = load_json(repo_dir / "data" / "exports" / "lab-verification-results.json")

    mml_files = list((repo_dir / "mml").glob("*.json")) if (repo_dir / "mml").is_dir() else []
    wl_files = list((repo_dir / "analysis" / "why-ladder").glob("*.json")) if (repo_dir / "analysis" / "why-ladder").is_dir() else []
    packet_count = len([f for f in mml_files if not f.name.startswith("_")]) or len([f for f in wl_files if not f.name.startswith("_")])

    lab_count = 0
    if isinstance(lab_res, list):
        lab_count = len(lab_res)
    elif isinstance(lab_res, dict):
        lab_count = len(lab_res.get("labs") or lab_res.get("results") or [])

    li_posts = int(li_idx.get("post_count") or len(li_idx.get("posts") or []))
    frontier_briefs = len(fs_idx.get("frontier_sources") or []) if isinstance(fs_idx, dict) else (len(fs_idx) if isinstance(fs_idx, list) else 0)
    nb_kits = len(list((repo_dir / "data" / "exports" / "notebooklm").glob("*"))) if (repo_dir / "data" / "exports" / "notebooklm").is_dir() else 0

    site_dir = repo_dir / "site"
    surfaces = {}
    for key, fname in (
        ("portal", "index.html"),
        ("partha", "partha-series.html"),
        ("companion", "papers-companion.html"),
        ("whitepaper", "whitepaper.html"),
        ("deck", "deck.html"),
        ("atlas", "atlas.html"),
        ("handout", "handout.html"),
        ("workbench", "learn.html"),
    ):
        if (site_dir / fname).is_file():
            surfaces[key] = f"https://mehtama1234.github.io/{slug}/{fname}"

    plates = sorted((site_dir / "assets").glob("*.jpg")) if (site_dir / "assets").is_dir() else []
    title = manifest.get("title") or slug.replace("-concepts-research", "").replace("-", " ").title()
    for abbr, repl in (
        ("Ai", "AI"), ("Llm", "LLM"), ("Mit", "MIT"), ("Mcp", "MCP"),
        ("Rlvr", "RLVR"), ("Cmu", "CMU"), ("Upenn", "UPenn"), ("Lmu", "LMU"),
        ("Aics", "AICS"), ("Rl", "RL"), ("Gpu", "GPU"), ("Jax", "JAX"),
        ("Ee290", "EE290"), ("Berkeley", "UC Berkeley"), ("65940", "6.5940"),
        ("64210", "6.4210"), ("65840", "6.5840"), ("68210", "6.8210"), ("6s184", "6.S184"),
    ):
        title = f" {title} ".replace(f" {abbr} ", f" {repl} ").strip()

    return {
        "slug": slug,
        "title": title,
        "github_url": f"https://github.com/mehtama1234/{slug}",
        "packet_count": packet_count,
        "lab_count": lab_count,
        "linkedin_posts": li_posts,
        "frontier_briefs": frontier_briefs,
        "notebooklm_files": nb_kits,
        "plate_count": len(plates),
        "surfaces": surfaces,
        "has_sota_atlas": any((repo_dir / "analysis" / "survey").glob("sota-*.md")) if (repo_dir / "analysis" / "survey").is_dir() else False,
    }


def main() -> int:
    repos: list[dict[str, Any]] = []
    if ORG_ROOT.is_dir():
        for child in sorted(ORG_ROOT.iterdir()):
            if not child.is_dir() or child.name == ROOT.name or child.name.startswith("."):
                continue
            if child.name.endswith("-concepts-research") or (child / "signal-desk.json").is_file():
                info = scan_repo(child)
                if info["packet_count"] or info["lab_count"] or info["linkedin_posts"] or info["surfaces"]:
                    repos.append(info)

    # Sort richest course repos first
    repos.sort(key=lambda r: (-(r["linkedin_posts"] + r["lab_count"] * 10 + r["packet_count"] * 5), r["slug"]))

    total_posts = sum(r["linkedin_posts"] for r in repos)
    total_labs = sum(r["lab_count"] for r in repos)
    total_packets = sum(r["packet_count"] for r in repos)
    total_briefs = sum(r["frontier_briefs"] for r in repos)
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    cards_html = []
    for r in repos:
        links = []
        if "portal" in r["surfaces"]:
            links.append(f'<a class="btn primary" href="{html.escape(r["surfaces"]["portal"])}">Portal</a>')
        if "partha" in r["surfaces"]:
            links.append(f'<a class="btn" href="{html.escape(r["surfaces"]["partha"])}">Day-by-Day Guide</a>')
        if "companion" in r["surfaces"]:
            links.append(f'<a class="btn" href="{html.escape(r["surfaces"]["companion"])}">5-Track Papers</a>')
        if "whitepaper" in r["surfaces"]:
            links.append(f'<a class="btn" href="{html.escape(r["surfaces"]["whitepaper"])}">Whitepaper</a>')
        if "deck" in r["surfaces"]:
            links.append(f'<a class="btn" href="{html.escape(r["surfaces"]["deck"])}">Deck</a>')
        if "atlas" in r["surfaces"]:
            links.append(f'<a class="btn" href="{html.escape(r["surfaces"]["atlas"])}">Trends Atlas</a>')
        if "handout" in r["surfaces"]:
            links.append(f'<a class="btn" href="{html.escape(r["surfaces"]["handout"])}">2-Page Handout</a>')
        if "workbench" in r["surfaces"]:
            links.append(f'<a class="btn" href="{html.escape(r["surfaces"]["workbench"])}">Workbench</a>')
        links.append(f'<a class="btn ghost" href="{html.escape(r["github_url"])}" target="_blank" rel="noopener">GitHub</a>')

        badges = []
        if r["lab_count"]:
            badges.append(f'<span class="badge green">{r["lab_count"]} Labs</span>')
        if r["packet_count"]:
            badges.append(f'<span class="badge">{r["packet_count"]} MMLs</span>')
        if r["linkedin_posts"]:
            badges.append(f'<span class="badge rust">{r["linkedin_posts"]} LinkedIn Posts</span>')
        if r["frontier_briefs"]:
            badges.append(f'<span class="badge">{r["frontier_briefs"]} Briefs</span>')
        if r["plate_count"]:
            badges.append(f'<span class="badge">{r["plate_count"]} 2.5D Plates</span>')

        search_blob = html.escape(f"{r['title']} {r['slug']}".lower())
        cards_html.append(f"""      <article class="card" data-search="{search_blob}" data-has-li="{'1' if r['linkedin_posts'] else '0'}">
        <div class="card-head">
          <h3>{html.escape(r['title'])}</h3>
          <code>{html.escape(r['slug'])}</code>
        </div>
        <div class="badge-row">{' '.join(badges)}</div>
        <div class="btn-row">{' '.join(links)}</div>
      </article>""")

    out_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Course &amp; Research Hub · Frontier Signal Atlas</title>
  <link rel="stylesheet" href="house-kit/fonts.css">
  <link rel="stylesheet" href="house-kit/tokens.css">
  <style>
    :root {{ --cream:#f4ede1; --sheet:#fbf8f2; --espresso:#2a1f19; --ink:#211a16; --muted:#54493f; --rust:#9b4019; --crema:#e3b98f; --forest:#266541; --border:#dccfba; }}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--cream); color:var(--ink); font-family:"Inter Tight",Inter,system-ui,-apple-system,sans-serif; line-height:1.55; overflow-x:hidden; }}
    .topbar {{ background:var(--espresso); color:var(--cream); padding:14px 24px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; }}
    .topbar .brand {{ font-family:"Fraunces",Georgia,serif; font-weight:700; font-size:1.08rem; }}
    .topbar nav {{ display:flex; flex-wrap:wrap; gap:14px; font-size:0.9rem; }}
    .topbar nav a {{ color:var(--crema); text-decoration:none; font-weight:600; }}
    .topbar nav a.active {{ color:#fbf8f2; text-decoration:underline; }}
    .wrap {{ max-width:1160px; margin:0 auto; padding:28px 20px 64px; }}
    .hero {{ background:var(--sheet); border:1px solid var(--border); border-top:5px solid var(--rust); border-radius:10px; padding:26px; margin-bottom:24px; }}
    .eyebrow {{ text-transform:uppercase; letter-spacing:0.08em; font-size:0.78rem; font-weight:700; color:var(--rust); margin:0 0 6px; }}
    h1 {{ margin:0 0 10px; font-size:clamp(1.6rem,3vw,2.3rem); color:var(--espresso); }}
    .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin-top:18px; }}
    .stat {{ background:var(--cream); border:1px solid var(--border); border-radius:8px; padding:12px 14px; }}
    .stat .val {{ font-size:1.55rem; font-weight:700; color:var(--espresso); }}
    .stat .lbl {{ font-size:0.8rem; color:var(--muted); text-transform:uppercase; letter-spacing:0.04em; }}
    .controls {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin:18px 0; }}
    .controls input {{ flex:1; min-width:220px; padding:10px 14px; border:1px solid var(--border); border-radius:8px; background:var(--sheet); color:var(--ink); font-size:0.95rem; }}
    .pill {{ background:var(--sheet); border:1px solid var(--border); color:var(--espresso); padding:8px 14px; border-radius:999px; cursor:pointer; font-weight:600; font-size:0.86rem; }}
    .pill[aria-pressed="true"] {{ background:var(--espresso); color:var(--cream); border-color:var(--espresso); }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:16px; }}
    .card {{ background:var(--sheet); border:1px solid var(--border); border-radius:10px; padding:18px; display:flex; flex-direction:column; justify-content:space-between; gap:12px; }}
    .card.hidden {{ display:none; }}
    .card h3 {{ margin:0 0 4px; font-size:1.12rem; color:var(--espresso); }}
    .card code {{ font-size:0.8rem; color:var(--muted); background:#efe6d7; padding:2px 6px; border-radius:4px; word-break:break-all; }}
    .badge-row {{ display:flex; flex-wrap:wrap; gap:6px; }}
    .badge {{ font-size:0.76rem; font-weight:700; padding:3px 9px; border-radius:999px; background:#efe6d7; color:var(--espresso); }}
    .badge.green {{ background:#e6f2ea; color:var(--forest); }}
    .badge.rust {{ background:#f5e4db; color:var(--rust); }}
    .btn-row {{ display:flex; flex-wrap:wrap; gap:8px; }}
    .btn {{ display:inline-block; padding:6px 12px; border-radius:6px; font-size:0.84rem; font-weight:600; text-decoration:none; border:1px solid var(--border); color:var(--espresso); background:var(--cream); }}
    .btn.primary {{ background:var(--espresso); color:var(--cream); border-color:var(--espresso); }}
    .btn.ghost {{ background:transparent; }}
    .site-footer {{ background:var(--espresso); color:var(--crema); padding:18px 24px; font-size:0.84rem; display:flex; flex-wrap:wrap; justify-content:space-between; gap:10px; }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">Frontier Signal Atlas · Course &amp; Research Hub</div>
    <nav>
      <a href="index.html">Atlas Home</a>
      <a href="fleet.html" class="active">Course Hub</a>
      <a href="search.html">Master Search</a>
      <a href="master-keynote.html">Master Investor Deck</a>
      <a href="master-whitepaper.html">Master Whitepaper</a>
      <a href="opportunities-radar.html">2027-2031 Opportunity Radar</a>
    </nav>
  </header>
  <main class="wrap">
    <section class="hero">
      <p class="eyebrow">Cross-Domain First-Principles Library</p>
      <h1>Explore University Courses, Whitepapers, Slide Decks, and Browser Labs</h1>
      <p>Every course below pairs primary lecture notes with plain-language explanations, causal why-ladders, and laptop-ready verification labs. Updated {generated}.</p>
      <div class="stats">
        <div class="stat"><div class="val">{len(repos)}</div><div class="lbl">Courses</div></div>
        <div class="stat"><div class="val">{total_posts}</div><div class="lbl">Industry Signals</div></div>
        <div class="stat"><div class="val">{total_labs}</div><div class="lbl">Interactive Labs</div></div>
        <div class="stat"><div class="val">{total_packets}</div><div class="lbl">Plain-Language Guides</div></div>
        <div class="stat"><div class="val">{total_briefs}</div><div class="lbl">Paper Briefs</div></div>
      </div>
    </section>

    <div class="controls">
      <input id="searchBox" type="search" placeholder="Search courses by topic or name..." aria-label="Search courses">
      <button class="pill" type="button" data-mode="all" aria-pressed="true">All Courses ({len(repos)})</button>
      <button class="pill" type="button" data-mode="li" aria-pressed="false">With Industry Signals</button>
    </div>

    <div class="grid" id="fleetGrid">
{chr(10).join(cards_html)}
    </div>
  </main>
  <footer class="site-footer">
    <span>frontier-signal-atlas · review_status: "draft_awaiting_meaning_review" · claims_allowed: false</span>
    <span>Run <code>python scripts/refresh_signal_desk_fleet.py</code> to refresh all hubs</span>
  </footer>
  <script>
    (function () {{
      const box = document.getElementById('searchBox');
      const pills = document.querySelectorAll('.controls .pill');
      const cards = document.querySelectorAll('#fleetGrid .card');
      let mode = 'all';
      function apply() {{
        const q = (box.value || '').trim().toLowerCase();
        cards.forEach(function (c) {{
          const matchQ = !q || c.getAttribute('data-search').indexOf(q) !== -1;
          const matchM = mode === 'all' || c.getAttribute('data-has-li') === '1';
          c.classList.toggle('hidden', !(matchQ && matchM));
        }});
      }}
      box.addEventListener('input', apply);
      pills.forEach(function (p) {{
        p.addEventListener('click', function () {{
          mode = p.getAttribute('data-mode');
          pills.forEach(function (o) {{ o.setAttribute('aria-pressed', o === p ? 'true' : 'false'); }});
          apply();
        }});
      }});
    }})();
  </script>
</body>
</html>
"""
    out_path = ROOT / "site" / "fleet.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out_html, encoding="utf-8")

    manifest_out = ROOT / "data" / "fleet-launcher.json"
    manifest_out.parent.mkdir(parents=True, exist_ok=True)
    manifest_out.write_text(
        json.dumps(
            {
                "generated_utc": generated,
                "repo_count": len(repos),
                "total_linkedin_posts": total_posts,
                "total_labs": total_labs,
                "total_packets": total_packets,
                "repos": repos,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Built site/fleet.html ({len(repos)} repos, {total_posts} LinkedIn posts, {total_labs} labs, {total_packets} MML packets)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
