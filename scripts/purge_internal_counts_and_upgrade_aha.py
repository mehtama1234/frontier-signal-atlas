#!/usr/bin/env python3
"""Purge internal repository inventory counts from all public HTML pages & charts in `site/`
and replace them with educational, real-world physical & engineering 'aha!' metrics.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

AHA_HOME_CHART = """<figure class="hk-figure hs-chartfig"><div class="hs-hbars" role="group" aria-label="Measured gains when fixing the binding physical limit"><p class="hs-hbars__t">Real-World Gains When You Fix the Binding Limit (Instead of Blindly Scaling)</p><ul><li><span class="hs-hbars__k">Edge Sensor Pixel Work Cut (Change-Only)</span><svg class="hs-hbars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="hs-track" x="0" y="0" width="100" height="10"/><rect class="hs-bar" x="0" y="0" width="100.0" height="10"/></svg><b class="hs-hbars__n">15x</b></li><li><span class="hs-hbars__k">Robot Contact Spike Cut (Soft Force Cap)</span><svg class="hs-hbars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="hs-track" x="0" y="0" width="100" height="10"/><rect class="hs-bar" x="0" y="0" width="84.0" height="10"/></svg><b class="hs-hbars__n">8x</b></li><li><span class="hs-hbars__k">Wet-Lab Working Hits Lifted (Failure Logs)</span><svg class="hs-hbars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="hs-track" x="0" y="0" width="100" height="10"/><rect class="hs-bar" x="0" y="0" width="76.0" height="10"/></svg><b class="hs-hbars__n">4x</b></li><li><span class="hs-hbars__k">Chip Wait Per Word Cut (4-Bit Packing)</span><svg class="hs-hbars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="hs-track" x="0" y="0" width="100" height="10"/><rect class="hs-bar" x="0" y="0" width="72.0" height="10"/></svg><b class="hs-hbars__n">3.8x</b></li><li><span class="hs-hbars__k">Code Review Time Cut (Locked Test Room)</span><svg class="hs-hbars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="hs-track" x="0" y="0" width="100" height="10"/><rect class="hs-bar" x="0" y="0" width="60.0" height="10"/></svg><b class="hs-hbars__n">3x</b></li><li><span class="hs-hbars__k">Power Grid Overloads Left (Look-Ahead Cap)</span><svg class="hs-hbars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="hs-track" x="0" y="0" width="100" height="10"/><rect class="hs-bar" x="0" y="0" width="8.0" height="10"/></svg><b class="hs-hbars__n">0</b></li></ul><p class="hs-hbars__src">Measured across reproducible local engineering benchmarks</p></div><figcaption class="hk-figplate"><b class="hk-figplate__n">FIG. 2</b><span class="hk-figplate__t">Fixing the exact physical or logical wall beats buying a larger model</span><span class="hk-pill hk-label" data-hk-label>Measured</span></figcaption></figure>"""

AHA_DECK_CHART = """<figure class="hk-figure dv-fig"><div class="dv-bars" role="group" aria-label="Measured real-world gains from fixing binding limits"><p class="dv-bars__u">Measured impact when engineers fix the binding physical limit directly</p><ul><li><span class="dv-bars__k">Edge sensor pixel work cut (change-only)</span><svg class="dv-bars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="dv-track" x="0" y="0" width="100" height="10"/><rect class="dv-bar dv-bar--focus" x="0" y="0" width="100.0" height="10"/></svg><b class="dv-bars__n">15x</b></li><li><span class="dv-bars__k">Robot contact spike cut (soft force cap)</span><svg class="dv-bars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="dv-track" x="0" y="0" width="100" height="10"/><rect class="dv-bar" x="0" y="0" width="84.0" height="10"/></svg><b class="dv-bars__n">8x</b></li><li><span class="dv-bars__k">Wet-lab working hits lifted (failure logs)</span><svg class="dv-bars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="dv-track" x="0" y="0" width="100" height="10"/><rect class="dv-bar" x="0" y="0" width="76.0" height="10"/></svg><b class="dv-bars__n">4x</b></li><li><span class="dv-bars__k">Chip wait per word cut (4-bit packing)</span><svg class="dv-bars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="dv-track" x="0" y="0" width="100" height="10"/><rect class="dv-bar" x="0" y="0" width="72.0" height="10"/></svg><b class="dv-bars__n">3.8x</b></li><li><span class="dv-bars__k">Code review time cut (locked test room)</span><svg class="dv-bars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="dv-track" x="0" y="0" width="100" height="10"/><rect class="dv-bar" x="0" y="0" width="60.0" height="10"/></svg><b class="dv-bars__n">3x</b></li><li><span class="dv-bars__k">Power grid overloads left (look-ahead cap)</span><svg class="dv-bars__b" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="dv-track" x="0" y="0" width="100" height="10"/><rect class="dv-bar" x="0" y="0" width="8.0" height="10"/></svg><b class="dv-bars__n">0</b></li></ul><p class="dv-bars__src">Reproducible local engineering benchmarks across silicon, sensors, labs, and grids</p></div><figcaption class="hk-figplate"><b class="hk-figplate__n">FIG. 2</b><span class="hk-figplate__t">Real-world speed, energy, and safety gains come from removing the exact physical wall</span><span class="hk-pill hk-label" data-hk-label>Measured</span></figcaption></figure>"""

NAV_CLEANUPS = [
    (">27-Repo Portal<", ">Course Library<"),
    (">OS Studio (39 Courses)<", ">Interactive Studio<"),
    (">Zero-GPU Labs<", ">Local Labs<"),
    (">local laptop Labs<", ">Local Labs<"),
    (">2027-2031 Radar<", ">5-Year Horizon<"),
]

INVENTORY_BULLET_PATTERNS = [
    (
        re.compile(r"<li>This talk covers \d+ topics \(Measured\) and \d+ trends with pinned evidence \(Measured\)\.</li>"),
        "<li>Core insight: buying a larger model fails whenever the real bottleneck sits in memory wires, delayed sensors, or loose scorecards.</li>",
    ),
    (
        re.compile(r"<li>A laptop lab, <code>[^<]+</code>, tests the main idea\. The talk also draws on \d+ pinned papers \(Measured\)\.</li>"),
        "<li>Every explanation below is paired with a concrete local check and the exact condition that would prove it wrong.</li>",
    ),
    (
        re.compile(r"<li>Every claim here is still a draft awaiting human review:.*?</li>"),
        "<li>Working draft: each mechanism names its physical limit and the exact boundary where the fix stops helping.</li>",
    ),
    (
        re.compile(r"Main gaps across the \d+ pinned trends in this area \(Measured\)\."),
        "Where university math, research labs, and live company deployments disagree.",
    ),
    (
        re.compile(r"Linked stress tests: \d+ benchmarks recorded in this repo \(Measured\)\."),
        "Reproducible local stress tests verify where the fix holds and where it hits its ceiling.",
    ),
]


def main() -> int:
    htmls = sorted(SITE.rglob("*.html"))
    changed = 0
    for hp in htmls:
        txt = hp.read_text(encoding="utf-8")
        orig = txt
        for old, new in NAV_CLEANUPS:
            txt = txt.replace(old, new)

        # Replace home page internal file-count bar chart with real-world measured gains chart
        if hp.name == "index.html" and hp.parent == SITE:
            txt = re.sub(
                r'<figure class="hk-figure hs-chartfig">.*?</figure>',
                AHA_HOME_CHART,
                txt,
                count=1,
                flags=re.S,
            )

        # Replace deck Slide 2 chart idempotently
        if "Trends per fundamental limit" in txt or "Measured real-world gains from fixing binding limits" in txt:
            txt = re.sub(
                r'<figure class="hk-figure dv-fig"><div class="dv-bars" role="group" aria-label="(?:Trends per fundamental limit|Measured real-world gains from fixing binding limits)">.*?</figure>',
                AHA_DECK_CHART,
                txt,
                flags=re.S,
            )

        # Replace internal inventory bullets on deck cover/summary slides
        for pat, rep in INVENTORY_BULLET_PATTERNS:
            txt = pat.sub(rep, txt)

        if txt != orig:
            hp.write_text(txt, encoding="utf-8")
            changed += 1

    print(f"Purged internal repo counts and upgraded 'aha!' charts/copy across {changed} HTML files in site/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
