#!/usr/bin/env python3
"""Build a single Coffee & Cream Conference & Investor Press Kit download hub at site/press-kit.html."""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SITE_DIR = ROOT / "site"


def esc(val: str) -> str:
    return html.escape(str(val or ""), quote=True)


def main() -> int:
    wps = json.loads((DATA_DIR / "whitepapers.json").read_text(encoding="utf-8"))["whitepapers"]
    decks = json.loads((DATA_DIR / "decks.json").read_text(encoding="utf-8"))["decks"]

    deck_rows = []
    for d in decks:
        slug = d["slug"]
        deck_rows.append(
            f"<tr>"
            f"<td><strong>{esc(d['code'])}</strong></td>"
            f"<td><a href='decks/{esc(slug)}.html'><strong>{esc(d['title'])}</strong></a><div class='sub'>{esc(d['audience'])}</div></td>"
            f"<td>{d['slide_count']} slides · {d['duration_min']} min</td>"
            f"<td><a class='pill' href='pdf/decks/{esc(slug)}.pdf' target='_blank' rel='noopener'>16:9 Vector PDF</a> "
            f"<a class='pill' href='pptx/decks/{esc(slug)}.pptx' download>PowerPoint (.pptx)</a></td>"
            f"</tr>"
        )

    wp_rows = []
    for w in wps:
        slug = w["slug"]
        wp_rows.append(
            f"<tr>"
            f"<td><strong>{esc(w['code'])}</strong></td>"
            f"<td><a href='whitepapers/{esc(slug)}.html'><strong>{esc(w['title'])}</strong></a><div class='sub'>{esc(w['subtitle'])}</div></td>"
            f"<td><code>{esc(w['fundamental_limit'])}</code></td>"
            f"<td><a class='pill' href='pdf/whitepapers/{esc(slug)}.pdf' target='_blank' rel='noopener'>Vector PDF</a></td>"
            f"</tr>"
        )

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Conference &amp; Investor Press Kit · Frontier Signal Atlas</title>
<meta name="description" content="Download all {len(decks)} 16:9 Coffee &amp; Cream presentation decks (PDF + editable PowerPoint) and {len(wps)} plain-language first-principles whitepapers." />
<meta property="og:title" content="Frontier Signal Atlas — Conference &amp; Investor Press Kit" />
<meta property="og:description" content="{len(wps)} Plain-Language Whitepapers + {len(decks)} Conference &amp; Startup Landscape Decks (16:9 PDF &amp; editable PowerPoint)." />
<style>
  :root {{ --bg:#faf6f0; --paper:#fffdf9; --ink:#2c221e; --muted:#5c4e45; --border:#d5c7b4; --accent:#b85d3b; --sand:#efe7dc; }}
  body {{ margin:0; background:var(--bg); color:var(--ink); font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; line-height:1.55; }}
  main {{ max-width:1080px; margin:0 auto; padding:2.2rem 1.25rem 4rem; }}
  h1,h2 {{ font-family:Georgia,serif; margin-top:0; }}
  h1 {{ font-size:2rem; line-height:1.2; margin-bottom:0.5rem; }}
  h2 {{ font-size:1.35rem; margin:2rem 0 0.75rem; }}
  .eyebrow {{ text-transform:uppercase; letter-spacing:0.08em; font-size:0.75rem; font-weight:700; color:var(--accent); }}
  .lede {{ color:var(--muted); max-width:74ch; margin-bottom:1.25rem; }}
  .banner {{ background:var(--sand); border:1px solid var(--border); border-radius:10px; padding:0.9rem 1.1rem; margin:1rem 0 1.6rem; font-size:0.92rem; }}
  .card {{ background:var(--paper); border:1px solid var(--border); border-radius:12px; padding:1rem 1.1rem; overflow-x:auto; }}
  table {{ width:100%; border-collapse:collapse; font-size:0.92rem; }}
  th,td {{ text-align:left; padding:0.7rem 0.6rem; border-bottom:1px solid #ece3d6; vertical-align:top; }}
  th {{ font-size:0.78rem; text-transform:uppercase; letter-spacing:0.06em; color:var(--muted); }}
  .sub {{ font-size:0.82rem; color:var(--muted); margin-top:2px; }}
  a {{ color:var(--ink); text-decoration:none; }}
  a:hover {{ color:var(--accent); text-decoration:underline; }}
  .pill {{ display:inline-block; padding:0.32rem 0.68rem; border-radius:999px; border:1px solid var(--border); background:var(--sand); font-size:0.8rem; font-weight:600; margin:2px 4px 2px 0; white-space:nowrap; }}
  .pill:hover {{ border-color:var(--accent); color:var(--accent); text-decoration:none; }}
  nav {{ display:flex; gap:0.75rem; flex-wrap:wrap; margin-bottom:1.4rem; font-size:0.88rem; }}
</style>
</head>
<body>
<main>
  <nav>
    <a class="pill" href="index.html">Atlas Home</a>
    <a class="pill" href="decks.html">Interactive Decks</a>
    <a class="pill" href="whitepapers.html">Whitepapers</a>
    <a class="pill" href="opportunities-radar.html">2027–2031 Opportunity Radar</a>
  </nav>
  <p class="eyebrow">Conference, Investor &amp; Enterprise Distribution Kit</p>
  <h1>Frontier Signal Atlas — Press &amp; Presentation Kit</h1>
  <p class="lede">Every whitepaper and 16:9 slide deck below is written in plain everyday words (zero jargon, zero clichés, zero analogies), paired with handcrafted house-style diagrams, WIPO patent and venture data, 3–5 year outlooks, and commercial whitespace maps.</p>
  <div class="banner"><strong>Governance Notice:</strong> All source-pinned briefs and decks remain at <code>review_status: draft_awaiting_meaning_review</code> (<code>claims_allowed: false</code>) until human Meaning Review is completed.</div>

  <h2>1. Presentation Decks ({len(decks)} Decks · 16:9 Vector PDF &amp; Editable PowerPoint)</h2>
  <div class="card">
    <table>
      <thead><tr><th>Code</th><th>Deck &amp; Audience</th><th>Format</th><th>Download</th></tr></thead>
      <tbody>{"".join(deck_rows)}</tbody>
    </table>
  </div>

  <h2>2. First-Principles Whitepapers ({len(wps)} Guides · Vector PDF)</h2>
  <div class="card">
    <table>
      <thead><tr><th>Code</th><th>Whitepaper</th><th>Hard Limit</th><th>Download</th></tr></thead>
      <tbody>{"".join(wp_rows)}</tbody>
    </table>
  </div>
</main>
</body>
</html>
"""
    out = SITE_DIR / "press-kit.html"
    out.write_text(page, encoding="utf-8")
    print(f"build_press_kit: wrote {out} ({len(decks)} decks + {len(wps)} whitepapers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
