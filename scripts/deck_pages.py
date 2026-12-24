#!/usr/bin/env python3
"""Site pages for every slide deck written in Markdown, so none of them shows as raw Markdown.

  decks/*.md       -> site/decks/text/<name>.html    (the presenter decks as text, and their list)
  docs/decks/*.md  -> site/decks/topics/<name>.html  (the Marp topic decks, and their list)

Also writes the presenter page for the earlier investor deck (no site build lists it any more).
Called by scripts/build_decks.py and by scripts/build_conference_kit.py after they write the Markdown,
so a clean rebuild of either leaves the pages in step. Standard library only.

The Markdown reader covers what the deck files use: front matter, '---' slide breaks, headings, paragraphs,
bold, italic, inline code, links, lists (nested, numbered, task boxes), tables with alignment, fenced code,
block quotes and '<!-- Speaker Notes: ... -->' comments (shown as a folded "Speaker notes" note).
"""
from __future__ import annotations

import html
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DECKS_MD = ROOT / "decks"
DOCS_DECKS = ROOT / "docs" / "decks"
TEXT_OUT = SITE / "decks" / "text"
TOPIC_OUT = SITE / "decks" / "topics"
REPO_URL = "https://github.com/mehtama1234/frontier-signal-atlas/blob/main/"
EARLIER = ("deck-06-investor-and-enterprise-pitch",)


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


# ---------------------------------------------------------------- Markdown to HTML

def _link_target(href: str, src: Path) -> str:
    """Map a link in a deck file to a site page, or to the file on GitHub when the site has no page for it."""
    if href.startswith(("http://", "https://", "mailto:", "#")):
        return href
    path, _, anchor = href.partition("#")
    target = (src.parent / path).resolve()
    try:
        rel = target.relative_to(ROOT)
    except ValueError:
        return href
    page = page_for(rel)
    if page is not None:
        return page + (f"#{anchor}" if anchor else "")
    return REPO_URL + rel.as_posix() + (f"#{anchor}" if anchor else "")


def page_for(rel: Path) -> str | None:
    """The site path (from site/decks/<folder>/) of the page that shows a repo file, if there is one."""
    rel_s = rel.as_posix()
    if rel_s.startswith("decks/") and rel_s.endswith(".md") and rel.parent.as_posix() == "decks":
        return f"../text/{_page_name(rel.name)}"
    if rel_s.startswith("docs/decks/") and rel_s.endswith(".md"):
        return f"../topics/{_page_name(rel.name)}"
    return None


def _page_name(md_name: str) -> str:
    stem = md_name[:-3]
    return "index.html" if stem == "INDEX" else f"{stem}.html"


INLINE_CODE = re.compile(r"`([^`]+)`")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
BOLD = re.compile(r"\*\*(.+?)\*\*")
ITAL = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")


def inline(text: str, src: Path) -> str:
    """Inline Markdown: code first (kept literal), then links, bold and italic."""
    codes: list[str] = []

    def keep(m: re.Match[str]) -> str:
        codes.append(m.group(1))
        return f"\u0000{len(codes) - 1}\u0000"

    t = INLINE_CODE.sub(keep, text)
    t = esc(t)
    t = LINK.sub(lambda m: f'<a href="{esc(_link_target(html.unescape(m.group(2)), src))}">{m.group(1)}</a>', t)
    t = BOLD.sub(r"<strong>\1</strong>", t)
    t = ITAL.sub(r"<em>\1</em>", t)
    t = re.sub(r"\u0000(\d+)\u0000", lambda m: f"<code>{esc(codes[int(m.group(1))])}</code>", t)
    return t


def _table(lines: list[str], src: Path) -> str:
    def cells(line: str) -> list[str]:
        line = line.strip()
        if line.startswith("|"):
            line = line[1:]
        if line.endswith("|"):
            line = line[:-1]
        return [c.strip() for c in line.split("|")]

    head = cells(lines[0])
    aligns = []
    for c in cells(lines[1]):
        right, left = c.endswith(":"), c.startswith(":")
        aligns.append("dv-num" if right and not left else ("dv-mid" if right and left else ""))
    th = "".join(
        f'<th scope="col"{f" class={chr(34)}{aligns[i]}{chr(34)}" if i < len(aligns) and aligns[i] else ""}>{inline(c, src)}</th>'
        for i, c in enumerate(head)
    )
    rows = []
    for line in lines[2:]:
        tds = "".join(
            f'<td{f" class={chr(34)}{aligns[i]}{chr(34)}" if i < len(aligns) and aligns[i] else ""}>{inline(c, src)}</td>'
            for i, c in enumerate(cells(line))
        )
        rows.append(f"<tr>{tds}</tr>")
    return f'<div class="dv-tablewrap"><table class="dv-table"><thead><tr>{th}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")


def _list(lines: list[str], src: Path) -> str:
    """Nested lists from indented items; a continuation line joins the item above it."""
    items: list[tuple[int, bool, str]] = []
    for line in lines:
        m = LIST_ITEM.match(line)
        if m:
            items.append((len(m.group(1).replace("\t", "    ")), m.group(2)[0].isdigit(), m.group(3)))
        elif items:
            ind, num, txt = items[-1]
            items[-1] = (ind, num, txt + " " + line.strip())

    def item_html(txt: str) -> str:
        box = re.match(r"^\[( |x|X)\]\s+(.*)$", txt)
        if box:
            done = box.group(1).lower() == "x"
            mark = "Done" if done else "To do"
            return f'<span class="dv-task">{mark}</span> {inline(box.group(2), src)}'
        return inline(txt, src)

    def build(i: int, indent: int) -> tuple[str, int]:
        ordered = items[i][1]
        tag = "ol" if ordered else "ul"
        out = [f"<{tag}>"]
        while i < len(items) and items[i][0] >= indent:
            ind, _, txt = items[i]
            if ind > indent:
                sub, i = build(i, ind)
                out[-1] = out[-1][: -len("</li>")] + sub + "</li>"
                continue
            out.append(f"<li>{item_html(txt)}</li>")
            i += 1
        out.append(f"</{tag}>")
        return "".join(out), i

    html_out, _ = build(0, items[0][0]) if items else ("", 0)
    return html_out


def render_block(md: str, src: Path, demote: int = 1) -> str:
    """One slide (or one plain document part) of Markdown to HTML."""
    lines = md.split("\n")
    out: list[str] = []
    i = 0
    para: list[str] = []

    def flush() -> None:
        if para:
            out.append(f"<p>{inline(' '.join(p.strip() for p in para), src)}</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            flush()
            i += 1
            continue
        if s.startswith("<!--"):
            flush()
            buf = [s]
            while not buf[-1].endswith("-->") and i + 1 < len(lines):
                i += 1
                buf.append(lines[i].strip())
            body = " ".join(buf)[4:-3].strip()
            label, _, rest = body.partition(":")
            if label.strip().lower() == "speaker notes":
                out.append(f'<details class="dv-notes"><summary>Speaker notes</summary><p>{inline(rest.strip(), src)}</p></details>')
            elif body:
                out.append(f'<p class="dv-aside">{inline(body, src)}</p>')
            i += 1
            continue
        if s.startswith("```"):
            flush()
            lang = s[3:].strip()
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            cls = f' class="language-{esc(lang)}"' if lang else ""
            out.append(f'<pre class="dv-code"><code{cls}>{esc(chr(10).join(buf))}</code></pre>')
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            flush()
            level = min(6, len(m.group(1)) + demote)
            out.append(f"<h{level}>{inline(m.group(2), src)}</h{level}>")
            i += 1
            continue
        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{2,}", lines[i + 1].strip()):
            flush()
            buf = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                buf.append(lines[i])
                i += 1
            out.append(_table(buf, src))
            continue
        if s.startswith(">"):
            flush()
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].lstrip())
                i += 1
            notes = " ".join(buf)
            nm = re.match(r"^\*\*Speaker Notes:\*\*\s*(.*)$", notes)
            if nm:
                out.append(f'<details class="dv-notes"><summary>Speaker notes</summary><p>{inline(nm.group(1), src)}</p></details>')
            else:
                out.append(f"<blockquote>{render_block(chr(10).join(buf), src, demote)}</blockquote>")
            continue
        if LIST_ITEM.match(line):
            flush()
            buf = []
            while i < len(lines) and (LIST_ITEM.match(lines[i]) or (lines[i].startswith("  ") and lines[i].strip() and buf)):
                buf.append(lines[i])
                i += 1
            out.append(_list(buf, src))
            continue
        para.append(line)
        i += 1
    flush()
    return "\n".join(out)


def split_front_matter(text: str) -> tuple[dict[str, str], str]:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            meta = {}
            for line in text[4:end].splitlines():
                k, _, v = line.partition(":")
                if k.strip():
                    meta[k.strip()] = v.strip()
            return meta, text[end + 5:]
    return {}, text


def split_slides(body: str) -> list[str]:
    parts = re.split(r"\n---\n", "\n" + body.strip() + "\n")
    return [p.strip() for p in parts if p.strip()]


# ---------------------------------------------------------------- data the pages draw from

def trend_limit_counts() -> dict[str, int]:
    """Trends per fundamental limit, counted the way scripts/build_site.py counts them."""
    taxonomy = json.loads((ROOT / "data" / "taxonomy.json").read_text(encoding="utf-8"))
    counts: Counter[str] = Counter()
    for theme in taxonomy["themes"]:
        for sub in theme["subthemes"]:
            p = ROOT / "analysis" / "trends" / f"{sub['slug']}.json"
            if p.exists():
                counts[json.loads(p.read_text(encoding="utf-8"))["why_ladder"]["fundamental_limit"]] += 1
    return dict(counts)


def lab_list() -> list[dict[str, Any]]:
    p = ROOT / "data" / "exports" / "lab-verification-results.json"
    return json.loads(p.read_text(encoding="utf-8")).get("labs", []) if p.exists() else []


def landscape() -> dict[str, Any]:
    return json.loads((ROOT / "platform" / "frontend" / "src" / "data" / "frontier-landscape.json").read_text(encoding="utf-8"))


def earlier_decks() -> list[dict[str, Any]]:
    return [json.loads((DECKS_MD / f"{slug}.json").read_text(encoding="utf-8"))
            for slug in EARLIER if (DECKS_MD / f"{slug}.json").exists()]


def _md_title(text: str) -> str:
    _, body = split_front_matter(text)
    m = re.search(r"^#\s+(.+)$", body, flags=re.M)
    return re.sub(r"[`*]", "", m.group(1)).strip() if m else ""


def topic_deck_list(prefix: str = "") -> list[dict[str, Any]]:
    """The Markdown topic decks in docs/decks, keynote first: file, title, slide count, page link."""
    out = []
    for p in sorted(DOCS_DECKS.glob("*.md")):
        if p.name == "INDEX.md":
            continue
        text = p.read_text(encoding="utf-8")
        _, body = split_front_matter(text)
        out.append({"file": p.name, "title": _md_title(text), "slides": len(split_slides(body)),
                    "href": prefix + _page_name(p.name)})
    return out


# ---------------------------------------------------------------- pages

def _shell():
    from build_site import shell

    return shell


def _opening(kicker: list[str], title: str, lede: str, fig: str, acts: str = "", icon: str = "") -> str:
    k = "".join(f"<span>{esc(x)}</span>" for x in kicker)
    ic = f'<span class="dv-card__icon">{icon}</span>' if icon else ""
    return f"""<section class="hs-open" aria-labelledby="page-h">
  <div class="hs-open__text">
    {ic}<p class="hk-kicker">{k}</p>
    <h1 id="page-h">{esc(title)}</h1>
    <p class="hs-lede">{esc(lede)}</p>{acts}
  </div>
  {fig}
</section>"""


def _slides_html(body: str, src: Path) -> str:
    slides = split_slides(body)
    parts = []
    for n, sl in enumerate(slides, start=1):
        parts.append(
            f'<section class="dv-mdslide" id="slide-{n}" aria-label="Slide {n} of {len(slides)}">'
            f'<p class="dv-mdslide__n">Slide {n} of {len(slides)}</p>{render_block(sl, src)}</section>'
        )
    return "\n".join(parts)


def _front_matter_note(meta: dict[str, str]) -> str:
    if not meta:
        return ""
    rows = "".join(f"<div><dt>{esc(k)}</dt><dd><code>{esc(v)}</code></dd></div>" for k, v in meta.items())
    return (f'<details class="dv-notes dv-fm"><summary>Slide-tool settings at the top of this file</summary>'
            f'<dl class="dv-kv">{rows}</dl></details>')


HEAD = ('<link rel="stylesheet" href="../../house-kit/components.css" />\n  <link rel="stylesheet" href="../../house-kit/premium.css" />\n'
        '  <link rel="stylesheet" href="../../house-kit/drawkit/drawkit.css" />\n'
        '  <link rel="stylesheet" href="../../house-site/decks.css" />\n  <script src="../../house-kit/premium.js" defer></script>')


def _page(title: str, opening: str, main: str) -> str:
    return _shell()(title, "decks", "", main, depth=2, extra_head=HEAD, open_html=opening)


def _next(links: list[tuple[str, str]], words: str) -> str:
    acts = "".join(
        f'<a class="dv-btn{" dv-btn--line" if i else ""}" href="{esc(h)}">{esc(t)}</a>' for i, (h, t) in enumerate(links)
    )
    return (f'<section class="dv-sec dv-next" aria-labelledby="next-h"><h2 id="next-h">Next step</h2>'
            f'<p>{esc(words)}</p><p class="dv-acts">{acts}</p></section>')


def topic_page(path: Path, topic: dict[str, Any] | None, plain: dict[str, Any]) -> str:
    from deck_art import art_defs
    from deck_views import limit_figure
    from topic_art import topic_icon_for, topic_illustration

    text = path.read_text(encoding="utf-8")
    meta, body = split_front_matter(text)
    title = _md_title(text)
    n_slides = len(split_slides(body))
    if topic:
        counts = Counter(s["fundamental_limit"] for s in topic["subtopics"])
        focus = counts.most_common(1)[0][0]
        tid = topic["id"]
        chart = limit_figure(dict(counts), 2, focus, what="subtopics",
                             source=f"platform/frontend/src/data/frontier-landscape.json (topic {topic['id']})")
        lede = plain.get("opening") or (
            f"This deck covers {len(topic['subtopics'])} subtopics of one frontier topic, one slide each. "
            "It is for anyone who presents or judges this area. You will learn what each method does, "
            "where it stops working, and which test would prove it wrong.")
        kicker = ["Topic deck", f"{n_slides} slides", f"{len(topic['subtopics'])} subtopics"]
    else:
        fl = landscape()
        counts = Counter()
        for t in fl["topics"]:
            for s in t["subtopics"]:
                counts[s["fundamental_limit"]] += 1
        tid = "keynote"
        chart = limit_figure(dict(counts), 2, counts.most_common(1)[0][0], what="subtopics",
                             source="platform/frontend/src/data/frontier-landscape.json (all topics)")
        lede = ("This is the opening talk for the topic decks: a map of frontier AI in plain words. "
                "It is for anyone new to the field who needs the whole picture first. "
                "You will learn the six fundamental limits and how each topic deck uses them.")
        kicker = ["Keynote", f"{n_slides} slides", "Marp slide file"]
    main = (
        f'<p class="dv-crumbs"><a href="../../decks.html">All slide decks</a> · <a href="index.html">Topic deck list</a> · '
        f'<a href="{REPO_URL}docs/decks/{esc(path.name)}">Markdown source</a></p>'
        f'<section class="dv-sec dv-chart-ink" aria-labelledby="limits-h"><h2 id="limits-h">Which limits the subtopics hit</h2>'
        f'<div class="dv-chartwrap">{chart}</div></section>'
        f'{_front_matter_note(meta)}<div class="dv-md">{_slides_html(body, path)}</div>'
        + _next([("index.html", "Choose another topic deck"), ("../../decks.html", "All slide decks")],
                "Pick one subtopic and run its disproof test on your own data, or open the next topic.")
    )
    fig = topic_illustration(tid, 1)
    return _page(title, _opening(kicker, title, lede, fig, icon=topic_icon_for(tid)), art_defs() + main)


def text_page(path: Path, deck: dict[str, Any] | None, limit_counts: dict[str, int], labs: list[dict[str, Any]]) -> str:
    from deck_views import first_figure

    text = path.read_text(encoding="utf-8")
    title = _md_title(text)
    if deck:
        fig = first_figure(deck, limit_counts, labs)
        lede = deck.get("opening") or deck.get("subtitle", "")
        kicker = [deck["code"], f"{deck['slide_count']} slides", "Text version"]
        acts = f'<p class="dv-acts"><a class="dv-btn" href="../{esc(deck["slug"])}.html">Open the slides</a></p>'
    else:
        fig, lede, kicker, acts = "", "", ["Text version"], ""
    # The text file's first heading and its summary lines become the page opening; the slides follow.
    head, _, rest = text.partition("\n---\n")
    body_html = _slides_html(rest, path) if rest else render_block(text, path)
    main = (
        f'<p class="dv-crumbs"><a href="../../decks.html">All slide decks</a> · <a href="index.html">All decks as text</a> · '
        f'<a href="{REPO_URL}decks/{esc(path.name)}">Markdown source</a></p>'
        f'<div class="dv-md dv-md--head">{render_block(head, path)}</div><div class="dv-md">{body_html}</div>'
        + _next([(f"../{deck['slug']}.html" if deck else "../../decks.html", "Present these slides" if deck else "All slide decks"),
                 ("index.html", "All decks as text")],
                "Present the deck from its slide page, or read the next deck.")
    )
    return _page(title, _opening(kicker, title, lede, fig, acts), main)


def _with_topic_icons(html: str) -> str:
    """Put each topic's icon (scripts/topic_art.py) beside its name in the topic deck list, as on the decks landing page."""
    from topic_art import topic_icon_for

    def row(m: re.Match) -> str:
        r = m.group(0)
        link = re.search(r'href="\.\./topics/([a-z0-9_]+)-deck\.html"', r)
        if not link:
            return r
        icon = topic_icon_for(link.group(1))
        return re.sub(r'(<td class="dv-num">\d+</td><td>)', rf'\1<span class="dv-row__icon">{icon}</span>', r, count=1) if icon else r

    html = re.sub(r"<tr>.*?</tr>", row, html, flags=re.S)
    keynote = topic_icon_for("keynote")
    return re.sub(r'(<li>)(<a href="\.\./topics/00-[^"]+-deck\.html")', rf'\1<span class="dv-row__icon">{keynote}</span>\2', html, count=1)


def index_page(path: Path, kind: str) -> str:
    """The list page for a folder of deck files (decks/INDEX.md or docs/decks/INDEX.md)."""
    from deck_views import bars, figure

    text = path.read_text(encoding="utf-8")
    title = _md_title(text)
    if kind == "topics":
        items = topic_deck_list()
        rows = [(t["title"], float(t["slides"]), str(t["slides"])) for t in items]
        src = "the Markdown files in docs/decks"
        lede = ("These are the Markdown slide files behind the topic decks, one per frontier topic plus a keynote. "
                "They are for presenters who use the Marp slide tool, and for readers who want each subtopic on one slide. "
                "Each deck ends with what it does not show.")
    else:
        decks = json.loads((ROOT / "data" / "decks.json").read_text(encoding="utf-8"))["decks"] + earlier_decks()
        rows = [(f"{d['code']}: {d['title'].split(':')[0]}", float(d["slide_count"]), str(d["slide_count"])) for d in decks]
        src = "data/decks.json and decks/deck-06-investor-and-enterprise-pitch.json"
        lede = ("These are the presenter decks as plain text, one file per deck. "
                "They are for reading before you present, or for anyone who prefers text to slides. "
                "Each text version holds every slide, its points and its speaker notes.")
    total = int(sum(v for _, v, _ in rows))
    fig = figure(bars(rows, None, f"Slides in each deck ({total} in all)", src, "Slides per deck"),
                 1, "How many slides each deck holds", "Measured")
    main = (
        f'<p class="dv-crumbs"><a href="../../decks.html">All slide decks</a> · '
        f'<a href="{REPO_URL}{esc(path.relative_to(ROOT).as_posix())}">Markdown source</a></p>'
        f'<div class="dv-md">{_with_topic_icons(render_block(split_front_matter(text)[1], path)) if kind == "topics" else render_block(split_front_matter(text)[1], path)}</div>'
        + _next([("../../decks.html", "All slide decks")], "Open a deck from the list above.")
    )
    return _page(title, _opening(["Deck list", f"{len(rows)} decks", f"{total} slides"], title, lede, fig), main)


def build_all_deck_pages() -> int:
    """Write every Markdown deck page and the earlier investor deck's slide page. Returns pages written."""
    from deck_plain import load
    from deck_views import build_presenter

    TEXT_OUT.mkdir(parents=True, exist_ok=True)
    TOPIC_OUT.mkdir(parents=True, exist_ok=True)
    limit_counts = trend_limit_counts()
    labs = lab_list()
    decks_by_slug = {d["slug"]: d for d in json.loads((ROOT / "data" / "decks.json").read_text(encoding="utf-8"))["decks"]}
    for d in earlier_decks():
        decks_by_slug[d["slug"]] = d
        (SITE / "decks" / f"{d['slug']}.html").write_text(build_presenter(d, limit_counts, labs), encoding="utf-8")
    n = len(EARLIER)

    for p in sorted(DECKS_MD.glob("*.md")):
        out = TEXT_OUT / _page_name(p.name)
        page = index_page(p, "text") if p.name == "INDEX.md" else text_page(p, decks_by_slug.get(p.stem), limit_counts, labs)
        out.write_text(page, encoding="utf-8")
        n += 1

    topics = {t["id"]: t for t in landscape()["topics"]}
    for p in sorted(DOCS_DECKS.glob("*.md")):
        out = TOPIC_OUT / _page_name(p.name)
        if p.name == "INDEX.md":
            page = index_page(p, "topics")
        else:
            tid = p.stem[: -len("-deck")] if p.stem.endswith("-deck") else p.stem
            page = topic_page(p, topics.get(tid), load(f"topics/{tid}.json") or {})
        out.write_text(page, encoding="utf-8")
        n += 1
    print(f"deck_pages: wrote {n} deck pages under site/decks/")
    return n


if __name__ == "__main__":
    build_all_deck_pages()
