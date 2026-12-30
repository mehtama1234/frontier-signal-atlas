#!/usr/bin/env python3
"""Build the Sense-to-Silicon 2-Page Executive Conference Handout.

Generates:
  - frontier-signal-atlas/site/handout.html
  - frontier-signal-atlas/site/downloads/constellation-executive-handout.pdf (via Playwright)

Uses the exact Sense-to-Silicon palette (#f4ede1 cream, #fbf8f2 paper, #ece4d5 sand,
#dccfba borders, #211a16 ink, #3a2e26 espresso, #9b4019 rust, #e3b98f crema — ZERO green),
self-hosted fonts from s2s/fonts/*.woff2, and @page print CSS for crisp 2-page Letter output.
"""
from __future__ import annotations

import argparse
import html
from pathlib import Path

ROOT = Path(r"C:\Users\mehta\.gemini\antigravity\scratch\frontier-signal-atlas")
SITE_DIR = ROOT / "site"
HTML_OUT = SITE_DIR / "handout.html"
PDF_OUT = SITE_DIR / "downloads" / "constellation-executive-handout.pdf"

FIVE_STEPS = [
    (
        "01",
        "Name the Real Task",
        "Write down the physical job and what a mistake actually costs in money, time, or safety.",
    ),
    (
        "02",
        "Measure the Baseline",
        "Record how today's working system performs on real cases before adding any AI model.",
    ),
    (
        "03",
        "Draft Fast Options",
        "Let AI write candidate code, circuit layouts, molecule ideas, or control plans in seconds.",
    ),
    (
        "04",
        "Grade Outside the Model",
        "Check every draft with an independent non-AI gate: a compiler, physics solver, power meter, or wet lab.",
    ),
    (
        "05",
        "Ship Only Stress-Tested Passes",
        "Release only drafts that hold up on unseen cases after a safety guard is challenged directly.",
    ),
]

ROOT_WALLS = [
    (
        "01",
        "Waiting or Data Movement",
        "Fast math units sit idle while numbers crawl across wires, memory banks, queues, or network links.",
        "Keep busy data close to compute, shrink weights cleanly, and use optical links where copper stalls.",
    ),
    (
        "02",
        "Missing Facts",
        "Key rules, hidden states, or source records are missing, noisy, or never written down.",
        "Log exact inputs, keep clear file and sample records, and stop guessing when required facts are absent.",
    ),
    (
        "03",
        "Slow Feedback",
        "Checks arrive too late — after long delays, multi-step drift, or costly real-world retries.",
        "Feed live sensor readings back into short bounded loops instead of trusting stale one-shot plans.",
    ),
    (
        "04",
        "Narrow Samples",
        "A model only saw a thin slice of examples and breaks as soon as real-world conditions shift.",
        "Test on brand-new tissues, unseen hardware loads, and out-of-sample stress cases before sign-off.",
    ),
    (
        "05",
        "Hard Physical Ceilings",
        "Heat, rack voltage, contact force, water chemistry, and lab doors stop software shortcuts cold.",
        "Design software together with power, cooling, hardware cutoffs, and physical lab verification.",
    ),
    (
        "06",
        "Weak Proxy Scores",
        "Easy approval scores stop matching the real goal, inviting shortcuts and false confidence.",
        "Replace fuzzy ratings with exact pass-fail checkers, isolated test boxes, and active safety probes.",
    ),
]

STATS = [
    ("14", "Live Sites"),
    ("153", "Chapters"),
    ("29", "Print PDFs"),
    ("13", "Interactive Labs"),
    ("104", "Mastery Scenarios"),
    ("40 / $23.14B", "Science Startups"),
    ("24", "Patent Drafts (Waiting on Patent Counsel)"),
]

TEN_SITES = [
    (
        "01",
        "Research Atlas Hub",
        "https://mehtama1234.github.io/frontier-signal-atlas/",
        "Master cross-domain guide uniting chips, robots, biology, human learning, and print kits.",
    ),
    (
        "02",
        "AI for Systems",
        "https://mehtama1234.github.io/ai-for-systems-unified-concepts-research/",
        "Compilers, chip memory, 800-volt power racks, optical switches, and data-center networks.",
    ),
    (
        "03",
        "AI, Cognition & Society",
        "https://mehtama1234.github.io/oxford-aics-ai-cognition-society-concepts-research/",
        "How human memory, judgment, classrooms, and public trust respond beside AI tools.",
    ),
    (
        "04",
        "Reinforcement Learning",
        "https://mehtama1234.github.io/rl-first-principles/",
        "Trial-and-error learning from delayed outcomes, safe step limits, and exact pass-fail checkers.",
    ),
    (
        "05",
        "Language Models & Reasoning",
        "https://mehtama1234.github.io/llm-architecture-and-reasoning-concepts-research/",
        "Attention, memory caching, step-by-step reasoning, and verified training under the hood.",
    ),
    (
        "06",
        "Efficient AI & Chips",
        "https://mehtama1234.github.io/mit-65940-efficient-ai-concepts-research/",
        "Compact model weights, pruning, low-bit arithmetic, and fast local chip memory.",
    ),
    (
        "07",
        "Agent Harnesses & Safety",
        "https://mehtama1234.github.io/agentic-engineering-and-harness-verification-concepts-research/",
        "Bounded work loops, isolated test boxes, strict tool permissions, and active safety probes.",
    ),
    (
        "08",
        "AI for Biology & Drugs",
        "https://mehtama1234.github.io/ai-for-biology-virtual-cells-and-drug-discovery-concepts-research/",
        "Protein folding, water-binding physics, virtual cell models, and real wet-lab validation.",
    ),
    (
        "09",
        "World Models & Video",
        "https://mehtama1234.github.io/upenn-cis6280-world-models-concepts-research/",
        "3D spatial geometry, video prediction, physical contact forces, and safe robot planning.",
    ),
    (
        "10",
        "40 Science AI Startups",
        "https://mehtama1234.github.io/ai-for-rd-40-startups/",
        "Plain-English market map of 40 scientific AI companies ($23.14B) and their missing proof gates.",
    ),
    (
        "11",
        "Robotics & Sim-to-Real",
        "https://mehtama1234.github.io/robotics-manipulation-and-sim2real-concepts-research/",
        "Joint-angle geometry, sharp contact physics, chunked action models, varied physics practice, and hardware safety cutoffs.",
    ),
    (
        "12",
        "AI Energy, Cooling & Grid",
        "https://mehtama1234.github.io/ai-energy-cooling-and-grid-physics-concepts-research/",
        "High-voltage rack power, liquid cold-plate cooling, megawatt grid swing buffers, and honest water accounting.",
    ),
    (
        "13",
        "Silicon Photonics & Chiplets",
        "https://mehtama1234.github.io/silicon-photonics-chiplets-and-ai-interconnects-concepts-research/",
        "Reticle yield limits, chiplet silicon bridges, copper skin loss, co-packaged optics, and optical circuit switches.",
    ),
    (
        "14",
        "Quantum Error Correction",
        "https://mehtama1234.github.io/quantum-error-correction-and-fault-tolerant-computing-concepts-research/",
        "Indirect parity checks, error thresholds, surface codes, real-time decoders, magic-state factories, and cryostat heat budgets.",
    ),
]

PATENT_SEAMS = [
    (
        "Chips, Cooling & Optical Links",
        "Heat-triggered memory page moves, 3D stack hotspot routing, and live chiplet wire healing.",
    ),
    (
        "Closed-Loop Science, Labs & Fab",
        "Live lab-instrument feedback loops, cold-stage quantum pre-filters, and wafer defect checks.",
    ),
    (
        "Physical-AI Safety & Sensing",
        "Independent hardware motor cutoffs, signed power locks, and drift-aware wireless edge splits.",
    ),
    (
        "Pre-Run Agent & Risk Gates",
        "Pre-action tool checkers, shrinking permission bounds, and inspectable risk stops before execution.",
    ),
]


def esc(val: str) -> str:
    return html.escape(val, quote=True)


def build_html() -> str:
    steps_html = "\n".join(
        f"""          <div class="step-card">
            <div class="step-card__num s2s-num">{esc(num)}</div>
            <h3>{esc(title)}</h3>
            <p>{esc(desc)}</p>
          </div>"""
        for num, title, desc in FIVE_STEPS
    )

    walls_html = "\n".join(
        f"""          <article class="wall-card">
            <div class="wall-card__head">
              <span class="wall-card__num s2s-num">{esc(num)}</span>
              <h3>{esc(title)}</h3>
            </div>
            <p class="wall-card__row"><strong>Cause:</strong> {esc(cause)}</p>
            <p class="wall-card__row"><strong>Fix:</strong> {esc(fix)}</p>
          </article>"""
        for num, title, cause, fix in ROOT_WALLS
    )

    stats_html = "\n".join(
        f"""          <div class="kpi-box">
            <div class="kpi-box__val s2s-num">{esc(val)}</div>
            <div class="kpi-box__lbl">{esc(lbl)}</div>
          </div>"""
        for val, lbl in STATS
    )

    sites_rows_html = "\n".join(
        f"""            <tr>
              <td class="col-num s2s-num">{esc(num)}</td>
              <td class="col-name"><strong>{esc(name)}</strong></td>
              <td class="col-focus">{esc(focus)}</td>
              <td class="col-url"><a href="{esc(url)}" target="_blank" rel="noopener">{esc(url)}</a></td>
            </tr>"""
        for num, name, url, focus in TEN_SITES
    )

    seams_html = "\n".join(
        f"""          <div class="seam-card">
            <h4>{esc(title)}</h4>
            <p>{esc(desc)}</p>
          </div>"""
        for title, desc in PATENT_SEAMS
    )

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Where Modern AI Works — and Where It Breaks · 2-Page Executive Brief</title>
  <link rel="icon" type="image/svg+xml" href="favicon.svg">
  <link rel="stylesheet" href="s2s/kit/s2s-tokens.css">
  <style>
    @font-face {{ font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }}
    @font-face {{ font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}

    :root {{
      --page:#f4ede1;
      --paper:#fbf8f2;
      --sand:#ece4d5;
      --line:#dccfba;
      --ink:#211a16;
      --muted:#54493f;
      --espresso:#3a2e26;
      --rust:#9b4019;
      --crema:#e3b98f;
      --rust-tint:rgba(155,64,25,0.10);
    }}

    * {{ box-sizing:border-box; }}
    html, body {{
      margin:0;
      padding:0;
      background:var(--page);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      line-height:1.48;
      overflow-x:hidden;
    }}

    /* Screen Top Bar */
    .topbar {{
      background:var(--espresso);
      color:var(--page);
      min-height:52px;
      padding:10px 20px;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 18px;
    }}
    .topbar__brand {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.02rem;
      color:var(--paper);
      text-decoration:none;
      white-space:nowrap;
    }}
    .topbar nav {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:8px 14px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
    }}
    .topbar nav a {{
      color:var(--crema);
      text-decoration:none;
      padding:2px 0;
    }}
    .topbar nav a:hover {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:4px;
    }}
    .topbar nav a.active {{
      color:var(--paper);
      border-bottom:2px solid var(--rust);
    }}

    /* Outer Stage */
    .stage {{
      max-width:1060px;
      margin:0 auto;
      padding:24px 18px 48px;
      display:flex;
      flex-direction:column;
      gap:24px;
    }}

    /* Printed Sheet Card */
    .sheet {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:5px solid var(--rust);
      border-radius:8px;
      padding:24px 26px 22px;
      box-shadow:0 8px 24px rgba(58,46,38,0.07);
    }}

    .sheet-head {{
      display:flex;
      flex-wrap:wrap;
      align-items:flex-start;
      justify-content:space-between;
      gap:14px 20px;
      padding-bottom:14px;
      border-bottom:1.5px solid var(--line);
      margin-bottom:16px;
    }}
    .sheet-head__main {{
      flex:1 1 520px;
      min-width:0;
    }}
    .eyebrow {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      letter-spacing:0.08em;
      text-transform:uppercase;
      color:var(--rust);
      font-weight:600;
      margin:0 0 6px;
    }}
    h1 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:clamp(1.42rem,2.6vw,2.05rem);
      line-height:1.15;
      margin:0 0 8px;
      color:var(--ink);
    }}
    .lede {{
      margin:0;
      font-size:0.95rem;
      color:var(--muted);
      max-width:70ch;
    }}
    .sheet-actions {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
      align-items:center;
      flex-shrink:0;
    }}
    .btn {{
      display:inline-flex;
      align-items:center;
      justify-content:center;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      font-weight:500;
      padding:8px 13px;
      border-radius:5px;
      text-decoration:none;
      border:1.5px solid var(--line);
      background:var(--page);
      color:var(--ink);
      cursor:pointer;
      white-space:nowrap;
      transition:background 140ms ease, border-color 140ms ease, color 140ms ease;
    }}
    .btn:hover {{
      border-color:var(--espresso);
      background:var(--sand);
    }}
    .btn--rust {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
      font-weight:600;
    }}
    .btn--rust:hover {{
      background:#7e3313;
      border-color:#7e3313;
      color:var(--paper);
    }}
    .btn--espresso {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--paper);
    }}
    .btn--espresso:hover {{
      background:var(--ink);
      border-color:var(--ink);
      color:var(--paper);
    }}

    /* Section Headers inside Sheets */
    .sec-bar {{
      display:flex;
      flex-wrap:wrap;
      align-items:baseline;
      justify-content:space-between;
      gap:6px 14px;
      margin:0 0 10px;
    }}
    .sec-bar h2 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.2rem;
      line-height:1.2;
      margin:0;
      color:var(--ink);
    }}
    .sec-bar__tag {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      text-transform:uppercase;
      letter-spacing:0.07em;
      color:var(--muted);
    }}

    .block {{
      margin-bottom:16px;
    }}
    .block:last-child {{
      margin-bottom:0;
    }}

    /* 5-Step Zero-Background Reset */
    .steps-grid {{
      display:grid;
      grid-template-columns:repeat(5,minmax(0,1fr));
      gap:10px;
    }}
    .step-card {{
      background:var(--sand);
      border:1px solid var(--line);
      border-top:3px solid var(--espresso);
      border-radius:6px;
      padding:10px 11px;
    }}
    .step-card__num {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      font-weight:600;
      color:var(--rust);
      margin-bottom:3px;
    }}
    .step-card h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:500;
      font-size:0.93rem;
      line-height:1.2;
      margin:0 0 5px;
      color:var(--ink);
    }}
    .step-card p {{
      margin:0;
      font-size:0.81rem;
      line-height:1.38;
      color:var(--muted);
    }}

    /* 6 Universal Root Walls (2x3 grid) */
    .walls-grid {{
      display:grid;
      grid-template-columns:repeat(3,minmax(0,1fr));
      gap:10px;
    }}
    .wall-card {{
      background:var(--page);
      border:1px solid var(--line);
      border-left:3.5px solid var(--rust);
      border-radius:6px;
      padding:10px 12px;
    }}
    .wall-card__head {{
      display:flex;
      align-items:baseline;
      gap:7px;
      margin-bottom:5px;
    }}
    .wall-card__num {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      font-weight:600;
      color:var(--rust);
      flex-shrink:0;
    }}
    .wall-card h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:500;
      font-size:0.96rem;
      line-height:1.2;
      margin:0;
      color:var(--ink);
    }}
    .wall-card__row {{
      margin:0 0 4px;
      font-size:0.81rem;
      line-height:1.36;
      color:var(--muted);
    }}
    .wall-card__row:last-child {{
      margin-bottom:0;
    }}
    .wall-card__row strong {{
      color:var(--espresso);
      font-weight:600;
    }}

    /* By the Numbers Strip */
    .kpi-band {{
      background:var(--espresso);
      color:var(--paper);
      border-radius:6px;
      padding:12px 14px;
    }}
    .kpi-band__title {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      text-transform:uppercase;
      letter-spacing:0.08em;
      color:var(--crema);
      margin:0 0 8px;
      font-weight:600;
    }}
    .kpi-grid {{
      display:grid;
      grid-template-columns:repeat(7,minmax(0,1fr));
      gap:8px;
    }}
    .kpi-box {{
      background:rgba(251,248,242,0.07);
      border:1px solid rgba(227,185,143,0.32);
      border-radius:5px;
      padding:8px 8px;
    }}
    .kpi-box__val {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.05rem;
      line-height:1.15;
      color:var(--paper);
      margin-bottom:2px;
    }}
    .kpi-box__lbl {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.62rem;
      line-height:1.25;
      color:var(--crema);
      text-transform:uppercase;
      letter-spacing:0.04em;
    }}

    /* Page 2 Directory Table */
    .table-wrap {{
      width:100%;
      overflow-x:auto;
      border:1px solid var(--line);
      border-radius:6px;
      background:var(--paper);
    }}
    table.dir-table {{
      width:100%;
      border-collapse:collapse;
      font-size:0.81rem;
      line-height:1.34;
    }}
    table.dir-table thead th {{
      background:var(--espresso);
      color:var(--crema);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.68rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      text-align:left;
      padding:7px 9px;
      font-weight:600;
    }}
    table.dir-table tbody td {{
      padding:6px 9px;
      border-top:1px solid var(--line);
      vertical-align:top;
      color:var(--ink);
    }}
    table.dir-table tbody tr:nth-child(even) td {{
      background:var(--page);
    }}
    .col-num {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-weight:600;
      color:var(--rust);
      width:34px;
      white-space:nowrap;
    }}
    .col-name {{
      width:175px;
      color:var(--espresso);
    }}
    .col-focus {{
      color:var(--muted);
    }}
    .col-url {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.68rem;
      word-break:break-all;
      width:315px;
    }}
    .col-url a {{
      color:var(--rust);
      text-decoration:underline;
      text-underline-offset:2px;
    }}

    /* Commercial & Patent White Space (2027-2031) */
    .outlook-grid {{
      display:grid;
      grid-template-columns:1.05fr 1.45fr;
      gap:12px;
      align-items:stretch;
    }}
    .skew-panel {{
      background:var(--sand);
      border:1px solid var(--line);
      border-left:4px solid var(--rust);
      border-radius:6px;
      padding:12px 14px;
      display:flex;
      flex-direction:column;
      justify-content:space-between;
      gap:10px;
    }}
    .skew-panel h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:500;
      font-size:1.02rem;
      margin:0 0 5px;
      color:var(--ink);
    }}
    .skew-panel p {{
      margin:0;
      font-size:0.82rem;
      line-height:1.4;
      color:var(--muted);
    }}
    .bar-group {{
      display:flex;
      flex-direction:column;
      gap:7px;
    }}
    .bar-row__meta {{
      display:flex;
      justify-content:space-between;
      gap:8px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      color:var(--espresso);
      margin-bottom:3px;
    }}
    .bar-track {{
      height:10px;
      background:var(--paper);
      border:1px solid var(--line);
      border-radius:999px;
      overflow:hidden;
    }}
    .bar-fill--crowd {{
      height:100%;
      width:79.6%;
      background:var(--espresso);
    }}
    .bar-fill--gate {{
      height:100%;
      width:3.0%;
      min-width:10px;
      background:var(--rust);
    }}
    .seams-panel {{
      background:var(--page);
      border:1px solid var(--line);
      border-radius:6px;
      padding:12px 14px;
    }}
    .seams-panel__head {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:6px 10px;
      margin-bottom:8px;
    }}
    .seams-panel__head h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:500;
      font-size:1.02rem;
      margin:0;
      color:var(--ink);
    }}
    .status-badge {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.66rem;
      font-weight:600;
      padding:2px 7px;
      border-radius:4px;
      background:var(--espresso);
      color:var(--crema);
      white-space:nowrap;
    }}
    .seams-grid {{
      display:grid;
      grid-template-columns:repeat(2,minmax(0,1fr));
      gap:8px;
    }}
    .seam-card {{
      background:var(--paper);
      border:1px solid var(--line);
      border-radius:5px;
      padding:8px 10px;
    }}
    .seam-card h4 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:500;
      font-size:0.87rem;
      line-height:1.2;
      margin:0 0 3px;
      color:var(--espresso);
    }}
    .seam-card p {{
      margin:0;
      font-size:0.77rem;
      line-height:1.34;
      color:var(--muted);
    }}

    /* Quiet Source Tracking Footer */
    .sheet-footer {{
      margin-top:14px;
      padding:10px 14px;
      background:var(--espresso);
      color:var(--crema);
      border-radius:6px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:6px 14px;
    }}
    .sheet-footer strong {{
      color:var(--paper);
      font-weight:600;
    }}

    /* Responsive Breakpoints */
    @media (max-width:960px) {{
      .steps-grid {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
      .walls-grid {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
      .kpi-grid {{ grid-template-columns:repeat(4,minmax(0,1fr)); }}
      .outlook-grid {{ grid-template-columns:1fr; }}
    }}
    @media (max-width:640px) {{
      .stage {{ padding:14px 10px 36px; gap:16px; }}
      .sheet {{ padding:16px 14px; }}
      .steps-grid {{ grid-template-columns:1fr; }}
      .walls-grid {{ grid-template-columns:1fr; }}
      .kpi-grid {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
      .seams-grid {{ grid-template-columns:1fr; }}
      table.dir-table thead {{ display:none; }}
      table.dir-table, table.dir-table tbody, table.dir-table tr, table.dir-table td {{
        display:block;
        width:100%;
      }}
      table.dir-table tr {{
        padding:8px 10px;
        border-top:1px solid var(--line);
      }}
      table.dir-table tbody td {{
        border-top:none;
        padding:2px 0;
        background:transparent !important;
      }}
      .col-num, .col-name, .col-url {{ width:auto; }}
    }}

    /* Clean 2-Page US Letter Print Layout */
    @page {{
      size:letter portrait;
      margin:0.32in;
    }}
    @media print {{
      html, body {{
        background:#ffffff !important;
        -webkit-print-color-adjust:exact;
        print-color-adjust:exact;
        font-size:12px;
      }}
      .topbar, .no-print {{
        display:none !important;
      }}
      .stage {{
        max-width:none;
        padding:0;
        margin:0;
        gap:0;
      }}
      .sheet {{
        border:1.25px solid var(--line);
        border-top:4px solid var(--rust);
        border-radius:6px;
        box-shadow:none;
        padding:15px 17px 14px;
        break-inside:avoid;
        page-break-inside:avoid;
      }}
      .sheet--p2 {{
        break-before:page;
        page-break-before:always;
      }}
      .sheet-head {{
        padding-bottom:10px;
        margin-bottom:11px;
      }}
      h1 {{ font-size:1.52rem; margin-bottom:5px; }}
      .lede {{ font-size:0.84rem; }}
      .block {{ margin-bottom:11px; }}
      .sec-bar {{ margin-bottom:7px; }}
      .sec-bar h2 {{ font-size:1.06rem; }}
      .steps-grid {{ grid-template-columns:repeat(5,minmax(0,1fr)) !important; gap:7px; }}
      .step-card {{ padding:8px 8px; }}
      .step-card h3 {{ font-size:0.82rem; }}
      .step-card p {{ font-size:0.72rem; line-height:1.32; }}
      .walls-grid {{ grid-template-columns:repeat(3,minmax(0,1fr)) !important; gap:8px; }}
      .wall-card {{ padding:8px 9px; }}
      .wall-card h3 {{ font-size:0.86rem; }}
      .wall-card__row {{ font-size:0.73rem; line-height:1.32; }}
      .kpi-band {{ padding:9px 11px; }}
      .kpi-grid {{ grid-template-columns:repeat(7,minmax(0,1fr)) !important; gap:6px; }}
      .kpi-box {{ padding:6px 6px; }}
      .kpi-box__val {{ font-size:0.9rem; }}
      .kpi-box__lbl {{ font-size:0.55rem; }}
      table.dir-table {{ font-size:0.65rem; line-height:1.15; }}
      table.dir-table thead th {{ padding:3.2px 7px; font-size:0.58rem; }}
      table.dir-table tbody td {{ padding:2.2px 7px; }}
      .col-name {{ width:132px; }}
      .col-url {{ font-size:0.6rem; width:245px; }}
      .outlook-grid {{ grid-template-columns:1.05fr 1.45fr !important; gap:9px; }}
      .skew-panel, .seams-panel {{ padding:9px 11px; }}
      .skew-panel h3, .seams-panel__head h3 {{ font-size:0.9rem; }}
      .skew-panel p {{ font-size:0.73rem; line-height:1.34; }}
      .seams-grid {{ grid-template-columns:repeat(2,minmax(0,1fr)) !important; gap:6px; }}
      .seam-card {{ padding:6px 8px; }}
      .seam-card h4 {{ font-size:0.77rem; }}
      .seam-card p {{ font-size:0.69rem; line-height:1.28; }}
      .sheet-footer {{ margin-top:10px; padding:7px 10px; font-size:0.62rem; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · Executive Brief</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html">14-Site Explorer</a>
      <a href="paths.html">Tracks</a>
      <a href="wall-map.html">Wall Map</a>
      <a href="patents-explorer.html">Patents</a>
      <a href="conference-kit.html">Print Kit</a>
      <a href="handout.html" class="active">Handout</a>
      <a href="glossary.html">Glossary</a>
      <a href="review-gate.html">Review Gate</a>
      <a href="status.html">Status</a>
    </nav>
  </header>

  <main class="stage">
    <!-- PAGE 1 -->
    <section class="sheet sheet--p1" aria-labelledby="brief-title">
      <div class="sheet-head">
        <div class="sheet-head__main">
          <p class="eyebrow">Sense-to-Silicon Research Atlas · Page 1 of 2 · Conference &amp; Boardroom Brief</p>
          <h1 id="brief-title">Where Modern AI Works — and Where It Breaks: 14-Site Executive Brief</h1>
          <p class="lede">Writing drafts is getting cheap fast. Lasting value now comes from putting an independent physical or logical checker between fast AI proposals and real hardware, labs, and people.</p>
        </div>
        <div class="sheet-actions no-print">
          <a class="btn btn--rust" href="downloads/constellation-executive-handout.pdf" download>Download Print PDF</a>
          <button type="button" class="btn btn--espresso" onclick="window.print()">Print 2 Pages</button>
        </div>
      </div>

      <div class="block">
        <div class="sec-bar">
          <h2>The 5-Step Zero-Background Reset</h2>
          <span class="sec-bar__tag">Plain-English Orientation</span>
        </div>
        <div class="steps-grid">
{steps_html}
        </div>
      </div>

      <div class="block">
        <div class="sec-bar">
          <h2>The 6 Universal Root Walls</h2>
          <span class="sec-bar__tag">Every Mapped Failure Across 14 Sites</span>
        </div>
        <div class="walls-grid">
{walls_html}
        </div>
      </div>

      <div class="block">
        <div class="kpi-band">
          <p class="kpi-band__title">By the Numbers · Verified 14-Site Constellation Totals</p>
          <div class="kpi-grid">
{stats_html}
          </div>
        </div>
      </div>
    </section>

    <!-- PAGE 2 -->
    <section class="sheet sheet--p2" aria-labelledby="dir-title">
      <div class="sheet-head">
        <div class="sheet-head__main">
          <p class="eyebrow">Sense-to-Silicon Research Atlas · Page 2 of 2 · Live Directory &amp; 2027–2031 Outlook</p>
          <h2 id="dir-title" style="font-family:'Fraunces',Georgia,serif;font-weight:400;font-size:1.38rem;line-height:1.18;margin:0 0 4px;color:var(--ink);">All 14 Live Sites Directory</h2>
          <p class="lede">Every guide below is open on the web with plain-English chapters, interactive labs, self-checks, and print-ready whitepaper and keynote editions.</p>
        </div>
      </div>

      <div class="block">
        <div class="table-wrap">
          <table class="dir-table">
            <thead>
              <tr>
                <th>#</th>
                <th>Live Site</th>
                <th>One-Line Plain-English Focus</th>
                <th>Exact Live URL</th>
              </tr>
            </thead>
            <tbody>
{sites_rows_html}
            </tbody>
          </table>
        </div>
      </div>

      <div class="block">
        <div class="sec-bar">
          <h2>Commercial &amp; Patent White Space (2027–2031 Outlook)</h2>
          <span class="sec-bar__tag">Outlook Separated From Published Findings</span>
        </div>
        <div class="outlook-grid">
          <div class="skew-panel">
            <div>
              <h3>79.6% vs. 3.0% Checking-Gate Funding Skew</h3>
              <p>Across 40 tracked scientific AI startups ($23.14B combined latest rounds), engineering physics ($12.78B) and protein models ($5.64B) absorb <strong>79.6%</strong> of capital. Meanwhile, robotic wet labs ($0.45B) and virtual cells ($0.25B) receive just <strong>3.0%</strong> combined — even though those physical checking gates decide whether model outputs work in real factories and clinics.</p>
            </div>
            <div class="bar-group" aria-label="Funding share comparison">
              <div>
                <div class="bar-row__meta"><span>Engineering + Protein Models ($18.42B)</span><span class="s2s-num">79.6%</span></div>
                <div class="bar-track"><div class="bar-fill--crowd"></div></div>
              </div>
              <div>
                <div class="bar-row__meta"><span>Robotic Wet Labs + Virtual Cells ($0.70B)</span><span class="s2s-num">3.0%</span></div>
                <div class="bar-track"><div class="bar-fill--gate"></div></div>
              </div>
            </div>
          </div>

          <div class="seams-panel">
            <div class="seams-panel__head">
              <h3>4 Open Technical Patent Seams (24 Drafts)</h3>
              <span class="status-badge">Waiting on Patent Counsel</span>
            </div>
            <div class="seams-grid">
{seams_html}
            </div>
          </div>
        </div>
      </div>

      <footer class="sheet-footer">
        <span><strong>Quiet Source Tracking</strong> · Sense-to-Silicon Research Atlas · All 24 patent drafts are Waiting on Patent Counsel</span>
        <span>review_status: "draft_awaiting_meaning_review" · claims_allowed: false</span>
      </footer>
    </section>
  </main>

  <script src="s2s/kit/s2s-jump.js" defer></script>
</body>
</html>
"""


def export_pdf() -> int:
    from playwright.sync_api import sync_playwright

    PDF_OUT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.goto(HTML_OUT.resolve().as_uri(), wait_until="load")
        page.emulate_media(media="print")
        page.pdf(
            path=str(PDF_OUT),
            format="Letter",
            print_background=True,
            prefer_css_page_size=True,
        )
        browser.close()
    size = PDF_OUT.stat().st_size
    print(f"Exported PDF: {PDF_OUT} ({size} bytes)")
    return size


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Sense-to-Silicon 2-Page Executive Handout.")
    parser.add_argument("--no-pdf", action="store_true", help="Skip Playwright PDF export.")
    args = parser.parse_args()

    HTML_OUT.write_text(build_html(), encoding="utf-8")
    print(f"Wrote HTML: {HTML_OUT} ({HTML_OUT.stat().st_size} bytes)")
    if not args.no_pdf:
        export_pdf()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
