#!/usr/bin/env python3
"""Ensure EVERY canonical Markdown document (`content/canonical/00..09*.md`) has BOTH:
  - A full Sense-to-Silicon styled Whitepaper (`whitepapers/*.md` + `site/whitepapers/*.html`)
  - A full Sense-to-Silicon styled Slide Deck (`decks/*.md` + `site/decks/*.html`)
and embed the handcrafted Sense-to-Silicon 2.5D architectural plates (`diag_s2s_wp00..09.svg`)
across the Home Landing Page, Whitepapers, and Slide Decks.

All prose is parsed directly from `content/canonical/*.md` (zero procedural filler, zero jargon,
zero internal counts, `review_status: draft_awaiting_meaning_review`, `claims_allowed: false`).
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANON = ROOT / "content" / "canonical"
WP_DIR = ROOT / "whitepapers"
DECK_DIR = ROOT / "decks"
SITE = ROOT / "site"

WALL_HUMAN = {
    "information": "Missing Facts",
    "waiting_or_movement": "Waiting on Wires",
    "feedback_or_delay": "Slow Feedback",
    "sample_support": "Missing Rare Cases",
    "boundary_constraint": "Hard Safety & Physics Rules",
    "incentive_or_proxy_gap": "Wrong Scorecard",
}


def esc(s: str) -> str:
    return html.escape(str(s or ""), quote=True)


def md_inline(s: str) -> str:
    s = esc(s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def parse_canonical_md(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    meta = {}
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) >= 3:
            for line in parts[1].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = parts[2].strip()

    title_m = re.search(r"^#\s+(.+)$", body, re.M)
    title = title_m.group(1).strip() if title_m else path.stem
    sub_m = re.search(r"^>\s+(.+)$", body, re.M)
    subtitle = sub_m.group(1).strip() if sub_m else ""

    sections = []
    chunks = re.split(r"(?m)^##\s+", body)
    for ch in chunks[1:]:
        lines = ch.splitlines()
        h2 = lines[0].strip()
        sec_body = "\n".join(lines[1:]).strip()
        # Strip HTML comment markers like <!-- section:core -->
        sec_body = re.sub(r"<!--.*?-->", "", sec_body, flags=re.S).strip()
        # Extract italic subhead if first line is *...*
        subhead = ""
        body_lines = sec_body.splitlines()
        if body_lines and re.fullmatch(r"\*[^*]+\*", body_lines[0].strip()):
            subhead = body_lines[0].strip().strip("*")
            sec_body = "\n".join(body_lines[1:]).strip()
        sections.append({"heading": h2, "subhead": subhead, "body": sec_body})

    return {
        "meta": meta,
        "title": title,
        "subtitle": subtitle,
        "sections": sections,
        "raw_body": body,
    }


def render_md_body_html(text: str) -> str:
    out = []
    in_ul = False
    in_ol = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line == "*Draft under human review.*":
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if in_ol:
                out.append("</ol>")
                in_ol = False
            continue
        if re.match(r"^\d+\.\s+", line):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            item = re.sub(r"^\d+\.\s+", "", line)
            out.append(f"<li>{md_inline(item)}</li>")
        elif line.startswith("- "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{md_inline(line[2:])}</li>")
        elif line.startswith("### "):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if in_ol:
                out.append("</ol>")
                in_ol = False
            out.append(f"<h3>{md_inline(line[4:])}</h3>")
        else:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if in_ol:
                out.append("</ol>")
                in_ol = False
            out.append(f"<p>{md_inline(line)}</p>")
    if in_ul:
        out.append("</ul>")
    if in_ol:
        out.append("</ol>")
    return "\n".join(out)


def build_wp09() -> None:
    src = CANON / "09-startup-sota-and-patents.md"
    doc = parse_canonical_md(src)
    slug = "wp-09-startup-moats-patents-and-open-gaps"
    wall = WALL_HUMAN.get(doc["meta"].get("fundamental_limit", ""), "Hard Safety & Physics Rules")

    # 1. Write canonical Markdown whitepaper
    md_out = WP_DIR / f"{slug}.md"
    md_out.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

    # 2. Write Sense-to-Silicon styled HTML whitepaper
    sec_html = []
    for sec in doc["sections"]:
        sub = f'<p class="lede" style="font-style:italic;color:var(--mute);margin-top:-0.25rem;">{esc(sec["subhead"])}</p>' if sec["subhead"] else ""
        sec_html.append(
            f'<section class="panel" style="margin-bottom:1.25rem;">'
            f'<h2>{esc(sec["heading"])}</h2>{sub}{render_md_body_html(sec["body"])}</section>'
        )

    plate_html = (
        '<figure class="s2s-plate-wrap" style="margin:1.5rem 0;">'
        '<img src="../assets/diagrams/diag_s2s_wp09.svg" '
        'alt="Physical Safety Caps, Failure Logs and Chip Layouts Protect Real Margins" '
        'style="width:100%;height:auto;border-radius:10px;border:1px solid #dccfba;display:block;"/>'
        '<figcaption style="font-size:0.86rem;color:#54493f;margin-top:0.5rem;">'
        'Sense-to-Silicon Architectural Plate: Thin wrappers over rented models race to zero margin; '
        'closed loops anchored in physical limits, private failure logs, and granted patents compound.'
        '</figcaption></figure>'
    )

    page_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(doc['title'])} · Frontier Signal Atlas</title>
  <link rel="stylesheet" href="../style.css" />
  <link rel="stylesheet" href="../signal-desk-theme.css" />
  <link rel="stylesheet" href="../assets/s2s-editorial.css" />
  <script defer src="../cmd-palette.js"></script>
</head>
<body>
  <header class="topbar">
    <a class="brand" href="../index.html">Frontier Signal Atlas</a>
    <nav class="nav">
      <a href="../index.html">Overview</a>
      <a href="../whitepapers.html" class="active">Whitepapers</a>
      <a href="../decks.html">Slide Decks</a>
      <a href="../startup-landscape.html">Startups &amp; Patents</a>
      <a href="../prototypes.html">Prototypes</a>
    </nav>
  </header>
  <section class="hero">
    <div class="hero-inner">
      <p class="eyebrow">Whitepaper · {esc(wall)}</p>
      <h1>{esc(doc['title'])}</h1>
      <p class="lede">{esc(doc['subtitle'])}</p>
      <div style="display:flex;flex-wrap:wrap;gap:0.6rem;margin-top:1rem;">
        <a class="pill active" href="../decks/deck-07-research-frontier-startup-landscape-and-whitespace.html">Open Companion Slide Deck</a>
        <a class="pill" href="../whitepapers.html">&larr; All Whitepapers</a>
        <button class="pill" onclick="window.print()" style="cursor:pointer;">Print / Save PDF</button>
      </div>
    </div>
  </section>
  <main class="wrap">
    {plate_html}
    {''.join(sec_html)}
  </main>
  <footer>Frontier Signal Atlas · Research draft awaiting human review.</footer>
</body>
</html>
"""
    (SITE / "whitepapers" / f"{slug}.html").write_text(page_html, encoding="utf-8")

    # Add wp-09 to whitepapers/INDEX.md if missing
    wp_idx = WP_DIR / "INDEX.md"
    idx_txt = wp_idx.read_text(encoding="utf-8")
    if slug not in idx_txt:
        idx_txt = idx_txt.rstrip() + f"\n| [{doc['title']}]({slug}.md) | {wall} | Startup Moats, Physical Caps & Patents |\n"
        wp_idx.write_text(idx_txt, encoding="utf-8")

    # Add wp-09 card to site/whitepapers.html if missing
    wp_hub = SITE / "whitepapers.html"
    hub_txt = wp_hub.read_text(encoding="utf-8")
    if slug not in hub_txt:
        card_html = (
            f'<article class="card"><div class="eyebrow">{esc(wall)}</div>'
            f'<h3><a href="whitepapers/{slug}.html">{esc(doc["title"])}</a></h3>'
            f'<p>{esc(doc["subtitle"])}</p>'
            f'<p style="margin-top:0.6rem;"><a class="pill active" href="whitepapers/{slug}.html">Read Whitepaper</a> '
            f'<a class="pill" href="decks/deck-07-research-frontier-startup-landscape-and-whitespace.html">Companion Deck</a></p>'
            f'</article>'
        )
        # Insert before closing </div> of the whitepapers card grid
        hub_txt = re.sub(r'(</article>\s*</div>\s*</section>)', r'</article>' + card_html + r'</div></section>', hub_txt, count=1)
        wp_hub.write_text(hub_txt, encoding="utf-8")
    print(f"Built canonical whitepaper: {slug}")


def build_canonical_deck(canon_file: str, deck_slug: str, wp_slug: str, plate_svg: str) -> dict:
    src = CANON / canon_file
    doc = parse_canonical_md(src)
    wall = WALL_HUMAN.get(doc["meta"].get("fundamental_limit", ""), "Hard Safety & Physics Rules")

    # Build clean standalone slides directly from canonical sections
    slides = [
        {
            "kicker": wall,
            "title": doc["title"],
            "subtitle": doc["subtitle"],
            "body_html": f'<p class="dv-opening">{esc(doc["subtitle"])}</p><p>Every claim below is written in plain everyday words and stays under human review until independently verified.</p>',
            "plate": f"../assets/diagrams/{plate_svg}",
        }
    ]
    for sec in doc["sections"]:
        slides.append(
            {
                "kicker": wall,
                "title": sec["heading"],
                "subtitle": sec["subhead"],
                "body_html": render_md_body_html(sec["body"]),
                "plate": "",
            }
        )

    # 1. Write decks/<deck_slug>.md
    md_lines = [f"# {doc['title']}", "", f"> {doc['subtitle']}", ""]
    for i, sl in enumerate(slides, 1):
        md_lines.append("---")
        md_lines.append(f"## {i}. {sl['title']}")
        if sl["subtitle"]:
            md_lines.append(f"*{sl['subtitle']}*")
        md_lines.append("")
        if i == 1:
            md_lines.append(doc["subtitle"])
        else:
            md_lines.append(doc["sections"][i - 2]["body"])
        md_lines.append("")
    (DECK_DIR / f"{deck_slug}.md").write_text("\n".join(md_lines) + "\n*Draft under human review.*\n", encoding="utf-8")

    # 2. Write Sense-to-Silicon styled presenter HTML site/decks/<deck_slug>.html
    total = len(slides)
    blocks = []
    for i, sl in enumerate(slides, 1):
        fig_html = ""
        if sl["plate"]:
            fig_html = (
                f'<div class="dv-slide__fig"><figure class="hk-figure dv-fig">'
                f'<img src="{sl["plate"]}" alt="{esc(sl["title"])}" style="width:100%;height:auto;border-radius:8px;border:1px solid #dccfba;display:block;"/>'
                f'<figcaption class="hk-figplate"><b class="hk-figplate__n">PLATE</b>'
                f'<span class="hk-figplate__t">Sense-to-Silicon Architectural Scale Model &amp; Quantitative Comparison</span>'
                f'</figcaption></figure></div>'
            )
        acts = (
            f'<p class="dv-acts"><a class="dv-btn" href="#s2">Next slide</a>'
            f'<button class="dv-btn dv-btn--line" type="button" data-present hidden>Present full screen</button></p>'
            if i == 1 else
            (f'<p class="dv-acts"><a class="dv-btn" href="../whitepapers/{wp_slug}.html">Read the full whitepaper</a>'
             f'<a class="dv-btn dv-btn--line" href="../decks.html">All slide decks</a></p>' if i == total else "")
        )
        sub_html = f'<p class="dv-sub"><em>{esc(sl["subtitle"])}</em></p>' if sl["subtitle"] and i > 1 else ""
        h_tag = "h1" if i == 1 else "h2"
        h_cls = "dv-title" if i == 1 else "dv-h"
        blocks.append(f"""<section class="dv-slide{' dv-slide--first' if i == 1 else ''}{' dv-slide--wide' if not fig_html else ''}" id="s{i}" aria-labelledby="s{i}-h" data-slide>
  <div class="dv-slide__text">
    <p class="hk-kicker"><span>{esc(sl['kicker'])}</span><span>{i} / {total}</span></p>
    <{h_tag} id="s{i}-h" class="{h_cls}">{esc(sl['title'])}</{h_tag}>
    {sub_html}
    <div class="dv-md">{sl['body_html']}</div>
    {acts}
  </div>
  {fig_html}
</section>""")

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(doc['title'])}</title>
  <link rel="stylesheet" href="../house-kit/fonts.css" />
  <link rel="stylesheet" href="../house-kit/tokens.css" />
  <link rel="stylesheet" href="../house-site/site.css" />
  <link rel="stylesheet" href="../house-kit/components.css" />
  <link rel="stylesheet" href="../house-kit/premium.css" />
  <link rel="stylesheet" href="../house-site/decks.css" />
  <link rel="stylesheet" href="../assets/s2s-editorial.css" />
  <script src="../house-kit/premium.js" defer></script>
  <script src="../house-site/decks.js" defer></script>
</head>
<body class="dv-page">
  <a class="dv-skip" href="#s1">Skip to the first slide</a>
  <header class="dv-top">
    <a class="dv-top__back" href="../decks.html">&larr; All slide decks</a>
    <span class="dv-top__name">{esc(doc['title'])}</span>
    <span class="dv-top__end"><a class="dv-top__link" href="../whitepapers/{wp_slug}.html">Whitepaper</a></span>
  </header>
  <div class="dv-controls" data-controls hidden>
    <button class="dv-btn dv-btn--line" type="button" data-prev>Previous slide</button>
    <span class="dv-pos" data-pos aria-live="polite">1 / {total}</span>
    <button class="dv-btn dv-btn--line" type="button" data-next>Next slide</button>
    <button class="dv-btn dv-btn--line" type="button" data-exit>Show all slides</button>
  </div>
  <main class="dv-deck" id="deck">
    {''.join(blocks)}
  </main>
  <footer class="dv-foot"><p>Draft under human review. <a href="../whitepapers/{wp_slug}.html">Read the full whitepaper</a>.</p></footer>
</body>
</html>
"""
    (SITE / "decks" / f"{deck_slug}.html").write_text(html_doc, encoding="utf-8")
    print(f"Built canonical slide deck: {deck_slug} ({total} slides)")
    return {"slug": deck_slug, "title": doc["title"], "subtitle": doc["subtitle"], "wall": wall, "wp_slug": wp_slug}


def wire_decks_and_home(new_decks: list[dict]) -> None:
    # 1. Add new decks to decks/INDEX.md
    idx_path = DECK_DIR / "INDEX.md"
    idx_txt = idx_path.read_text(encoding="utf-8")
    for d in new_decks:
        if d["slug"] not in idx_txt:
            row = f"| [{d['title']}]({d['slug']}.md) | {d['wall']} |\n"
            idx_txt = idx_txt.replace("\n*Drafts under human review.*", f"\n{row}\n*Drafts under human review.*")
    idx_path.write_text(idx_txt, encoding="utf-8")

    # 2. Add new deck cards to site/decks.html under the tracks section
    hub = SITE / "decks.html"
    hub_txt = hub.read_text(encoding="utf-8")
    cards = []
    for d in new_decks:
        if d["slug"] not in hub_txt:
            cards.append(
                f'<li class="dv-card">'
                f'<p class="hk-kicker"><span>{esc(d["wall"])}</span></p>'
                f'<h3><a href="decks/{d["slug"]}.html">{esc(d["title"])}</a></h3>'
                f'<p>{esc(d["subtitle"])}</p>'
                f'<p class="dv-card__links"><a href="decks/{d["slug"]}.html">Open slides</a>'
                f'<a href="whitepapers/{d["wp_slug"]}.html">Read whitepaper</a></p></li>'
            )
    if cards:
        hub_txt = re.sub(
            r'(<section class="dv-sec" id="tracks".*?<ul class="dv-cards">)(.*?)(</ul>)',
            lambda m: m.group(1) + m.group(2) + "".join(cards) + m.group(3),
            hub_txt,
            count=1,
            flags=re.S,
        )
        hub.write_text(hub_txt, encoding="utf-8")

    # 3. Embed handcrafted Sense-to-Silicon master architectural plate on site/index.html
    home = SITE / "index.html"
    home_txt = home.read_text(encoding="utf-8")
    if "diag_s2s_wp00.svg" not in home_txt:
        plate_sec = (
            '<section class="panel" style="margin-bottom:1.4rem;">'
            '<p class="eyebrow">Handcrafted Architectural Scale Model</p>'
            '<h2 style="margin-top:0.2rem;">Why Bigger Models Cannot Bypass Six Physical and Logical Walls</h2>'
            '<figure class="s2s-plate-wrap" style="margin:0.9rem 0 0;">'
            '<img src="assets/diagrams/diag_s2s_wp00.svg" '
            'alt="Six Physical and Logical Walls Govern Every Live AI Failure" '
            'style="width:100%;height:auto;border-radius:10px;border:1px solid #dccfba;display:block;"/>'
            '<figcaption style="font-size:0.86rem;color:#54493f;margin-top:0.5rem;">'
            'Every production AI failure traces back to one of six concrete limits — and matching the fix directly to the active wall beats blind scaling.'
            '</figcaption></figure></section>'
        )
        home_txt = home_txt.replace('<main class="wrap">', '<main class="wrap">\n' + plate_sec, 1)
        home.write_text(home_txt, encoding="utf-8")
        print("Embedded Sense-to-Silicon master plate on site/index.html")


def main() -> int:
    build_wp09()
    new_decks = [
        build_canonical_deck(
            "05-alignment-interpretability-and-tool-safety.md",
            "deck-08-hard-tool-locks-for-live-ai-safety",
            "wp-05-alignment-interpretability-and-tool-safety",
            "diag_s2s_wp05.svg",
        ),
        build_canonical_deck(
            "07-strategic-agents-markets-and-collective-cascades.md",
            "deck-09-stopping-agent-crowd-cascades",
            "wp-07-strategic-agents-markets-and-collective-cascades",
            "diag_s2s_wp07.svg",
        ),
        build_canonical_deck(
            "08-information-convexity-causality-and-quorum-ops.md",
            "deck-10-slice-checks-and-majority-vote-logs",
            "wp-08-information-convexity-causality-and-quorum-ops",
            "diag_s2s_wp08.svg",
        ),
    ]
    wire_decks_and_home(new_decks)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
