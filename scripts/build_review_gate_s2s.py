"""Build the Sense-to-Silicon Master Human Meaning-Review & Source-Verification Dashboard.

Scans all 14 Sense-to-Silicon repositories on disk, computes real SHA-256 hashes,
chapter counts, pinned source file counts, and verified artifact presence, and writes
a pure-static, zero-CDN interactive dashboard to:
    frontier-signal-atlas/site/review-gate.html
"""
from __future__ import annotations

import hashlib
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"C:\Users\mehta\.gemini\antigravity\scratch")
OUT_PATH = ROOT / "frontier-signal-atlas" / "site" / "review-gate.html"
GITHUB_PAGES_BASE = "https://mehtama1234.github.io"

SITES = [
    {
        "num": "01",
        "repo": "frontier-signal-atlas",
        "label": "Research Atlas Hub",
        "source_dir": "sources",
        "links": {
            "overview": "index.html",
            "whitepaper": "master-whitepaper.html",
            "deck": "master-keynote.html",
            "playground": "labs.html",
            "quiz": "learn.html",
            "sources": "papers.html",
        },
    },
    {
        "num": "02",
        "repo": "ai-for-systems-unified-concepts-research",
        "label": "AI for Systems",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "03",
        "repo": "oxford-aics-ai-cognition-society-concepts-research",
        "label": "AI, Cognition & Society",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "04",
        "repo": "rl-first-principles",
        "label": "Reinforcement Learning",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "05",
        "repo": "llm-architecture-and-reasoning-concepts-research",
        "label": "Language Models & Reasoning",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "06",
        "repo": "mit-65940-efficient-ai-concepts-research",
        "label": "Efficient AI & Chips",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "07",
        "repo": "agentic-engineering-and-harness-verification-concepts-research",
        "label": "Agent Harnesses & Safety",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "08",
        "repo": "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research",
        "label": "AI for Biology & Drugs",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "09",
        "repo": "upenn-cis6280-world-models-concepts-research",
        "label": "World Models & Video",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "10",
        "repo": "ai-for-rd-40-startups",
        "label": "40 Science AI Startups",
        "source_dir": "startups",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "11",
        "repo": "robotics-manipulation-and-sim2real-concepts-research",
        "label": "Robotics & Sim-to-Real",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "12",
        "repo": "ai-energy-cooling-and-grid-physics-concepts-research",
        "label": "AI Energy, Cooling & Grid",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "13",
        "repo": "silicon-photonics-chiplets-and-ai-interconnects-concepts-research",
        "label": "Silicon Photonics & Chiplets",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
    {
        "num": "14",
        "repo": "quantum-error-correction-and-fault-tolerant-computing-concepts-research",
        "label": "Quantum Error Correction",
        "source_dir": "raw-material",
        "links": {
            "overview": "index.html",
            "whitepaper": "whitepaper.html",
            "deck": "deck.html",
            "playground": "playground.html",
            "quiz": "quiz.html",
            "sources": "sources.html",
        },
    },
]

STANDARD_ARTIFACTS = [
    ("index.html", "index"),
    ("whitepaper.html", "whitepaper"),
    ("deck.html", "deck"),
    ("playground.html", "playground"),
    ("quiz.html", "quiz"),
    ("sources.html", "sources"),
]

LINK_LABELS = [
    ("overview", "Overview"),
    ("whitepaper", "Whitepaper"),
    ("deck", "Keynote Deck"),
    ("playground", "Interactive Lab"),
    ("quiz", "Mastery Check"),
    ("sources", "Sources"),
]


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def scan_repo(spec: dict) -> dict:
    repo = spec["repo"]
    base = ROOT / repo
    md_path = base / "content" / "first-principles-canonical.md"
    site_dir = base / "site"

    if md_path.exists():
        raw_bytes = md_path.read_bytes()
        sha256_full = hashlib.sha256(raw_bytes).hexdigest()
        raw_text = raw_bytes.decode("utf-8")
        chapters = len(re.findall(r"(?m)^##\s+", raw_text))
    else:
        sha256_full = "missing"
        chapters = 0

    source_dir_name = spec["source_dir"]
    source_dir_path = base / source_dir_name
    if not source_dir_path.exists() and (base / "raw-material").exists():
        source_dir_name = "raw-material"
        source_dir_path = base / "raw-material"
    source_count = (
        sum(1 for p in source_dir_path.rglob("*") if p.is_file())
        if source_dir_path.exists()
        else 0
    )

    standard_presence = {
        fname: (site_dir / fname).exists() for fname, _ in STANDARD_ARTIFACTS
    }
    pdf_files = (
        sorted(p.name for p in (site_dir / "downloads").glob("*.pdf"))
        if (site_dir / "downloads").exists()
        else []
    )

    live_base = f"{GITHUB_PAGES_BASE}/{repo}/"
    resolved_links = {}
    for key, fname in spec["links"].items():
        exists = (site_dir / fname).exists()
        url = live_base if key == "overview" else f"{live_base}{fname}"
        resolved_links[key] = {
            "file": fname,
            "exists": exists,
            "url": url,
        }

    return {
        "num": spec["num"],
        "repo": repo,
        "label": spec["label"],
        "live_base": live_base,
        "canonical_md": "content/first-principles-canonical.md",
        "sha256": sha256_full,
        "sha16": sha256_full[:16],
        "chapters": chapters,
        "source_dir": source_dir_name,
        "source_count": source_count,
        "standard_presence": standard_presence,
        "pdf_count": len(pdf_files),
        "pdf_files": pdf_files,
        "links": resolved_links,
    }


def build_card_html(item: dict) -> str:
    repo = item["repo"]
    link_buttons = []
    for key, label in LINK_LABELS:
        info = item["links"][key]
        if info["exists"]:
            link_buttons.append(
                f'<a class="btn" href="{esc(info["url"])}" target="_blank" rel="noopener">{esc(label)}</a>'
            )
        else:
            link_buttons.append(
                f'<span class="btn btn--missing" title="{esc(info["file"])} not present in site/ on disk">{esc(label)} (not built)</span>'
            )

    artifact_pills = []
    for key, short_label in [
        ("overview", "index"),
        ("whitepaper", "whitepaper"),
        ("deck", "deck"),
        ("playground", "lab"),
        ("quiz", "quiz"),
        ("sources", "sources"),
    ]:
        info = item["links"][key]
        if info["exists"]:
            artifact_pills.append(
                f'<span class="art-pill art-pill--ok" title="Verified on disk: site/{esc(info["file"])}">&#10003; {esc(short_label)}</span>'
            )
        else:
            artifact_pills.append(
                f'<span class="art-pill art-pill--miss" title="Not found on disk: site/{esc(info["file"])}">&#8212; {esc(short_label)}</span>'
            )

    pdf_cls = "art-pill--ok" if item["pdf_count"] > 0 else "art-pill--miss"
    pdf_mark = "&#10003;" if item["pdf_count"] > 0 else "&#8212;"
    pdf_title = ", ".join(item["pdf_files"]) if item["pdf_files"] else "No print copies found"
    artifact_pills.append(
        f'<span class="art-pill {pdf_cls} s2s-num" title="{esc(pdf_title)}">{pdf_mark} {item["pdf_count"]} print files</span>'
    )

    return f"""      <article class="repo-card" data-repo="{esc(repo)}">
        <div class="repo-card__head">
          <div class="repo-card__title-wrap">
            <span class="repo-card__num s2s-num">{esc(item["num"])}</span>
            <h3>{esc(item["label"])}</h3>
          </div>
          <span class="status-pill s2s-num" data-status-pill>0 / 3 checks</span>
        </div>

        <div class="meta-row">
          <span class="sha-chip s2s-num" title="Full SHA-256 of {esc(item["canonical_md"])}: {esc(item["sha256"])}">SHA-256 {esc(item["sha16"])}</span>
          <span class="meta-chip s2s-num">{item["chapters"]} chapters</span>
          <span class="meta-chip s2s-num">{item["source_count"]} pinned sources ({esc(item["source_dir"])})</span>
        </div>

        <div class="art-row" aria-label="Verified files on disk">
          {"".join(artifact_pills)}
        </div>

        <div class="links-block">
          <span class="block-lbl">Live Pages to Inspect</span>
          <div class="btn-row">
            {"".join(link_buttons)}
          </div>
        </div>

        <fieldset class="checks-block">
          <legend class="block-lbl">Human Meaning-Review Sign-Off</legend>
          <label class="chk-row">
            <input type="checkbox" data-repo="{esc(repo)}" data-check="meaning">
            <span>Plain-English Meaning Checked</span>
          </label>
          <label class="chk-row">
            <input type="checkbox" data-repo="{esc(repo)}" data-check="sources">
            <span>Primary Sources &amp; Numbers Checked</span>
          </label>
          <label class="chk-row">
            <input type="checkbox" data-repo="{esc(repo)}" data-check="claims">
            <span>Approved for Public Claims</span>
          </label>
        </fieldset>

        <div class="note-block">
          <label class="block-lbl" for="note-{esc(item["num"])}">Reviewer Note (Optional)</label>
          <input id="note-{esc(item["num"])}" class="note-input" type="text" data-repo="{esc(repo)}" data-note placeholder="Add a short note or correction needed (saved locally in this browser)...">
        </div>
      </article>"""


def build_html(records: list[dict], scanned_at: str) -> str:
    total_chapters = sum(r["chapters"] for r in records)
    total_sources = sum(r["source_count"] for r in records)
    total_pdfs = sum(r["pdf_count"] for r in records)
    cards_html = "\n".join(build_card_html(r) for r in records)

    # Embedded verified snapshot for JSON ledger export
    export_seed = [
        {
            "num": r["num"],
            "repo": r["repo"],
            "label": r["label"],
            "live_base": r["live_base"],
            "canonical_md": r["canonical_md"],
            "sha256": r["sha256"],
            "chapters": r["chapters"],
            "source_dir": r["source_dir"],
            "source_count": r["source_count"],
            "standard_presence": r["standard_presence"],
            "pdf_count": r["pdf_count"],
            "pdf_files": r["pdf_files"],
            "links": r["links"],
        }
        for r in records
    ]
    export_json = json.dumps(export_seed, ensure_ascii=False)

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Human Meaning-Review &amp; Source-Verification Gate · Sense-to-Silicon Research Atlas</title>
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
      padding:24px 20px 64px;
    }}

    /* Gate Status Banner */
    .gate-banner {{
      background:var(--espresso);
      color:var(--paper);
      border-radius:8px;
      border-left:5px solid var(--rust);
      padding:18px 22px;
      margin-bottom:20px;
      display:flex;
      flex-direction:column;
      gap:14px;
    }}
    .gate-banner__top {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:12px 18px;
    }}
    .gate-flags {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
      align-items:center;
    }}
    .flag-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      padding:4px 10px;
      border-radius:4px;
      background:rgba(251,248,242,0.10);
      border:1px solid rgba(227,185,143,0.45);
      color:var(--crema);
    }}
    .flag-pill--rust {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
      font-weight:500;
    }}
    .gate-progress {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 18px;
    }}
    .gate-progress__text {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.12rem;
      color:var(--paper);
      margin:0;
    }}
    .gate-progress__text strong {{
      color:var(--crema);
    }}
    .gate-bar {{
      width:100%;
      height:10px;
      background:rgba(251,248,242,0.14);
      border-radius:999px;
      overflow:hidden;
    }}
    .gate-bar__fill {{
      height:100%;
      width:0%;
      background:linear-gradient(90deg, var(--rust), var(--crema));
      transition:width 220ms ease;
    }}
    .gate-actions {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
      align-items:center;
    }}

    /* Hero */
    .hero {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:5px solid var(--rust);
      border-radius:8px;
      padding:24px 26px;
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
      font-size:clamp(1.6rem,3.1vw,2.3rem);
      line-height:1.16;
      margin:0 0 10px;
      color:var(--ink);
    }}
    .hero__lede {{
      font-size:1rem;
      color:var(--muted);
      max-width:76ch;
      margin:0 0 18px;
    }}
    .stat-strip {{
      display:grid;
      grid-template-columns:repeat(auto-fit,minmax(160px,1fr));
      gap:12px;
    }}
    .stat-box {{
      background:var(--sand);
      border:1px solid var(--line);
      border-radius:6px;
      padding:11px 14px;
    }}
    .stat-box__val {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.55rem;
      line-height:1.1;
      color:var(--ink);
    }}
    .stat-box__lbl {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--muted);
      margin-top:4px;
    }}

    /* Section Head */
    .sec-head {{
      display:flex;
      flex-wrap:wrap;
      align-items:baseline;
      justify-content:space-between;
      gap:8px 16px;
      margin:0 0 14px;
    }}
    .sec-head h2 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.42rem;
      margin:0;
      color:var(--ink);
    }}
    .sec-head__note {{
      font-size:0.88rem;
      color:var(--muted);
      margin:0;
    }}

    /* 10-Repo Grid */
    .repo-grid {{
      display:grid;
      grid-template-columns:repeat(2,minmax(0,1fr));
      gap:16px;
    }}
    .repo-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 20px;
      display:flex;
      flex-direction:column;
      gap:12px;
      transition:border-color 160ms ease, box-shadow 160ms ease;
    }}
    .repo-card.is-signed {{
      border-color:var(--rust);
      border-left:5px solid var(--rust);
      box-shadow:0 3px 12px rgba(58,46,38,0.08);
    }}
    .repo-card__head {{
      display:flex;
      align-items:flex-start;
      justify-content:space-between;
      gap:10px;
    }}
    .repo-card__title-wrap {{
      display:flex;
      align-items:baseline;
      gap:9px;
      min-width:0;
    }}
    .repo-card__num {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
      font-weight:600;
      color:var(--rust);
      flex-shrink:0;
    }}
    .repo-card h3 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.15rem;
      line-height:1.22;
      margin:0;
      color:var(--ink);
    }}
    .status-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      padding:3px 9px;
      border-radius:999px;
      background:var(--sand);
      border:1px solid var(--line);
      color:var(--espresso);
      white-space:nowrap;
      flex-shrink:0;
    }}
    .repo-card.is-signed .status-pill {{
      background:var(--rust);
      border-color:var(--rust);
      color:var(--paper);
    }}

    /* Meta & Artifact Pills */
    .meta-row {{
      display:flex;
      flex-wrap:wrap;
      gap:6px;
      align-items:center;
    }}
    .sha-chip {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      padding:3px 8px;
      border-radius:4px;
      background:var(--espresso);
      color:var(--crema);
      cursor:help;
    }}
    .meta-chip {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      padding:3px 8px;
      border-radius:4px;
      background:var(--sand);
      border:1px solid var(--line);
      color:var(--ink);
    }}
    .art-row {{
      display:flex;
      flex-wrap:wrap;
      gap:5px;
    }}
    .art-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      padding:2px 7px;
      border-radius:4px;
    }}
    .art-pill--ok {{
      background:var(--page);
      border:1px solid var(--line);
      color:var(--espresso);
    }}
    .art-pill--miss {{
      background:transparent;
      border:1px dashed var(--line);
      color:var(--muted);
    }}

    /* Links & Buttons */
    .links-block {{
      display:flex;
      flex-direction:column;
      gap:6px;
    }}
    .block-lbl {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      text-transform:uppercase;
      letter-spacing:0.07em;
      color:var(--muted);
      padding:0;
      margin:0;
    }}
    .btn-row {{
      display:flex;
      flex-wrap:wrap;
      gap:6px;
    }}
    .btn {{
      display:inline-flex;
      align-items:center;
      justify-content:center;
      min-height:32px;
      padding:4px 10px;
      border-radius:5px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.73rem;
      text-decoration:none;
      border:1px solid var(--line);
      background:var(--page);
      color:var(--ink);
      cursor:pointer;
      transition:border-color 140ms ease, background 140ms ease, color 140ms ease;
    }}
    .btn:hover {{
      border-color:var(--rust);
      color:var(--rust);
    }}
    .btn--missing {{
      background:transparent;
      border-style:dashed;
      color:var(--muted);
      cursor:default;
    }}
    .btn--missing:hover {{
      border-color:var(--line);
      color:var(--muted);
    }}
    .btn--crema {{
      background:var(--crema);
      border-color:var(--crema);
      color:var(--ink);
      font-weight:600;
      min-height:38px;
      padding:6px 14px;
    }}
    .btn--crema:hover {{
      background:var(--paper);
      border-color:var(--paper);
      color:var(--ink);
    }}
    .btn--ghost-light {{
      background:transparent;
      border-color:rgba(227,185,143,0.55);
      color:var(--paper);
      min-height:38px;
      padding:6px 14px;
    }}
    .btn--ghost-light:hover {{
      background:rgba(251,248,242,0.12);
      border-color:var(--paper);
      color:var(--paper);
    }}

    /* Checkboxes */
    .checks-block {{
      border:1px solid var(--line);
      border-radius:6px;
      background:var(--page);
      padding:10px 12px;
      margin:0;
      display:flex;
      flex-direction:column;
      gap:8px;
    }}
    .chk-row {{
      display:flex;
      align-items:center;
      gap:9px;
      font-size:0.9rem;
      color:var(--ink);
      cursor:pointer;
      user-select:none;
    }}
    .chk-row input[type="checkbox"] {{
      width:18px;
      height:18px;
      margin:0;
      accent-color:var(--rust);
      cursor:pointer;
      flex-shrink:0;
    }}

    /* Reviewer Note */
    .note-block {{
      display:flex;
      flex-direction:column;
      gap:5px;
    }}
    .note-input {{
      width:100%;
      padding:8px 10px;
      border:1.5px solid var(--line);
      border-radius:5px;
      background:var(--page);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      font-size:0.88rem;
    }}
    .note-input:focus {{
      outline:2px solid var(--rust);
      outline-offset:1px;
      border-color:var(--rust);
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

    @media (max-width:820px) {{
      .repo-grid {{ grid-template-columns:1fr; }}
    }}
    @media (max-width:600px) {{
      .wrap {{ padding:16px 12px 48px; }}
      .gate-banner {{ padding:15px 14px; }}
      .hero {{ padding:18px 16px; }}
      .repo-card {{ padding:15px 14px; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · Human Review Gate</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html">14-Site Explorer</a>
      <a href="wall-map.html">Wall Map</a>
      <a href="patents-explorer.html">Patents</a>
      <a href="master-whitepaper.html">Whitepaper</a>
      <a href="master-keynote.html">Keynote Deck</a>
      <a href="conference-kit.html">Print Kit</a>
      <a href="review-gate.html" class="active">Review Gate</a>
      <a href="status.html">Status</a>
      <a href="fleet.html">Course Hub</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="gate-banner" aria-label="Release gate status and controls">
      <div class="gate-banner__top">
        <div class="gate-flags">
          <span class="flag-pill flag-pill--rust">review_status: "draft_awaiting_meaning_review"</span>
          <span class="flag-pill">claims_allowed: false</span>
          <span class="flag-pill s2s-num">Scanned: {esc(scanned_at)}</span>
        </div>
        <div class="gate-actions">
          <button type="button" class="btn btn--crema" id="btn-export">Export Meaning-Review Ledger (JSON)</button>
          <button type="button" class="btn btn--ghost-light" id="btn-reset">Reset Local Checks</button>
        </div>
      </div>
      <div class="gate-progress">
        <p class="gate-progress__text"><strong id="signed-count" class="s2s-num">0</strong> of {len(records)} Repositories Signed Off Locally</p>
        <span class="flag-pill s2s-num" id="checks-total">0 / {len(records) * 3} individual checks complete</span>
      </div>
      <div class="gate-bar" role="progressbar" aria-valuemin="0" aria-valuemax="{len(records)}" aria-valuenow="0" id="gate-bar">
        <div class="gate-bar__fill" id="gate-bar-fill"></div>
      </div>
    </section>

    <section class="hero" aria-labelledby="gate-title">
      <p class="eyebrow">Sense-to-Silicon Source &amp; Meaning Verification · Pure Static · Saved Locally</p>
      <h1 id="gate-title">Human Meaning-Review &amp; Source-Verification Dashboard</h1>
      <p class="hero__lede">Every file fingerprint, chapter count, pinned source tally, and page check below is computed directly from the {len(records)} repositories on disk. Open each live site, verify the plain-English meaning and underlying numbers, record your sign-off locally in this browser, and export a timestamped JSON ledger when ready.</p>
      <div class="stat-strip">
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{len(records)}</div>
          <div class="stat-box__lbl">Repositories Scanned</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{total_chapters}</div>
          <div class="stat-box__lbl">Verified Chapters</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{total_sources}</div>
          <div class="stat-box__lbl">Pinned Source Files</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val s2s-num">{total_pdfs}</div>
          <div class="stat-box__lbl">Print Copies Found</div>
        </div>
      </div>
    </section>

    <section aria-labelledby="repos-title">
      <div class="sec-head">
        <h2 id="repos-title">{len(records)} Repositories — File Fingerprints &amp; Human Sign-Off</h2>
        <p class="sec-head__note">Hover any SHA-256 badge to inspect the full 64-character hash of its main Markdown source file.</p>
      </div>
      <div class="repo-grid" id="repo-grid">
{cards_html}
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <span>Sense-to-Silicon Research Atlas · Human Meaning-Review Gate</span>
    <span><a href="index.html">Themes</a> · <a href="constellation.html">14-Site Explorer</a> · <a href="patents-explorer.html">Patents</a> · <a href="conference-kit.html">Print Kit</a> · <a href="status.html">Status</a></span>
  </footer>

  <script id="s2s-review-seed" type="application/json">{export_json}</script>
  <script>
  (function () {{
    var STORAGE_KEY = 's2s_meaning_review_gate_v1';
    var seedEl = document.getElementById('s2s-review-seed');
    var repos = seedEl ? JSON.parse(seedEl.textContent) : [];

    function loadState() {{
      try {{
        var raw = localStorage.getItem(STORAGE_KEY);
        return raw ? JSON.parse(raw) : {{}};
      }} catch (err) {{
        return {{}};
      }}
    }}

    function saveState(state) {{
      try {{
        localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      }} catch (err) {{
        // Storage unavailable; keep working in memory
      }}
    }}

    var state = loadState();

    function ensureRepoState(repo) {{
      if (!state[repo]) {{
        state[repo] = {{ meaning: false, sources: false, claims: false, note: '' }};
      }}
      return state[repo];
    }}

    function renderAll() {{
      var signedRepos = 0;
      var checkedTotal = 0;

      repos.forEach(function (r) {{
        var rec = ensureRepoState(r.repo);
        var card = document.querySelector('.repo-card[data-repo="' + r.repo + '"]');
        if (!card) return;

        var checks = ['meaning', 'sources', 'claims'];
        var cardChecks = 0;
        checks.forEach(function (k) {{
          var cb = card.querySelector('input[type="checkbox"][data-check="' + k + '"]');
          if (cb) cb.checked = Boolean(rec[k]);
          if (rec[k]) {{
            cardChecks += 1;
            checkedTotal += 1;
          }}
        }});

        var noteInput = card.querySelector('input[data-note]');
        if (noteInput && noteInput.value !== (rec.note || '')) {{
          noteInput.value = rec.note || '';
        }}

        var signed = cardChecks === 3;
        if (signed) signedRepos += 1;
        card.classList.toggle('is-signed', signed);

        var pill = card.querySelector('[data-status-pill]');
        if (pill) {{
          pill.textContent = signed ? 'Signed Off Locally' : (cardChecks + ' / 3 checks');
        }}
      }});

      var countEl = document.getElementById('signed-count');
      if (countEl) countEl.textContent = String(signedRepos);

      var totalEl = document.getElementById('checks-total');
      if (totalEl) totalEl.textContent = checkedTotal + ' / ' + (repos.length * 3) + ' individual checks complete';

      var bar = document.getElementById('gate-bar');
      var fill = document.getElementById('gate-bar-fill');
      if (bar) bar.setAttribute('aria-valuenow', String(signedRepos));
      if (fill) fill.style.width = ((signedRepos / Math.max(1, repos.length)) * 100).toFixed(1) + '%';
    }}

    document.addEventListener('change', function (e) {{
      var t = e.target;
      if (!t || !t.matches('input[type="checkbox"][data-repo][data-check]')) return;
      var rec = ensureRepoState(t.getAttribute('data-repo'));
      rec[t.getAttribute('data-check')] = Boolean(t.checked);
      saveState(state);
      renderAll();
    }});

    document.addEventListener('input', function (e) {{
      var t = e.target;
      if (!t || !t.matches('input[data-repo][data-note]')) return;
      var rec = ensureRepoState(t.getAttribute('data-repo'));
      rec.note = t.value;
      saveState(state);
    }});

    var btnExport = document.getElementById('btn-export');
    if (btnExport) {{
      btnExport.addEventListener('click', function () {{
        var now = new Date();
        var signedCount = 0;
        var entries = repos.map(function (r) {{
          var rec = ensureRepoState(r.repo);
          var signedOff = Boolean(rec.meaning && rec.sources && rec.claims);
          if (signedOff) signedCount += 1;
          return {{
            num: r.num,
            repo: r.repo,
            label: r.label,
            live_base: r.live_base,
            canonical_md: r.canonical_md,
            sha256: r.sha256,
            chapters: r.chapters,
            source_dir: r.source_dir,
            source_count: r.source_count,
            standard_presence: r.standard_presence,
            pdf_count: r.pdf_count,
            checks: {{
              plain_english_meaning_checked: Boolean(rec.meaning),
              primary_sources_and_numbers_checked: Boolean(rec.sources),
              approved_for_public_claims: Boolean(rec.claims)
            }},
            signed_off_locally: signedOff,
            reviewer_note: rec.note || ''
          }};
        }});

        var payload = {{
          exported_at: now.toISOString(),
          review_status: signedCount === repos.length ? 'locally_signed_off_pending_commit' : 'draft_awaiting_meaning_review',
          claims_allowed: false,
          signed_off_repositories: signedCount,
          total_repositories: repos.length,
          repositories: entries
        }};

        var blob = new Blob([JSON.stringify(payload, null, 2)], {{ type: 'application/json' }});
        var url = URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url;
        a.download = 'meaning-review-ledger.json';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(function () {{ URL.revokeObjectURL(url); }}, 1000);
      }});
    }}

    var btnReset = document.getElementById('btn-reset');
    if (btnReset) {{
      btnReset.addEventListener('click', function () {{
        state = {{}};
        try {{ localStorage.removeItem(STORAGE_KEY); }} catch (err) {{}}
        renderAll();
      }});
    }}

    renderAll();
  }})();
  </script>
</body>
</html>
"""


def main() -> None:
    scanned_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    records = [scan_repo(spec) for spec in SITES]
    html_text = build_html(records, scanned_at)
    OUT_PATH.write_text(html_text, encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(html_text):,} bytes) covering {len(records)} repositories.")
    for r in records:
        print(
            f"  {r['num']} {r['repo']:66s} sha={r['sha16']} ch={r['chapters']:2d} "
            f"src={r['source_count']:3d} ({r['source_dir']}) pdfs={r['pdf_count']}"
        )


if __name__ == "__main__":
    main()
