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
    --plate-bg: #f6f1e9; --plate-fill: #e7ded2; --plate-top: #f2ebe1;
    --font-display: Georgia, "Iowan Old Style", serif;
    --font-body: system-ui, -apple-system, "Segoe UI", sans-serif;
    --font-mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  }}
  [data-theme="research-dark"] {{
    color-scheme: dark;
    --page: #151210; --paper: #1e1916; --sand: #27201c; --ink: #f4ede4; --muted: #b0a398;
    --line: #342b26; --line-strong: #4d4038; --rust: #e07a54; --espresso: #f4c2a3;
    --on-espresso: #1c1512; --selected-fill: rgba(224, 122, 84, 0.14);
    --plate-bg: #191512; --plate-fill: #2d2520; --plate-top: #382e28;
  }}
  [data-theme="pitch"] {{
    color-scheme: light;
    --page: #ffffff; --paper: #ffffff; --sand: #f6f4f0; --ink: #111111; --muted: #57534e;
    --line: #e5e0d8; --line-strong: #1f1916; --rust: #a63d1e; --espresso: #111111;
    --on-espresso: #ffffff; --selected-fill: rgba(166, 61, 30, 0.08);
    --plate-bg: #faf9f7; --plate-fill: #ebe6de; --plate-top: #f5f2ec;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: var(--font-body); color: var(--ink); background: var(--page); line-height: 1.6; }}
  .topbar {{ position: sticky; top: 0; z-index: 20; background: var(--sand); border-bottom: 1.5px solid var(--line-strong); padding: 12px clamp(16px, 4vw, 48px); display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }}
  .brand {{ font: 600 1.05rem/1.2 var(--font-display); }}
  .brand small {{ display: block; font: 500 0.78rem/1.2 var(--font-mono); color: var(--muted); }}
  .themes {{ display: inline-flex; border: 1.5px solid var(--line-strong); border-radius: 8px; overflow: hidden; background: var(--paper); }}
  .themes button {{ border: 0; border-inline-start: 1px solid var(--line); background: transparent; color: var(--muted); padding: 6px 10px; font: 600 12px/1 var(--font-body); cursor: pointer; }}
  .themes button:first-child {{ border-inline-start: 0; }}
  .themes button[aria-pressed="true"] {{ background: var(--espresso); color: var(--on-espresso); }}
  .wrap {{ max-width: 1100px; margin: 0 auto; padding: 24px clamp(16px, 4vw, 40px) 64px; display: flex; flex-direction: column; gap: 18px; }}
  .panel {{ background: var(--paper); border: 1.5px solid var(--line); border-radius: var(--radius); padding: 20px 22px; }}
  .panel--accent {{ border-top: 4px solid var(--rust); }}
  .eyebrow {{ margin: 0; font: 600 11px/1.2 var(--font-mono); text-transform: uppercase; letter-spacing: 0.08em; color: var(--rust); }}
  h1 {{ margin: 6px 0 4px; font: 600 clamp(1.5rem, 2.5vw, 2.05rem)/1.2 var(--font-display); }}
  h2 {{ margin: 6px 0 8px; font: 600 1.25rem/1.25 var(--font-display); }}
  .meta {{ color: var(--muted); font-size: 0.9rem; }}
  .row {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .between {{ justify-content: space-between; }}
  .pill {{ display: inline-flex; align-items: center; gap: 5px; padding: 5px 10px; border-radius: 999px; border: 1.5px solid var(--line-strong); background: var(--paper); color: var(--ink); font: 600 12px/1.1 var(--font-body); cursor: pointer; }}
  .pill[aria-pressed="true"] {{ background: var(--rust); border-color: var(--rust); color: #fff; }}
  .pill--tag {{ cursor: default; background: var(--sand); border-color: var(--line); font-family: var(--font-mono); font-size: 11px; }}
  .pill--word {{ cursor: default; background: var(--selected-fill); border-color: var(--rust); color: var(--ink); font-size: 12px; }}
  input[type="search"] {{ flex: 1 1 220px; padding: 8px 12px; border-radius: 8px; border: 1.5px solid var(--line-strong); background: var(--page); color: var(--ink); font: inherit; }}
  .tabs {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 14px 0; border-bottom: 1px solid var(--line); padding-bottom: 10px; }}
  .tab {{ padding: 7px 13px; border-radius: 8px; border: 1.5px solid var(--line-strong); background: var(--sand); color: var(--ink); font: 600 12px/1.1 var(--font-body); cursor: pointer; }}
  .tab[aria-selected="true"] {{ background: var(--espresso); border-color: var(--espresso); color: var(--on-espresso); }}
  .plate {{ margin: 12px 0 14px; border: 1px solid var(--line); border-radius: 9px; background: var(--plate-bg); padding: 12px 14px; }}
  .plate svg {{ width: 100%; height: auto; max-height: 158px; display: block; }}
  .plate figcaption {{ margin-top: 8px; font: 500 12px/1.4 var(--font-mono); color: var(--muted); display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap; }}
  .callout {{ padding: 11px 14px; border-radius: 8px; background: var(--selected-fill); border-left: 3.5px solid var(--rust); margin: 10px 0 14px; font-size: 0.94rem; }}
  .ladder {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; list-style: none; padding: 0; margin: 12px 0 0; }}
  .ladder li {{ background: var(--page); border: 1px solid var(--line); border-top: 3px solid var(--rust); border-radius: 8px; padding: 11px 13px; font-size: 0.92rem; }}
  .ladder b {{ display: block; font: 600 11px/1.25 var(--font-mono); text-transform: uppercase; letter-spacing: 0.04em; color: var(--rust); margin-bottom: 5px; }}
  .split {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; margin-bottom: 12px; }}
  .box {{ padding: 12px 14px; border-radius: 8px; border: 1px solid var(--line); background: var(--page); }}
  .box--warn {{ border-left: 3.5px solid var(--rust); }}
  .term-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; margin: 10px 0 14px; }}
  .term-card {{ padding: 10px 12px; border-radius: 8px; border: 1px solid var(--line); background: var(--page); }}
  .term-card strong {{ display: block; font-family: var(--font-display); margin-bottom: 3px; }}
  textarea {{ width: 100%; min-height: 78px; margin-top: 8px; padding: 10px; border: 1.5px solid var(--line-strong); border-radius: 8px; background: var(--page); color: var(--ink); font-family: inherit; }}
  .rubric {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; margin-top: 10px; }}
  .rubric > div {{ padding: 10px 12px; border-radius: 8px; border: 1px solid var(--line); background: var(--page); font-size: 0.9rem; }}
  .labs-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 12px; }}
  .metric-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(130px, 1fr)); gap: 7px; margin-top: 10px; }}
  .metric {{ padding: 7px 9px; border: 1px solid var(--line); border-radius: 6px; background: var(--page); font: 500 11px/1.25 var(--font-mono); }}
  .metric b {{ display: block; font-size: 13px; color: var(--ink); margin-top: 2px; }}
  .mbar {{ height: 5px; border-radius: 999px; background: var(--sand); overflow: hidden; margin-top: 5px; }}
  .mbar > span {{ display: block; height: 100%; background: var(--rust); }}
  .bar {{ height: 8px; border-radius: 999px; background: var(--sand); overflow: hidden; margin-top: 8px; }}
  .bar > span {{ display: block; height: 100%; background: var(--rust); transition: width 180ms ease; }}
  .prov-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 8px; margin-top: 8px; }}
  code {{ font-family: var(--font-mono); font-size: 0.86em; background: var(--sand); padding: 1px 5px; border-radius: 4px; }}
</style>
</head>
<body>
<header class="topbar">
  <div class="brand">{domain_id}<small>Signal-Desk OS · Plain-Language &amp; First-Principles Active Learning Workbench</small></div>
  <div class="themes" role="group" aria-label="Color theme">
    <button type="button" data-set-theme="research-dark" aria-pressed="true">Dark</button>
    <button type="button" data-set-theme="research" aria-pressed="false">Paper</button>
    <button type="button" data-set-theme="pitch" aria-pressed="false">Pitch</button>
  </div>
</header>
<main class="wrap">
  <section class="panel panel--accent">
    <p class="eyebrow">Generated {utc_now_iso()[:10]} · Plain Words First · 5-Rung Why-Ladder · Zero-GPU Labs</p>
    <h1>{domain_id} — Active Learning Workbench</h1>
    <div class="meta" id="summary-line">{len(packets)} validated MML packets · {len(labs)} Zero-GPU labs · Press / to search</div>
    <div class="bar" aria-label="Local mastery progress"><span id="mastery-bar" style="width:0%"></span></div>
  </section>
  <section class="panel">
    <div class="row">
      <input id="search" type="search" placeholder="Search concepts, everyday answers, or why-ladders (press /)..." aria-label="Search concepts">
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

function limitSvg(limit, title) {{
  const key = LIMITS.includes(limit) ? limit : "boundary_constraint";
  const plates = {{
    information: {{
      caption: "Information limit: what is measured clearly vs. what stays hidden behind noise",
      svg: `<svg viewBox="0 0 640 150" role="img" aria-label="Diagram of information limit for ${{esc(title)}}: noisy inputs pass through a filter into clean verified signal while missing facts remain in a dashed rust box.">
        <rect x="24" y="28" width="140" height="94" rx="6" fill="var(--plate-fill)" stroke="var(--line-strong)" stroke-width="1.5"/>
        <text x="94" y="54" text-anchor="middle" fill="var(--muted)" font-size="11" font-family="var(--font-mono)">RAW CLAIMS</text>
        <path d="M44 76 L62 66 L78 86 L96 68 L114 88 L134 72 L146 80" fill="none" stroke="var(--muted)" stroke-width="2"/>
        <path d="M168 75 L234 75" stroke="var(--line-strong)" stroke-width="2" stroke-dasharray="4 3"/>
        <polygon points="244,24 316,52 316,98 244,126" fill="var(--plate-top)" stroke="var(--rust)" stroke-width="2"/>
        <text x="278" y="79" text-anchor="middle" fill="var(--rust)" font-size="11" font-weight="700" font-family="var(--font-mono)">CHECK</text>
        <path d="M320 62 L384 62" stroke="var(--ink)" stroke-width="2"/>
        <rect x="390" y="34" width="110" height="54" rx="6" fill="var(--plate-top)" stroke="var(--ink)" stroke-width="1.5"/>
        <text x="445" y="58" text-anchor="middle" fill="var(--ink)" font-size="11" font-weight="700" font-family="var(--font-mono)">PINNED SIGNAL</text>
        <text x="445" y="75" text-anchor="middle" fill="var(--muted)" font-size="10" font-family="var(--font-mono)">verified bytes</text>
        <rect x="518" y="34" width="100" height="82" rx="6" fill="none" stroke="var(--rust)" stroke-width="2" stroke-dasharray="6 4"/>
        <text x="568" y="68" text-anchor="middle" fill="var(--rust)" font-size="11" font-weight="700" font-family="var(--font-mono)">UNOBSERVED</text>
        <text x="568" y="86" text-anchor="middle" fill="var(--muted)" font-size="10" font-family="var(--font-mono)">held out</text>
      </svg>`
    }},
    waiting_or_movement: {{
      caption: "Waiting & movement limit: fast work queues behind a narrow transfer or handoff gate",
      svg: `<svg viewBox="0 0 640 150" role="img" aria-label="Diagram of waiting and movement limit for ${{esc(title)}}: three wide work blocks queue behind one narrow rust bottleneck gate before output.">
        <rect x="28" y="36" width="54" height="78" rx="4" fill="var(--plate-fill)" stroke="var(--line-strong)" stroke-width="1.5"/>
        <rect x="92" y="36" width="54" height="78" rx="4" fill="var(--plate-fill)" stroke="var(--line-strong)" stroke-width="1.5"/>
        <rect x="156" y="36" width="54" height="78" rx="4" fill="var(--plate-top)" stroke="var(--ink)" stroke-width="1.5"/>
        <text x="119" y="132" text-anchor="middle" fill="var(--muted)" font-size="11" font-family="var(--font-mono)">QUEUED WORK / CAPITAL</text>
        <path d="M214 75 L268 75" stroke="var(--rust)" stroke-width="2.5"/>
        <rect x="272" y="22" width="108" height="32" rx="4" fill="var(--rust)"/>
        <rect x="272" y="96" width="108" height="32" rx="4" fill="var(--rust)"/>
        <rect x="272" y="60" width="108" height="30" rx="4" fill="none" stroke="var(--rust)" stroke-width="2" stroke-dasharray="5 3"/>
        <text x="326" y="79" text-anchor="middle" fill="var(--rust)" font-size="11" font-weight="700" font-family="var(--font-mono)">NARROW GATE</text>
        <path d="M386 75 L452 75" stroke="var(--ink)" stroke-width="2"/>
        <rect x="460" y="48" width="152" height="54" rx="6" fill="var(--plate-top)" stroke="var(--ink)" stroke-width="1.5"/>
        <text x="536" y="72" text-anchor="middle" fill="var(--ink)" font-size="11" font-weight="700" font-family="var(--font-mono)">ACTUAL THROUGHPUT</text>
        <text x="536" y="89" text-anchor="middle" fill="var(--muted)" font-size="10" font-family="var(--font-mono)">paced by slowest move</text>
      </svg>`
    }},
    feedback_or_delay: {{
      caption: "Feedback & delay limit: late error signals arrive after the system has already drifted",
      svg: `<svg viewBox="0 0 640 150" role="img" aria-label="Diagram of feedback and delay limit for ${{esc(title)}}: an action box sends output forward while a dashed rust return loop shows delayed correction.">
        <rect x="34" y="34" width="136" height="52" rx="6" fill="var(--plate-top)" stroke="var(--ink)" stroke-width="1.5"/>
        <text x="102" y="64" text-anchor="middle" fill="var(--ink)" font-size="11" font-weight="700" font-family="var(--font-mono)">DECISION (t = 0)</text>
        <path d="M170 60 L276 60" stroke="var(--ink)" stroke-width="2"/>
        <rect x="280" y="34" width="142" height="52" rx="6" fill="var(--plate-fill)" stroke="var(--line-strong)" stroke-width="1.5"/>
        <text x="351" y="64" text-anchor="middle" fill="var(--ink)" font-size="11" font-weight="700" font-family="var(--font-mono)">REAL-WORLD EFFECT</text>
        <path d="M422 60 L506 60" stroke="var(--ink)" stroke-width="2"/>
        <rect x="510" y="34" width="102" height="52" rx="6" fill="var(--plate-top)" stroke="var(--rust)" stroke-width="2"/>
        <text x="561" y="57" text-anchor="middle" fill="var(--rust)" font-size="11" font-weight="700" font-family="var(--font-mono)">LATE SIGNAL</text>
        <text x="561" y="73" text-anchor="middle" fill="var(--muted)" font-size="10" font-family="var(--font-mono)">t = +delay</text>
        <path d="M561 86 L561 124 L102 124 L102 88" fill="none" stroke="var(--rust)" stroke-width="2" stroke-dasharray="6 4"/>
        <text x="332" y="117" text-anchor="middle" fill="var(--rust)" font-size="11" font-weight="700" font-family="var(--font-mono)">DELAY GAP → OVERSHOOT IF UNCHECKED</text>
      </svg>`
    }},
    sample_support: {{
      caption: "Sample support limit: thick evidence in common cases, thin or missing evidence in the tail",
      svg: `<svg viewBox="0 0 640 150" role="img" aria-label="Diagram of sample support limit for ${{esc(title)}}: tall solid bars in the center drop into a dashed rust empty zone in the rare tail.">
        <line x1="36" y1="118" x2="604" y2="118" stroke="var(--line-strong)" stroke-width="1.5"/>
        <rect x="64" y="78" width="48" height="40" rx="3" fill="var(--plate-fill)" stroke="var(--line-strong)"/>
        <rect x="124" y="42" width="48" height="76" rx="3" fill="var(--plate-top)" stroke="var(--ink)"/>
        <rect x="184" y="28" width="48" height="90" rx="3" fill="var(--plate-top)" stroke="var(--ink)"/>
        <rect x="244" y="48" width="48" height="70" rx="3" fill="var(--plate-fill)" stroke="var(--line-strong)"/>
        <rect x="304" y="84" width="48" height="34" rx="3" fill="var(--plate-fill)" stroke="var(--line-strong)"/>
        <rect x="384" y="44" width="198" height="74" rx="6" fill="none" stroke="var(--rust)" stroke-width="2" stroke-dasharray="6 4"/>
        <text x="208" y="138" text-anchor="middle" fill="var(--muted)" font-size="11" font-family="var(--font-mono)">DENSE OBSERVED CASES</text>
        <text x="483" y="77" text-anchor="middle" fill="var(--rust)" font-size="11" font-weight="700" font-family="var(--font-mono)">THIN / UNSEEN TAIL</text>
        <text x="483" y="95" text-anchor="middle" fill="var(--muted)" font-size="10" font-family="var(--font-mono)">averages hide rare breaks</text>
      </svg>`
    }},
    boundary_constraint: {{
      caption: "Boundary constraint limit: a hard physical, legal, or math wall that cannot be crossed",
      svg: `<svg viewBox="0 0 640 150" role="img" aria-label="Diagram of boundary constraint limit for ${{esc(title)}}: solid feasible bars stay inside a vertical rust boundary wall while forbidden region is dashed.">
        <rect x="36" y="34" width="320" height="86" rx="6" fill="var(--plate-fill)" stroke="var(--line-strong)" stroke-width="1.5"/>
        <text x="196" y="68" text-anchor="middle" fill="var(--ink)" font-size="12" font-weight="700" font-family="var(--font-mono)">FEASIBLE ZONE</text>
        <text x="196" y="88" text-anchor="middle" fill="var(--muted)" font-size="10" font-family="var(--font-mono)">budget, power, covenant, or conservation holds</text>
        <line x1="382" y1="20" x2="382" y2="132" stroke="var(--rust)" stroke-width="4"/>
        <text x="382" y="14" text-anchor="middle" fill="var(--rust)" font-size="10" font-weight="700" font-family="var(--font-mono)">HARD WALL</text>
        <rect x="404" y="34" width="200" height="86" rx="6" fill="none" stroke="var(--rust)" stroke-width="2" stroke-dasharray="6 4"/>
        <text x="504" y="68" text-anchor="middle" fill="var(--rust)" font-size="11" font-weight="700" font-family="var(--font-mono)">BLOCKED / BREACH</text>
        <text x="504" y="88" text-anchor="middle" fill="var(--muted)" font-size="10" font-family="var(--font-mono)">must hold, reserve, or stop</text>
      </svg>`
    }},
    incentive_or_proxy_gap: {{
      caption: "Incentive & proxy gap: what the easy score rewards vs. what the real outcome needs",
      svg: `<svg viewBox="0 0 640 150" role="img" aria-label="Diagram of incentive or proxy gap for ${{esc(title)}}: a tall proxy pillar rises above a shorter real-outcome pillar with a rust gap bracket between them.">
        <line x1="48" y1="122" x2="592" y2="122" stroke="var(--line-strong)" stroke-width="1.5"/>
        <rect x="96" y="28" width="150" height="94" rx="5" fill="var(--plate-top)" stroke="var(--ink)" stroke-width="1.5"/>
        <text x="171" y="68" text-anchor="middle" fill="var(--ink)" font-size="11" font-weight="700" font-family="var(--font-mono)">MEASURED PROXY</text>
        <text x="171" y="86" text-anchor="middle" fill="var(--muted)" font-size="10" font-family="var(--font-mono)">what gets paid or scored</text>
        <rect x="394" y="72" width="150" height="50" rx="5" fill="var(--plate-fill)" stroke="var(--line-strong)" stroke-width="1.5"/>
        <text x="469" y="96" text-anchor="middle" fill="var(--ink)" font-size="11" font-weight="700" font-family="var(--font-mono)">REAL OUTCOME</text>
        <text x="469" y="111" text-anchor="middle" fill="var(--muted)" font-size="10" font-family="var(--font-mono)">what owners actually need</text>
        <rect x="394" y="28" width="150" height="40" rx="5" fill="none" stroke="var(--rust)" stroke-width="2" stroke-dasharray="6 4"/>
        <text x="469" y="52" text-anchor="middle" fill="var(--rust)" font-size="11" font-weight="700" font-family="var(--font-mono)">UNCOVERED GAP</text>
        <path d="M254 48 L386 48" stroke="var(--rust)" stroke-width="2" stroke-dasharray="4 3"/>
      </svg>`
    }}
  }};
  const chosen = plates[key];
  return `<figure class="plate">${{chosen.svg}}<figcaption><span>${{esc(chosen.caption)}}</span><span>Limit: ${{esc(key.replace(/_/g, " "))}}</span></figcaption></figure>`;
}}

function formatTerms(terms) {{
  if (!Array.isArray(terms) || !terms.length) {{
    return '<p class="meta">No formal terms listed for this packet.</p>';
  }}
  return '<div class="term-grid">' + terms.map(item => {{
    if (typeof item === "string") return `<div class="term-card"><strong>${{esc(item)}}</strong></div>`;
    const term = item.term || item.name || "Term";
    const plain = item.plain_anchor || item.plain_meaning || item.meaning || item.anchor || "";
    return `<div class="term-card"><strong>${{esc(term)}}</strong><span class="meta">${{esc(plain)}}</span></div>`;
  }}).join("") + '</div>';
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
    return [p.title, p.question_and_purpose, p.layer_1_plain_answer, wl.what_changed, wl.why_it_helps].join(" ").toLowerCase().includes(query);
  }});
  if (!list.length) {{
    app.innerHTML = '<div class="panel">No matching validated MML packets.</div>';
    return;
  }}
  list.forEach((p, idx) => {{
    const wl = p.why_ladder || {{}};
    const fam = p.familiar_situation || {{}};
    const ch = p.challenge || {{}};
    const tr = p.transfer || {{}};
    const rb = p.rubric || {{}};
    const ev = p.evidence || {{}};
    const rev = p.revision_data || {{}};
    const words = Array.isArray(p.everyday_words) ? p.everyday_words : [];
    const id = p.id || p.title || String(idx);
    const sha = p.source_sha256 ? String(p.source_sha256).slice(0, 16) + "…" : "Unpinned";
    const card = document.createElement("article");
    card.className = "panel";
    card.style.marginBottom = "16px";
    card.innerHTML = `
      <div class="row between">
        <div class="row">
          <span class="pill pill--tag">${{esc((wl.fundamental_limit || "limit").replace(/_/g, " "))}}</span>
          <span class="pill pill--tag">${{esc(rev.review_status || "draft_awaiting_meaning_review")}}</span>
          ${{mastery[id] ? `<span class="pill pill--tag">Self-grade: ${{esc(mastery[id])}}</span>` : ""}}
        </div>
        <span class="meta">#${{idx + 1}}</span>
      </div>
      <h2>${{esc(p.title || p.id)}}</h2>
      <div class="tabs" role="tablist">
        <button type="button" role="tab" class="tab" data-tab="l1" aria-selected="true">Layer 1 · Plain Words &amp; 5-Rung Why-Ladder</button>
        <button type="button" role="tab" class="tab" data-tab="l2" aria-selected="false">Layer 2 · Analogy &amp; Transfer Check</button>
        <button type="button" role="tab" class="tab" data-tab="l3" aria-selected="false">Layer 3 · Formal Terms &amp; Provenance</button>
      </div>
      <div data-pane="l1">
        ${{limitSvg(wl.fundamental_limit, p.title || id)}}
        <p><strong>Everyday puzzle:</strong> ${{esc(p.question_and_purpose || "")}}</p>
        ${{words.length ? `<div class="row" style="margin:8px 0 10px"><span class="meta">Everyday words used:</span>${{words.map(w => `<span class="pill pill--word">${{esc(w)}}</span>`).join("")}}</div>` : ""}}
        <p>${{esc(p.layer_1_plain_answer || "")}}</p>
        ${{p.answer_changing_condition ? `<div class="callout"><strong>When the answer changes:</strong> ${{esc(p.answer_changing_condition)}}</div>` : ""}}
        <p class="eyebrow" style="margin-top:12px">Deep Why-Ladder (5 questions down to the fundamental limit)</p>
        <ol class="ladder">
          <li><b>1 · What actually changed?</b>${{esc(wl.what_changed || "")}}</li>
          <li><b>2 · Why does that help?</b>${{esc(wl.why_it_helps || "")}}</li>
          <li><b>3 · Why does that matter?</b>${{esc(wl.why_that_matters || "")}}</li>
          <li><b>4 · What simple picture shows it?</b>${{esc(wl.simple_picture || "")}}</li>
          <li><b>5 · What test would prove this wrong?</b>${{esc(wl.disproof_test || "")}}</li>
        </ol>
      </div>
      <div data-pane="l2" style="display:none">
        <div class="split">
          <div class="box">
            <p class="eyebrow">Familiar analogy</p>
            <p style="margin:6px 0 0">${{esc(fam.example || "")}}</p>
          </div>
          <div class="box box--warn">
            <p class="eyebrow">Where the analogy breaks</p>
            <p style="margin:6px 0 0">${{esc(fam.what_analogy_does_not_preserve || "")}}</p>
          </div>
        </div>
        ${{ch.objection ? `<div class="box" style="margin-bottom:12px"><p class="eyebrow">Common objection &amp; check</p><p style="margin:6px 0 4px"><strong>Objection:</strong> ${{esc(ch.objection)}}</p><p style="margin:0"><strong>Check:</strong> ${{esc(ch.check || "")}}</p></div>` : ""}}
        <div class="box">
          <p class="eyebrow">Unfamiliar transfer puzzle</p>
          <p style="margin:6px 0 4px">${{esc(tr.scenario || "")}}</p>
          <p style="margin:0"><em>${{esc(tr.question || "")}}</em></p>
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
      </div>
      <div data-pane="l3" style="display:none">
        <p class="eyebrow">Formal terms anchored to plain meanings</p>
        ${{formatTerms(p.precise_terms)}}
        <div class="box">
          <p class="eyebrow">Pinned source provenance &amp; evidence boundary</p>
          <div class="prov-grid">
            <div class="metric">Source path<b>${{esc(p.source || "—")}}</b></div>
            <div class="metric">Source SHA-256<b title="${{esc(p.source_sha256 || "")}}">${{esc(sha)}}</b></div>
            <div class="metric">Inspection scope<b>${{esc(p.inspection_scope || "selected_sections_read")}}</b></div>
            <div class="metric">Claims allowed<b>${{esc(rev.claims_allowed === true ? "true" : "false")}}</b></div>
          </div>
          ${{ev.what_proof_does_not_establish ? `<p class="meta" style="margin:10px 0 0"><strong>What this source does not prove:</strong> ${{esc(ev.what_proof_does_not_establish)}}</p>` : ""}}
        </div>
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
    const entries = Object.entries(lab.metrics || {{}}).slice(0, 6);
    const nums = entries.map(([, v]) => typeof v === "number" && Number.isFinite(v) ? Math.abs(v) : 0);
    const maxNum = Math.max(...nums, 1);
    const metrics = entries.map(([k, v]) => {{
      const pct = typeof v === "number" && Number.isFinite(v) ? Math.max(6, Math.round((Math.abs(v) / maxNum) * 100)) : 0;
      const bar = pct ? `<div class="mbar"><span style="width:${{pct}}%"></span></div>` : "";
      return `<div class="metric">${{esc(k.replace(/_/g," "))}}<b>${{esc(v)}}</b>${{bar}}</div>`;
    }}).join("");
    div.innerHTML = `<span class="pill pill--tag">${{esc((lab.fundamental_limit || "lab").replace(/_/g," "))}}</span><h3 style="margin:6px 0 4px">${{esc(lab.topic || lab.lab_id)}}</h3><div class="meta"><code>${{esc(lab.lab_id || "")}}.py</code></div><div class="metric-grid">${{metrics}}</div>`;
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
                f"Host a sharp, plain-language 10-to-14 minute first-principles podcast episode on '{title}'. "
                "Use everyday words only — no hype, no buzzwords, and no empty or circular praise. "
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
