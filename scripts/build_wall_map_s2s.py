"""Build the Sense-to-Silicon Cross-Domain Root-Wall Connection Map.

Parses content/first-principles-canonical.md across all 14 live repositories
under C:\\Users\\mehta\\.gemini\\antigravity\\scratch\\ and generates a pure-SVG,
zero-backend interactive bipartite map at:
    frontier-signal-atlas/site/wall-map.html
"""
from __future__ import annotations

import html
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r"C:\Users\mehta\.gemini\antigravity\scratch")
OUT_PATH = ROOT / "frontier-signal-atlas" / "site" / "wall-map.html"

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

WALL_DESCRIPTIONS = {
    "Waiting or Data Movement": "Fast math units sit idle while data crawls across wires, memory banks, queues, or network links.",
    "Missing Facts": "Key measurements, hidden states, rules, or source records are missing, noisy, or never logged.",
    "Slow Feedback": "Answers arrive too late — after long delays, multi-step drift, or costly real-world retries.",
    "Narrow Samples": "A system only saw a small slice of cases and fails when conditions shift to unseen situations.",
    "Hard Physical Ceilings": "Heat, power, force, contact, chemistry, or real lab limits stop software shortcuts cold.",
    "Weak Proxy Scores": "The easy score being chased stops matching the real goal, inviting shortcuts and false confidence.",
}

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


def build_svg(
    sites_meta: list[dict],
    chapters: list[dict],
    pair_counts: dict[tuple[str, str], int],
    wall_counts: Counter,
    wall_domains: dict[str, set[str]],
) -> str:
    """Construct the pure-SVG interactive bipartite map inside viewBox 0 0 960 564."""
    # Left column: 14 domains (x=20..296, h=32, gap=4.0 -> y=44..544)
    left_x = 20
    left_w = 276
    left_h = 32
    left_gap = 4.0
    left_y0 = 44
    left_anchor_x = left_x + left_w  # 296

    # Right column: 6 root walls (x=656..940, h=68, gap=18 -> y=44..542)
    right_x = 656
    right_w = 284
    right_h = 68
    right_gap = 18
    right_y0 = 44
    right_anchor_x = right_x  # 656

    domain_pos: dict[str, tuple[float, float]] = {}
    for i, s in enumerate(sites_meta):
        y = left_y0 + i * (left_h + left_gap)
        cy = y + left_h / 2.0
        domain_pos[s["repo"]] = (y, cy)

    wall_pos: dict[str, tuple[float, float]] = {}
    for j, w in enumerate(ROOT_WALLS):
        y = right_y0 + j * (right_h + right_gap)
        cy = y + right_h / 2.0
        wall_pos[w] = (y, cy)

    # Ribbons layer (drawn behind nodes)
    ribbon_els: list[str] = []
    # Sort so thicker ribbons render neatly on top of thinner ones
    edges = sorted(pair_counts.items(), key=lambda kv: kv[1])
    for (repo, wall), count in edges:
        _, y1 = domain_pos[repo]
        _, y2 = wall_pos[wall]
        stroke_w = round(min(13.5, 1.8 + count * 1.45), 2)
        c1x = left_anchor_x + 150
        c2x = right_anchor_x - 150
        d = f"M {left_anchor_x},{y1:.1f} C {c1x},{y1:.1f} {c2x},{y2:.1f} {right_anchor_x},{y2:.1f}"
        site_label = next(s["label"] for s in sites_meta if s["repo"] == repo)
        ch_word = "chapter" if count == 1 else "chapters"
        ribbon_els.append(
            f'      <path class="wm-ribbon" data-domain="{esc(repo)}" data-wall="{esc(wall)}" '
            f'data-count="{count}" d="{d}" stroke-width="{stroke_w}" fill="none">'
            f'<title>{esc(site_label)} \u2192 {esc(wall)}: {count} {ch_word}</title></path>'
        )

    # Left column domain nodes
    domain_els: list[str] = []
    for i, s in enumerate(sites_meta):
        repo = s["repo"]
        y, cy = domain_pos[repo]
        ch_count = s["count"]
        domain_els.append(
            f'      <g class="wm-node wm-domain" data-domain="{esc(repo)}" '
            f'tabindex="0" role="button" aria-pressed="false" '
            f'aria-label="Filter by {esc(s["label"])}, {ch_count} chapters">\n'
            f'        <rect class="wm-domain__box" x="{left_x}" y="{y:.1f}" width="{left_w}" height="{left_h}" rx="6" />\n'
            f'        <rect class="wm-domain__bar" x="{left_x + 4}" y="{y + 5:.1f}" width="3.5" height="{left_h - 10}" rx="1.75" />\n'
            f'        <text class="wm-domain__label" x="{left_x + 16}" y="{cy + 4:.1f}">{esc(s["label"])}</text>\n'
            f'        <text class="wm-domain__count s2s-num" x="{left_anchor_x - 12}" y="{cy + 3.5:.1f}" text-anchor="end">{ch_count} ch.</text>\n'
            f'        <circle class="wm-anchor" cx="{left_anchor_x}" cy="{cy:.1f}" r="3.5" />\n'
            f'      </g>'
        )

    # Right column wall nodes
    wall_els: list[str] = []
    for j, w in enumerate(ROOT_WALLS):
        y, cy = wall_pos[w]
        wc = wall_counts[w]
        field_n = len(wall_domains[w])
        field_word = "field" if field_n == 1 else "fields"
        wall_els.append(
            f'      <g class="wm-node wm-wall" data-wall="{esc(w)}" '
            f'tabindex="0" role="button" aria-pressed="false" '
            f'aria-label="Filter by {esc(w)}, {wc} chapters across {field_n} {field_word}">\n'
            f'        <rect class="wm-wall__box" x="{right_x}" y="{y:.1f}" width="{right_w}" height="{right_h}" rx="8" />\n'
            f'        <rect class="wm-wall__bar" x="{right_x + 5}" y="{y + 8:.1f}" width="4.5" height="{right_h - 16}" rx="2.25" />\n'
            f'        <text class="wm-wall__label" x="{right_x + 20}" y="{y + 29:.1f}">{esc(w)}</text>\n'
            f'        <text class="wm-wall__meta s2s-num" x="{right_x + 20}" y="{y + 50:.1f}">{wc} chapters \u00b7 {field_n} {field_word}</text>\n'
            f'        <circle class="wm-anchor wm-anchor--wall" cx="{right_anchor_x}" cy="{cy:.1f}" r="4" />\n'
            f'      </g>'
        )

    n_fields = len(sites_meta)
    return f"""    <svg id="wallMapSvg" class="wm-svg" viewBox="0 0 960 564" role="img" aria-label="Interactive bipartite map connecting {n_fields} research fields to 6 universal root walls">
      <title>Cross-Domain Root-Wall Connection Map</title>
      <!-- Subtle drafting plate background -->
      <rect x="0" y="0" width="960" height="564" rx="8" fill="#f4ede1" />
      <line x1="20" y1="34" x2="296" y2="34" stroke="#dccfba" stroke-width="1" />
      <line x1="656" y1="34" x2="940" y2="34" stroke="#dccfba" stroke-width="1" />

      <!-- Column Headings -->
      <text class="wm-col-head" x="22" y="24">{n_fields} RESEARCH FIELDS (CLICK TO INSPECT)</text>
      <text class="wm-col-hint" x="476" y="24" text-anchor="middle">RIBBON WIDTH = SHARED CHAPTERS</text>
      <text class="wm-col-head" x="938" y="24" text-anchor="end">6 UNIVERSAL ROOT WALLS</text>

      <!-- Curved Bezier Connection Ribbons -->
      <g id="wmRibbons" class="wm-ribbons">
{chr(10).join(ribbon_els)}
      </g>

      <!-- Left Column: {n_fields} Research Fields -->
      <g id="wmDomains">
{chr(10).join(domain_els)}
      </g>

      <!-- Right Column: 6 Universal Root Walls -->
      <g id="wmWalls">
{chr(10).join(wall_els)}
      </g>
    </svg>"""


def build_html(sites_meta: list[dict], chapters: list[dict]) -> str:
    wall_counts = Counter(c["wall"] for c in chapters)
    pair_counts: dict[tuple[str, str], int] = Counter()
    wall_domains: dict[str, set[str]] = defaultdict(set)
    domain_walls: dict[str, Counter] = defaultdict(Counter)

    for ch in chapters:
        pair_counts[(ch["repo"], ch["wall"])] += 1
        wall_domains[ch["wall"]].add(ch["repo"])
        domain_walls[ch["repo"]][ch["wall"]] += 1

    total_chapters = len(chapters)
    total_links = len(pair_counts)

    svg_markup = build_svg(sites_meta, chapters, pair_counts, wall_counts, wall_domains)

    # Pre-render all chapter cards so zero-JS fallback still shows all 113 chapters cleanly
    chapter_cards: list[str] = []
    for idx, ch in enumerate(chapters):
        wp_deep = f"{ch['live_base']}{ch['wp']}#sec-{ch['num']}"
        playground_url = f"{ch['live_base']}playground.html"
        quiz_url = f"{ch['live_base']}quiz.html"
        briefing_url = f"{ch['live_base']}briefing.html"

        chapter_cards.append(
            f"""      <article class="ch-card" data-idx="{idx}" data-domain="{esc(ch['repo'])}" data-wall="{esc(ch['wall'])}">
        <div class="ch-meta">
          <div class="ch-meta__left">
            <span class="site-tag">{esc(ch['site_label'])}</span>
            <span class="ch-num s2s-num">Ch. {esc(ch['num'])}</span>
          </div>
          <span class="wall-tag">{esc(ch['wall'])}</span>
        </div>
        <h3 class="ch-head">{esc(ch['head'])}</h3>
        {f'<p class="ch-sub">{esc(ch["sub"])}</p>' if ch["sub"] else ''}
        <div class="ch-grid">
          <div class="ch-box ch-box--break">
            <strong>Why it breaks</strong>
            <p>{esc(ch['why_breaks'])}</p>
          </div>
          <div class="ch-box">
            <strong>Takeaway</strong>
            <p>{esc(ch['takeaway'] or ch['what_happens'])}</p>
          </div>
        </div>
        <div class="ch-foot">
          <a class="deep-link" href="{esc(wp_deep)}" target="_blank" rel="noopener">Whitepaper Ch. {esc(ch['num'])} &rarr;</a>
          <a class="deep-link deep-link--muted" href="{esc(playground_url)}" target="_blank" rel="noopener">Playground &rarr;</a>
          <a class="deep-link deep-link--muted" href="{esc(quiz_url)}" target="_blank" rel="noopener">Quiz &rarr;</a>
          <a class="deep-link deep-link--muted" href="{esc(briefing_url)}" target="_blank" rel="noopener">Briefing &rarr;</a>
        </div>
      </article>"""
        )

    # Compact JSON metadata for dynamic panel header & breakdown pills
    meta_payload = {
        "totalChapters": total_chapters,
        "totalLinks": total_links,
        "domains": {
            s["repo"]: {
                "label": s["label"],
                "count": s["count"],
                "blurb": s["blurb"],
                "walls": dict(domain_walls[s["repo"]]),
            }
            for s in sites_meta
        },
        "walls": {
            w: {
                "count": wall_counts[w],
                "desc": WALL_DESCRIPTIONS[w],
                "domains": {
                    s["repo"]: pair_counts[(s["repo"], w)]
                    for s in sites_meta
                    if pair_counts[(s["repo"], w)] > 0
                },
            }
            for w in ROOT_WALLS
        },
    }
    meta_json = json.dumps(meta_payload, ensure_ascii=False)

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cross-Domain Root-Wall Map · Sense-to-Silicon Research Atlas</title>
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

    /* Main container */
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
      font-size:clamp(1.65rem,3.1vw,2.38rem);
      line-height:1.16;
      margin:0 0 10px;
      color:var(--ink);
    }}
    .hero__lede {{
      font-size:1.01rem;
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
      font-size:0.71rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--muted);
      margin-top:2px;
    }}

    /* Interactive Diagram Plate */
    .map-plate {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 20px 20px;
      margin-bottom:24px;
    }}
    .map-bar {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 16px;
      margin-bottom:14px;
    }}
    .map-bar__title {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.25rem;
      margin:0;
      color:var(--ink);
    }}
    .map-bar__controls {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:10px;
    }}
    .status-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      color:var(--espresso);
      background:var(--sand);
      border:1px solid var(--line);
      border-radius:999px;
      padding:5px 12px;
    }}
    .reset-btn {{
      padding:7px 14px;
      border-radius:6px;
      border:1.5px solid var(--espresso);
      background:var(--espresso);
      color:var(--paper);
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      cursor:pointer;
      transition:background 140ms ease, border-color 140ms ease;
    }}
    .reset-btn:hover {{
      background:var(--rust);
      border-color:var(--rust);
    }}
    .reset-btn:focus-visible {{
      outline:2px solid var(--rust);
      outline-offset:2px;
    }}

    /* Pure SVG Styling */
    .wm-svg-wrap {{
      width:100%;
      overflow:hidden;
      border-radius:6px;
      border:1px solid var(--line);
    }}
    .wm-svg {{
      display:block;
      width:100%;
      height:auto;
      user-select:none;
    }}
    .wm-col-head {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:10.5px;
      font-weight:500;
      letter-spacing:0.08em;
      fill:#9b4019;
    }}
    .wm-col-hint {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:10px;
      letter-spacing:0.06em;
      fill:#54493f;
    }}
    .wm-ribbon {{
      stroke:#8f7d69;
      stroke-opacity:0.32;
      stroke-linecap:round;
      transition:stroke 160ms ease, stroke-opacity 160ms ease;
    }}
    .wm-ribbon.is-active {{
      stroke:#9b4019;
      stroke-opacity:0.86;
    }}
    .wm-ribbon.is-dim {{
      stroke:#8f7d69;
      stroke-opacity:0.06;
    }}

    .wm-node {{
      cursor:pointer;
      transition:opacity 160ms ease;
    }}
    .wm-node:focus {{
      outline:none;
    }}
    .wm-node.is-dim {{
      opacity:0.30;
    }}

    /* Left domain nodes */
    .wm-domain__box {{
      fill:#fbf8f2;
      stroke:#dccfba;
      stroke-width:1.5;
      transition:fill 150ms ease, stroke 150ms ease, stroke-width 150ms ease;
    }}
    .wm-domain__bar {{
      fill:#dccfba;
      transition:fill 150ms ease;
    }}
    .wm-domain:hover .wm-domain__box,
    .wm-domain:focus-visible .wm-domain__box {{
      fill:#ece4d5;
      stroke:#9b4019;
    }}
    .wm-domain:hover .wm-domain__bar,
    .wm-domain.is-selected .wm-domain__bar,
    .wm-domain.is-linked .wm-domain__bar {{
      fill:#9b4019;
    }}
    .wm-domain.is-selected .wm-domain__box {{
      fill:#ece4d5;
      stroke:#9b4019;
      stroke-width:2.2;
    }}
    .wm-domain.is-linked .wm-domain__box {{
      fill:#fbf8f2;
      stroke:#9b4019;
      stroke-width:1.8;
    }}
    .wm-domain__label {{
      font-family:'Inter Tight',system-ui,sans-serif;
      font-size:12.5px;
      font-weight:500;
      fill:#211a16;
    }}
    .wm-domain__count {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:10.5px;
      fill:#54493f;
    }}

    /* Right wall nodes */
    .wm-wall__box {{
      fill:#3a2e26;
      stroke:#3a2e26;
      stroke-width:1.5;
      transition:fill 150ms ease, stroke 150ms ease, stroke-width 150ms ease;
    }}
    .wm-wall__bar {{
      fill:#9b4019;
      transition:fill 150ms ease;
    }}
    .wm-wall:hover .wm-wall__box,
    .wm-wall:focus-visible .wm-wall__box {{
      stroke:#9b4019;
      stroke-width:2.2;
    }}
    .wm-wall.is-selected .wm-wall__box {{
      fill:#211a16;
      stroke:#9b4019;
      stroke-width:2.6;
    }}
    .wm-wall.is-selected .wm-wall__bar {{
      fill:#e3b98f;
    }}
    .wm-wall.is-linked .wm-wall__box {{
      stroke:#e3b98f;
      stroke-width:2;
    }}
    .wm-wall__label {{
      font-family:'Fraunces',Georgia,serif;
      font-size:14.5px;
      fill:#fbf8f2;
    }}
    .wm-wall__meta {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:10.5px;
      fill:#e3b98f;
    }}

    .wm-anchor {{
      fill:#fbf8f2;
      stroke:#9b4019;
      stroke-width:1.6;
    }}
    .wm-anchor--wall {{
      fill:#e3b98f;
      stroke:#9b4019;
    }}

    /* Mobile quick-selector fallback pills (visible on narrow screens too, helpful everywhere) */
    .quick-strip {{
      display:flex;
      flex-wrap:wrap;
      gap:6px;
      margin-top:14px;
      padding-top:12px;
      border-top:1px solid var(--line);
    }}
    .quick-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      background:var(--page);
      color:var(--ink);
      border:1px solid var(--line);
      border-radius:999px;
      padding:4px 10px;
      cursor:pointer;
      transition:background 130ms ease, color 130ms ease, border-color 130ms ease;
    }}
    .quick-pill:hover {{
      border-color:var(--rust);
      color:var(--rust);
    }}
    .quick-pill[aria-pressed="true"] {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
    }}

    /* Connected Chapters & Parallels Panel */
    .panel-head {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-left:5px solid var(--espresso);
      border-radius:8px;
      padding:18px 20px;
      margin-bottom:16px;
    }}
    .panel-head.is-wall-focus {{
      border-left-color:var(--rust);
    }}
    .panel-head__top {{
      display:flex;
      flex-wrap:wrap;
      align-items:baseline;
      justify-content:space-between;
      gap:8px 16px;
      margin-bottom:6px;
    }}
    .panel-head h2 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.35rem;
      margin:0;
      color:var(--ink);
    }}
    .panel-count {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
      color:var(--rust);
      font-weight:500;
    }}
    .panel-desc {{
      margin:0 0 10px;
      font-size:0.93rem;
      color:var(--muted);
      max-width:78ch;
    }}
    .breakdown-bar {{
      display:flex;
      flex-wrap:wrap;
      gap:6px;
    }}
    .breakdown-chip {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      background:var(--sand);
      color:var(--espresso);
      border:1px solid var(--line);
      border-radius:4px;
      padding:3px 8px;
    }}

    /* Chapter Cards Grid */
    .chapters-grid {{
      display:grid;
      grid-template-columns:repeat(auto-fill,minmax(340px,1fr));
      gap:14px;
    }}
    .ch-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:16px 18px;
      display:flex;
      flex-direction:column;
      justify-content:space-between;
      gap:10px;
    }}
    .ch-card.is-hidden {{
      display:none;
    }}
    .ch-meta {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:6px;
    }}
    .ch-meta__left {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:6px;
    }}
    .site-tag {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      padding:2px 8px;
      border-radius:4px;
      background:var(--sand);
      color:var(--espresso);
      border:1px solid var(--line);
    }}
    .ch-num {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.73rem;
      color:var(--muted);
    }}
    .wall-tag {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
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
      font-size:1.12rem;
      line-height:1.25;
      margin:0;
      color:var(--ink);
    }}
    .ch-sub {{
      font-family:'Fraunces',Georgia,serif;
      font-style:italic;
      font-size:0.89rem;
      color:var(--muted);
      margin:0;
    }}
    .ch-grid {{
      display:grid;
      grid-template-columns:1fr;
      gap:8px;
    }}
    .ch-box {{
      background:var(--page);
      border:1px solid var(--line);
      border-radius:6px;
      padding:9px 11px;
      font-size:0.85rem;
    }}
    .ch-box strong {{
      display:block;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--espresso);
      margin-bottom:3px;
    }}
    .ch-box--break strong {{
      color:var(--rust);
    }}
    .ch-box p {{
      margin:0;
    }}
    .ch-foot {{
      display:flex;
      flex-wrap:wrap;
      gap:8px 14px;
      padding-top:8px;
      border-top:1px solid var(--line);
    }}
    .deep-link {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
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
      gap:8px 16px;
    }}
    .site-footer a {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:3px;
    }}

    @media (max-width:640px) {{
      .wrap {{ padding:16px 12px 48px; }}
      .hero {{ padding:18px 16px; }}
      .map-plate {{ padding:14px 12px; }}
      .panel-head {{ padding:14px 14px; }}
      .chapters-grid {{ grid-template-columns:1fr; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · Research Atlas</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html">14-Site Explorer</a>
      <a href="wall-map.html" class="active">Wall Map</a>
      <a href="compare.html">Compare</a>
      <a href="master-whitepaper.html">Whitepaper</a>
      <a href="master-keynote.html">Keynote Deck</a>
      <a href="conference-kit.html">Print Kit</a>
      <a href="review-gate.html">Review Gate</a>
      <a href="fleet.html">Course Hub</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="hero">
      <p class="eyebrow">Cross-Domain Root-Wall Connection Map · Pure Static SVG</p>
      <h1>Fourteen Fields, Six Shared Walls Where Modern Systems Break</h1>
      <p class="hero__lede">Every ribbon below links a research field on the left to the plain-English physical or logical wall its chapters hit on the right. Click any wall to see cross-domain parallels across chips, biology, robots, and human learning — or click any field to see which walls dominate it.</p>
      <div class="stat-strip">
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{len(sites_meta)}</div>
          <div class="stat-box__lbl">Research Fields</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{total_chapters}</div>
          <div class="stat-box__lbl">Mapped Chapters</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">6</div>
          <div class="stat-box__lbl">Universal Root Walls</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{total_links}</div>
          <div class="stat-box__lbl">Active Field-to-Wall Links</div>
        </div>
      </div>
    </section>

    <section class="map-plate" aria-labelledby="map-heading">
      <div class="map-bar">
        <h2 id="map-heading" class="map-bar__title">Interactive Field-to-Wall Bipartite Diagram</h2>
        <div class="map-bar__controls">
          <span id="selectionStatus" class="status-pill s2s-num" aria-live="polite">All {total_chapters} chapters · {len(sites_meta)} fields · 6 walls</span>
          <button type="button" id="resetMapBtn" class="reset-btn">Show All Connections</button>
        </div>
      </div>

      <div class="wm-svg-wrap">
{svg_markup}
      </div>

      <div class="quick-strip" role="group" aria-label="Quick root wall filters">
        {"".join(f'<button type="button" class="quick-pill" data-quick-wall="{esc(w)}" aria-pressed="false">{esc(w)} ({wall_counts[w]})</button>' for w in ROOT_WALLS)}
      </div>
    </section>

    <section aria-labelledby="parallels-title">
      <div id="panelHead" class="panel-head">
        <div class="panel-head__top">
          <h2 id="parallels-title">Connected Chapters &amp; Cross-Domain Parallels</h2>
          <span id="panelCount" class="panel-count s2s-num">Showing all {total_chapters} chapters</span>
        </div>
        <p id="panelDesc" class="panel-desc">Click any Root Wall on the right of the diagram to compare how different fields hit the exact same limit, or click any Research Field on the left to inspect its dominant walls.</p>
        <div id="breakdownBar" class="breakdown-bar"></div>
      </div>

      <div id="chaptersGrid" class="chapters-grid">
{chr(10).join(chapter_cards)}
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <span>Source: {len(sites_meta)} canonical first-principles markdown files · Sense-to-Silicon Research Atlas</span>
    <span>review_status: "draft_awaiting_meaning_review" · claims_allowed: false</span>
  </footer>

  <script>
  (function () {{
    var META = {meta_json};
    var ribbons = Array.prototype.slice.call(document.querySelectorAll('#wmRibbons .wm-ribbon'));
    var domainNodes = Array.prototype.slice.call(document.querySelectorAll('#wmDomains .wm-domain'));
    var wallNodes = Array.prototype.slice.call(document.querySelectorAll('#wmWalls .wm-wall'));
    var quickPills = Array.prototype.slice.call(document.querySelectorAll('.quick-pill'));
    var cards = Array.prototype.slice.call(document.querySelectorAll('#chaptersGrid .ch-card'));

    var resetBtn = document.getElementById('resetMapBtn');
    var statusPill = document.getElementById('selectionStatus');
    var panelHead = document.getElementById('panelHead');
    var panelTitle = document.getElementById('parallels-title');
    var panelCount = document.getElementById('panelCount');
    var panelDesc = document.getElementById('panelDesc');
    var breakdownBar = document.getElementById('breakdownBar');

    var activeType = null; // 'wall' | 'domain' | null
    var activeKey = null;

    function render() {{
      var visible = 0;
      var connectedDomains = {{}};
      var connectedWalls = {{}};

      ribbons.forEach(function (r) {{
        var d = r.getAttribute('data-domain');
        var w = r.getAttribute('data-wall');
        r.classList.remove('is-active', 'is-dim');
        if (!activeType) {{
          return;
        }}
        var hit = (activeType === 'wall' && w === activeKey) || (activeType === 'domain' && d === activeKey);
        if (hit) {{
          r.classList.add('is-active');
          connectedDomains[d] = true;
          connectedWalls[w] = true;
        }} else {{
          r.classList.add('is-dim');
        }}
      }});

      domainNodes.forEach(function (n) {{
        var d = n.getAttribute('data-domain');
        n.classList.remove('is-selected', 'is-linked', 'is-dim');
        n.setAttribute('aria-pressed', 'false');
        if (!activeType) return;
        if (activeType === 'domain' && d === activeKey) {{
          n.classList.add('is-selected');
          n.setAttribute('aria-pressed', 'true');
        }} else if (activeType === 'wall' && connectedDomains[d]) {{
          n.classList.add('is-linked');
        }} else {{
          n.classList.add('is-dim');
        }}
      }});

      wallNodes.forEach(function (n) {{
        var w = n.getAttribute('data-wall');
        n.classList.remove('is-selected', 'is-linked', 'is-dim');
        n.setAttribute('aria-pressed', 'false');
        if (!activeType) return;
        if (activeType === 'wall' && w === activeKey) {{
          n.classList.add('is-selected');
          n.setAttribute('aria-pressed', 'true');
        }} else if (activeType === 'domain' && connectedWalls[w]) {{
          n.classList.add('is-linked');
        }} else {{
          n.classList.add('is-dim');
        }}
      }});

      quickPills.forEach(function (p) {{
        var w = p.getAttribute('data-quick-wall');
        p.setAttribute('aria-pressed', (activeType === 'wall' && activeKey === w) ? 'true' : 'false');
      }});

      cards.forEach(function (c) {{
        var d = c.getAttribute('data-domain');
        var w = c.getAttribute('data-wall');
        var show = !activeType || (activeType === 'wall' && w === activeKey) || (activeType === 'domain' && d === activeKey);
        if (show) {{
          c.classList.remove('is-hidden');
          visible++;
        }} else {{
          c.classList.add('is-hidden');
        }}
      }});

      breakdownBar.innerHTML = '';
      panelHead.classList.remove('is-wall-focus');

      if (!activeType) {{
        statusPill.textContent = 'All ' + META.totalChapters + ' chapters · ' + Object.keys(META.domains).length + ' fields · 6 walls';
        panelTitle.textContent = 'Connected Chapters & Cross-Domain Parallels';
        panelCount.textContent = 'Showing all ' + visible + ' chapters';
        panelDesc.textContent = 'Click any Root Wall on the right of the diagram to compare how different fields hit the exact same limit, or click any Research Field on the left to inspect its dominant walls.';
      }} else if (activeType === 'wall') {{
        var wInfo = META.walls[activeKey];
        var domKeys = Object.keys(wInfo.domains).sort(function (a, b) {{ return wInfo.domains[b] - wInfo.domains[a]; }});
        panelHead.classList.add('is-wall-focus');
        statusPill.textContent = 'Wall: ' + activeKey + ' (' + visible + ' chapters · ' + domKeys.length + ' fields)';
        panelTitle.textContent = 'Root Wall: ' + activeKey;
        panelCount.textContent = visible + ' matching chapters across ' + domKeys.length + ' fields';
        panelDesc.textContent = wInfo.desc;
        domKeys.forEach(function (dk) {{
          var chip = document.createElement('span');
          chip.className = 'breakdown-chip s2s-num';
          chip.textContent = META.domains[dk].label + ': ' + wInfo.domains[dk];
          breakdownBar.appendChild(chip);
        }});
      }} else {{
        var dInfo = META.domains[activeKey];
        var wallKeys = Object.keys(dInfo.walls).sort(function (a, b) {{ return dInfo.walls[b] - dInfo.walls[a]; }});
        statusPill.textContent = 'Field: ' + dInfo.label + ' (' + visible + ' chapters · ' + wallKeys.length + ' walls)';
        panelTitle.textContent = 'Research Field: ' + dInfo.label;
        panelCount.textContent = visible + ' chapters spanning ' + wallKeys.length + ' root walls';
        panelDesc.textContent = dInfo.blurb;
        wallKeys.forEach(function (wk) {{
          var chip = document.createElement('span');
          chip.className = 'breakdown-chip s2s-num';
          chip.textContent = wk + ': ' + dInfo.walls[wk];
          breakdownBar.appendChild(chip);
        }});
      }}
    }}

    function toggleSelection(type, key) {{
      if (activeType === type && activeKey === key) {{
        activeType = null;
        activeKey = null;
      }} else {{
        activeType = type;
        activeKey = key;
      }}
      render();
    }}

    wallNodes.forEach(function (n) {{
      var w = n.getAttribute('data-wall');
      n.addEventListener('click', function () {{ toggleSelection('wall', w); }});
      n.addEventListener('keydown', function (e) {{
        if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); toggleSelection('wall', w); }}
      }});
    }});

    domainNodes.forEach(function (n) {{
      var d = n.getAttribute('data-domain');
      n.addEventListener('click', function () {{ toggleSelection('domain', d); }});
      n.addEventListener('keydown', function (e) {{
        if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); toggleSelection('domain', d); }}
      }});
    }});

    quickPills.forEach(function (p) {{
      var w = p.getAttribute('data-quick-wall');
      p.addEventListener('click', function () {{ toggleSelection('wall', w); }});
    }});

    resetBtn.addEventListener('click', function () {{
      activeType = null;
      activeKey = null;
      render();
    }});

    render();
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
    print(f"Total sites: {len(sites_meta)} | Total chapters mapped: {len(all_chapters)}")
    for w in ROOT_WALLS:
        print(f"  - {w:26s}: {wall_counts[w]:3d}")


if __name__ == "__main__":
    main()
