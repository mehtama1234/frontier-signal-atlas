#!/usr/bin/env python3
"""Build the Sense-to-Silicon Executive Briefings & Deep Guides download hub at site/press-kit.html."""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SITE_DIR = ROOT / "site"

LIMIT_LABELS = {
    "information": "Missing Facts",
    "waiting_or_movement": "Memory & Wire Wait",
    "feedback_or_delay": "Late Feedback",
    "sample_support": "Scarce Real Examples",
    "boundary_constraint": "Hard Physical or Safety Ceiling",
    "incentive_or_proxy_gap": "Loose Scorecard vs. Real Goal",
}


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
            f"<td><a href='decks/{esc(slug)}.html'><strong>{esc(d['title'])}</strong></a>"
            f"<div class='sub'>{esc(d.get('subtitle', ''))}</div></td>"
            f"<td>{esc(d.get('audience', ''))}</td>"
            f"<td><a class='pill' href='pdf/decks/{esc(slug)}.pdf' target='_blank' rel='noopener'>PDF</a> "
            f"<a class='pill' href='pptx/decks/{esc(slug)}.pptx' download>PowerPoint</a></td>"
            f"</tr>"
        )

    wp_rows = []
    for w in wps:
        slug = w["slug"]
        lim = LIMIT_LABELS.get(w.get("fundamental_limit", ""), w.get("fundamental_limit", "").replace("_", " ").title())
        wp_rows.append(
            f"<tr>"
            f"<td><a href='whitepapers/{esc(slug)}.html'><strong>{esc(w['title'])}</strong></a>"
            f"<div class='sub'>{esc(w.get('subtitle', ''))}</div></td>"
            f"<td><span class='tag'>{esc(lim)}</span></td>"
            f"<td><a class='pill' href='pdf/whitepapers/{esc(slug)}.pdf' target='_blank' rel='noopener'>Read PDF</a></td>"
            f"</tr>"
        )

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Why Modern AI Stalls in the Real World · Briefings &amp; Deep Guides</title>
<meta name="description" content="Visual briefings and deep guides explaining why AI chips sit idle, why loose scorecards get gamed, why rigid robots jam, and what actually fixes each bottleneck." />
<link rel="stylesheet" href="house-kit/fonts.css" />
<link rel="stylesheet" href="house-kit/tokens.css" />
<style>
  :root {{ --page:#f4ede1; --card:#fbf8f2; --sand:#ece3d3; --line:#dccfba; --ink:#211a16; --mute:#54493f; --rust:#9b4019; }}
  body {{ margin:0; background:var(--page); color:var(--ink); font-family:"Inter Tight",Inter,-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; line-height:1.58; }}
  main {{ max-width:1080px; margin:0 auto; padding:2.4rem 1.25rem 4rem; }}
  h1,h2 {{ font-family:"Fraunces","Source Serif 4",Georgia,serif; margin-top:0; font-weight:600; }}
  h1 {{ font-size:2.2rem; line-height:1.18; margin-bottom:0.65rem; max-width:26ch; }}
  h2 {{ font-size:1.35rem; margin:2.2rem 0 0.75rem; }}
  .eyebrow {{ text-transform:uppercase; letter-spacing:0.12em; font-family:"JetBrains Mono",ui-monospace,monospace; font-size:0.74rem; font-weight:600; color:var(--rust); }}
  .lede {{ color:var(--mute); max-width:68ch; font-size:1.05rem; margin-bottom:1.6rem; }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:0.75rem 1.1rem; overflow-x:auto; }}
  table {{ width:100%; border-collapse:collapse; font-size:0.93rem; }}
  th,td {{ text-align:left; padding:0.8rem 0.65rem; border-bottom:1px solid var(--sand); vertical-align:top; }}
  th {{ font-family:"JetBrains Mono",ui-monospace,monospace; font-size:0.72rem; text-transform:uppercase; letter-spacing:0.08em; color:var(--mute); }}
  .sub {{ font-size:0.84rem; color:var(--mute); margin-top:3px; line-height:1.45; }}
  a {{ color:var(--ink); text-decoration:none; }}
  a:hover {{ color:var(--rust); text-decoration:underline; }}
  .pill {{ display:inline-block; padding:0.32rem 0.72rem; border-radius:999px; border:1px solid var(--line); background:var(--sand); font-size:0.8rem; font-weight:600; margin:2px 4px 2px 0; white-space:nowrap; }}
  .pill:hover {{ border-color:var(--rust); color:var(--rust); text-decoration:none; }}
  .tag {{ display:inline-block; padding:0.2rem 0.55rem; border-radius:6px; background:var(--sand); color:var(--ink); font-size:0.78rem; font-weight:600; white-space:nowrap; }}
  nav {{ display:flex; gap:0.65rem; flex-wrap:wrap; margin-bottom:1.6rem; }}
  footer {{ margin-top:2.2rem; font-size:0.82rem; color:var(--mute); }}
</style>
</head>
<body>
<main>
  <nav>
    <a class="pill" href="index.html">Home</a>
    <a class="pill" href="decks.html">Visual Briefings</a>
    <a class="pill" href="whitepapers.html">Deep Guides</a>
    <a class="pill" href="opportunities-radar.html">2027–2031 Outlook</a>
  </nav>
  <p class="eyebrow">First-Principles Briefings &amp; Deep Guides</p>
  <h1>Why Modern AI Stalls in the Real World — And What Actually Fixes It</h1>
  <p class="lede">Fast chips sit idle waiting on memory wires. Loose scorecards get gamed when models try harder. Rigid robots jam on millimeter bumps, and polite prompts fail against hidden text traps. Every briefing and deep guide below traces one real breakdown straight to the physical or logical limit behind it.</p>

  <h2>Visual Briefings (Widescreen PDF &amp; Editable PowerPoint)</h2>
  <div class="card">
    <table>
      <thead><tr><th>What You Will Learn</th><th>For</th><th>Download</th></tr></thead>
      <tbody>{"".join(deck_rows)}</tbody>
    </table>
  </div>

  <h2>Deep Guides (Full Cause-and-Effect &amp; Worked Examples)</h2>
  <div class="card">
    <table>
      <thead><tr><th>Core Question &amp; Insight</th><th>Underlying Limit</th><th>Download</th></tr></thead>
      <tbody>{"".join(wp_rows)}</tbody>
    </table>
  </div>
  <footer>Working drafts awaiting final human review before external citation.</footer>
</main>
</body>
</html>
"""
    from plain_text_rewriter import rewrite_html_visible

    out = SITE_DIR / "press-kit.html"
    out.write_text(rewrite_html_visible(page), encoding="utf-8")
    print(f"build_press_kit: wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
