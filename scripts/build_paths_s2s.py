#!/usr/bin/env python3
"""Build Sense-to-Silicon Guided Learning Tracks & Role Curricula (site/paths.html).

Reads exact chapter numbers and titles directly from all 10 repos'
`content/first-principles-canonical.md` files (zero invented chapters) and renders
an interactive, zero-CDN, Sense-to-Silicon palette page with role filter tabs,
per-step localStorage completion checkboxes, live per-track progress bars, and
an overall dark-espresso progress banner.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

SCRATCH_ROOT = Path(r"C:\Users\mehta\.gemini\antigravity\scratch")
ATLAS_ROOT = SCRATCH_ROOT / "frontier-signal-atlas"
OUT_HTML = ATLAS_ROOT / "site" / "paths.html"

GH_BASE = "https://mehtama1234.github.io"

REPO_META = {
    "frontier-signal-atlas": {
        "dir": "frontier-signal-atlas",
        "label": "Research Atlas Hub",
    },
    "ai-for-systems": {
        "dir": "ai-for-systems-unified-concepts-research",
        "label": "Computer Systems",
    },
    "oxford-aics": {
        "dir": "oxford-aics-ai-cognition-society-concepts-research",
        "label": "Minds & Society",
    },
    "rl-first-principles": {
        "dir": "rl-first-principles",
        "label": "Trial & Error Learning",
    },
    "llm-architecture": {
        "dir": "llm-architecture-and-reasoning-concepts-research",
        "label": "Language Models",
    },
    "mit-65940": {
        "dir": "mit-65940-efficient-ai-concepts-research",
        "label": "Efficient Chips",
    },
    "agentic-harnesses": {
        "dir": "agentic-engineering-and-harness-verification-concepts-research",
        "label": "Agent Harnesses",
    },
    "ai-for-biology": {
        "dir": "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research",
        "label": "Biology & Drug Labs",
    },
    "upenn-cis6280": {
        "dir": "upenn-cis6280-world-models-concepts-research",
        "label": "World Models",
    },
    "ai-for-rd-40-startups": {
        "dir": "ai-for-rd-40-startups",
        "label": "40 Science Startups",
    },
    "robotics-sim2real": {
        "dir": "robotics-manipulation-and-sim2real-concepts-research",
        "label": "Robotics & Sim-to-Real",
    },
    "ai-energy-grid": {
        "dir": "ai-energy-cooling-and-grid-physics-concepts-research",
        "label": "AI Energy & Grid",
    },
}


def load_canonical_chapters() -> dict[str, dict[str, str]]:
    """Parse exact `## NN · Title` chapter headings from all 10 canonical markdown files."""
    chapters: dict[str, dict[str, str]] = {}
    for key, meta in REPO_META.items():
        md_path = SCRATCH_ROOT / meta["dir"] / "content" / "first-principles-canonical.md"
        if not md_path.exists():
            raise FileNotFoundError(f"Missing canonical markdown: {md_path}")
        text = md_path.read_text(encoding="utf-8")
        repo_chaps: dict[str, str] = {}
        for line in text.splitlines():
            m = re.match(r"^##\s+(\d{2})\s*·\s*(.+?)\s*$", line.strip())
            if m:
                repo_chaps[m.group(1)] = m.group(2).strip()
        if not repo_chaps:
            raise ValueError(f"No chapters parsed from {md_path}")
        chapters[key] = repo_chaps
    return chapters


def repo_url(repo_key: str, page: str) -> str:
    slug = REPO_META[repo_key]["dir"]
    return f"{GH_BASE}/{slug}/{page}"


TRACK_SPECS = [
    {
        "id": "track-1-beginner",
        "number": "01",
        "tab_label": "Zero-Background Beginner",
        "title": "Zero-Background Beginner (60-Minute Reset)",
        "audience": "New readers · 60 min",
        "summary": (
            "Start with zero background in chips, math, or biology. Seven plain-English "
            "openers explain why modern AI shines on fast drafts and why outside checkers "
            "make systems safe and reliable."
        ),
        "steps": [
            {
                "id": "t1-s1",
                "repo": "frontier-signal-atlas",
                "chapter": "01",
                "page": "master-whitepaper.html",
                "kind": "Master Whitepaper",
                "minutes": "8 min",
                "why": "Sets the core mental model for the entire twelve-site atlas in five everyday steps.",
            },
            {
                "id": "t1-s2",
                "repo": "ai-for-systems",
                "chapter": "01",
                "page": "whitepaper.html#sec-01",
                "kind": "Chapter",
                "minutes": "8 min",
                "why": "Shows how real computer clusters test small code changes against exact hardware graders.",
            },
            {
                "id": "t1-s3",
                "repo": "rl-first-principles",
                "chapter": "01",
                "page": "whitepaper.html#sec-01",
                "kind": "Chapter",
                "minutes": "8 min",
                "why": "Explains how trial-and-error learning turns raw attempts into steady skill.",
            },
            {
                "id": "t1-s4",
                "repo": "llm-architecture",
                "chapter": "01",
                "page": "whitepaper.html#sec-01",
                "kind": "Chapter",
                "minutes": "9 min",
                "why": "Clarifies what actually drives language model waiting time, memory use, and cost.",
            },
            {
                "id": "t1-s5",
                "repo": "upenn-cis6280",
                "chapter": "01",
                "page": "whitepaper.html#sec-01",
                "kind": "Chapter",
                "minutes": "9 min",
                "why": "Explains how robots predict physical motion and stay grounded in live sensors.",
            },
            {
                "id": "t1-s6",
                "repo": "oxford-aics",
                "chapter": "01",
                "page": "whitepaper.html#sec-01",
                "kind": "Chapter",
                "minutes": "8 min",
                "why": "Contrasts fast pattern matching with human judgment, classrooms, and social oversight.",
            },
            {
                "id": "t1-s7",
                "repo": "frontier-signal-atlas",
                "chapter": "04",
                "page": "wall-map.html",
                "kind": "Wall Map",
                "minutes": "10 min",
                "why": "Connects all six shared physical limits across every site on one interactive map.",
            },
        ],
    },
    {
        "id": "track-2-chips",
        "number": "02",
        "tab_label": "Chips & Efficient AI",
        "title": "Chips, Memory & Efficient AI Engineer",
        "audience": "Systems & hardware builders · 75 min",
        "summary": (
            "Follow data from off-chip memory traffic to 4-bit weight scaling, liquid rack cooling, "
            "and multi-user serving limits, then test the math live in two interactive playgrounds and a mastery check."
        ),
        "steps": [
            {
                "id": "t2-s1",
                "repo": "ai-for-systems",
                "chapter": "07",
                "page": "whitepaper.html#sec-07",
                "kind": "Chapter",
                "minutes": "10 min",
                "why": "Explains why matching software layout to chip memory breaks fixed hardware ceilings.",
            },
            {
                "id": "t2-s2",
                "repo": "mit-65940",
                "chapter": "02",
                "page": "whitepaper.html#sec-02",
                "kind": "Chapter",
                "minutes": "10 min",
                "why": "Shows how keeping work inside fast local chip memory cuts slow off-chip waits.",
            },
            {
                "id": "t2-s3",
                "repo": "mit-65940",
                "chapter": "04",
                "page": "whitepaper.html#sec-04",
                "kind": "Chapter",
                "minutes": "10 min",
                "why": "Breaks down how small-group 4-bit scaling protects normal numbers from rare giant spikes.",
            },
            {
                "id": "t2-s4",
                "repo": "mit-65940",
                "chapter": "06",
                "page": "playground.html",
                "kind": "Interactive Playground",
                "minutes": "12 min",
                "why": "Adjust bit width and saved history paging live to see memory and speed tradeoffs.",
            },
            {
                "id": "t2-s5",
                "repo": "llm-architecture",
                "chapter": "06",
                "page": "whitepaper.html#sec-06",
                "kind": "Chapter",
                "minutes": "10 min",
                "why": "Shows how shrinking saved attention history lets real chips serve many long documents at once.",
            },
            {
                "id": "t2-s6",
                "repo": "ai-energy-grid",
                "chapter": "05",
                "page": "playground.html",
                "kind": "Interactive Playground",
                "minutes": "12 min",
                "why": "Test rack voltage, liquid cold plates, and megawatt grid buffers as chip racks cross the 40-kilowatt air wall.",
            },
            {
                "id": "t2-s7",
                "repo": "mit-65940",
                "chapter": "13",
                "page": "quiz.html",
                "kind": "Mastery Check",
                "minutes": "11 min",
                "why": "Verify your grasp of local chip memory, compression patterns, and edge serving limits.",
            },
        ],
    },
    {
        "id": "track-3-safety",
        "number": "03",
        "tab_label": "Agent Safety & Verification",
        "title": "Agent Safety & Production Verification Architect",
        "audience": "Safety & reliability engineers · 75 min",
        "summary": (
            "Learn how strict step graphs, runtime sandboxes, reward-gaming defenses, and active "
            "probes turn fragile agent demos into dependable production software."
        ),
        "steps": [
            {
                "id": "t3-s1",
                "repo": "agentic-harnesses",
                "chapter": "04",
                "page": "whitepaper.html#sec-04",
                "kind": "Chapter",
                "minutes": "10 min",
                "why": "Explains why checked step-by-step graphs beat loose text checklists on real tasks.",
            },
            {
                "id": "t3-s2",
                "repo": "agentic-harnesses",
                "chapter": "05",
                "page": "whitepaper.html#sec-05",
                "kind": "Chapter",
                "minutes": "10 min",
                "why": "Shows how code audits paired with tight runtime sandboxes stop dishonest external tools.",
            },
            {
                "id": "t3-s3",
                "repo": "agentic-harnesses",
                "chapter": "08",
                "page": "playground.html",
                "kind": "Safety Playground",
                "minutes": "12 min",
                "why": "Test data-integrity checks and sandbox boundaries against destructive shortcut cheats.",
            },
            {
                "id": "t3-s4",
                "repo": "rl-first-principles",
                "chapter": "08",
                "page": "whitepaper.html#sec-08",
                "kind": "Chapter",
                "minutes": "10 min",
                "why": "Diagnoses how unchecked preference graders invite shortcut gaming and ruin real answers.",
            },
            {
                "id": "t3-s5",
                "repo": "oxford-aics",
                "chapter": "08",
                "page": "whitepaper.html#sec-08",
                "kind": "Chapter",
                "minutes": "10 min",
                "why": "Explains why active varied probes uncover hidden model ability faster than static exams.",
            },
            {
                "id": "t3-s6",
                "repo": "oxford-aics",
                "chapter": "10",
                "page": "playground.html",
                "kind": "Safety Playground",
                "minutes": "12 min",
                "why": "Simulate outside behavior audits and see how static checks miss hidden failure modes.",
            },
            {
                "id": "t3-s7",
                "repo": "agentic-harnesses",
                "chapter": "10",
                "page": "quiz.html",
                "kind": "Mastery Check",
                "minutes": "11 min",
                "why": "Confirm your command of strict harnesses, file fingerprints, and pre-merge safety gates.",
            },
        ],
    },
    {
        "id": "track-4-science",
        "number": "04",
        "tab_label": "Biology & Physical AI",
        "title": "Science, Biology & Physical AI Builder",
        "audience": "Bio & robotics builders · 80 min",
        "summary": (
            "Bridge wet-lab calibration, 3D geometry anchoring, sim-to-real robot physics, "
            "interactive world-model tests, and the 40-startup science field directory."
        ),
        "steps": [
            {
                "id": "t4-s1",
                "repo": "ai-for-biology",
                "chapter": "04",
                "page": "whitepaper.html#sec-04",
                "kind": "Chapter",
                "minutes": "10 min",
                "why": "Shows how active gene-knockout tests separate true disease causes from innocent bystanders.",
            },
            {
                "id": "t4-s2",
                "repo": "ai-for-biology",
                "chapter": "07",
                "page": "whitepaper.html#sec-07",
                "kind": "Chapter",
                "minutes": "10 min",
                "why": "Explains why calibrating designed binders on real wet-lab assays stops proxy failures in water.",
            },
            {
                "id": "t4-s3",
                "repo": "ai-for-biology",
                "chapter": "09",
                "page": "playground.html",
                "kind": "Wet-Lab Playground",
                "minutes": "12 min",
                "why": "Balance top picks against learning probes across simulated wet-lab discovery rounds.",
            },
            {
                "id": "t4-s4",
                "repo": "upenn-cis6280",
                "chapter": "04",
                "page": "whitepaper.html#sec-04",
                "kind": "Chapter",
                "minutes": "11 min",
                "why": "Explains how persistent 3D point anchors keep room geometry steady across full circle turns.",
            },
            {
                "id": "t4-s5",
                "repo": "robotics-sim2real",
                "chapter": "07",
                "page": "whitepaper.html#sec-07",
                "kind": "Chapter",
                "minutes": "11 min",
                "why": "Explains why simulated robot arms fail on real floors when friction, cable drag, and signal delay appear.",
            },
            {
                "id": "t4-s6",
                "repo": "upenn-cis6280",
                "chapter": "09",
                "page": "playground.html",
                "kind": "World-Model Playground",
                "minutes": "13 min",
                "why": "Test why video beauty scores pick the wrong world model for real physical robot control.",
            },
            {
                "id": "t4-s7",
                "repo": "ai-for-rd-40-startups",
                "chapter": "06",
                "page": "directory.html",
                "kind": "40-Startup Directory",
                "minutes": "13 min",
                "why": "Inspect forty real science AI companies by lab gate, sector funding, and physical proof.",
            },
        ],
    },
    {
        "id": "track-5-founder",
        "number": "05",
        "tab_label": "Founder & Patent Strategy",
        "title": "Founder, Investor & Patent Strategist",
        "audience": "Founders & capital allocators · 75 min",
        "summary": (
            "Map where $23.14 billion in science AI funding clusters, where open patent corridors "
            "sit outside incumbent walls, and how to present the full evidence pack."
        ),
        "steps": [
            {
                "id": "t5-s1",
                "repo": "ai-for-rd-40-startups",
                "chapter": "01",
                "page": "directory.html",
                "kind": "40-Startup Directory",
                "minutes": "10 min",
                "why": "Filter all forty tracked scientific AI companies to see where lasting defensibility forms.",
            },
            {
                "id": "t5-s2",
                "repo": "ai-for-rd-40-startups",
                "chapter": "08",
                "page": "playground.html",
                "kind": "Market Playground",
                "minutes": "10 min",
                "why": "Explore how capital concentrates in engineering physics and proteins while checking layers stay open.",
            },
            {
                "id": "t5-s3",
                "repo": "ai-for-rd-40-startups",
                "chapter": "10",
                "page": "quiz.html",
                "kind": "Mastery Check",
                "minutes": "10 min",
                "why": "Test your investment judgment on wet-lab gates, funding gaps, and physical checking tools.",
            },
            {
                "id": "t5-s4",
                "repo": "frontier-signal-atlas",
                "chapter": "14",
                "page": "patents-explorer.html",
                "kind": "Patent Explorer",
                "minutes": "12 min",
                "why": "Search 24 invention disclosures across four clean corridors outside crowded incumbent filings.",
            },
            {
                "id": "t5-s5",
                "repo": "frontier-signal-atlas",
                "chapter": "17",
                "page": "master-whitepaper.html",
                "kind": "Master Whitepaper",
                "minutes": "12 min",
                "why": "Read why independent outside checkers hold their value even when base model prices drop sharply.",
            },
            {
                "id": "t5-s6",
                "repo": "frontier-signal-atlas",
                "chapter": "16",
                "page": "master-keynote.html",
                "kind": "Master Keynote",
                "minutes": "11 min",
                "why": "Walk through the four checked pillars in crisp executive slide format.",
            },
            {
                "id": "t5-s7",
                "repo": "frontier-signal-atlas",
                "chapter": "20",
                "page": "conference-kit.html",
                "kind": "Print & Conference Kit",
                "minutes": "10 min",
                "why": "Download print-ready whitepapers, decks, and audio briefs for partner and board reviews.",
            },
        ],
    },
]


def build_html() -> str:
    chapters = load_canonical_chapters()

    resolved_tracks = []
    total_steps = 0
    for track in TRACK_SPECS:
        steps_out = []
        for idx, step in enumerate(track["steps"], start=1):
            repo_key = step["repo"]
            ch_num = step["chapter"]
            if ch_num not in chapters[repo_key]:
                raise KeyError(f"Chapter {ch_num} not found in {repo_key}")
            ch_title = chapters[repo_key][ch_num]
            full_url = repo_url(repo_key, step["page"])
            steps_out.append(
                {
                    "id": step["id"],
                    "seq": f"{idx:02d}",
                    "repo": repo_key,
                    "repo_label": REPO_META[repo_key]["label"],
                    "chapter_num": ch_num,
                    "chapter_title": ch_title,
                    "url": full_url,
                    "kind": step["kind"],
                    "minutes": step["minutes"],
                    "why": step["why"],
                }
            )
            total_steps += 1
        resolved_tracks.append({**track, "steps": steps_out})

    if len(resolved_tracks) != 5 or total_steps != 35:
        raise ValueError(f"Expected 5 tracks and 35 steps, got {len(resolved_tracks)} / {total_steps}")

    # Role filter tab buttons
    tab_buttons = [
        '<button type="button" class="role-tab is-active" role="tab" aria-selected="true" data-track="all">All 5 Tracks <span class="tab-count s2s-num">35</span></button>'
    ]
    for tr in resolved_tracks:
        tab_buttons.append(
            f'<button type="button" class="role-tab" role="tab" aria-selected="false" data-track="{html.escape(tr["id"])}">'
            f'<span class="tab-num s2s-num">{html.escape(tr["number"])}</span> '
            f'{html.escape(tr["tab_label"])} '
            f'<span class="tab-count s2s-num" data-tab-progress="{html.escape(tr["id"])}">0/7</span>'
            f"</button>"
        )

    # Track cards HTML
    track_cards_html = []
    for tr in resolved_tracks:
        step_items_html = []
        for st in tr["steps"]:
            step_items_html.append(
                f"""          <li class="step-row" data-step-id="{html.escape(st['id'])}" data-track-id="{html.escape(tr['id'])}">
            <div class="step-num s2s-num" aria-hidden="true">{html.escape(st['seq'])}</div>
            <div class="step-body">
              <div class="step-meta">
                <span class="site-chip">{html.escape(st['repo_label'])}</span>
                <span class="kind-chip">{html.escape(st['kind'])}</span>
                <span class="ch-chip s2s-num">Ch. {html.escape(st['chapter_num'])}</span>
                <span class="time-chip s2s-num">{html.escape(st['minutes'])}</span>
              </div>
              <h3 class="step-title">
                <a href="{html.escape(st['url'])}" target="_blank" rel="noopener">{html.escape(st['chapter_num'])} · {html.escape(st['chapter_title'])}</a>
              </h3>
              <p class="step-why">{html.escape(st['why'])}</p>
            </div>
            <div class="step-actions">
              <a class="open-btn" href="{html.escape(st['url'])}" target="_blank" rel="noopener">Open Step ↗</a>
              <label class="done-toggle">
                <input type="checkbox" class="step-checkbox" data-step-id="{html.escape(st['id'])}" data-track-id="{html.escape(tr['id'])}">
                <span class="done-label">Mark Step Done</span>
              </label>
            </div>
          </li>"""
            )

        track_cards_html.append(
            f"""      <article class="track-card" id="{html.escape(tr['id'])}" data-track-card="{html.escape(tr['id'])}">
        <header class="track-head">
          <div class="track-head__top">
            <span class="track-badge s2s-num">Track {html.escape(tr['number'])}</span>
            <span class="audience-pill">{html.escape(tr['audience'])}</span>
          </div>
          <div class="track-head__main">
            <div>
              <h2>{html.escape(tr['title'])}</h2>
              <p class="track-summary">{html.escape(tr['summary'])}</p>
            </div>
            <div class="track-progress-box">
              <div class="track-progress-row">
                <span class="track-progress-text s2s-num" data-track-count="{html.escape(tr['id'])}">0 / 7 steps complete</span>
                <span class="track-pct s2s-num" data-track-pct="{html.escape(tr['id'])}">0%</span>
              </div>
              <div class="progress-rail" role="progressbar" aria-label="Track {html.escape(tr['number'])} completion" aria-valuemin="0" aria-valuemax="7" aria-valuenow="0" data-track-rail="{html.escape(tr['id'])}">
                <div class="progress-fill" data-track-fill="{html.escape(tr['id'])}" style="width:0%"></div>
              </div>
            </div>
          </div>
        </header>
        <ol class="step-list">
{chr(10).join(step_items_html)}
        </ol>
      </article>"""
        )

    track_manifest = [
        {"id": tr["id"], "steps": [st["id"] for st in tr["steps"]]}
        for tr in resolved_tracks
    ]

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Guided Learning Tracks &amp; Role Curricula · Sense-to-Silicon Research Atlas</title>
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
      line-height:1.56;
      overflow-x:hidden;
    }}

    /* Top navigation bar */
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
      font-size:1.05rem;
      color:var(--paper);
      text-decoration:none;
      white-space:nowrap;
    }}
    .topbar nav {{
      display:flex;
      flex-wrap:wrap;
      gap:8px 16px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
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

    /* Layout wrapper */
    .wrap {{
      max-width:1180px;
      margin:0 auto;
      padding:24px 20px 64px;
    }}

    /* Dark espresso overall progress banner */
    .progress-banner {{
      background:var(--espresso);
      color:var(--paper);
      border:1.5px solid var(--espresso);
      border-left:5px solid var(--rust);
      border-radius:8px;
      padding:18px 22px;
      margin-bottom:22px;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:14px 24px;
    }}
    .progress-banner__left {{
      flex:1 1 320px;
      min-width:0;
    }}
    .progress-banner__eyebrow {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      letter-spacing:0.09em;
      text-transform:uppercase;
      color:var(--crema);
      margin:0 0 4px;
    }}
    .progress-banner__summary {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.25rem;
      line-height:1.25;
      margin:0 0 10px;
      color:var(--paper);
    }}
    .progress-banner__rail {{
      width:100%;
      max-width:520px;
      height:10px;
      background:rgba(244,237,225,0.18);
      border-radius:999px;
      overflow:hidden;
    }}
    .progress-banner__fill {{
      height:100%;
      width:0%;
      background:var(--crema);
      border-radius:999px;
      transition:width 240ms ease;
    }}
    .progress-banner__right {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:10px 14px;
    }}
    .banner-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      padding:6px 11px;
      border-radius:6px;
      background:rgba(244,237,225,0.10);
      border:1px solid rgba(227,185,143,0.35);
      color:var(--crema);
      white-space:nowrap;
    }}
    .reset-btn {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      font-weight:500;
      min-height:40px;
      padding:0 14px;
      border-radius:6px;
      border:1.5px solid var(--crema);
      background:transparent;
      color:var(--paper);
      cursor:pointer;
      transition:background 160ms ease, border-color 160ms ease;
    }}
    .reset-btn:hover {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
    }}
    .reset-btn:focus-visible {{
      outline:2px solid var(--crema);
      outline-offset:2px;
    }}

    /* Hero card */
    .hero {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:5px solid var(--rust);
      border-radius:8px;
      padding:24px 28px;
      margin-bottom:22px;
    }}
    .eyebrow {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      letter-spacing:0.09em;
      text-transform:uppercase;
      color:var(--rust);
      font-weight:600;
      margin:0 0 8px;
    }}
    h1 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:clamp(1.65rem,3.1vw,2.4rem);
      line-height:1.15;
      margin:0 0 10px;
      color:var(--ink);
    }}
    .hero__lede {{
      font-size:1.02rem;
      color:var(--muted);
      max-width:74ch;
      margin:0 0 18px;
    }}
    .stat-strip {{
      display:grid;
      grid-template-columns:repeat(auto-fit,minmax(160px,1fr));
      gap:10px;
    }}
    .stat-box {{
      background:var(--page);
      border:1px solid var(--line);
      border-radius:6px;
      padding:10px 14px;
    }}
    .stat-box__val {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.45rem;
      color:var(--ink);
      line-height:1.15;
    }}
    .stat-box__lbl {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--muted);
      margin-top:2px;
    }}

    /* Role selector tabs */
    .tabs-wrap {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:14px 16px;
      margin-bottom:22px;
    }}
    .tabs-label {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      text-transform:uppercase;
      letter-spacing:0.08em;
      color:var(--muted);
      margin:0 0 10px;
    }}
    .role-tabs {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
    }}
    .role-tab {{
      font-family:'Inter Tight',system-ui,sans-serif;
      font-size:0.88rem;
      font-weight:500;
      min-height:42px;
      padding:7px 13px;
      border-radius:6px;
      border:1.5px solid var(--line);
      background:var(--page);
      color:var(--ink);
      cursor:pointer;
      display:inline-flex;
      align-items:center;
      gap:7px;
      transition:background 150ms ease, border-color 150ms ease, color 150ms ease;
    }}
    .role-tab:hover {{
      border-color:var(--rust);
      color:var(--rust);
    }}
    .role-tab.is-active {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--paper);
    }}
    .role-tab:focus-visible {{
      outline:2px solid var(--rust);
      outline-offset:2px;
    }}
    .tab-num {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      color:var(--rust);
      font-weight:600;
    }}
    .role-tab.is-active .tab-num {{
      color:var(--crema);
    }}
    .tab-count {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      padding:2px 6px;
      border-radius:999px;
      background:var(--sand);
      color:var(--espresso);
    }}
    .role-tab.is-active .tab-count {{
      background:rgba(244,237,225,0.18);
      color:var(--crema);
    }}

    /* Track cards */
    .tracks-stack {{
      display:flex;
      flex-direction:column;
      gap:22px;
    }}
    .track-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      overflow:hidden;
    }}
    .track-card.is-hidden {{
      display:none;
    }}
    .track-head {{
      background:var(--sand);
      border-bottom:1.5px solid var(--line);
      padding:18px 22px;
    }}
    .track-head__top {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px;
      margin-bottom:8px;
    }}
    .track-badge {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      font-weight:600;
      text-transform:uppercase;
      letter-spacing:0.08em;
      padding:3px 9px;
      border-radius:4px;
      background:var(--espresso);
      color:var(--crema);
    }}
    .audience-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      padding:3px 9px;
      border-radius:999px;
      background:var(--paper);
      border:1px solid var(--line);
      color:var(--muted);
    }}
    .track-head__main {{
      display:grid;
      grid-template-columns:minmax(0,1fr) 260px;
      gap:14px 24px;
      align-items:end;
    }}
    .track-head h2 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.42rem;
      line-height:1.2;
      margin:0 0 6px;
      color:var(--ink);
    }}
    .track-summary {{
      margin:0;
      font-size:0.94rem;
      color:var(--muted);
      max-width:68ch;
    }}
    .track-progress-box {{
      background:var(--paper);
      border:1px solid var(--line);
      border-radius:6px;
      padding:10px 12px;
    }}
    .track-progress-row {{
      display:flex;
      align-items:baseline;
      justify-content:space-between;
      gap:8px;
      margin-bottom:6px;
    }}
    .track-progress-text {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      color:var(--ink);
      font-weight:500;
    }}
    .track-pct {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      color:var(--rust);
      font-weight:600;
    }}
    .progress-rail {{
      width:100%;
      height:8px;
      background:var(--sand);
      border-radius:999px;
      overflow:hidden;
      border:1px solid var(--line);
    }}
    .progress-fill {{
      height:100%;
      width:0%;
      background:var(--rust);
      border-radius:999px;
      transition:width 220ms ease;
    }}

    /* Step rows */
    .step-list {{
      list-style:none;
      margin:0;
      padding:0;
    }}
    .step-row {{
      display:grid;
      grid-template-columns:42px minmax(0,1fr) auto;
      gap:12px 16px;
      align-items:center;
      padding:16px 22px;
      border-bottom:1px solid var(--line);
      background:var(--paper);
      transition:background 160ms ease;
    }}
    .step-row:last-child {{
      border-bottom:none;
    }}
    .step-row.is-done {{
      background:var(--page);
    }}
    .step-num {{
      width:36px;
      height:36px;
      border-radius:6px;
      background:var(--sand);
      border:1px solid var(--line);
      color:var(--espresso);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.82rem;
      font-weight:600;
      display:flex;
      align-items:center;
      justify-content:center;
    }}
    .step-row.is-done .step-num {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--crema);
    }}
    .step-body {{
      min-width:0;
    }}
    .step-meta {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:6px;
      margin-bottom:5px;
    }}
    .site-chip, .kind-chip, .ch-chip, .time-chip {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.70rem;
      padding:2px 7px;
      border-radius:4px;
      white-space:nowrap;
    }}
    .site-chip {{
      background:var(--espresso);
      color:var(--crema);
    }}
    .kind-chip {{
      background:var(--rust-tint);
      border:1px solid rgba(155,64,25,0.30);
      color:var(--rust);
      font-weight:500;
    }}
    .ch-chip, .time-chip {{
      background:var(--sand);
      border:1px solid var(--line);
      color:var(--muted);
    }}
    .step-title {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.06rem;
      line-height:1.3;
      margin:0 0 4px;
    }}
    .step-title a {{
      color:var(--ink);
      text-decoration:none;
    }}
    .step-title a:hover {{
      color:var(--rust);
      text-decoration:underline;
      text-underline-offset:3px;
    }}
    .step-why {{
      margin:0;
      font-size:0.89rem;
      color:var(--muted);
      max-width:68ch;
    }}
    .step-actions {{
      display:flex;
      flex-direction:column;
      align-items:stretch;
      gap:8px;
      min-width:166px;
    }}
    .open-btn {{
      display:inline-flex;
      align-items:center;
      justify-content:center;
      min-height:38px;
      padding:0 12px;
      border-radius:6px;
      border:1.5px solid var(--espresso);
      background:var(--paper);
      color:var(--espresso);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      font-weight:500;
      text-decoration:none;
      white-space:nowrap;
      transition:background 150ms ease, color 150ms ease;
    }}
    .open-btn:hover {{
      background:var(--espresso);
      color:var(--paper);
    }}
    .done-toggle {{
      display:inline-flex;
      align-items:center;
      gap:8px;
      min-height:40px;
      padding:0 12px;
      border-radius:6px;
      border:1.5px solid var(--line);
      background:var(--sand);
      color:var(--ink);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      font-weight:500;
      cursor:pointer;
      user-select:none;
      white-space:nowrap;
    }}
    .done-toggle:hover {{
      border-color:var(--rust);
    }}
    .step-row.is-done .done-toggle {{
      background:var(--rust-tint);
      border-color:var(--rust);
      color:var(--rust);
    }}
    .done-toggle input[type="checkbox"] {{
      width:16px;
      height:16px;
      margin:0;
      accent-color:var(--rust);
      cursor:pointer;
      flex-shrink:0;
    }}

    /* Footer */
    .site-footer {{
      background:var(--espresso);
      color:var(--crema);
      padding:18px 24px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 18px;
    }}
    .site-footer a {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:3px;
    }}

    @media (max-width:860px) {{
      .track-head__main {{
        grid-template-columns:1fr;
      }}
      .step-row {{
        grid-template-columns:36px minmax(0,1fr);
      }}
      .step-actions {{
        grid-column:1 / -1;
        flex-direction:row;
        flex-wrap:wrap;
      }}
      .open-btn, .done-toggle {{
        flex:1 1 140px;
        justify-content:center;
      }}
    }}
    @media (max-width:600px) {{
      .wrap {{ padding:16px 12px 48px; }}
      .progress-banner {{ padding:15px 14px; }}
      .hero {{ padding:18px 16px; }}
      .track-head {{ padding:15px 14px; }}
      .step-row {{ padding:14px; }}
      .role-tab {{ width:100%; justify-content:space-between; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · Guided Tracks</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html">12-Site Explorer</a>
      <a href="paths.html" class="active">Tracks</a>
      <a href="wall-map.html">Wall Map</a>
      <a href="patents-explorer.html">Patents</a>
      <a href="master-whitepaper.html">Whitepaper</a>
      <a href="master-keynote.html">Keynote Deck</a>
      <a href="conference-kit.html">Print Kit</a>
      <a href="review-gate.html">Review Gate</a>
      <a href="status.html">Status</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="progress-banner" aria-label="Overall Track Progress">
      <div class="progress-banner__left">
        <p class="progress-banner__eyebrow">Local Study Progress · Saved in This Browser</p>
        <p class="progress-banner__summary s2s-num" id="overall-summary">0 / 35 steps complete (0%)</p>
        <div class="progress-banner__rail" role="progressbar" aria-label="Overall progress across all 35 steps" aria-valuemin="0" aria-valuemax="35" aria-valuenow="0" id="overall-rail">
          <div class="progress-banner__fill" id="overall-fill"></div>
        </div>
      </div>
      <div class="progress-banner__right">
        <span class="banner-pill s2s-num" id="tracks-done-pill">0 / 5 tracks finished</span>
        <button type="button" class="reset-btn" id="reset-progress-btn">Reset Track Progress</button>
      </div>
    </section>

    <section class="hero">
      <p class="eyebrow">Sense-to-Silicon · Role Curricula</p>
      <h1>Guided Learning Tracks &amp; Role Curricula</h1>
      <p class="hero__lede">Pick your role below and follow seven concrete steps across our twelve research sites. Every chapter title comes directly from each site&apos;s canonical guide, paired with live playgrounds, mastery checks, and primary directories.</p>
      <div class="stat-strip">
        <div class="stat-box">
          <div class="stat-box__val s2s-num">5</div>
          <div class="stat-box__lbl">Role Tracks</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">35</div>
          <div class="stat-box__lbl">Curated Steps</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">12</div>
          <div class="stat-box__lbl">Live Research Sites</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val">Local</div>
          <div class="stat-box__lbl">Browser Checkboxes</div>
        </div>
      </div>
    </section>

    <section class="tabs-wrap" aria-label="Filter by role track">
      <p class="tabs-label">Select a Role Track</p>
      <div class="role-tabs" role="tablist" aria-label="Role tracks">
        {' '.join(tab_buttons)}
      </div>
    </section>

    <section class="tracks-stack" aria-label="Guided learning tracks">
{chr(10).join(track_cards_html)}
    </section>
  </main>

  <footer class="site-footer">
    <span>Quiet Source Tracking · review_status: &quot;draft_awaiting_meaning_review&quot; · claims_allowed: false · Built from 12 canonical chapter files</span>
    <span><a href="index.html">Themes</a> · <a href="constellation.html">12-Site Explorer</a> · <a href="wall-map.html">Wall Map</a> · <a href="review-gate.html">Review Gate</a> · <a href="status.html">Status</a></span>
  </footer>

  <script>
  (function () {{
    var STORAGE_KEY = 's2s_guided_tracks_progress_v1';
    var TRACKS = {json.dumps(track_manifest)};
    var TOTAL_STEPS = 35;

    function loadProgress() {{
      try {{
        var raw = window.localStorage.getItem(STORAGE_KEY);
        if (!raw) return {{}};
        var parsed = JSON.parse(raw);
        return (parsed && typeof parsed === 'object') ? parsed : {{}};
      }} catch (err) {{
        return {{}};
      }}
    }}

    function saveProgress(map) {{
      try {{
        window.localStorage.setItem(STORAGE_KEY, JSON.stringify(map));
      }} catch (err) {{
        // Storage unavailable; keep state in memory
      }}
    }}

    var state = loadProgress();
    var activeFilter = 'all';

    var checkboxes = Array.prototype.slice.call(document.querySelectorAll('.step-checkbox'));
    var tabs = Array.prototype.slice.call(document.querySelectorAll('.role-tab'));
    var cards = Array.prototype.slice.call(document.querySelectorAll('[data-track-card]'));
    var overallSummary = document.getElementById('overall-summary');
    var overallRail = document.getElementById('overall-rail');
    var overallFill = document.getElementById('overall-fill');
    var tracksDonePill = document.getElementById('tracks-done-pill');
    var resetBtn = document.getElementById('reset-progress-btn');

    function renderProgress() {{
      var doneTotal = 0;
      var tracksFinished = 0;

      checkboxes.forEach(function (cb) {{
        var sid = cb.getAttribute('data-step-id');
        var checked = Boolean(state[sid]);
        cb.checked = checked;
        var row = cb.closest('.step-row');
        if (row) {{
          row.classList.toggle('is-done', checked);
          var lbl = row.querySelector('.done-label');
          if (lbl) lbl.textContent = checked ? 'Step Done' : 'Mark Step Done';
        }}
      }});

      TRACKS.forEach(function (tr) {{
        var count = 0;
        tr.steps.forEach(function (sid) {{
          if (state[sid]) {{
            count += 1;
            doneTotal += 1;
          }}
        }});
        if (count === tr.steps.length) tracksFinished += 1;

        var pct = Math.round((count / tr.steps.length) * 100);
        var countEl = document.querySelector('[data-track-count="' + tr.id + '"]');
        var pctEl = document.querySelector('[data-track-pct="' + tr.id + '"]');
        var fillEl = document.querySelector('[data-track-fill="' + tr.id + '"]');
        var railEl = document.querySelector('[data-track-rail="' + tr.id + '"]');
        var tabCountEl = document.querySelector('[data-tab-progress="' + tr.id + '"]');

        if (countEl) countEl.textContent = count + ' / ' + tr.steps.length + ' steps complete';
        if (pctEl) pctEl.textContent = pct + '%';
        if (fillEl) fillEl.style.width = pct + '%';
        if (railEl) railEl.setAttribute('aria-valuenow', String(count));
        if (tabCountEl) tabCountEl.textContent = count + '/' + tr.steps.length;
      }});

      var overallPct = Math.round((doneTotal / TOTAL_STEPS) * 100);
      if (overallSummary) {{
        overallSummary.textContent = doneTotal + ' / ' + TOTAL_STEPS + ' steps complete (' + overallPct + '%)';
      }}
      if (overallRail) overallRail.setAttribute('aria-valuenow', String(doneTotal));
      if (overallFill) overallFill.style.width = overallPct + '%';
      if (tracksDonePill) tracksDonePill.textContent = tracksFinished + ' / ' + TRACKS.length + ' tracks finished';
    }}

    function applyFilter(trackId) {{
      activeFilter = trackId;
      tabs.forEach(function (btn) {{
        var isMatch = btn.getAttribute('data-track') === trackId;
        btn.classList.toggle('is-active', isMatch);
        btn.setAttribute('aria-selected', isMatch ? 'true' : 'false');
      }});
      cards.forEach(function (card) {{
        var cid = card.getAttribute('data-track-card');
        var show = (trackId === 'all') || (cid === trackId);
        card.classList.toggle('is-hidden', !show);
      }});
    }}

    checkboxes.forEach(function (cb) {{
      cb.addEventListener('change', function () {{
        var sid = cb.getAttribute('data-step-id');
        if (cb.checked) {{
          state[sid] = true;
        }} else {{
          delete state[sid];
        }}
        saveProgress(state);
        renderProgress();
      }});
    }});

    tabs.forEach(function (btn) {{
      btn.addEventListener('click', function () {{
        applyFilter(btn.getAttribute('data-track'));
      }});
    }});

    if (resetBtn) {{
      resetBtn.addEventListener('click', function () {{
        state = {{}};
        saveProgress(state);
        renderProgress();
      }});
    }}

    renderProgress();
    applyFilter(activeFilter);
  }})();
  </script>
  <script src="s2s/kit/s2s-jump.js" defer></script>
</body>
</html>
"""


def main() -> None:
    html_out = build_html()
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html_out, encoding="utf-8")
    print(f"Wrote {OUT_HTML} ({len(html_out):,} bytes)")


if __name__ == "__main__":
    main()
