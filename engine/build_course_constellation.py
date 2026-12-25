#!/usr/bin/env python3
"""Aggregate all Signal-Desk OS course repos into a unified Cross-Course Constellation JSON + Hub UI."""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path


def _read_json(p: Path):
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def _parse_product_names(md_path: Path) -> list[dict]:
    if not md_path.is_file():
        return []
    text = md_path.read_text(encoding="utf-8")
    out = []
    for sec in re.split(r"(?m)^##\s+", text)[1:]:
        line = sec.splitlines()[0].strip()
        if not line.lower().startswith("product "):
            continue
        m = re.match(r"^(Product\s+[A-Z])\s*[·:]\s*`?([^`]+?)`?(?:\s+[—–-]\s+(.*))?$", line)
        lim = re.search(r"(?m)^-\s+\*\*Colliding Fundamental Limits:\*\*\s*(.+)$", sec)
        if m:
            out.append(
                {
                    "code": m.group(1).strip(),
                    "name": m.group(2).strip(),
                    "subtitle": (m.group(3) or "").strip(),
                    "limits": lim.group(1).strip() if lim else "",
                }
            )
    return out


def scan_workspace(workspace_root: Path) -> dict:
    courses = []
    totals = {"courses": 0, "papers": 0, "mml": 0, "labs": 0, "products": 0, "drive_folders": 0}
    limit_counts: dict[str, int] = {
        "information": 0,
        "waiting_or_movement": 0,
        "feedback_or_delay": 0,
        "sample_support": 0,
        "boundary_constraint": 0,
        "incentive_or_proxy_gap": 0,
    }

    for repo_dir in sorted(workspace_root.iterdir()):
        if not repo_dir.is_dir() or not (repo_dir / ".git").exists():
            continue
        name = repo_dir.name
        if name in {"signal-desk-ui", "agent-os-platform"}:
            continue
        sd = _read_json(repo_dir / "signal-desk.json")
        mml_dir = repo_dir / "mml"
        mml_files = sorted(mml_dir.glob("*.json")) if mml_dir.is_dir() else []
        labs_raw = _read_json(repo_dir / "data" / "exports" / "lab-verification-results.json")
        labs = labs_raw.get("labs", []) if isinstance(labs_raw, dict) else []
        ledger = _read_json(repo_dir / "papers" / "findings-ledger.json")
        papers = ledger.get("papers", []) if isinstance(ledger, dict) else []
        products = _parse_product_names(repo_dir / "vision" / "PRODUCTS-A-B-C-D-SPECS.md")
        drive_state = _read_json(repo_dir / "data" / "state" / "gdrive_sync_state.json") or {}
        drive_fid = drive_state.get("subfolder_id") or drive_state.get("folder_id") or ""
        drive_url = drive_state.get("folder_url") or (
            f"https://drive.google.com/drive/folders/{drive_fid}" if drive_fid else ""
        )

        if not sd and not mml_files and not labs and not papers and not products:
            continue

        limits = set()
        for l in labs:
            fl = l.get("fundamental_limit")
            if fl in limit_counts:
                limits.add(fl)
                limit_counts[fl] += 1
        for p in papers:
            fl = p.get("fundamental_limit")
            if fl in limit_counts:
                limits.add(fl)

        vision_title = ""
        vpath = repo_dir / "vision" / "NORTH-STAR-VISION.md"
        if vpath.is_file():
            for ln in vpath.read_text(encoding="utf-8").splitlines():
                if ln.startswith("# "):
                    vision_title = ln[2:].strip()
                    break

        human_title = name.removesuffix("-concepts-research").replace("-", " ").title()
        for abbr, repl in (
            ("Ai", "AI"), ("Llm", "LLM"), ("Mit", "MIT"), ("Mcp", "MCP"),
            ("Rlvr", "RLVR"), ("Cmu", "CMU"), ("Upenn", "UPenn"), ("Lmu", "LMU"),
            ("Aics", "AICS"), ("Rl", "RL"), ("Gpu", "GPU"), ("Jax", "JAX"),
            ("Ee290", "EE290"), ("Berkeley", "UC Berkeley"), ("65940", "6.5940"),
            ("64210", "6.4210"), ("65840", "6.5840"), ("68210", "6.8210"), ("6s184", "6.S184"),
        ):
            human_title = f" {human_title} ".replace(f" {abbr} ", f" {repl} ").strip()

        entry = {
            "repo": name,
            "title": human_title,
            "source_type": (sd or {}).get("source_type", "course"),
            "github_url": f"https://github.com/mehtama1234/{name}",
            "pages_url": f"https://mehtama1234.github.io/{name}/",
            "has_studio": (repo_dir / "site" / "studio.html").is_file(),
            "has_guide": (repo_dir / "site" / "guide" / "index.html").is_file(),
            "has_sd_kit": (repo_dir / "site" / "sd-kit" / "site.css").is_file(),
            "drive_url": drive_url,
            "vision_title": vision_title,
            "papers_count": len(papers),
            "mml_count": len(mml_files),
            "labs_count": len(labs),
            "products": products,
            "fundamental_limits": sorted(limits),
            "sample_labs": [
                {"lab_id": l.get("lab_id", ""), "limit": l.get("fundamental_limit", ""), "takeaway": l.get("takeaway", "")}
                for l in labs[:4]
            ],
            "sample_papers": [
                {"paper_id": p.get("paper_id", ""), "title": p.get("title", ""), "lens": p.get("institution_type", ""), "limit": p.get("fundamental_limit", "")}
                for p in papers[:6]
            ],
        }
        courses.append(entry)
        totals["courses"] += 1
        totals["papers"] += len(papers)
        totals["mml"] += len(mml_files)
        totals["labs"] += len(labs)
        totals["products"] += len(products)
        if drive_url:
            totals["drive_folders"] += 1

    courses.sort(key=lambda c: (-len(c["products"]), -c["papers_count"], -c["labs_count"], c["repo"]))
    return {
        "schema_version": "1.0",
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "totals": totals,
        "limit_counts": limit_counts,
        "courses": courses,
    }


def render_hub_html(data: dict) -> str:
    import sys

    scripts_dir = str(Path(__file__).resolve().parents[1] / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from plain_text_rewriter import rewrite_json_strings

    clean_data = rewrite_json_strings(data)
    payload = json.dumps(clean_data, ensure_ascii=False).replace("</", "<\\/")
    t = clean_data["totals"]
    return f"""<!doctype html>
<html lang="en" data-theme="paper">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Signal-Desk Academy &amp; Platform Visionary Hub · Cross-Course Constellation</title>
  <style>
    :root, [data-theme="paper"] {{
      --h-bg: #f8f6f1; --h-surface: #ffffff; --h-surface-2: #f1eee7;
      --h-ink: #17181c; --h-muted: #525660; --h-line: #dcd7cc;
      --h-band: #14161a; --h-accent: #1d4ed8; --h-gold: #f6d38b;
    }}
    [data-theme="dark"] {{
      --h-bg: #0e1014; --h-surface: #171a21; --h-surface-2: #20242e;
      --h-ink: #f1f3f7; --h-muted: #9ca3af; --h-line: #2d323f;
      --h-band: #090b0e; --h-accent: #60a5fa;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--h-bg); color: var(--h-ink); font-family: Georgia, serif; line-height: 1.5; }}
    .h-nav {{ position: sticky; top: 0; z-index: 40; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; padding: 11px 24px; background: var(--h-band); color: #f8f6f1; border-bottom: 1px solid #2b2f38; font-family: system-ui, sans-serif; }}
    .h-nav a {{ color: #d8d3c8; text-decoration: none; margin-right: 14px; font-size: 0.9rem; }}
    .h-nav a:hover {{ color: #fff; text-decoration: underline; }}
    .h-btn {{ padding: 5px 11px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.22); background: rgba(255,255,255,0.08); color: #f8f6f1; font-family: monospace; font-size: 0.78rem; cursor: pointer; }}
    .h-band {{ background: var(--h-band); color: #f8f6f1; padding: 36px 24px 28px; }}
    .h-wrap {{ max-width: 1220px; margin: 0 auto; }}
    .h-band h1 {{ font-size: clamp(1.9rem, 3.4vw, 2.8rem); font-weight: 500; margin: 6px 0 10px; line-height: 1.12; }}
    .h-band h1 em {{ color: var(--h-gold); font-style: italic; }}
    .h-kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-top: 20px; }}
    .h-kpi {{ background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); border-radius: 10px; padding: 12px 14px; }}
    .h-kpi-val {{ font-size: 1.8rem; line-height: 1.1; }}
    .h-kpi-lbl {{ font-family: monospace; font-size: 0.75rem; color: #c8c1b4; }}
    main {{ padding: 26px 24px 60px; }}
    .h-limits {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }}
    .h-chip {{ padding: 7px 13px; border-radius: 999px; border: 1px solid var(--h-line); background: var(--h-surface); color: var(--h-ink); font-family: monospace; font-size: 0.8rem; cursor: pointer; }}
    .h-chip.active {{ background: var(--h-ink); color: var(--h-surface); border-color: var(--h-ink); }}
    .h-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; }}
    .h-card {{ background: var(--h-surface); border: 1px solid var(--h-line); border-radius: 10px; padding: 18px; display: flex; flex-direction: column; gap: 10px; }}
    .h-card h3 {{ margin: 0; font-size: 1.08rem; line-height: 1.25; }}
    .h-pills {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .h-pill {{ font-family: monospace; font-size: 0.72rem; padding: 2px 8px; border-radius: 999px; background: var(--h-surface-2); border: 1px solid var(--h-line); color: var(--h-ink); }}
    .h-pill--pro {{ background: #dcfce7; color: #166534; border-color: #86efac; }}
    .h-links {{ display: flex; flex-wrap: wrap; gap: 10px; font-family: system-ui, sans-serif; font-size: 0.85rem; margin-top: auto; padding-top: 6px; border-top: 1px solid var(--h-line); }}
    .h-links a {{ color: var(--h-accent); text-decoration: none; font-weight: 600; }}
    .h-links a:hover {{ text-decoration: underline; }}
    .h-modal {{ position: fixed; inset: 0; background: rgba(10,12,16,0.65); display: none; align-items: flex-start; justify-content: center; padding-top: 10vh; z-index: 100; }}
    .h-modal.open {{ display: flex; }}
    .h-cmd {{ width: min(680px, 94vw); background: var(--h-surface); border: 1px solid var(--h-line); border-radius: 12px; overflow: hidden; }}
    .h-cmd input {{ width: 100%; padding: 14px 16px; border: none; border-bottom: 1px solid var(--h-line); background: transparent; color: var(--h-ink); font-size: 1rem; outline: none; }}
    .h-cmd-list {{ max-height: 55vh; overflow-y: auto; }}
    .h-cmd-item {{ padding: 10px 16px; border-bottom: 1px solid var(--h-line); display: flex; justify-content: space-between; align-items: center; gap: 10px; cursor: pointer; }}
    .h-cmd-item:hover {{ background: var(--h-surface-2); }}
  </style>
</head>
<body>
  <nav class="h-nav">
    <div>
      <a href="index.html">← Frontier Signal Atlas</a>
      <a href="learn.html">Atlas Workbench</a>
    </div>
    <div style="display:flex; gap:8px;">
      <button type="button" class="h-btn" id="open-cmd">⌘K Global Search</button>
      <button type="button" class="h-btn" id="toggle-theme">Theme: Paper</button>
    </div>
  </nav>

  <header class="h-band">
    <div class="h-wrap">
      <div style="font-family:monospace; font-size:0.78rem; color:#c8c1b4; text-transform:uppercase;">Cross-Course First-Principles Library</div>
      <h1>How University Courses Map Onto <em>Six Hard Limits</em></h1>
      <p style="margin:0; color:#d5cfc3; max-width:68ch;">Explore foundational course lessons, primary paper findings, interactive laptop labs, and system blueprints unified by the six physical and logical limits.</p>
      <div class="h-kpis">
        <div class="h-kpi"><div class="h-kpi-val">6</div><div class="h-kpi-lbl">Fundamental Limits</div></div>
        <div class="h-kpi"><div class="h-kpi-val">3 Lenses</div><div class="h-kpi-lbl">Academia · Labs · Industry</div></div>
        <div class="h-kpi"><div class="h-kpi-val">Laptop</div><div class="h-kpi-lbl">Interactive Labs</div></div>
        <div class="h-kpi"><div class="h-kpi-val">Source-Pinned</div><div class="h-kpi-lbl">Primary Papers</div></div>
      </div>
    </div>
  </header>

  <main class="h-wrap">
    <h2 style="margin-top:0;">Explore Courses by the Limit They Explain</h2>
    <div class="h-limits" id="limit-chips"></div>
    <div class="h-grid" id="course-grid"></div>
  </main>

  <div class="h-modal" id="cmd-modal" role="dialog" aria-modal="true" aria-label="Global Course Search">
    <div class="h-cmd">
      <input type="text" id="cmd-input" placeholder="Search all courses, blueprints, pinned papers, or interactive labs..." autocomplete="off" />
      <div class="h-cmd-list" id="cmd-list"></div>
    </div>
  </div>

  <script id="constellation-data" type="application/json">{payload}</script>
  <script>
    const DATA = JSON.parse(document.getElementById('constellation-data').textContent);
    let activeLimit = 'all';

    function esc(s) {{ return String(s ?? '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c])); }}

    document.getElementById('toggle-theme').addEventListener('click', () => {{
      const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'paper' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      document.getElementById('toggle-theme').textContent = 'Theme: ' + (next === 'dark' ? 'Dark' : 'Paper');
    }});

    function renderChips() {{
      const limits = ['all', ...Object.keys(DATA.limit_counts)];
      document.getElementById('limit-chips').innerHTML = limits.map(l => `
        <button type="button" class="h-chip ${{activeLimit === l ? 'active' : ''}}" data-lim="${{esc(l)}}">
          ${{l === 'all' ? 'All Limits' : esc(l)}}
        </button>
      `).join('');
      document.querySelectorAll('[data-lim]').forEach(btn => {{
        btn.addEventListener('click', () => {{ activeLimit = btn.dataset.lim; renderChips(); renderCourses(); }});
      }});
    }}

    function renderCourses() {{
      const list = DATA.courses.filter(c => activeLimit === 'all' || (c.fundamental_limits || []).includes(activeLimit));
      document.getElementById('course-grid').innerHTML = list.map(c => `
        <article class="h-card">
          <div class="h-pills">
            ${{c.mml_count ? '<span class="h-pill">Plain-Language Guides</span>' : ''}}
            ${{c.labs_count ? '<span class="h-pill">Interactive Experiments</span>' : ''}}
            ${{c.papers_count ? '<span class="h-pill h-pill--pro">Primary Papers</span>' : ''}}
            ${{c.products.length ? '<span class="h-pill h-pill--pro">System Blueprints</span>' : ''}}
            ${{c.has_studio ? `<span class="h-pill h-pill--pro">Interactive Studio ✓</span>` : ''}}
            ${{c.has_guide ? `<span class="h-pill h-pill--pro">Visual Guide ✓</span>` : ''}}
          </div>
          <h3>${{esc(c.title || c.repo)}}</h3>
          ${{c.vision_title ? `<div style="font-size:0.9rem; color:var(--h-muted);">${{esc(c.vision_title)}}</div>` : ''}}
          ${{c.products.length ? `<div class="h-pills">${{c.products.map(p => `<span class="h-pill">${{esc(p.code)}}: ${{esc(p.name)}}</span>`).join('')}}</div>` : ''}}
          <div class="h-pills">${{(c.fundamental_limits || []).map(fl => `<span class="h-pill">${{esc(fl)}}</span>`).join('')}}</div>
          <div class="h-links">
            <a href="${{esc(c.github_url)}}" target="_blank" rel="noopener">GitHub ↗</a>
            ${{c.has_studio ? `<a href="${{esc(c.pages_url)}}studio.html" target="_blank" rel="noopener">5-Tab Studio ↗</a>` : ''}}
            ${{c.has_guide ? `<a href="${{esc(c.pages_url)}}guide/index.html" target="_blank" rel="noopener">Drawing Set ↗</a>` : ''}}
            ${{c.drive_url ? `<a href="${{esc(c.drive_url)}}" target="_blank" rel="noopener">NotebookLM Drive ↗</a>` : ''}}
          </div>
        </article>
      `).join('');
    }}

    const searchIndex = [];
    DATA.courses.forEach(c => {{
      const courseName = c.title || c.repo;
      searchIndex.push({{ type: 'Course', title: courseName, sub: c.vision_title || c.fundamental_limits.join(', '), url: c.github_url }});
      c.products.forEach(p => searchIndex.push({{ type: p.code, title: `${{p.name}} (${{courseName}})`, sub: p.limits, url: c.github_url }}));
      c.sample_papers.forEach(p => searchIndex.push({{ type: 'Paper', title: p.title, sub: `${{courseName}} · ${{p.limit}}`, url: c.github_url }}));
    }});
    function openCmd() {{
      document.getElementById('cmd-modal').classList.add('open');
      const inp = document.getElementById('cmd-input');
      inp.value = '';
      renderCmd('');
      inp.focus();
    }}
    function closeCmd() {{ document.getElementById('cmd-modal').classList.remove('open'); }}
    function renderCmd(q) {{
      const ql = q.trim().toLowerCase();
      const hits = searchIndex.filter(x => !ql || (x.title + ' ' + x.sub + ' ' + x.type).toLowerCase().includes(ql)).slice(0, 14);
      document.getElementById('cmd-list').innerHTML = hits.map(x => `
        <a class="h-cmd-item" href="${{esc(x.url)}}" target="_blank" rel="noopener" style="text-decoration:none; color:inherit;">
          <div><strong>${{esc(x.title)}}</strong><div style="font-family:monospace; font-size:0.75rem; color:var(--h-muted);">${{esc(x.sub)}}</div></div>
          <span class="h-pill">${{esc(x.type)}}</span>
        </a>
      `).join('') || '<div class="h-cmd-item">No matches</div>';
    }}
    document.getElementById('open-cmd').addEventListener('click', openCmd);
    document.getElementById('cmd-modal').addEventListener('click', e => {{ if (e.target.id === 'cmd-modal') closeCmd(); }});
    document.getElementById('cmd-input').addEventListener('input', e => renderCmd(e.target.value));
    document.addEventListener('keydown', e => {{
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {{ e.preventDefault(); openCmd(); }}
      if (e.key === 'Escape') closeCmd();
    }});

    renderChips();
    renderCourses();
  </script>
</body>
</html>
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", default="/home/antigravity/mehtama1234", help="Parent workspace directory")
    ap.add_argument("--atlas", default="/home/antigravity/mehtama1234/frontier-signal-atlas", help="Atlas repo root")
    args = ap.parse_args()

    data = scan_workspace(Path(args.workspace))
    atlas = Path(args.atlas)
    out_json = atlas / "data" / "exports" / "course-constellation.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    payload_str = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    out_json.write_text(payload_str, encoding="utf-8")

    fe_json = atlas / "platform" / "frontend" / "src" / "data" / "course-constellation-visionary.json"
    fe_json.parent.mkdir(parents=True, exist_ok=True)
    fe_json.write_text(payload_str, encoding="utf-8")

    import sys

    scripts_dir = str(atlas / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from plain_text_rewriter import rewrite_html_visible

    out_html = atlas / "site" / "courses-hub.html"
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(rewrite_html_visible(render_hub_html(data)), encoding="utf-8")
    print(json.dumps({"json": str(out_json), "html": str(out_html), "totals": data["totals"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
