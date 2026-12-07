#!/usr/bin/env python3
"""Canonical Target-Aware Repo Pack Builder (NotebookLM packs + site/learn.html workbench).

Run against ANY repository without copying scripts:
    python3 /path/to/frontier-signal-atlas/engine/build_repo_pack.py --target .
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path, default: Any = None) -> Any:
    if not path.is_file():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def build_workbench_html(domain_id: str, packets: list[dict[str, Any]], labs: list[dict[str, Any]]) -> str:
    data_blob = json.dumps({"domain_id": domain_id, "packets": packets, "labs": labs}, ensure_ascii=False)
    data_blob = data_blob.replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="en" data-theme="research-dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{domain_id} — Signal-Desk Active Learning Workbench</title>
<style>
  :root {{
    --page: #faf7f2; --paper: #ffffff; --sand: #f2ece3; --ink: #1f1916; --muted: #655952;
    --line: #e2d8cc; --line-strong: #c8bbae; --rust: #b54726; --espresso: #2c221e;
    --on-espresso: #faf7f2; --selected-fill: rgba(181, 71, 38, 0.10); --radius: 10px;
    --font-display: Georgia, "Iowan Old Style", serif;
    --font-body: system-ui, -apple-system, "Segoe UI", sans-serif;
    --font-mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  }}
  [data-theme="research-dark"] {{
    color-scheme: dark;
    --page: #151210; --paper: #1e1916; --sand: #27201c; --ink: #f4ede4; --muted: #b0a398;
    --line: #342b26; --line-strong: #4d4038; --rust: #e07a54; --espresso: #f4c2a3;
    --on-espresso: #1c1512; --selected-fill: rgba(224, 122, 84, 0.14);
  }}
  [data-theme="pitch"] {{
    color-scheme: light;
    --page: #ffffff; --paper: #ffffff; --sand: #f6f4f0; --ink: #111111; --muted: #57534e;
    --line: #e5e0d8; --line-strong: #1f1916; --rust: #a63d1e; --espresso: #111111;
    --on-espresso: #ffffff; --selected-fill: rgba(166, 61, 30, 0.08);
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: var(--font-body); color: var(--ink); background: var(--page); line-height: 1.55; }}
  .topbar {{ position: sticky; top: 0; z-index: 20; background: var(--sand); border-bottom: 1.5px solid var(--line-strong); padding: 12px clamp(16px, 4vw, 48px); display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }}
  .brand {{ font: 600 1.05rem/1.2 var(--font-display); }}
  .brand small {{ display: block; font: 500 0.78rem/1.2 var(--font-mono); color: var(--muted); }}
  .themes {{ display: inline-flex; border: 1.5px solid var(--line-strong); border-radius: 8px; overflow: hidden; background: var(--paper); }}
  .themes button {{ border: 0; border-inline-start: 1px solid var(--line); background: transparent; color: var(--muted); padding: 6px 10px; font: 600 12px/1 var(--font-body); cursor: pointer; }}
  .themes button:first-child {{ border-inline-start: 0; }}
  .themes button[aria-pressed="true"] {{ background: var(--espresso); color: var(--on-espresso); }}
  .wrap {{ max-width: 1080px; margin: 0 auto; padding: 24px clamp(16px, 4vw, 40px) 64px; display: flex; flex-direction: column; gap: 18px; }}
  .panel {{ background: var(--paper); border: 1.5px solid var(--line); border-radius: var(--radius); padding: 18px 20px; }}
  .panel--accent {{ border-top: 4px solid var(--rust); }}
  .eyebrow {{ margin: 0; font: 600 11px/1.2 var(--font-mono); text-transform: uppercase; letter-spacing: 0.08em; color: var(--rust); }}
  h1 {{ margin: 6px 0 4px; font: 600 clamp(1.5rem, 2.5vw, 2rem)/1.2 var(--font-display); }}
  h2 {{ margin: 4px 0 8px; font: 600 1.2rem/1.25 var(--font-display); }}
  .meta {{ color: var(--muted); font-size: 0.9rem; }}
  .row {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .between {{ justify-content: space-between; }}
  .pill {{ display: inline-flex; align-items: center; gap: 5px; padding: 5px 10px; border-radius: 999px; border: 1.5px solid var(--line-strong); background: var(--paper); color: var(--ink); font: 600 12px/1.1 var(--font-body); cursor: pointer; }}
  .pill[aria-pressed="true"] {{ background: var(--rust); border-color: var(--rust); color: #fff; }}
  .pill--tag {{ cursor: default; background: var(--sand); border-color: var(--line); font-family: var(--font-mono); font-size: 11px; }}
  input[type="search"] {{ flex: 1 1 220px; padding: 8px 12px; border-radius: 8px; border: 1.5px solid var(--line-strong); background: var(--page); color: var(--ink); font: inherit; }}
  .tabs {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 12px 0; border-bottom: 1px solid var(--line); padding-bottom: 10px; }}
  .tab {{ padding: 6px 12px; border-radius: 8px; border: 1.5px solid var(--line-strong); background: var(--sand); color: var(--ink); font: 600 12px/1.1 var(--font-body); cursor: pointer; }}
  .tab[aria-selected="true"] {{ background: var(--espresso); border-color: var(--espresso); color: var(--on-espresso); }}
  .ladder {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 10px; list-style: none; padding: 0; margin: 10px 0 0; }}
  .ladder li {{ background: var(--page); border: 1px solid var(--line); border-top: 3px solid var(--rust); border-radius: 8px; padding: 10px 12px; font-size: 0.9rem; }}
  .ladder b {{ display: block; font: 600 11px/1.2 var(--font-mono); text-transform: uppercase; color: var(--rust); margin-bottom: 4px; }}
  textarea {{ width: 100%; min-height: 76px; margin-top: 8px; padding: 10px; border: 1.5px solid var(--line-strong); border-radius: 8px; background: var(--page); color: var(--ink); font-family: inherit; }}
  .rubric {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; margin-top: 10px; }}
  .rubric > div {{ padding: 10px 12px; border-radius: 8px; border: 1px solid var(--line); background: var(--page); font-size: 0.9rem; }}
  .labs-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; }}
  .metric-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: 6px; margin-top: 8px; }}
  .metric {{ padding: 6px 8px; border: 1px solid var(--line); border-radius: 6px; background: var(--page); font: 500 11px/1.25 var(--font-mono); }}
  .metric b {{ display: block; font-size: 13px; color: var(--ink); margin-top: 2px; }}
  .bar {{ height: 8px; border-radius: 999px; background: var(--sand); overflow: hidden; margin-top: 8px; }}
  .bar > span {{ display: block; height: 100%; background: var(--rust); transition: width 180ms ease; }}
</style>
</head>
<body>
<header class="topbar">
  <div class="brand">{domain_id}<small>Signal-Desk OS · First-Principles Active Learning Workbench</small></div>
  <div class="themes" role="group" aria-label="Color theme">
    <button type="button" data-set-theme="research-dark" aria-pressed="true">Dark</button>
    <button type="button" data-set-theme="research" aria-pressed="false">Paper</button>
    <button type="button" data-set-theme="pitch" aria-pressed="false">Pitch</button>
  </div>
</header>
<main class="wrap">
  <section class="panel panel--accent">
    <p class="eyebrow">Generated {utc_now_iso()[:10]} · Recall-first MML &amp; 5-Rung Why-Ladder</p>
    <h1>{domain_id} — Active Learning Workbench</h1>
    <div class="meta" id="summary-line">{len(packets)} validated MML packets · {len(labs)} Zero-GPU labs · Press / to search</div>
    <div class="bar" aria-label="Local mastery progress"><span id="mastery-bar" style="width:0%"></span></div>
  </section>
  <section class="panel">
    <div class="row">
      <input id="search" type="search" placeholder="Search concepts, plain answers, or mechanisms (press /)..." aria-label="Search concepts">
      <div class="row" id="limit-pills"></div>
    </div>
  </section>
  <div id="app"></div>
  <section class="panel" id="labs-section" style="display:none">
    <p class="eyebrow">Deterministic Zero-GPU verification labs</p>
    <h2>Verified Simulation Results</h2>
    <div class="labs-grid" id="labs-grid"></div>
  </section>
</main>
<script>
const DATA = {data_blob};
const STORE_KEY = "signal-desk.learn." + DATA.domain_id;
const THEME_KEY = "signal-desk.theme.v1";
const LIMITS = ["information","waiting_or_movement","feedback_or_delay","sample_support","boundary_constraint","incentive_or_proxy_gap"];
let activeLimit = "all";
let query = "";
let mastery = {{}};
try {{ mastery = JSON.parse(localStorage.getItem(STORE_KEY) || "{{}}"); }} catch {{ mastery = {{}}; }}

function applyTheme(t) {{
  document.documentElement.setAttribute("data-theme", t);
  document.querySelectorAll("[data-set-theme]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.setTheme === t)));
  try {{ localStorage.setItem(THEME_KEY, t); }} catch {{}}
}}
try {{ const saved = localStorage.getItem(THEME_KEY); if (saved) applyTheme(saved); }} catch {{}}
document.querySelectorAll("[data-set-theme]").forEach(b => b.addEventListener("click", () => applyTheme(b.dataset.setTheme)));

const searchEl = document.getElementById("search");
searchEl.addEventListener("input", () => {{ query = searchEl.value.trim().toLowerCase(); render(); }});
window.addEventListener("keydown", (e) => {{
  if (e.key === "/" && document.activeElement !== searchEl && document.activeElement.tagName !== "TEXTAREA") {{
    e.preventDefault(); searchEl.focus();
  }}
}});

function esc(s) {{
  return String(s == null ? "" : s).replace(/[&<>"]/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}})[c]);
}}

function updateMasteryUI() {{
  const total = DATA.packets.length || 1;
  const strong = Object.values(mastery).filter(v => v === "strong").length;
  const graded = Object.keys(mastery).length;
  document.getElementById("mastery-bar").style.width = Math.round((strong / total) * 100) + "%";
  document.getElementById("summary-line").textContent =
    `${{DATA.packets.length}} validated MML packets · ${{DATA.labs.length}} Zero-GPU labs · ${{strong}} strong / ${{graded}} self-graded`;
}}

function renderLimitPills() {{
  const host = document.getElementById("limit-pills");
  host.innerHTML = "";
  const counts = {{}};
  DATA.packets.forEach(p => {{ const l = (p.why_ladder || {{}}).fundamental_limit || "boundary_constraint"; counts[l] = (counts[l] || 0) + 1; }});
  const mk = (id, label) => {{
    const btn = document.createElement("button");
    btn.type = "button"; btn.className = "pill"; btn.textContent = label;
    btn.setAttribute("aria-pressed", String(activeLimit === id));
    btn.onclick = () => {{ activeLimit = id; renderLimitPills(); render(); }};
    host.appendChild(btn);
  }};
  mk("all", `All (${{DATA.packets.length}})`);
  LIMITS.forEach(l => {{ if (counts[l]) mk(l, `${{l.replace(/_/g," ")}} (${{counts[l]}})`); }});
}}

function render() {{
  updateMasteryUI();
  const app = document.getElementById("app");
  app.innerHTML = "";
  const list = DATA.packets.filter(p => {{
    const wl = p.why_ladder || {{}};
    if (activeLimit !== "all" && wl.fundamental_limit !== activeLimit) return false;
    if (!query) return true;
    return [p.title, p.question_and_purpose, p.layer_1_plain_answer, wl.what_changed].join(" ").toLowerCase().includes(query);
  }});
  if (!list.length) {{
    app.innerHTML = '<div class="panel">No matching validated MML packets.</div>';
    return;
  }}
  list.forEach((p, idx) => {{
    const wl = p.why_ladder || {{}};
    const fam = p.familiar_situation || {{}};
    const tr = p.transfer || {{}};
    const rb = p.rubric || {{}};
    const rev = p.revision_data || {{}};
    const id = p.id || p.title || String(idx);
    const card = document.createElement("article");
    card.className = "panel";
    card.style.marginBottom = "14px";
    card.innerHTML = `
      <div class="row between">
        <div class="row">
          <span class="pill pill--tag">${{esc(wl.fundamental_limit || "limit")}}</span>
          <span class="pill pill--tag">${{esc(rev.review_status || "draft_awaiting_meaning_review")}}</span>
          ${{mastery[id] ? `<span class="pill pill--tag">Self-grade: ${{esc(mastery[id])}}</span>` : ""}}
        </div>
        <span class="meta">#${{idx + 1}}</span>
      </div>
      <h2>${{esc(p.title || p.id)}}</h2>
      <div class="tabs" role="tablist">
        <button type="button" role="tab" class="tab" data-tab="l1" aria-selected="true">Layer 1 · Everyday Words &amp; 5-Rung Ladder</button>
        <button type="button" role="tab" class="tab" data-tab="l2" aria-selected="false">Layer 2 · Analogy &amp; Transfer Check</button>
        <button type="button" role="tab" class="tab" data-tab="l3" aria-selected="false">Layer 3 · Formal &amp; Provenance</button>
      </div>
      <div data-pane="l1">
        <p><strong>Puzzle:</strong> ${{esc(p.question_and_purpose || "")}}</p>
        <p>${{esc(p.layer_1_plain_answer || "")}}</p>
        <ol class="ladder">
          <li><b>1 · What changed</b>${{esc(wl.what_changed || "")}}</li>
          <li><b>2 · Why it helps</b>${{esc(wl.why_it_helps || "")}}</li>
          <li><b>3 · Why that matters</b>${{esc(wl.why_that_matters || "")}}</li>
          <li><b>4 · Simple picture</b>${{esc(wl.simple_picture || "")}}</li>
          <li><b>5 · Disproof test</b>${{esc(wl.disproof_test || "")}}</li>
        </ol>
      </div>
      <div data-pane="l2" style="display:none">
        <p><strong>Familiar analogy:</strong> ${{esc(fam.example || "")}}</p>
        <p><strong>Where the analogy breaks:</strong> ${{esc(fam.what_analogy_does_not_preserve || "")}}</p>
        <p><strong>Transfer scenario:</strong> ${{esc(tr.scenario || "")}}<br><em>${{esc(tr.question || "")}}</em></p>
        <textarea placeholder="Write your plain-language transfer answer before revealing the rubric..."></textarea>
        <details style="margin-top:10px"><summary style="cursor:pointer;font-weight:600">Reveal Strong / Partial / Misconception Rubric</summary>
          <div class="rubric">
            <div><strong>Strong:</strong> ${{esc(rb.strong || "")}}</div>
            <div><strong>Partial:</strong> ${{esc(rb.partial || "")}}</div>
            <div><strong>Misconception:</strong> ${{esc(rb.misconception || "")}}</div>
          </div>
          <div class="row" style="margin-top:10px">
            <span class="meta">Self-grade:</span>
            <button type="button" class="pill" data-grade="strong">Strong</button>
            <button type="button" class="pill" data-grade="partial">Partial</button>
            <button type="button" class="pill" data-grade="review">Review again</button>
          </div>
        </details>
      </div>
      <div data-pane="l3" style="display:none">
        <p><strong>Precise terms:</strong> ${{esc(JSON.stringify(p.precise_terms || []))}}</p>
        <p class="meta"><strong>Claims allowed:</strong> ${{esc(rev.claims_allowed === true ? "true" : "false")}}</p>
      </div>`;
    card.querySelectorAll(".tab").forEach(btn => {{
      btn.onclick = () => {{
        const t = btn.dataset.tab;
        card.querySelectorAll(".tab").forEach(b => b.setAttribute("aria-selected", String(b.dataset.tab === t)));
        card.querySelectorAll("[data-pane]").forEach(pane => {{ pane.style.display = pane.dataset.pane === t ? "" : "none"; }});
      }};
    }});
    card.querySelectorAll("[data-grade]").forEach(btn => {{
      btn.onclick = () => {{
        mastery[id] = btn.dataset.grade;
        try {{ localStorage.setItem(STORE_KEY, JSON.stringify(mastery)); }} catch {{}}
        render();
      }};
    }});
    app.appendChild(card);
  }});
}}

if (DATA.labs && DATA.labs.length) {{
  document.getElementById("labs-section").style.display = "";
  const grid = document.getElementById("labs-grid");
  DATA.labs.forEach(lab => {{
    const div = document.createElement("div");
    div.className = "panel";
    const metrics = Object.entries(lab.metrics || {{}}).slice(0, 6).map(([k, v]) =>
      `<div class="metric">${{esc(k.replace(/_/g," "))}}<b>${{esc(v)}}</b></div>`).join("");
    div.innerHTML = `<span class="pill pill--tag">${{esc(lab.fundamental_limit || "lab")}}</span><h3 style="margin:6px 0 4px">${{esc(lab.topic || lab.lab_id)}}</h3><div class="meta">${{esc(lab.lab_id || "")}}</div><div class="metric-grid">${{metrics}}</div>`;
    grid.appendChild(div);
  }});
}}

renderLimitPills();
render();
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build standalone NotebookLM packs and site/learn.html for any Signal-Desk repo.")
    parser.add_argument("--target", default=".", help="Target repository directory")
    args = parser.parse_args()

    root = Path(args.target).resolve()
    manifest = load_json(root / "signal-desk.json", default={})
    domain_id = manifest.get("domain_id") or root.name
    mml_dir = root / "mml"
    surveys_dir = root / "research" / "deep-surveys"
    nb_dir = root / "data" / "exports" / "notebooklm"
    nb_dir.mkdir(parents=True, exist_ok=True)

    labs_payload = load_json(root / "data" / "exports" / "lab-verification-results.json", default={"labs": []})
    labs = labs_payload.get("labs") or []

    packets: list[dict[str, Any]] = []
    index_lines = [
        f"# {domain_id} — NotebookLM Source & First-Principles Companion Index",
        "",
        f"Generated: `{utc_now_iso()[:10]}` | Drive subfolder: `Signal-Desk-NotebookLM/{manifest.get('drive_subfolder', domain_id)}/`",
        "",
        "| Slug | Fundamental Limit | NotebookLM Source | Custom Host Prompt | Clean 3-Min Writeup |",
        "| --- | --- | --- | --- | --- |",
    ]

    if mml_dir.exists():
        for jf in sorted(mml_dir.glob("*.json")):
            pkt = load_json(jf, default={})
            if not pkt or not pkt.get("why_ladder"):
                continue
            packets.append(pkt)
            slug = jf.stem
            wl = pkt.get("why_ladder") or {}
            fam = pkt.get("familiar_situation") or {}
            tr = pkt.get("transfer") or {}
            rb = pkt.get("rubric") or {}
            title = pkt.get("title") or slug

            survey_path = surveys_dir / f"{slug}.md"
            mml_md_path = mml_dir / f"{slug}.md"
            survey_text = survey_path.read_text(encoding="utf-8").strip() if survey_path.is_file() else ""
            mml_md_text = mml_md_path.read_text(encoding="utf-8").strip() if mml_md_path.is_file() else ""

            src_lines = [f"# {domain_id} — {title}", ""]
            if survey_text:
                src_lines.extend([survey_text, "", "---", ""])
            if mml_md_text:
                src_lines.extend([mml_md_text, ""])
            else:
                src_lines.extend([
                    f"**Puzzle:** {pkt.get('question_and_purpose', '')}",
                    "",
                    pkt.get("layer_1_plain_answer", ""),
                    "",
                ])
            src_name = f"{slug}-notebooklm-source.md"
            (nb_dir / src_name).write_text("\n".join(src_lines), encoding="utf-8")

            prompt_text = (
                f"Host a sharp, zero-fluff 10-to-14 minute first-principles podcast episode on '{title}'. "
                "No hype, no buzzwords, and no circular explanations like 'more robust' or 'more efficient'. "
                f"Start with the everyday puzzle, walk down the 5-Rung Why-Ladder to the `{wl.get('fundamental_limit', '')}` limit, "
                "explain the analogy and where it breaks, test the listener with the transfer scenario, "
                "and close with the exact Disproof Test."
            )
            prompt_name = f"{slug}-podcast-prompt.txt"
            (nb_dir / prompt_name).write_text(prompt_text + "\n", encoding="utf-8")

            writeup_lines = [
                f"# {title} — Clean Companion Writeup",
                "",
                f"> **Domain:** `{domain_id}` · **Fundamental Limit:** `{wl.get('fundamental_limit', '')}` · **Status:** `{(pkt.get('revision_data') or {}).get('review_status', 'draft_awaiting_meaning_review')}`",
                "",
                "## 1. Plain-Language Takeaway",
                f"**Puzzle:** {pkt.get('question_and_purpose', '')}",
                "",
                pkt.get("layer_1_plain_answer", ""),
                "",
                "## 2. 5-Rung Why-Ladder",
                f"1. **What changed:** {wl.get('what_changed', '')}",
                f"2. **Why it helps:** {wl.get('why_it_helps', '')}",
                f"3. **Why that matters:** {wl.get('why_that_matters', '')}",
                f"4. **Simple picture:** {wl.get('simple_picture', '')}",
                f"5. **What would disprove it:** {wl.get('disproof_test', '')}",
                "",
                "## 3. Analogy & Where It Breaks",
                f"- **Familiar example:** {fam.get('example', '')}",
                f"- **Where it breaks:** {fam.get('what_analogy_does_not_preserve', '')}",
                "",
                "## 4. Active-Recall Transfer Check",
                f"- **Scenario:** {tr.get('scenario', '')}",
                f"- **Question:** *{tr.get('question', '')}*",
                f"- **Strong answer:** {rb.get('strong', '')}",
                f"- **Common misconception:** {rb.get('misconception', '')}",
                "",
            ]
            writeup_name = f"{slug}-clean-writeup.md"
            (nb_dir / writeup_name).write_text("\n".join(writeup_lines), encoding="utf-8")

            index_lines.append(
                f"| `{slug}` | `{wl.get('fundamental_limit', '')}` | [`{src_name}`]({src_name}) | [`{prompt_name}`]({prompt_name}) | [`{writeup_name}`]({writeup_name}) |"
            )

    (nb_dir / "INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")

    site_dir = root / "site"
    site_dir.mkdir(parents=True, exist_ok=True)
    (site_dir / "learn.html").write_text(build_workbench_html(domain_id, packets, labs), encoding="utf-8")

    print(json.dumps({
        "domain_id": domain_id,
        "packets_built": len(packets),
        "labs_embedded": len(labs),
        "notebooklm_dir": str(nb_dir),
        "workbench": str(site_dir / "learn.html"),
    }, indent=2))


if __name__ == "__main__":
    main()
