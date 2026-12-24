#!/usr/bin/env python3
"""House-style helpers for the pages the Signal-Desk engine writes into a course repo (site/learn.html, site/studio.html).

- copy_house_assets(site_dir): puts the house kit (site/house-kit, MIT) and this repo's thin layer (site/house-site)
  next to the pages, so they load their fonts, tokens and page CSS from the course repo itself. Kit files are generated
  copies: a course repo that pins a different kit version is left alone.
- head(page_css): the <link>/<script> lines a page needs.
- why_ladder_figure(...), limit_bars(...): drawings and hand-made charts from the page's real content.

Every figure carries exactly one evidence label from the approved set. Standard library only.
"""
from __future__ import annotations

import html
import shutil
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[1]
KIT_SRC = HUB / "site" / "house-kit"
SITE_LAYER_SRC = HUB / "site" / "house-site"
if str(KIT_SRC) not in sys.path:
    sys.path.insert(0, str(KIT_SRC))

LABELS_OK = ("Measured", "Simulated", "Planning estimate", "Assumed", "Not known", "Illustrative")
LIMITS = [
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
]

# The kit's core files only (no demo, reference, guards or other sites' token and word files).
KIT_FILES = [
    "LICENSE", "VERSION", "HOUSE-KIT-VERSION", "fonts.css", "tokens.css", "components.css", "components.js",
    "premium.css", "premium.js", "fonts/LICENSE-SourceSerif4.txt", "fonts/source-serif-4-latin-wght-normal.woff2",
    "fonts/source-serif-4-latin-wght-italic.woff2", "drawkit/drawkit.css",
]
SITE_LAYER_FILES = [
    "site.css", "learn.css", "studio.css",
    "fonts/inter-tight-latin-400-normal.woff2", "fonts/inter-tight-latin-500-normal.woff2",
    "fonts/jetbrains-mono-latin-400-normal.woff2", "fonts/jetbrains-mono-latin-500-normal.woff2",
    "fonts/OFL-InterTight.txt", "fonts/OFL-JetBrainsMono.txt",
]


def copy_house_assets(site_dir: Path) -> dict[str, str]:
    """Copy the kit and the site layer into site_dir. Returns what was done, for the build log."""
    out: dict[str, str] = {}
    if not KIT_SRC.is_dir():
        return {"house_kit": f"missing at {KIT_SRC}: pages will fall back to system fonts and no colours"}
    ours = (KIT_SRC / "VERSION").read_text(encoding="utf-8").strip()
    kit_dst = site_dir / "house-kit"
    theirs_p = kit_dst / "VERSION"
    theirs = theirs_p.read_text(encoding="utf-8").strip() if theirs_p.is_file() else ""
    if theirs and theirs != ours:
        out["house_kit"] = f"left alone: the course pins kit {theirs}, the engine ships {ours}"
    else:
        for rel in KIT_FILES:
            src = KIT_SRC / rel
            if src.is_file():
                dst = kit_dst / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                if not dst.exists() or dst.read_bytes() != src.read_bytes():
                    shutil.copyfile(src, dst)
        out["house_kit"] = f"kit {ours} in {kit_dst}"
    layer_dst = site_dir / "house-site"
    for rel in SITE_LAYER_FILES:
        src = SITE_LAYER_SRC / rel
        if src.is_file():
            dst = layer_dst / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists() or dst.read_bytes() != src.read_bytes():
                shutil.copyfile(src, dst)
    out["house_site"] = str(layer_dst)
    return out


def head(page_css: str) -> str:
    return (
        '<link rel="stylesheet" href="house-kit/fonts.css">\n'
        '<link rel="stylesheet" href="house-kit/tokens.css">\n'
        '<link rel="stylesheet" href="house-kit/components.css">\n'
        '<link rel="stylesheet" href="house-kit/premium.css">\n'
        '<link rel="stylesheet" href="house-kit/drawkit/drawkit.css">\n'
        '<link rel="stylesheet" href="house-site/site.css">\n'
        f'<link rel="stylesheet" href="house-site/{page_css}">\n'
        '<script src="house-kit/premium.js"></script>\n'
        '<script src="house-kit/components.js" defer></script>'
    )


def drawing_defs() -> str:
    from drawkit.scene import defs

    return defs()


def why_ladder_figure(review_pending: bool, n: int = 1) -> str:
    """Five steps going down to the fundamental limit, the one thing in focus. Carries no numbers: Illustrative.
    When every packet still waits for human Meaning Review, that gate is drawn as a gap (not run)."""
    from drawkit.scene import Scene

    S = Scene(14, gp=False)
    S.slab(-1, -1, 24, 13, .5, grid=2)
    S.shadow(0, 2, 15, 6, 1, 1)
    rungs = ["What changed", "Why it helps", "Why it matters", "Simple picture", "Disproof test"]
    for k in range(5):
        h = 5.5 - k * 1.0
        S.sub(f"rung {k + 1}")
        S.box(k * 3, 2, .5, 3, 6, h, key=10 + k)
        S.line((k * 3 + .4, 2.6, .5 + h + .001), (k * 3 + .4, 7.4, .5 + h + .001), "ln", key=10.5 + k)
    S.sub("fundamental limit")
    S.box(15.5, 2, .5, 5, 6, 1.0, cls="focus", key=30)
    S.halo((18, 5, .5), 4.2, key=29)
    if review_pending:
        S.ghost(15.5, -0.6, 1.5, 5, 2, 2.6, key=40, floor=False)
    # rung labels stand in one column to the right of the stair, top to bottom, so no two leaders cross
    col_x = S.P(27, 2, 0)[0]
    top_y = S.P(0, 2, 7.5)[1]
    for k in range(5):
        at = (k * 3 + 1.5, 4.0, .5 + 5.5 - k * 1.0)
        ax, ay = S.P(*at)
        S.callout(at, col_x - ax, top_y + k * 34 - ay, str(k + 1), rungs[k], side="right", phone=k in (0, 4))
    S.callout((18, 5, 1.5), 40, 70, "L", "Fundamental limit", state="focus", side="below")
    if review_pending:
        S.callout((18, 0.4, 4.1), 70, 60, "R", "Meaning Review", "Not run", state="notrun", side="right")
    return S.figure(
        "Five questions step down, one at a time, to the fundamental limit under the idea",
        "Illustrative",
        n=n,
        caption="The 5-rung why-ladder: each packet steps down to one fundamental limit",
        labels_ok=LABELS_OK,
    )


def limit_bars(counts: dict[str, int], title: str, source: str) -> str:
    """A hand-made bar chart in the house ink, drawn to scale; HTML words stay 14px at any width."""
    max_val = max(list(counts.values()) or [1]) or 1
    rows = []
    for lim in LIMITS:
        cnt = int(counts.get(lim, 0))
        w = round(cnt / max_val * 100, 2)
        bar = f'<rect class="hs-bar" x="0" y="0" width="{w}" height="10"/>' if cnt else ""
        rows.append(
            f'<li><span class="hs-hbars__k">{html.escape(lim.replace("_", " "))}</span>'
            f'<svg class="hs-hbars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true">'
            f'<rect class="hs-track" x="0" y="0" width="100" height="10"/>{bar}</svg>'
            f'<b class="hs-hbars__n">{cnt}</b></li>'
        )
    return (
        f'<div class="hs-hbars" role="group" aria-label="{html.escape(title)}">'
        f'<p class="hs-hbars__t">{html.escape(title)}</p><ul>{"".join(rows)}</ul>'
        f'<p class="hs-hbars__src">{html.escape(source)}</p></div>'
    )


def chart_figure(inner: str, n: int, caption: str, label: str) -> str:
    if label not in LABELS_OK:
        raise ValueError(f"evidence label {label!r} is not one of {LABELS_OK}")
    return (
        f'<figure class="hk-figure hs-chartfig">{inner}'
        f'<figcaption class="hk-figplate"><b class="hk-figplate__n">FIG. {n}</b>'
        f'<span class="hk-figplate__t">{html.escape(caption)}</span>'
        f'<span class="hk-pill hk-label" data-hk-label>{html.escape(label)}</span></figcaption></figure>'
    )


def studio_figure(n: int = 1) -> str:
    """The studio's five tabs as five trays on one desk; the study and Meaning Review tray is the one in focus.
    The callouts use the tab names. Carries no numbers: Illustrative."""
    from drawkit.scene import Scene

    S = Scene(14, gp=False)
    S.slab(-1, -1, 30, 11, .5, grid=2)
    names = ["Papers & Proof", "Interactive Labs", "Platform Visionary", "Study & Meaning Review", "Executive Deck & Podcast"]
    heights = [2.2, 1.6, 2.8, 1.2, 2.0]
    for k in range(5):
        x = k * 5.6
        h = heights[k]
        S.sub(names[k])
        S.shadow(x, 1, 4.4, 7, .8, .8)
        S.box(x, 1, .5, 4.4, 7, h, cls="focus" if k == 3 else "", key=10 + k)
        top = .5 + h + .001
        if k == 0:      # papers: ruled sheets
            for j in range(4):
                S.line((x + .6, 2 + j * 1.4, top), (x + 3.8 - (j == 3) * 1.4, 2 + j * 1.4, top), "ln", key=10.5 + k)
        elif k == 1:    # labs: a slider on a track
            S.line((x + .8, 4.5, top), (x + 3.6, 4.5, top), "ln", key=10.5 + k)
            S.box(x + 2.0, 4.0, top, .7, 1.0, .5, key=10.6 + k)
        elif k == 2:    # visionary: a small block on top
            S.box(x + 1.2, 2.5, top, 2, 2.5, 1.4, key=10.6 + k)
        elif k == 3:    # review: ruled answer lines
            for j in range(3):
                S.line((x + .6, 2.4 + j * 1.6, top), (x + 3.8, 2.4 + j * 1.6, top), "ln", key=10.5 + k)
        else:           # deck: one tilted slide stands on it
            S.box(x + .8, 3, top, 2.8, .25, 1.8, key=10.6 + k)
    S.halo((3 * 5.6 + 2.2, 4.5, .5), 5.2, key=9)
    S.callout((2.2, 4.5, 2.7), -70, -30, "1", names[0], side="left")
    S.callout((5.6 + 2.2, 4.5, 2.1), -60, -110, "2", names[1], side="above", phone=False)
    S.callout((11.2 + 2.2, 3.7, 4.7), 70, -90, "3", names[2], side="above")
    S.callout((16.8 + 2.2, 4.5, 1.7), 30, 80, "4", names[3], state="focus", side="below")
    S.callout((22.4 + 2.2, 3.1, 4.3), 60, -60, "5", names[4], side="above", phone=False)
    return S.figure(
        "Five trays on one desk, one per studio tab; the study and Meaning Review tray is in focus",
        "Illustrative",
        n=n,
        caption="The five studio tabs, left to right",
        labels_ok=LABELS_OK,
    )
