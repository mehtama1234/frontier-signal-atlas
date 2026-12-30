"""Build the Sense-to-Silicon 14-Site Interactive First-Principles Concept Explorer.

Parses content/first-principles-canonical.md across all 14 live repositories
under C:\\Users\\mehta\\.gemini\\antigravity\\scratch\\ and writes a pure-static,
zero-backend HTML explorer to:
    frontier-signal-atlas/site/constellation.html
"""
from __future__ import annotations

import html
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(r"C:\Users\mehta\.gemini\antigravity\scratch")
OUT_PATH = ROOT / "frontier-signal-atlas" / "site" / "constellation.html"

SITES = [
    {
        "repo": "frontier-signal-atlas",
        "label": "Research Atlas Hub",
        "live_base": "https://mehtama1234.github.io/frontier-signal-atlas/",
        "wp": "master-whitepaper.html",
        "deck": "master-keynote.html",
        "blurb": "Master cross-domain guide connecting chips, robots, biology, and human learning.",
    },
    {
        "repo": "ai-for-systems-unified-concepts-research",
        "label": "AI for Systems",
        "live_base": "https://mehtama1234.github.io/ai-for-systems-unified-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "How machine learning works with compilers, chip memory, power racks, and networks.",
    },
    {
        "repo": "oxford-aics-ai-cognition-society-concepts-research",
        "label": "AI, Cognition & Society",
        "live_base": "https://mehtama1234.github.io/oxford-aics-ai-cognition-society-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "How human memory, judgment, education, and public trust respond to AI tools.",
    },
    {
        "repo": "rl-first-principles",
        "label": "Reinforcement Learning",
        "live_base": "https://mehtama1234.github.io/rl-first-principles/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Trial-and-error learning from delayed outcomes, safe step caps, and exact checkers.",
    },
    {
        "repo": "llm-architecture-and-reasoning-concepts-research",
        "label": "Language Models & Reasoning",
        "live_base": "https://mehtama1234.github.io/llm-architecture-and-reasoning-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Attention, memory caching, reasoning chains, and verified post-training.",
    },
    {
        "repo": "mit-65940-efficient-ai-concepts-research",
        "label": "Efficient AI & Chips",
        "live_base": "https://mehtama1234.github.io/mit-65940-efficient-ai-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Smaller weights, fast chip memory, pruning, and low-bit math on real hardware.",
    },
    {
        "repo": "agentic-engineering-and-harness-verification-concepts-research",
        "label": "Agent Harnesses & Safety",
        "live_base": "https://mehtama1234.github.io/agentic-engineering-and-harness-verification-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Bounded workflows, isolated test boxes, tool permissions, and active safety probes.",
    },
    {
        "repo": "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research",
        "label": "AI for Biology & Drugs",
        "live_base": "https://mehtama1234.github.io/ai-for-biology-virtual-cells-and-drug-discovery-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Protein shapes, water-binding physics, virtual cells, and real wet-lab proof.",
    },
    {
        "repo": "upenn-cis6280-world-models-concepts-research",
        "label": "World Models & Video",
        "live_base": "https://mehtama1234.github.io/upenn-cis6280-world-models-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "3D spatial geometry, video prediction, physical contact, and robot planning.",
    },
    {
        "repo": "ai-for-rd-40-startups",
        "label": "40 Science AI Startups",
        "live_base": "https://mehtama1234.github.io/ai-for-rd-40-startups/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Market map of 40 scientific AI companies ($23.14B) and their missing proof gates.",
    },
    {
        "repo": "robotics-manipulation-and-sim2real-concepts-research",
        "label": "Robotics & Sim-to-Real",
        "live_base": "https://mehtama1234.github.io/robotics-manipulation-and-sim2real-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Joint-angle geometry, sharp contact physics, chunked action models, varied practice, and hardware safety stops.",
    },
    {
        "repo": "ai-energy-cooling-and-grid-physics-concepts-research",
        "label": "AI Energy, Cooling & Grid",
        "live_base": "https://mehtama1234.github.io/ai-energy-cooling-and-grid-physics-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "High-voltage rack power, liquid cold-plate cooling, grid swing buffers, transformer lead times, and water accounting.",
    },
    {
        "repo": "silicon-photonics-chiplets-and-ai-interconnects-concepts-research",
        "label": "Silicon Photonics & Chiplets",
        "live_base": "https://mehtama1234.github.io/silicon-photonics-chiplets-and-ai-interconnects-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Reticle yield limits, chiplet silicon bridges, copper skin attenuation, co-packaged optics, multi-color fiber, and optical circuit switches.",
    },
    {
        "repo": "quantum-error-correction-and-fault-tolerant-computing-concepts-research",
        "label": "Quantum Error Correction",
        "live_base": "https://mehtama1234.github.io/quantum-error-correction-and-fault-tolerant-computing-concepts-research/",
        "wp": "whitepaper.html",
        "deck": "deck.html",
        "blurb": "Indirect parity checks, error thresholds, checkerboard surface codes, real-time decoders, movable atoms, magic-state factories, and cryostat heat budgets.",
    },
]

ROOT_WALLS = [
    "Waiting or Data Movement",
    "Missing Facts",
    "Slow Feedback",
    "Narrow Samples",
    "Hard Physical Ceilings",
    "Weak Proxy Scores",
]

WALL_RULES: list[tuple[str, list[str]]] = [
    (
        "Waiting or Data Movement",
        [
            "wait", "bandwidth", "memory", "wire", "copper", "cache", "fetch", "move",
            "moving", "transfer", "idle", "queue", "bottleneck", "choke point",
            "bus", "ram", "disk", "traffic", "congestion", "loading", "read", "write",
            "kv", "chip", "hardware", "stall", "speed", "overhead", "communication",
            "network", "routing", "optical", "switch", "sram", "dram",
        ],
    ),
    (
        "Weak Proxy Scores",
        [
            "proxy", "score", "reward", "shortcut", "gaming", "game", "metric",
            "agreeable", "flatter", "praise", "click", "benchmark", "memoriz",
            "vague", "blind", "confidence", "grade", "grader", "incentive",
            "cheat", "hack", "appearance", "smooth", "plausible", "unverified",
            "unchecked", "checker", "audit", "overconfident", "false belief",
        ],
    ),
    (
        "Hard Physical Ceilings",
        [
            "heat", "power", "watt", "volt", "cooling", "water", "physics", "physical",
            "gravity", "friction", "force", "energy", "thermal", "substation",
            "permit", "manufactur", "wet-lab", "wet lab", "lab door", "molecule",
            "binding", "pocket", "cell", "tissue", "toxic", "immune", "geometry",
            "3d", "collision", "contact", "joint", "ceiling", "wall", "limit",
            "law", "safety", "damage", "hardware", "silicon", "circuit",
        ],
    ),
    (
        "Slow Feedback",
        [
            "delay", "late", "slow", "feedback", "loop", "drift", "stale",
            "old data", "static", "long", "horizon", "step", "collapse",
            "blowup", "blow up", "runaway", "unstable", "years", "months",
            "days", "retry", "repeat", "dead-end", "dead end", "handoff",
            "pile up", "compound", "cascade", "online", "live", "sensor",
        ],
    ),
    (
        "Narrow Samples",
        [
            "sample", "unseen", "rare", "edge", "narrow", "coverage", "missing data",
            "fixed log", "offline", "distribution", "shift", "new", "out-of",
            "speculation", "overfit", "narrowly", "tiny", "few", "patient",
            "subgroup", "bias", "training data", "public data", "diverse",
            "generaliz", "transfer",
        ],
    ),
    (
        "Missing Facts",
        [
            "missing", "fact", "rule", "hidden", "unknown", "noise", "noisy",
            "blur", "ambig", "context", "record", "log", "track", "observ",
            "blind spot", "unobserved", "guess", "hallucinat", "wrong", "error",
            "information", "signal", "measure", "instrument", "provenance",
            "evidence", "truth", "source", "secret", "leak", "permission",
        ],
    ),
]


def classify_wall(why_breaks: str, fallback_text: str = "") -> str:
    """Classify a section into one of 6 plain-English root walls using keyword matching on Why it breaks."""
    text = why_breaks.lower()
    scores: dict[str, int] = {w: 0 for w in ROOT_WALLS}
    for wall, keywords in WALL_RULES:
        for kw in keywords:
            if kw in text:
                scores[wall] += 1

    best_wall = max(ROOT_WALLS, key=lambda w: scores[w])
    if scores[best_wall] > 0:
        return best_wall

    # Fallback: match against combined fallback text if Why it breaks had zero keyword hits
    fb = fallback_text.lower()
    for wall, keywords in WALL_RULES:
        for kw in keywords:
            if kw in fb:
                scores[wall] += 1
    best_wall = max(ROOT_WALLS, key=lambda w: scores[w])
    return best_wall if scores[best_wall] > 0 else "Missing Facts"


def parse_canonical_md(md_path: Path) -> list[dict[str, str]]:
    """Extract every numbered section from a repo's content/first-principles-canonical.md."""
    raw = md_path.read_text(encoding="utf-8")
    # Split on level-2 headings like "## 01 · Title"
    blocks = re.split(r"(?m)^##\s+", raw)
    sections: list[dict[str, str]] = []

    for block in blocks[1:]:
        lines = block.splitlines()
        if not lines:
            continue
        header = lines[0].strip()
        m = re.match(r"^(\d{1,2})\s*[·\-–—:]\s*(.+)$", header)
        if not m:
            continue
        num = m.group(1).zfill(2)
        head = m.group(2).strip()

        sub = ""
        fields: dict[str, str] = {
            "why_q": "",
            "what_happens": "",
            "why_works": "",
            "why_breaks": "",
            "how_disprove": "",
            "takeaway": "",
        }

        field_map = {
            "why-question": "why_q",
            "what happens": "what_happens",
            "why it works": "why_works",
            "why it breaks": "why_breaks",
            "how to prove it wrong": "how_disprove",
            "takeaway": "takeaway",
        }

        for line in lines[1:]:
            s = line.strip()
            if not s:
                continue
            if not sub and s.startswith("> "):
                sub = s[2:].strip()
                continue
            fm = re.match(r"^-\s*\*\*([^*:]+):?\*\*:?\s*(.+)$", s)
            if fm:
                key = fm.group(1).strip().lower()
                val = fm.group(2).strip()
                if key in field_map:
                    fields[field_map[key]] = val

        wall = classify_wall(
            fields["why_breaks"],
            f"{head} {sub} {fields['why_q']} {fields['what_happens']}",
        )

        sections.append(
            {
                "num": num,
                "head": head,
                "sub": sub,
                "why_q": fields["why_q"],
                "what_happens": fields["what_happens"],
                "why_works": fields["why_works"],
                "why_breaks": fields["why_breaks"],
                "how_disprove": fields["how_disprove"],
                "takeaway": fields["takeaway"],
                "wall": wall,
            }
        )
    return sections


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def build_html(sites_meta: list[dict], chapters: list[dict]) -> str:
    wall_counts = Counter(c["wall"] for c in chapters)
    total_chapters = len(chapters)

    # Directory cards
    dir_cards = []
    for s in sites_meta:
        overview_url = f"{s['live_base']}index.html"
        wp_url = f"{s['live_base']}{s['wp']}"
        deck_url = f"{s['live_base']}{s['deck']}"
        dir_cards.append(
            f"""      <article class="dir-card">
        <div class="dir-card__top">
          <h3>{esc(s['label'])}</h3>
          <span class="count-pill s2s-num">{s['count']} chapters</span>
        </div>
        <p class="dir-card__blurb">{esc(s['blurb'])}</p>
        <div class="dir-card__links">
          <a class="btn btn--primary" href="{esc(overview_url)}" target="_blank" rel="noopener">Overview</a>
          <a class="btn" href="{esc(wp_url)}" target="_blank" rel="noopener">Whitepaper</a>
          <a class="btn" href="{esc(deck_url)}" target="_blank" rel="noopener">Keynote Deck</a>
        </div>
      </article>"""
        )

    # Site filter pills
    site_pills = [
        f'          <button type="button" class="pill" data-site="all" aria-pressed="true">All {len(sites_meta)} Sites <span class="pill-n s2s-num">{total_chapters}</span></button>'
    ]
    for s in sites_meta:
        site_pills.append(
            f'          <button type="button" class="pill" data-site="{esc(s["repo"])}" aria-pressed="false">{esc(s["label"])} <span class="pill-n s2s-num">{s["count"]}</span></button>'
        )

    # Wall filter pills
    wall_pills = [
        f'          <button type="button" class="pill" data-wall="all" aria-pressed="true">All 6 Root Walls <span class="pill-n s2s-num">{total_chapters}</span></button>'
    ]
    for w in ROOT_WALLS:
        wall_pills.append(
            f'          <button type="button" class="pill" data-wall="{esc(w)}" aria-pressed="false">{esc(w)} <span class="pill-n s2s-num">{wall_counts[w]}</span></button>'
        )

    # Chapter cards
    chapter_cards = []
    for idx, ch in enumerate(chapters):
        search_blob = " ".join(
            [
                ch["site_label"],
                ch["num"],
                ch["head"],
                ch["sub"],
                ch["why_q"],
                ch["what_happens"],
                ch["why_works"],
                ch["why_breaks"],
                ch["how_disprove"],
                ch["takeaway"],
                ch["wall"],
            ]
        ).lower()
        wp_deep = f"{ch['live_base']}{ch['wp']}#sec-{ch['num']}"
        deck_link = f"{ch['live_base']}{ch['deck']}"

        extra_details = ""
        if ch["why_works"] or ch["how_disprove"]:
            extra_details = f"""        <details class="ch-more">
          <summary>Why it works &amp; how to prove it wrong</summary>
          <div class="ch-grid ch-grid--more">
            <div class="ch-box">
              <strong>Why it works</strong>
              <p>{esc(ch['why_works'])}</p>
            </div>
            <div class="ch-box">
              <strong>How to prove it wrong</strong>
              <p>{esc(ch['how_disprove'])}</p>
            </div>
          </div>
        </details>"""

        chapter_cards.append(
            f"""      <article class="ch-card" data-idx="{idx}" data-site="{esc(ch['repo'])}" data-wall="{esc(ch['wall'])}" data-search="{esc(search_blob)}">
        <div class="ch-meta">
          <div class="ch-meta__left">
            <span class="site-tag">{esc(ch['site_label'])}</span>
            <span class="ch-num s2s-num">Ch. {esc(ch['num'])}</span>
          </div>
          <span class="wall-tag">{esc(ch['wall'])}</span>
        </div>
        <h3 class="ch-head">{esc(ch['head'])}</h3>
        {f'<p class="ch-sub">{esc(ch["sub"])}</p>' if ch["sub"] else ''}
        {f'<div class="why-q"><strong>Why-Question:</strong> {esc(ch["why_q"])}</div>' if ch["why_q"] else ''}
        <div class="ch-grid">
          <div class="ch-box">
            <strong>What happens</strong>
            <p>{esc(ch['what_happens'])}</p>
          </div>
          <div class="ch-box ch-box--break">
            <strong>Why it breaks</strong>
            <p>{esc(ch['why_breaks'])}</p>
          </div>
        </div>
        {f'<div class="takeaway"><strong>Takeaway:</strong> {esc(ch["takeaway"])}</div>' if ch["takeaway"] else ''}
{extra_details}
        <div class="ch-foot">
          <a class="deep-link" href="{esc(wp_deep)}" target="_blank" rel="noopener">Read Chapter {esc(ch['num'])} in Whitepaper &rarr;</a>
          <a class="deep-link deep-link--muted" href="{esc(deck_link)}" target="_blank" rel="noopener">Open Keynote Deck &rarr;</a>
        </div>
      </article>"""
        )

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>14-Site Concept Explorer · Sense-to-Silicon Research Atlas</title>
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

    /* Top bar */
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

    /* Main layout */
    .wrap {{
      max-width:1180px;
      margin:0 auto;
      padding:26px 20px 64px;
    }}

    /* Hero */
    .hero {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:5px solid var(--rust);
      border-radius:8px;
      padding:26px 28px;
      margin-bottom:24px;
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
      font-size:clamp(1.65rem,3.2vw,2.45rem);
      line-height:1.16;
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
      font-size:1.5rem;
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

    /* Section headings */
    .sec-head {{
      display:flex;
      flex-wrap:wrap;
      align-items:baseline;
      justify-content:space-between;
      gap:8px;
      margin:0 0 12px;
    }}
    .sec-head h2 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.4rem;
      margin:0;
      color:var(--ink);
    }}
    .sec-head__note {{
      font-size:0.86rem;
      color:var(--muted);
      margin:0;
    }}

    /* 10 Live Sites Directory Grid */
    .dir-section {{
      margin-bottom:28px;
    }}
    .dir-grid {{
      display:grid;
      grid-template-columns:repeat(auto-fill,minmax(290px,1fr));
      gap:12px;
    }}
    .dir-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:15px 16px;
      display:flex;
      flex-direction:column;
      justify-content:space-between;
      gap:10px;
    }}
    .dir-card__top {{
      display:flex;
      align-items:flex-start;
      justify-content:space-between;
      gap:8px;
    }}
    .dir-card h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:500;
      font-size:1.05rem;
      margin:0;
      color:var(--ink);
      line-height:1.25;
    }}
    .count-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.7rem;
      padding:2px 8px;
      border-radius:999px;
      background:var(--sand);
      color:var(--espresso);
      white-space:nowrap;
      border:1px solid var(--line);
    }}
    .dir-card__blurb {{
      font-size:0.86rem;
      color:var(--muted);
      margin:0;
      line-height:1.45;
    }}
    .dir-card__links {{
      display:flex;
      flex-wrap:wrap;
      gap:6px;
      padding-top:4px;
    }}
    .btn {{
      display:inline-flex;
      align-items:center;
      justify-content:center;
      padding:5px 10px;
      border-radius:5px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      text-decoration:none;
      border:1px solid var(--line);
      background:var(--page);
      color:var(--ink);
      transition:border-color 140ms ease, background 140ms ease, color 140ms ease;
    }}
    .btn:hover {{
      border-color:var(--rust);
      color:var(--rust);
    }}
    .btn--primary {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--paper);
    }}
    .btn--primary:hover {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
    }}

    /* Search & Filter Panel */
    .controls-panel {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 20px;
      margin-bottom:20px;
    }}
    .search-row {{
      display:flex;
      flex-wrap:wrap;
      gap:10px;
      align-items:center;
      margin-bottom:14px;
    }}
    .search-input {{
      flex:1 1 280px;
      min-width:0;
      padding:10px 14px;
      border:1.5px solid var(--line);
      border-radius:6px;
      background:var(--page);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      font-size:0.95rem;
    }}
    .search-input:focus {{
      outline:2px solid var(--rust);
      outline-offset:1px;
      border-color:var(--rust);
    }}
    .reset-btn {{
      padding:9px 14px;
      border-radius:6px;
      border:1.5px solid var(--line);
      background:var(--sand);
      color:var(--ink);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      cursor:pointer;
    }}
    .reset-btn:hover {{
      border-color:var(--rust);
      color:var(--rust);
    }}
    .result-count {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
      color:var(--muted);
      white-space:nowrap;
    }}
    .filter-group {{
      margin-top:10px;
    }}
    .filter-group__label {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      text-transform:uppercase;
      letter-spacing:0.08em;
      color:var(--muted);
      margin:0 0 6px;
    }}
    .pill-bar {{
      display:flex;
      flex-wrap:wrap;
      gap:6px;
    }}
    .pill {{
      font-family:'Inter Tight',system-ui,sans-serif;
      font-size:0.81rem;
      font-weight:500;
      background:var(--page);
      border:1px solid var(--line);
      color:var(--ink);
      padding:5px 11px;
      border-radius:999px;
      cursor:pointer;
      display:inline-flex;
      align-items:center;
      gap:5px;
      transition:background 130ms ease, color 130ms ease, border-color 130ms ease;
    }}
    .pill:hover {{
      border-color:var(--rust);
    }}
    .pill-n {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.7rem;
      opacity:0.78;
    }}
    .pill[aria-pressed="true"] {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--paper);
    }}
    .pill[data-wall][aria-pressed="true"] {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
    }}

    /* Chapter Cards */
    .chapters-grid {{
      display:grid;
      grid-template-columns:1fr;
      gap:14px;
    }}
    .ch-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 20px;
    }}
    .ch-card.is-hidden {{
      display:none;
    }}
    .ch-meta {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px;
      margin-bottom:8px;
    }}
    .ch-meta__left {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:8px;
    }}
    .site-tag {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      padding:2px 8px;
      border-radius:4px;
      background:var(--sand);
      color:var(--espresso);
      border:1px solid var(--line);
    }}
    .ch-num {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      color:var(--muted);
    }}
    .wall-tag {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      padding:2px 9px;
      border-radius:999px;
      background:var(--rust-tint);
      color:var(--rust);
      border:1px solid rgba(155,64,25,0.28);
      font-weight:500;
    }}
    .ch-head {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.22rem;
      line-height:1.25;
      margin:0 0 5px;
      color:var(--ink);
    }}
    .ch-sub {{
      font-family:'Fraunces',Georgia,serif;
      font-style:italic;
      font-size:0.93rem;
      color:var(--muted);
      margin:0 0 11px;
    }}
    .why-q {{
      background:var(--sand);
      border-left:3px solid var(--espresso);
      padding:8px 12px;
      border-radius:4px;
      font-size:0.9rem;
      margin-bottom:11px;
    }}
    .why-q strong {{
      color:var(--espresso);
    }}
    .ch-grid {{
      display:grid;
      grid-template-columns:repeat(auto-fit,minmax(240px,1fr));
      gap:10px;
      margin-bottom:10px;
    }}
    .ch-grid--more {{
      margin-top:8px;
      margin-bottom:4px;
    }}
    .ch-box {{
      background:var(--page);
      border:1px solid var(--line);
      border-radius:6px;
      padding:10px 12px;
      font-size:0.88rem;
    }}
    .ch-box strong {{
      display:block;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--espresso);
      margin-bottom:4px;
    }}
    .ch-box--break strong {{
      color:var(--rust);
    }}
    .ch-box p {{
      margin:0;
    }}
    .takeaway {{
      background:var(--sand);
      border-left:3px solid var(--rust);
      padding:8px 12px;
      border-radius:4px;
      font-size:0.88rem;
      margin-bottom:10px;
    }}
    .takeaway strong {{
      color:var(--rust);
    }}
    .ch-more {{
      margin-bottom:10px;
      font-size:0.86rem;
    }}
    .ch-more summary {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      color:var(--muted);
      cursor:pointer;
      user-select:none;
      padding:3px 0;
    }}
    .ch-more summary:hover {{
      color:var(--rust);
    }}
    .ch-foot {{
      display:flex;
      flex-wrap:wrap;
      gap:10px 18px;
      padding-top:8px;
      border-top:1px solid var(--line);
    }}
    .deep-link {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.77rem;
      color:var(--rust);
      text-decoration:none;
      font-weight:500;
    }}
    .deep-link:hover {{
      text-decoration:underline;
      text-underline-offset:3px;
    }}
    .deep-link--muted {{
      color:var(--espresso);
    }}

    .empty-state {{
      display:none;
      background:var(--paper);
      border:1.5px dashed var(--line);
      border-radius:8px;
      padding:30px 20px;
      text-align:center;
      color:var(--muted);
    }}
    .empty-state.is-visible {{
      display:block;
    }}

    /* Footer */
    .site-footer {{
      background:var(--espresso);
      color:var(--crema);
      padding:18px 24px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px 16px;
    }}
    .site-footer a {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:3px;
    }}

    @media (max-width:600px) {{
      .wrap {{ padding:16px 12px 48px; }}
      .hero {{ padding:18px 16px; }}
      .controls-panel {{ padding:14px 12px; }}
      .ch-card {{ padding:14px 14px; }}
      .dir-grid {{ grid-template-columns:1fr; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · 14-Site Concept Explorer</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html" class="active">14-Site Explorer</a>
      <a href="wall-map.html">Wall Map</a>
      <a href="master-whitepaper.html">Whitepaper</a>
      <a href="master-keynote.html">Keynote Deck</a>
      <a href="conference-kit.html">Print Kit</a>
      <a href="fleet.html">Course Hub</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="hero">
      <p class="eyebrow">Fourteen-Site First-Principles Index · Pure Static · Zero Backend</p>
      <h1>Every First-Principles Chapter Across All 14 Live Research Sites</h1>
      <p class="hero__lede">Search, filter, and compare all {total_chapters} chapters spanning chips, silicon photonics, quantum error correction, computer systems, AI data center power and cooling, trial-and-error learning, language models, agent safety, living biology, world models, robotics and sim-to-real transfer, human cognition, and 40 scientific AI startups — grouped by the exact physical or logical wall where each system breaks.</p>
      <div class="stat-strip">
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{len(sites_meta)}</div>
          <div class="stat-box__lbl">Live Research Sites</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{total_chapters}</div>
          <div class="stat-box__lbl">Indexed Chapters</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">6</div>
          <div class="stat-box__lbl">Plain-English Root Walls</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val">1-Click</div>
          <div class="stat-box__lbl">Deep-Links to Every Page</div>
        </div>
      </div>
    </section>

    <section class="dir-section" aria-labelledby="dir-title">
      <div class="sec-head">
        <h2 id="dir-title">14 Live Sites Directory</h2>
        <p class="sec-head__note">Jump directly into any live site's overview, full whitepaper, or keynote deck.</p>
      </div>
      <div class="dir-grid">
{chr(10).join(dir_cards)}
      </div>
    </section>

    <section aria-labelledby="explorer-title">
      <div class="sec-head">
        <h2 id="explorer-title">Search &amp; Filter All {total_chapters} Chapters</h2>
        <p class="sec-head__note">Filter by site, by the root wall that breaks each system, or by any keyword.</p>
      </div>

      <div class="controls-panel">
        <div class="search-row">
          <input id="searchInput" class="search-input" type="search" placeholder="Search titles, why-questions, breakdowns, or takeaways..." aria-label="Search all chapters">
          <button type="button" id="resetBtn" class="reset-btn">Reset Filters</button>
          <span id="resultCount" class="result-count s2s-num" aria-live="polite">Showing {total_chapters} of {total_chapters} chapters</span>
        </div>

        <div class="filter-group">
          <p class="filter-group__label">Filter by Site</p>
          <div class="pill-bar" id="sitePills" role="group" aria-label="Filter by site">
{chr(10).join(site_pills)}
          </div>
        </div>

        <div class="filter-group">
          <p class="filter-group__label">Filter by Root Wall</p>
          <div class="pill-bar" id="wallPills" role="group" aria-label="Filter by root wall">
{chr(10).join(wall_pills)}
          </div>
        </div>
      </div>

      <div class="chapters-grid" id="chaptersGrid">
{chr(10).join(chapter_cards)}
      </div>

      <div class="empty-state" id="emptyState">
        <p><strong>No chapters match your current search and filter combination.</strong></p>
        <p>Try clearing the search box or clicking "Reset Filters" above.</p>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <span>Source: {len(sites_meta)} canonical first-principles markdown files · Sense-to-Silicon Research Atlas</span>
    <span>review_status: "draft_awaiting_meaning_review" · claims_allowed: false</span>
  </footer>

  <script>
  (function () {{
    var searchInput = document.getElementById('searchInput');
    var resetBtn = document.getElementById('resetBtn');
    var resultCount = document.getElementById('resultCount');
    var emptyState = document.getElementById('emptyState');
    var sitePills = Array.prototype.slice.call(document.querySelectorAll('#sitePills .pill'));
    var wallPills = Array.prototype.slice.call(document.querySelectorAll('#wallPills .pill'));
    var cards = Array.prototype.slice.call(document.querySelectorAll('#chaptersGrid .ch-card'));
    var total = cards.length;

    var activeSite = 'all';
    var activeWall = 'all';

    function applyFilters() {{
      var q = (searchInput.value || '').trim().toLowerCase();
      var terms = q ? q.split(/\\s+/) : [];
      var visible = 0;

      for (var i = 0; i < cards.length; i++) {{
        var card = cards[i];
        var matchSite = activeSite === 'all' || card.getAttribute('data-site') === activeSite;
        var matchWall = activeWall === 'all' || card.getAttribute('data-wall') === activeWall;
        var matchQuery = true;

        if (matchSite && matchWall && terms.length > 0) {{
          var hay = card.getAttribute('data-search') || '';
          for (var t = 0; t < terms.length; t++) {{
            if (hay.indexOf(terms[t]) === -1) {{
              matchQuery = false;
              break;
            }}
          }}
        }}

        if (matchSite && matchWall && matchQuery) {{
          card.classList.remove('is-hidden');
          visible++;
        }} else {{
          card.classList.add('is-hidden');
        }}
      }}

      resultCount.textContent = 'Showing ' + visible + ' of ' + total + ' chapters';
      if (visible === 0) {{
        emptyState.classList.add('is-visible');
      }} else {{
        emptyState.classList.remove('is-visible');
      }}
    }}

    sitePills.forEach(function (btn) {{
      btn.addEventListener('click', function () {{
        activeSite = btn.getAttribute('data-site');
        sitePills.forEach(function (p) {{
          p.setAttribute('aria-pressed', p === btn ? 'true' : 'false');
        }});
        applyFilters();
      }});
    }});

    wallPills.forEach(function (btn) {{
      btn.addEventListener('click', function () {{
        activeWall = btn.getAttribute('data-wall');
        wallPills.forEach(function (p) {{
          p.setAttribute('aria-pressed', p === btn ? 'true' : 'false');
        }});
        applyFilters();
      }});
    }});

    searchInput.addEventListener('input', applyFilters);

    resetBtn.addEventListener('click', function () {{
      searchInput.value = '';
      activeSite = 'all';
      activeWall = 'all';
      sitePills.forEach(function (p) {{
        p.setAttribute('aria-pressed', p.getAttribute('data-site') === 'all' ? 'true' : 'false');
      }});
      wallPills.forEach(function (p) {{
        p.setAttribute('aria-pressed', p.getAttribute('data-wall') === 'all' ? 'true' : 'false');
      }});
      applyFilters();
    }});
  }})();
  </script>
</body>
</html>
"""


def main() -> None:
    sites_meta = []
    all_chapters = []

    for site in SITES:
        md_path = ROOT / site["repo"] / "content" / "first-principles-canonical.md"
        if not md_path.exists():
            raise FileNotFoundError(f"Missing canonical markdown: {md_path}")
        secs = parse_canonical_md(md_path)
        sites_meta.append({**site, "count": len(secs)})
        for sec in secs:
            all_chapters.append(
                {
                    **sec,
                    "repo": site["repo"],
                    "site_label": site["label"],
                    "live_base": site["live_base"],
                    "wp": site["wp"],
                    "deck": site["deck"],
                }
            )

    html_out = build_html(sites_meta, all_chapters)
    OUT_PATH.write_text(html_out, encoding="utf-8")

    wall_counts = Counter(c["wall"] for c in all_chapters)
    print(f"Built {OUT_PATH} ({len(html_out):,} bytes)")
    print(f"Total sites: {len(sites_meta)} | Total chapters indexed: {len(all_chapters)}")
    for s in sites_meta:
        print(f"  - {s['label']:30s}: {s['count']:2d} chapters ({s['repo']})")
    print("Root Wall distribution:")
    for w in ROOT_WALLS:
        print(f"  - {w:26s}: {wall_counts[w]:3d}")


if __name__ == "__main__":
    main()
