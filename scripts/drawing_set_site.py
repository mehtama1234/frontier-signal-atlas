#!/usr/bin/env python3
"""Drawing-set pages for the Signal Desk site.

Builds site/guide/ from the repo's own data: a 2.5D scale model of the review pipeline, how it works,
an evidence register (every number with its file and line), the meaning-review queue, a five-slide deck,
five test tasks and a 404. Static parts (drawing kit, styles, behaviour, fonts) live in design/drawing-set/ and
are copied as they are. Every number on the pages is computed here at build time; where the repo holds
no source for a value, the page draws a ghost instead of a number.

Called from scripts/build_site.py; can also run alone: python3 scripts/drawing_set_site.py
"""
from __future__ import annotations

import html
import json
import re
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "design" / "drawing-set"
OUT = ROOT / "site" / "guide"
TAG = "prototype · v2"
NAV = [("index.html", "Model"), ("how.html", "How it works"), ("evidence.html", "Evidence"),
       ("app.html", "Review queue"), ("deck.html", "Deck"), ("test.html", "Test")]
# Public pages carry no AI model or method names from draft titles; only the internal review queue (app.html) loads
# the titles as written. check_public() fails the build if a name reaches a public page or data.js.
PUBLIC_NAMES = re.compile(r"Chinchilla|GEPA|Muon|JEPA|TITO|GRPO|AWQ|SmoothQuant|SVDQuant|SANA|DC-AE|XLA|CUDA|\bMCP\b|Mini-Frontier-Lab|WAMs")


LIMITS = ["information", "boundary_constraint", "waiting_or_movement", "feedback_or_delay", "sample_support", "incentive_or_proxy_gap"]


# ---------------------------------------------------------------- facts from the repo
def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def line_of(path: Path, needle: str) -> int | None:
    if not path.exists():
        return None
    for i, ln in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if needle in ln:
            return i
    return None


def ref(path: Path, needle: str) -> str:
    n = line_of(path, needle)
    return f"{rel(path)}:{n}" if n else rel(path)


def readme_value(pattern: str) -> tuple[list[int] | None, int | None]:
    """Find a number the README states. Returns (values, line) or (None, None) when the text has changed."""
    p = ROOT / "README.md"
    for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        m = re.search(pattern, ln)
        if m:
            return [int(g) for g in m.groups()], i
    return None, None


def promotion_code() -> str | None:
    """file:line of code that writes claims_allowed = True, or None. Policy says an accept must do this."""
    pat = re.compile(r"""\[\s*["']claims_allowed["']\s*\]\s*=\s*True|["']claims_allowed["']\s*:\s*True|claims_allowed\s*=\s*True""")
    for d in ("scripts", "engine"):
        for p in sorted((ROOT / d).glob("*.py")):
            if p.name == Path(__file__).name:
                continue
            for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if pat.search(ln):
                    return f"{rel(p)}:{i}"
    return None


def facts() -> dict:
    tdir = ROOT / "analysis" / "trends"
    tfiles = sorted(tdir.glob("*.json"))
    trends = []
    for p in tfiles:
        d = json.loads(p.read_text(encoding="utf-8"))
        trends.append({
            "slug": d["slug"], "title": d["title"], "theme_id": d["theme_id"], "maturity": d.get("maturity", "—"),
            "limit": d.get("why_ladder", {}).get("fundamental_limit", "—"), "status": d.get("review_status", "—"),
            "claims": bool(d.get("claims_allowed", False)), "disproof": d.get("why_ladder", {}).get("disproof_test", ""),
            "file": rel(p), "lStatus": line_of(p, '"review_status"'), "lDisproof": line_of(p, '"disproof_test"'),
        })
    tax_p = ROOT / "data" / "taxonomy.json"
    tax = json.loads(tax_p.read_text(encoding="utf-8"))
    theme_title = {t["id"]: t["title"] for t in tax["themes"]}
    sub_slugs = {s["slug"] for t in tax["themes"] for s in t["subthemes"]}
    for t in trends:
        t["theme"] = theme_title.get(t["theme_id"], t["theme_id"])
    led_p = ROOT / "data" / "review-ledger.json"
    led = json.loads(led_p.read_text(encoding="utf-8"))
    g_p = ROOT / "data" / "course-graph.json"
    g = json.loads(g_p.read_text(encoding="utf-8"))
    sig_p = ROOT / "data" / "signal-ledger.json"
    sigs = json.loads(sig_p.read_text(encoding="utf-8"))["signals"]
    bets = sorted((ROOT / "analysis" / "bets").glob("*.json"))
    entries = led.get("entries", [])
    latest = {e["packet_id"]: e for e in entries}
    gate_p, rl_p, bs_p = ROOT / "scripts" / "trend_gate.py", ROOT / "scripts" / "review_ledger.py", ROOT / "scripts" / "build_site.py"
    rec_a = line_of(rl_p, "def cmd_record")
    rec_b = line_of(rl_p, "def cmd_status")
    sent_ln = line_of(gate_p, "avg_w >")
    sent_max = None
    if sent_ln:
        m = re.search(r"avg_w\s*>\s*([\d.]+)", gate_p.read_text(encoding="utf-8").splitlines()[sent_ln - 1])
        sent_max = float(m.group(1)) if m else None
    rm_packets, rm_packets_ln = readme_value(r"(\d+) harvested .*? across (\d+) sibling")
    rm_themes, rm_themes_ln = readme_value(r"(\d+) Cross-Cutting Themes × (\d+)")
    rm_sigs, rm_sigs_ln = readme_value(r"(\d+) append-only pinned signals")
    rm_bets, rm_bets_ln = readme_value(r"(\d+) structured Research/Product Bet Memos")
    ag_vals = None
    ag_ln = line_of(ROOT / "AGENTS.md", "first-principles course repositories")
    if ag_ln:
        m = re.search(r"the (\d+) first-principles course repositories", (ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()[ag_ln - 1])
        ag_vals = int(m.group(1)) if m else None
    return dict(
        trends=trends, n=len(trends), claims_false=sum(not t["claims"] for t in trends),
        awaiting=sum(t["status"] == "draft_awaiting_meaning_review" for t in trends),
        reviewed=len([s for s in latest if s.startswith("trend:")]), accepted=sum(e["decision"] == "accept" for e in latest.values()),
        entries=entries, led_p=led_p, revisit=led.get("policy", {}).get("revisit_days", {}),
        repos=g["repo_count"], packets=g["total_packets"], limits=g["limit_counts"], g_p=g_p,
        themes=len(tax["themes"]), tax_p=tax_p, subthemes=len(sub_slugs), no_page=sorted({t["slug"] for t in trends} - sub_slugs),
        signals=len(sigs), sig_p=sig_p, dirs=Counter(s.get("direction") for s in sigs), bets=len(bets),
        maturity=Counter(t["maturity"] for t in trends), gate_p=gate_p, rl_p=rl_p, bs_p=bs_p,
        rec=(rec_a, (rec_b - 3) if rec_b else None), sent_ln=sent_ln, sent_max=sent_max,
        words_ln=line_of(gate_p, "must have 4 to 6"), accept_label_ln=line_of(bs_p, "Accept (promote claims_allowed)"),
        promotion=promotion_code(),
        rm=dict(packets=(rm_packets, rm_packets_ln), themes=(rm_themes, rm_themes_ln), sigs=(rm_sigs, rm_sigs_ln), bets=(rm_bets, rm_bets_ln)),
        agents=(ag_vals, ag_ln),
    )


def numbers(F: dict) -> list[dict]:
    L, G = F["led_p"], F["g_p"]
    rec = f"{rel(F['rl_p'])}:{F['rec'][0]}-{F['rec'][1]}" if F["rec"][0] and F["rec"][1] else rel(F["rl_p"])
    st_line = F["trends"][0]["lStatus"] if F["trends"] else None
    N = []

    def add(i, v, what, ev, src, note=""):
        N.append({"id": f"N-{i:02d}", "v": str(v), "what": what, "ev": ev, "src": src, "note": note})

    def readme(key, idx=None):
        vals, ln = F["rm"][key]
        return (vals, f"README.md:{ln}") if vals else (None, "README.md")

    add(1, F["n"], "Trend drafts on file", "worked out", "analysis/trends/*.json", f"{F['n']} files counted." + (f" Each states its review_status on line {st_line}." if st_line else ""))
    add(2, F["reviewed"], "Human review decisions recorded for trends", "sourced", ref(L, '"entries"'),
        "The ledger holds no entries: no accept, revise or reject has been written." if not F["entries"] else f"{len(F['entries'])} ledger entries, {F['accepted']} of them accept.")
    add(3, f"{F['claims_false']} of {F['n']}", "Drafts still marked claims_allowed: false", "worked out", "analysis/trends/*.json (claims_allowed)", "Counted across every trend file.")
    add(4, F["packets"], "Course packets in the graph", "sourced", ref(G, '"total_packets"'))
    add(5, F["repos"], "Course repositories in the graph", "sourced", ref(G, '"repo_count"'))
    v, s = readme("packets")
    add(6, f"{v[0]} · {v[1]}" if v else "—", "Packets and repositories the README states", ("conflict" if v and (v[0], v[1]) != (F["packets"], F["repos"]) else "sourced") if v else "unknown", s,
        f"The graph file says {F['packets']} packets across {F['repos']} repos (N-04, N-05)." if v else "README line not found.")
    ag, agl = F["agents"]
    add(7, ag if ag is not None else "—", "Course repositories AGENTS.md names", ("conflict" if ag != F["repos"] else "sourced") if ag is not None else "unknown",
        f"AGENTS.md:{agl}" if agl else "AGENTS.md", f"The graph file says {F['repos']} (N-05).")
    add(8, F["themes"], "Themes in the taxonomy", "worked out", ref(F["tax_p"], '"themes"'), f"The themes array holds {F['themes']} entries.")
    v, s = readme("themes")
    add(9, f"{v[0]} × {v[1]}" if v else "—", "Themes × trend briefs the README states", ("conflict" if v and (v[0], v[1]) != (F["themes"], F["n"]) else "sourced") if v else "unknown", s,
        f"The repo holds {F['themes']} themes (N-08) and {F['n']} trend drafts (N-01)." if v else "README line not found.")
    add(10, F["signals"], "Evidence signals logged", "worked out", ref(F["sig_p"], '"signals"'), f"The signals array holds {F['signals']} entries.")
    v, s = readme("sigs")
    add(11, v[0] if v else "—", "Signals the README states", ("conflict" if v and v[0] != F["signals"] else "sourced") if v else "unknown", s, f"The ledger holds {F['signals']} (N-10).")
    d = F["dirs"]
    add(12, " · ".join(str(d.get(k, 0)) for k in ("baseline", "strengthens", "weakens", "triggers_disproof")),
        "Signals that are baseline · strengthen · weaken · trigger a disproof", "worked out", f"{rel(F['sig_p'])} (direction fields)", f"Counted across all {F['signals']} entries.")
    add(13, F["bets"], "Bet memos on file", "worked out", "analysis/bets/*.json", f"{F['bets']} files counted.")
    v, s = readme("bets")
    add(14, v[0] if v else "—", "Bet memos the README states", ("conflict" if v and v[0] != F["bets"] else "sourced") if v else "unknown", s, f"The folder holds {F['bets']} (N-13).")
    for k, lim in enumerate(LIMITS):
        add(15 + k, F["limits"].get(lim, "—"), f"Packets that bottom out in {lim}", "sourced", ref(G, f'"{lim}"'),
            f"The six counts add up to {sum(F['limits'].values())}." if k == len(LIMITS) - 1 else "")
    mats = ["deploying", "inflecting", "emerging", "bottlenecked", "maturing"]
    add(21, " · ".join(str(F["maturity"].get(m, 0)) for m in mats), "Drafts that are " + " · ".join(mats), "worked out", "analysis/trends/*.json (maturity)", f"Counted across the {F['n']} drafts.")
    rv = F["revisit"]
    a, b = line_of(L, '"strong"'), line_of(L, '"misconception"')
    add(22, " · ".join(str(rv.get(k, "—")) for k in ("strong", "partial", "misconception")), "Days to the next revisit after a strong · partial · misconception grade",
        "sourced", f"{rel(L)}:{a}-{b}" if a and b else rel(L))
    add(23, f"≤ {F['sent_max']:g}" if F["sent_max"] else "—", "Average words per sentence allowed in plain-language Layer 1", "sourced" if F["sent_max"] else "unknown",
        f"{rel(F['gate_p'])}:{F['sent_ln']}" if F["sent_ln"] else rel(F["gate_p"]))
    add(24, "4–6" if F["words_ln"] else "—", "Everyday words each brief must declare", "sourced" if F["words_ln"] else "unknown",
        f"{rel(F['gate_p'])}:{F['words_ln']}" if F["words_ln"] else rel(F["gate_p"]))
    if F["promotion"]:
        add(25, "found", "Code that sets claims_allowed to true", "sourced", F["promotion"])
    else:
        lab = f" The site's option labelled “Accept (promote claims_allowed)” ({rel(F['bs_p'])}:{F['accept_label_ln']}) promotes nothing." if F["accept_label_ln"] else ""
        add(25, "—", "Code that sets claims_allowed to true after an accept", "unknown", "policy: " + ref(L, '"promotion_rule"'),
            f"The policy says only an accept sets claims_allowed=true. The recorder ({rec}) only appends a ledger entry. No script in scripts/ or engine/ writes claims_allowed = True.{lab}")
    add(26, F["subthemes"], "Trend pages the site builds (taxonomy subthemes)", "conflict" if F["no_page"] else "sourced", ref(F["tax_p"], '"subthemes"'),
        (f"{len(F['no_page'])} trend drafts have no subtheme, so no trend page: " + ", ".join(F["no_page"]) + ".") if F["no_page"] else "Every draft has a page.")
    return N


# ---------------------------------------------------------------- pages
def esc(s) -> str:
    return html.escape(str(s))


def tb(dwg, status="DRAFT", rev="A", w=400):
    return f'<div class="tb" data-tb="{esc(dwg)}" data-status="{esc(status)}" data-rev="{rev}" data-w="{w}"></div>'


def page(name, title, desc, body_page, main, current=None, internal=False):
    nav = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a></li>' for h, t in NAV)
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#3a2e26">
<link rel="preload" href="fonts/fraunces-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/inter-tight-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/jetbrains-mono-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../house-kit/tokens.css">
<link rel="stylesheet" href="kit/site.css">
<link rel="stylesheet" href="kit/fsa.css">
<script src="kit/data.js" defer></script>
{'<script src="kit/trends.js" defer></script>' + chr(10) if internal else ''}<script src="kit/drawing-kit.js" defer></script>
<script src="kit/fsa.js" defer></script>
</head>
<body data-page="{body_page}">
<a class="skip" href="#main">Skip to content</a>
<header class="hd dk">
<div class="wrap">
<a class="brand" href="index.html">SIGNAL ATLAS</a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
<nav aria-label="Primary"><ul class="nav" id="nav">{nav}</ul></nav>
</div>
</header>
<main id="main" tabindex="-1">
{main}
</main>
<footer class="ft dk">
<div class="wrap">
<div><p class="eyebrow">Frontier Signal Atlas · {TAG}</p><p style="margin:8px 0 0;max-width:52ch">Trend drafts, evidence signals and bet memos, all held at one human review gate. Every number names its file and line, computed from the repo by scripts/drawing_set_site.py.</p></div>
<nav aria-label="Footer"><ul>{nav.replace(' aria-current="page"', '')}<li><a href="404.html">404 page</a></li><li><a href="../index.html">Signal Desk site</a></li></ul></nav>
</div>
</footer>
<div class="proto-tag">{TAG}</div>
</body>
</html>
"""
    (OUT / name).write_text(doc, encoding="utf-8")


def build_pages(F: dict, N: list[dict]) -> None:
    n, rv = F["n"], F["reviewed"]
    conflicts = [x for x in N if x["ev"] == "conflict" and x["src"].startswith("README")]
    n_readme = sum(2 if "·" in x["v"] or "×" in x["v"] else 1 for x in conflicts)
    corrected = F["corrected"]
    corrected_html = ("<div class=\"notice\" style=\"margin-top:28px;flex-direction:column;align-items:flex-start\"><p class=\"eyebrow\">Corrected in the docs · now match the data</p><ul class=\"focus-list\" style=\"margin:0;list-style:none;padding:0\">"
                      + "".join(f'<li>{esc(x["what"])}: <strong>{esc(x["v"])}</strong> <span class="mono">{esc(x["src"])}</span></li>' for x in corrected) + "</ul></div>") if corrected else ""
    promo_ghost = not F["promotion"]
    rec = f"{rel(F['rl_p'])}:{F['rec'][0]}-{F['rec'][1]}" if F["rec"][0] and F["rec"][1] else rel(F["rl_p"])
    L = F["led_p"]
    gate_h1 = f"{n} trend drafts wait at one gate. <em>{'No person has checked one yet.' if not rv else f'{rv} checked by a person.'}</em>"
    ghost_li = '<span class="ghost-tag">source: none in code</span>' if promo_ghost else f'<span class="mono">{esc(F["promotion"])}</span>'

    page("index.html", "Signal atlas model", f"A 2.5D scale model of the Frontier Signal Atlas review pipeline. {n} trend drafts at one human gate.", "home", f"""<section class="hero">
<div class="wrap">
<div class="hero-top">
<div class="hero-title"><p class="eyebrow">Sheet 00 · the review floor</p>
<h1>{gate_h1}</h1>
<p class="lead">Machines harvest, draft and format-check. Only a person may let a draft make claims.</p></div>
<div class="hero-side">
<div class="hero-head"><h2 class="eyebrow" style="margin:0">Stations · counts</h2><div class="seg" id="countSeg" role="group" aria-label="Show counts as"><button type="button" data-mode="repo" aria-pressed="true">in the data</button><button type="button" data-mode="readme" aria-pressed="false">README says</button></div></div>
<ul class="hero-legend" id="legend"></ul>
<p class="mono" id="countNote" aria-live="polite" style="font-size:13px;color:#54493f;margin:4px 0 0"></p>
</div>
</div>
<figure class="sheet" id="fig1" style="margin-left:0;margin-right:0;margin-bottom:0">
<div class="floor-desk"><div id="floor"></div></div>
<div class="floor-mobile">
<div class="crop-box" id="floorCrop"></div>
<p class="cap" style="margin:8px 0 0">DETAIL A · 2:1 — the meaning-review gate.</p>
<ol class="crop-key">
<li><span class="n">01</span><span>Drafts at the gate: <strong>{F['awaiting']}</strong> waiting</span></li>
<li><span class="n">02</span><span>Reviews recorded: <strong>{rv}</strong>{', ledger empty' if not F['entries'] else ''}</span></li>
<li><span class="n">03</span><span>Decisions offered: accept · revise · reject</span></li>
<li><span class="n">04</span><span>Step that allows claims: {'— ' if promo_ghost else ''}{ghost_li}</span></li>
</ol>
<div class="ov" id="floorOv" style="margin-top:12px;max-width:100%"></div>
</div>
<figcaption class="figfoot">
<p class="cap">FIG. 1 — The pipeline as one floor: six stations and a ghost for allowed claims. Generic; not to scale. Rust: the meaning-review gate.</p>
{tb('FSA-000 FLOOR', 'DRAFT', 'A', 400)}
</figcaption>
</figure>
</div>
</section>
<section class="dk sec">
<div class="wrap grid g3">
<div><p class="eyebrow">Read the model · 01</p><p style="font:400 26px/1.2 Fraunces,serif;margin:12px 0 0">How a packet becomes <em>a draft at the gate.</em></p><p style="margin:12px 0 0"><a href="how.html">How it works</a></p></div>
<div><p class="eyebrow">Read the model · 02</p><p style="font:400 26px/1.2 Fraunces,serif;margin:12px 0 0">Every number <em>names its file and line.</em></p><p style="margin:12px 0 0"><a href="evidence.html">The evidence register</a></p></div>
<div><p class="eyebrow">Read the model · 03</p><p style="font:400 26px/1.2 Fraunces,serif;margin:12px 0 0">Open the queue and <em>record a decision.</em></p><p style="margin:12px 0 0"><a href="app.html">The review queue</a></p></div>
</div>
</section>""", "index.html")

    g = F["g_p"]
    rvd = F["revisit"]
    steps = [
        ("1", "Harvest course packets", "Why-ladder and plain-language packets are pulled from the sibling course repositories into one graph. Each packet bottoms out in one of six fundamental limits.",
         f"scripts/harvest_courses.py<br>{ref(g, '\"repo_count\"')} · {F['repos']} repos, {F['packets']} packets"),
        ("2", "Write trend drafts", "Each trend is written as one JSON packet with three lenses kept apart: academia, industrial lab and industry, plus a gap diagnosis. Each pins at least one inspected source by path and SHA-256.",
         f"analysis/trends/*.json · {n} files<br>{ref(ROOT / 'AGENTS.md', 'Evidence Pinning')}"),
        ("3", "Format gate", f"A script checks the shape of each draft. Result-words such as “more robust” are refused in why_it_helps. The disproof test must name something you could observe. Layer 1 must use 4 to 6 everyday words and keep sentences to {F['sent_max']:g} words on average." if F["sent_max"] else "A script checks the shape of each draft.",
         f"{ref(F['gate_p'], 'CIRCULAR_RESULT_WORDS = [')} · :{F['words_ln'] or '—'} · :{F['sent_ln'] or '—'}"),
        ("4", "Meaning review by a person", f"A person reads the draft, tries the transfer puzzle and records accept, revise or reject with a self-grade. The grade sets the next revisit: {rvd.get('strong', '—')}, {rvd.get('partial', '—')} or {rvd.get('misconception', '—')} days. Until then the draft keeps claims_allowed: false.",
         f"{ref(F['rl_p'], 'VALID_DECISIONS')} · {rec}<br>{ref(L, '\"revisit_days\"')}"),
        ("5", "Watch evidence signals", "New evidence is appended, never edited. Each signal pins a source and says whether it is baseline, strengthens, weakens or triggers a disproof.",
         f"{ref(F['sig_p'], '\"signals\"')} · {F['signals']} signals"),
        ("6", "Bet memos", "Where two limits collide, a memo names a bounding theorem, a two-week prototype and the condition that would kill the bet.",
         f"analysis/bets/*.json · {F['bets']} memos<br>scripts/bet_gate.py"),
    ]
    steps_html = "".join(
        f'<li id="step-{k}"{" class=\"focus\"" if k == "4" else ""}><span class="k" aria-hidden="true">{k}</span><div><h3>{"<em>" if k == "4" else ""}{esc(t)}{"</em>" if k == "4" else ""}</h3><p>{esc(p)}</p></div><p class="src">{s}</p></li>'
        for k, t, p, s in steps)
    lead_lim = max(F["limits"], key=F["limits"].get) if F["limits"] else "—"
    page("how.html", "How it works", "Scripts check the format; a person checks the meaning. The six-station route of Frontier Signal Atlas.", "how", f"""<section class="sec" style="padding-top:32px">
<div class="wrap">
<p class="eyebrow">Sheet 01 · how it works</p>
<h1 style="margin-top:8px;max-width:24ch;font-size:clamp(30px,3.4vw,48px)">Scripts check the format. <em>A person checks the meaning.</em></h1>
<p class="lead">Six stations, one route. Steps 1 to 3 and 5 to 6 run as scripts. Step 4 waits for a person, and nothing downstream may make a claim until it does.</p>
<figure class="sheet" style="margin:24px 0 0;box-shadow:none;border:1px solid #dccfba">
<div id="route" class="route"></div>
<figcaption class="figfoot"><p class="cap">FIG. 2 — The route, left to right. The last station is a ghost: {'no step turns an accept into allowed claims yet' if promo_ghost else 'allowed claims'}. Rust: step 4, meaning review.</p>{tb('FSA-001 ROUTE', 'DRAFT', 'A', 380)}</figcaption>
</figure>
<ol class="steps" style="margin-top:40px">{steps_html}</ol>
</div>
</section>
<section class="sec" style="background:#ece4d5">
<div class="wrap grid g2" style="align-items:start">
<div><p class="eyebrow">Sheet 02 · the six limits</p>
<h2 style="margin-top:12px;max-width:20ch">Every packet bottoms out in one of six limits. <em>{esc(lead_lim.replace('_', ' ').capitalize())} leads.</em></h2>
<p style="margin:16px 0 0;max-width:52ch">The why-ladder must end in a limit you can name, not in a result-word. Across the {F['packets']} packets in the course graph, these are the counts the graph file stores.</p>
<p style="margin:12px 0 0"><a href="evidence.html?n=N-15">See each count with its line</a></p></div>
<figure class="sheet" style="margin:0;box-shadow:none;border:1px solid #dccfba;overflow-x:auto">
<div id="limits" class="bars"></div>
<figcaption class="figfoot"><p class="cap">FIG. 3 — Packets per fundamental limit, from {rel(g)}. Short names: waiting/moving = waiting_or_movement, incentive/proxy = incentive_or_proxy_gap. Rust: the largest.</p>{tb('FSA-002 LIMITS', 'SOURCED', 'A', 340)}</figcaption>
</figure>
</div>
</section>""", "how.html")

    if promo_ghost:
        focus_items = [f"The policy: only a human accept sets <code>claims_allowed=true</code>. <span class=\"mono\">{ref(L, '\"promotion_rule\"')}</span>",
                       f"The recorder only appends a ledger entry. <span class=\"mono\">{rec}</span>"]
        if F["accept_label_ln"]:
            focus_items.append(f"The site offers “Accept (promote claims_allowed)”, which promotes nothing. <span class=\"mono\">{rel(F['bs_p'])}:{F['accept_label_ln']}</span>")
        focus_items.append(f"{'The ledger is empty: no decision has been recorded.' if not F['entries'] else f'{len(F['entries'])} ledger entries so far.'} <span class=\"mono\">{ref(L, '\"entries\"')}</span>")
        focus_big = f"{n - F['accepted']} of {n} drafts are unaccepted, and an accept would not change claims_allowed."
        if not F["entries"]:
            focus_big = f"{n} of {n} drafts are unreviewed, and an accept would not change that."
        focus = f"""<figure class="sheet focus-sheet" style="margin:28px 0 0">
<div class="focus-grid">
<div class="focus-art" aria-hidden="true"><div data-draw='{{"part":"station","variant":"gate","focus":true}}'></div><div data-draw='{{"part":"ghost","a":64,"b":48,"h":40,"label":"Promotion step","source":"source: none in scripts/"}}'></div></div>
<div><p class="eyebrow" style="color:#9b4019">In focus · N-25 and N-02</p>
<p class="focus-big">{focus_big}</p>
<ol class="focus-list">{''.join(f'<li>{x}</li>' for x in focus_items)}</ol>
<p style="margin:10px 0 0"><span class="ghost-tag">ghost · missing source: promotion code</span></p></div>
</div>
<figcaption class="figfoot"><p class="cap">FIG. 5A — The review gate, then the step that should open it, drawn as a ghost because no code exists. Rust: the gate.</p>{tb('FSA-003 GAP', 'NOT BUILT', 'A', 360)}</figcaption>
</figure>"""
        ev_h1 = "Every number, with its file and line. <em>An accept promotes nothing.</em>"
    else:
        focus = ""
        ev_h1 = (f"Every number, with its file and line. <em>{n_readme} README counts disagree with the data.</em>" if n_readme
                 else "Every number, with its file and line. <em>The README matches the data.</em>")
    page("evidence.html", "Evidence register", "Every number on these pages with the repo file and line it comes from.", "evidence", f"""<section class="sec" style="padding-top:32px">
<div class="wrap">
<p class="eyebrow">Sheet 03 · evidence register</p>
<h1 style="margin-top:8px;max-width:24ch;font-size:clamp(30px,3.4vw,48px)">{ev_h1}</h1>
<p class="lead">Each row names where the number lives. Sourced means the line holds it. Worked out means it was counted from the files named. Conflict means two repo texts disagree.</p>
{focus}
{corrected_html}
<div class="ev-grid" style="margin-top:28px">
<div>
<div class="tbl-wrap"><table class="stack"><caption class="sr-only">Numbers used on these pages and their sources</caption><thead><tr><th scope="col">ID</th><th scope="col">Number</th><th scope="col">What it counts</th><th scope="col">Source</th><th scope="col">How we know</th></tr></thead><tbody id="cbody"></tbody></table></div>
</div>
<aside>
<div class="ev-ins" id="ins" tabindex="-1" aria-live="polite"></div>
<figure class="sheet" style="margin:24px 0 0;box-shadow:none;border:1px solid #dccfba;overflow-x:auto">
<div id="evbars" class="bars"></div>
<figcaption class="figfoot"><p class="cap">FIG. 5B — The register by line style. Rust: {'unknown, numbers with no source' if promo_ghost else 'conflicts'}.</p>{tb('FSA-003 REGISTER', 'COUNTED', 'A', 300)}</figcaption>
</figure>
</aside>
</div>
</div>
</section>""", "evidence.html")

    page("app.html", "Review queue", f"The meaning-review queue: {F['awaiting']} trend drafts waiting, {rv} reviewed. Empty, loading, error and populated states.", "app", f"""<section class="sec" style="padding-top:28px">
<div class="wrap">
<p class="eyebrow">Sheet 04 · meaning-review queue</p>
<h1 style="margin-top:8px;font-size:clamp(30px,3.2vw,44px)">Review queue. <em>{F['awaiting']} waiting, {rv} reviewed.</em></h1>
<nav class="tabs" aria-label="Queue"><a href="app.html" data-tab="waiting">Waiting · {F['awaiting']}</a><a href="app.html?tab=reviewed" data-tab="reviewed">Reviewed · {rv}</a></nav>
<div class="app-bar">
<div class="field" style="flex:1 1 240px"><label for="qq">Search drafts</label><input type="search" id="qq" autocomplete="off" placeholder="control, trust, verifier"></div>
<div class="field" style="flex:0 1 260px"><label for="qlim">Fundamental limit</label><select id="qlim"></select></div>
<div class="field" style="flex:0 1 200px"><label for="qstate">Prototype state</label><select id="qstate"><option value="populated">Populated</option><option value="empty">Empty</option><option value="loading">Loading</option><option value="error">Error</option></select></div>
</div>
<p class="mono" id="qstatus" role="status" style="font-size:13px;color:#54493f;margin:0 0 10px"></p>
<div class="app-grid">
<div class="qlist" id="qlist"></div>
<div class="panel" id="qdetail"></div>
</div>
<p class="cap" style="margin-top:16px">Internal page: all {n} drafts with titles as written, read from analysis/trends/*.json at build time. The decision form runs in this tab only: prototype · nothing sent. To record a real decision, use scripts/review_ledger.py record.</p>
</div>
</section>""", "app.html", internal=True)

    pairs = [(x[0], x[1]) for x in F["pairs"]]
    pair_txt = " · ".join(f"{lab} {a} → {b}" for lab, (a, b) in zip(("Packets", "Briefs", "Signals"), pairs))
    SL = [
        dict(t="Title", c="dkS", art="floor",
             text=f'<p class="row52" style="color:#e3b98f;margin:0">Frontier Signal Atlas</p><h2>{n} drafts wait at one gate. <em>{rv} reviewed.</em></h2>',
             lines=["Frontier Signal Atlas.", f"{n} trend drafts wait at one review gate.", f"{rv} have been reviewed by a person."],
             cap="FIG. D1 — The whole floor: six stations and the ghost of allowed claims. Rust: the review gate.", dwg="FSA-DK-01"),
        dict(t="How it works", c="ltS", art="route", text="<h2>Scripts check the format. <em>A person checks the meaning.</em></h2>",
             lines=["Scripts check the format.", "A person checks the meaning.", "Route: harvest · draft · format · review · watch · bet."],
             cap="FIG. D2 — Six stations, one route, then a ghost. Rust: step 4, meaning review.", dwg="FSA-DK-02"),
        dict(t="Evidence", c="ltS", art="pairs",
             text=(f'<h2>The README and the data <em>disagree on {n_readme} counts.</em></h2>' if n_readme else f'<h2>The README now matches the data. <em>{len(F["no_page"])} drafts have no page.</em></h2>') + f'<p class="row52" style="margin:0;color:#54493f">{pair_txt}</p>',
             lines=([f"The README and the data disagree on {n_readme} counts."] if n_readme else ["The README now matches the data.", f"{len(F['no_page'])} trend drafts have no taxonomy subtheme, so no trend page (N-26)."]) + [f"{lab}: README {a}, data {b}." for lab, (a, b) in zip(("Packets", "Trend briefs", "Signals"), pairs)],
             cap=("FIG. D3 — Pairs of blocks, README (dotted) beside data (solid), each pair to its own scale." if n_readme else "FIG. D3 — Pairs of blocks, README (dotted) beside data (solid): each pair now matches.") + " Rust: trend briefs. Sources: README.md and the data files (evidence register).", dwg="FSA-DK-03"),
        dict(t="What is not built", c="ltS", art="gap",
             text=f'<h2>An accept <em>promotes nothing.</em></h2><p class="row52" style="margin:0;color:#54493f">Policy at {ref(L, chr(34) + "promotion_rule" + chr(34))} · no code</p>' if promo_ghost else "<h2>An accept <em>promotes the draft.</em></h2>",
             lines=(["An accept promotes nothing.", f"The policy is written down: {ref(L, chr(34) + 'promotion_rule' + chr(34))}.", f"No script sets claims_allowed to true ({rec} only appends)."] if promo_ghost else ["An accept promotes the draft.", f"Code: {F['promotion']}."]),
             cap="FIG. D4 — The gate, then a ghost: the promotion step has no code. Ghost source: none in scripts/. Rust: the gate." if promo_ghost else "FIG. D4 — The gate and the promotion step. Rust: the gate.", dwg="FSA-DK-04"),
        dict(t="Next", c="dkS", art="gate",
             text='<h2>Record one decision. <em>Then build the step it needs.</em></h2><p class="row52" style="margin:0"><a href="app.html">Open the review queue →</a></p>',
             lines=["Record one decision.", "Then build the step that turns an accept into allowed claims.", f"Open the review queue: {F['awaiting']} waiting, {rv} reviewed."],
             cap="FIG. D5 — The gate alone, waiting for its first decision. Rust: the gate.", dwg="FSA-DK-05"),
    ]
    slides = "".join(
        f'<section class="slide {s["c"]}" data-title="{s["t"]}" aria-roledescription="slide" aria-label="{k + 1} of 5: {s["t"]}"><div class="s-text">{s["text"]}</div><div class="s-art" data-art="{s["art"]}" aria-hidden="true"></div></section>'
        for k, s in enumerate(SL))
    notes = "".join(
        f'<div class="slide-note"{" hidden" if k else ""}><ol class="slide-text">' + "".join(f"<li>{esc(x)}</li>" for x in s["lines"]) + f'</ol><div class="in"><div><p class="eyebrow">Slide {k + 1} of 5 · {s["t"]}</p><p class="cap" style="margin-top:4px">{esc(s["cap"])}</p></div>{tb(s["dwg"], "DRAFT", "A", 380)}</div></div>'
        for k, s in enumerate(SL))
    page("deck.html", "Signal atlas deck", "Five slides at 16:9 on every screen. Arrow keys move between slides; full screen rotates the slide on phones.", "deck", f"""<div class="deck-shell" role="region" aria-label="Deck. Use the left and right arrow keys.">
<h1 class="sr-only">Frontier Signal Atlas deck</h1>
<div class="deck-frame"><div class="stage-box"><div class="stage">{slides}</div></div></div>
<div class="deck-notes" aria-live="polite">{notes}</div>
<div class="deck-bar"><button class="cta" id="dprev" type="button">← Previous</button><div class="dots"></div><span id="dcount" class="mono" style="font-size:13px;min-width:56px;text-align:center"></span><button class="cta" id="dnext" type="button">Next →</button><button class="cta ghost" id="dfull" type="button" aria-pressed="false">Full screen</button></div>
</div>""", "deck.html")

    rev_days = F["revisit"].get("partial", "—")
    tasks = [
        (1, "From the scale model on the home page, open the station where a person decides.", "Review queue opens from station 04", "index.html?task=1"),
        (2, "Find the file and line that show how many human reviews have been recorded.", "N-02 opens in the number inspector", "index.html?task=2"),
        (3, "In the review queue, show only drafts that bottom out in incentive_or_proxy_gap, then open “Verifier Selection Gaps & Reward Hacking”.", "That draft opens with the filter on", "app.html?task=3"),
        (4, "Record a Revise decision with a partial grade on any draft. Fix anything the form flags.", f"“prototype · nothing sent” shows with a {rev_days}-day revisit", "app.html?task=4"),
        (5, "The review queue failed to load. Get it back.", "The list loads after “Try again”", "app.html?state=error&task=5"),
    ]
    rows = "".join(
        f'<tr data-task="{k}"><td class="mono" data-l="ID">T{k}</td><td data-l="Task">{esc(t)}<br><span class="mono" style="font-size:13px;color:#54493f">Success: {esc(s)}</span></td><td data-l="Start"><a href="{esc(u)}">Start task {k}</a></td><td class="st mono" data-l="Result">—</td></tr>'
        for k, t, s, u in tasks)
    page("test.html", "Test this prototype", "Five end-user tasks to try, each with a start link and a clear success state.", "test", f"""<section class="sec" style="padding-top:32px">
<div class="wrap">
<p class="eyebrow">Sheet 05 · test this prototype</p>
<h1 style="margin-top:8px;max-width:22ch;font-size:clamp(30px,3.4vw,48px)">Five tasks, no hints. <em>Note where you got stuck.</em></h1>
<p class="lead">Start a task and do it as you would. “Task complete” shows when you are done. Results stay in this browser tab only; nothing is sent.</p>
<div class="grid g2" style="margin-top:28px;align-items:start">
<div class="tbl-wrap"><table class="stack"><thead><tr><th scope="col">ID</th><th scope="col">Task</th><th scope="col">Start</th><th scope="col">Result</th></tr></thead><tbody>{rows}</tbody></table></div>
<figure class="sheet" style="margin:0;box-shadow:none;border:1px solid #dccfba"><div style="display:flex;justify-content:center" id="tdial"></div>
<p style="margin:12px 0 0">The bar is worked out: 70% of the tasks, rounded up, is <span id="tneed" class="num"></span>. <button class="cta ghost" id="treset" type="button" style="margin-left:8px">Reset results</button></p>
<figcaption class="figfoot"><p class="cap">FIG. 6 — Tasks passed against the bar. Rust: your count.</p>{tb('FSA-TEST', 'LIVE IN TAB', 'A', 340)}</figcaption></figure>
</div>
<div class="notice ghostbox" style="margin-top:28px"><span><strong>What we don't know yet:</strong> how real reviewers do on these tasks. — · 0 sessions recorded.</span><span class="ghost-tag">source: no test sessions run</span></div>
</div>
</section>""", "test.html")

    page("404.html", "Page not found", "This page is not on the floor.", "notfound", f"""<section class="sec" style="padding-top:40px">
<div class="wrap" style="text-align:center">
<div style="display:flex;justify-content:center"><div style="width:200px" data-draw='{{"part":"station","variant":"ghost","tag":"404","alt":"A ghost station: this page is not built"}}'></div></div>
<p class="eyebrow">Error 404 · not found</p>
<h1 style="margin-top:12px;font-size:clamp(30px,3.4vw,48px)">This station is not on the floor. <em>Not yet, anyway.</em></h1>
<p class="lead" style="margin-left:auto;margin-right:auto">The link may be old, or the page was never built.</p>
<p style="display:flex;gap:16px;justify-content:center;flex-wrap:wrap;margin-top:24px"><a class="cta" href="index.html">Back to the model</a><a class="cta ghost" href="app.html">Open the review queue</a></p>
<div style="display:flex;justify-content:center;margin-top:32px">{tb('FSA-404', 'NOT FOUND', 'A', 380)}</div>
<p class="cap" style="margin:12px auto 0">FIG. 404 — A ghost: dashed and hatched. Ghost source: no page at this address. Rust: none, nothing is in focus.</p>
</div>
</section>""")


def write_data(F: dict, N: list[dict]) -> None:
    rm = F["rm"]
    def rmv(key, i=0):
        v = rm[key][0]
        return str(v[i]) if v else "—"
    L = F["led_p"]
    stations = [
        {"tag": "01", "name": "Course packets", "repo": str(F["packets"]), "readme": rmv("packets"), "href": "evidence.html?n=N-04"},
        {"tag": "02", "name": "Trend drafts", "repo": str(F["n"]), "readme": rmv("themes", 1), "href": "app.html"},
        {"tag": "03", "name": "Format gate", "repo": "script", "readme": "script", "href": "how.html#step-3"},
        {"tag": "04", "name": "Meaning review", "repo": f"{F['reviewed']} done", "readme": "not stated", "href": "app.html?from=model", "focus": True},
        {"tag": "05", "name": "Evidence signals", "repo": str(F["signals"]), "readme": rmv("sigs"), "href": "evidence.html?n=N-10"},
        {"tag": "06", "name": "Bet memos", "repo": str(F["bets"]), "readme": rmv("bets"), "href": "evidence.html?n=N-13"},
    ]
    limits = sorted(([k, v, ref(F["g_p"], f'"{k}"')] for k, v in F["limits"].items()), key=lambda x: -x[1])
    lines = {k: line_of(L, f'"{k}"') for k in ("strong", "partial", "misconception")}
    data = {
        "numbers": N, "stations": stations, "limits": limits, "revisit": F["revisit"], "revisitLines": lines,
        "counts": {"trends": F["n"], "awaiting": F["awaiting"], "reviewed": F["reviewed"], "entries": len(F["entries"])},
        "readmeLines": {k: v[1] for k, v in rm.items()},
        "pairs": F["pairs"], "promotion": F["promotion"], "ledgerRef": ref(L, '"entries"'),
        "recorderRef": f"{rel(F['rl_p'])}:{F['rec'][0]}-{F['rec'][1]}" if F["rec"][0] and F["rec"][1] else rel(F["rl_p"]),
        "reviews": [{k: e.get(k) for k in ("packet_id", "decision", "self_grade", "timestamp_utc", "next_revisit_utc")} for e in F["entries"]],
    }
    hdr = "/* Generated by scripts/drawing_set_site.py from data/ and analysis/. Do not edit. */\n"
    (OUT / "kit" / "data.js").write_text(hdr + "window.FSA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    trs = [{k: t[k] for k in ("slug", "title", "theme", "maturity", "limit", "status", "claims", "disproof", "file", "lStatus", "lDisproof")} for t in F["trends"]]
    (OUT / "kit" / "trends.js").write_text(hdr + "window.FSA_TRENDS = " + json.dumps(trs, ensure_ascii=False, indent=0) + ";\n", encoding="utf-8")


def check_public() -> None:
    """Fail the build if a page for public reading, or a file every page loads, carries a model or method name."""
    bad = []
    for p in sorted(OUT.glob("*.html")) + [OUT / "kit" / "data.js"]:
        if p.name == "app.html":
            continue
        for m in sorted(set(PUBLIC_NAMES.findall(p.read_text(encoding="utf-8")))):
            bad.append(f"{rel(p)}: {m}")
    if bad:
        raise SystemExit("drawing_set_site: model or method names on public pages:\n  " + "\n  ".join(bad))


def build() -> int:
    F = facts()
    rm = F["rm"]
    F["pairs"] = [[rm["packets"][0][0] if rm["packets"][0] else 0, F["packets"], False],
                  [rm["themes"][0][1] if rm["themes"][0] else 0, F["n"], True],
                  [rm["sigs"][0][0] if rm["sigs"][0] else 0, F["signals"], False]]
    N = numbers(F)
    doc_rows = {"N-06", "N-07", "N-09", "N-11", "N-14"}
    F["corrected"] = [x for x in N if x["id"] in doc_rows and x["ev"] == "sourced"]
    N = [x for x in N if x not in F["corrected"]]
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    write_data(F, N)
    build_pages(F, N)
    check_public()
    return len(list(OUT.glob("*.html")))


if __name__ == "__main__":
    print(f"built drawing-set pages -> {OUT} ({build()} pages)")
