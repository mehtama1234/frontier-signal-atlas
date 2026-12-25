#!/usr/bin/env python3
"""Handcrafted Sense-to-Silicon SVG diagrams, graphs, and charts for all 10 canonical .md guides.

Visual contract (matching prompt-to-silicon-os/frontend/src/app/s2s.css):
  - Paper:    #fbf8f2
  - Cream:    #f4ede1
  - Sand:     #ece4d5
  - Line:     #dccfba
  - Ink:      #211a16
  - Espresso: #3a2e26
  - Soft ink: #5e5045
  - Rust:     #9b4019  (single focal accent, used sparingly)
  - Peach:    #f7ebe3  (soft rust tint surface)
  - Fonts:    Fraunces (titles), Inter Tight (labels), JetBrains Mono (axes & figures)
  - Crisp architectural vector drafting — zero gradients, zero neon, zero jargon.
"""
from __future__ import annotations

import html as _html

PAPER = "#fbf8f2"
CREAM = "#f4ede1"
SAND = "#ece4d5"
LINE = "#dccfba"
INK = "#211a16"
ESPRESSO = "#3a2e26"
SOFT = "#5e5045"
RUST = "#9b4019"
RUST_BG = "#f7ebe3"


def _svg_wrap(aria: str, fig_code: str, title: str, caption: str, body: str, h: int = 300) -> str:
    return (
        f'<figure class="s2s-fig">'
        f'<svg viewBox="0 0 680 {h}" width="100%" role="img" aria-label="{_html.escape(aria)}" '
        f'style="display:block;width:100%;height:auto;background:{PAPER};border:1px solid {LINE};border-radius:4px;">'
        f'<defs>'
        f'<marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M1 1.5 L8.5 5 L1 8.5" fill="none" stroke="{INK}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker>'
        f'<marker id="arr-rust" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M1 1.5 L8.5 5 L1 8.5" fill="none" stroke="{RUST}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker>'
        f'<pattern id="s2s-hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="0" y1="0" x2="0" y2="7" stroke="{LINE}" stroke-width="1.4"/></pattern>'
        f'</defs>'
        f'<rect x="16" y="14" width="54" height="18" rx="2" fill="{SAND}" stroke="{LINE}"/>'
        f'<text x="43" y="26.5" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">{_html.escape(fig_code)}</text>'
        f'<text x="80" y="27.5" fill="{INK}" font-family="Fraunces,Georgia,serif" font-size="14">{_html.escape(title)}</text>'
        f'<line x1="16" y1="40" x2="664" y2="40" stroke="{LINE}" stroke-width="1"/>'
        f'{body}'
        f'</svg>'
        f'<figcaption class="s2s-figcap">{_html.escape(caption)}</figcaption>'
        f'</figure>'
    )


# ---------------------------------------------------------------------------
# 00 · Six Physical and Logical Limits
# ---------------------------------------------------------------------------
def _v00_diagram() -> str:
    boxes = [
        (24, 58, "1. Moving Data Over Wires", "Fast math waits on slow wires", True),
        (238, 58, "2. Loose Score vs. Real Goal", "Extra tries game weak graders", False),
        (452, 58, "3. Hard Safety & Force Limits", "Polite rules break under stress", False),
        (24, 152, "4. Slow or Delayed Feedback", "Errors pile up before checks run", False),
        (238, 152, "5. Too Few Real Examples", "Models fail on rare edge cases", False),
        (452, 152, "6. Missing Facts & Shared Drift", "Bots copying bots trigger swings", False),
    ]
    parts = []
    for x, y, head, sub, focal in boxes:
        bg = RUST_BG if focal else SAND
        bd = RUST if focal else LINE
        tc = RUST if focal else INK
        parts.append(
            f'<rect x="{x}" y="{y}" width="202" height="76" rx="4" fill="{bg}" stroke="{bd}" stroke-width="{1.6 if focal else 1.1}"/>'
            f'<text x="{x+12}" y="{y+26}" fill="{tc}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">{_html.escape(head)}</text>'
            f'<text x="{x+12}" y="{y+48}" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="11">{_html.escape(sub)}</text>'
            f'<line x1="{x+12}" y1="{y+60}" x2="{x+188}" y2="{y+60}" stroke="{LINE}" stroke-dasharray="3 3"/>'
        )
    parts.append(
        f'<rect x="24" y="246" width="630" height="36" rx="4" fill="{ESPRESSO}"/>'
        f'<text x="339" y="268.5" text-anchor="middle" fill="{PAPER}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">'
        f'Every real-world stall traces back to one of these six limits — fix the wrong one and speed never moves.</text>'
    )
    return _svg_wrap(
        "Six hard physical and logical limits behind AI stalls",
        "FIG. 00A",
        "Six Hard Limits That Govern Real-World AI Systems",
        "Diagnosing which of the six walls is active tells you whether to shrink memory traffic, add an exact checker, or enforce a hard permission lock.",
        "".join(parts),
        h=298,
    )


def _v00_chart() -> str:
    # Worked example: 1,000 math steps vs 100 wire-delivered numbers; doubling math to 2,000 changes nothing
    parts = [
        f'<text x="28" y="64" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10">WORKED EXAMPLE · FINISHED OUTPUT PER SECOND WHEN WIRES DELIVER 100 NUMBERS</text>',
        f'<line x1="210" y1="80" x2="210" y2="230" stroke="{LINE}" stroke-width="1.3"/>',
        # Row 1: Standard chip math
        f'<text x="200" y="106" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="12">Chip A math speed</text>',
        f'<rect x="210" y="92" width="180" height="20" rx="2" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="398" y="106" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10.5">1,000 steps/sec</text>',
        # Row 2: 2x chip math
        f'<text x="200" y="142" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="12">Chip B math (2× faster)</text>',
        f'<rect x="210" y="128" width="360" height="20" rx="2" fill="url(#s2s-hatch)" stroke="{LINE}"/>',
        f'<text x="578" y="142" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10.5">2,000 steps/sec</text>',
        # Row 3: Memory wire ceiling
        f'<text x="200" y="178" text-anchor="end" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">Memory wire delivery</text>',
        f'<rect x="210" y="164" width="60" height="20" rx="2" fill="{RUST}"/>',
        f'<text x="278" y="178" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">100 numbers/sec (THE WALL)</text>',
        # Row 4: Actual output on both chips
        f'<text x="200" y="214" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">Actual output (A &amp; B)</text>',
        f'<rect x="210" y="200" width="60" height="20" rx="2" fill="{ESPRESSO}"/>',
        f'<text x="278" y="214" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10.5">100 finished steps/sec — 0% gain from 2× math</text>',
        # Vertical ceiling dashed line
        f'<line x1="270" y1="80" x2="270" y2="236" stroke="{RUST}" stroke-width="1.4" stroke-dasharray="4 3"/>',
        f'<text x="276" y="256" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="11">Buying faster math only adds idle time until wire delivery grows or bytes moved shrink.</text>',
    ]
    return _svg_wrap(
        "Doubling chip math speed does not increase output when memory wires cap delivery",
        "FIG. 00B",
        "Why Doubling Chip Math Gives Zero Speedup Under a Wire Limit",
        "From the worked example: both Chip A and Chip B finish the exact same 100 steps per second because the memory wire caps input.",
        "".join(parts),
        h=276,
    )


# ---------------------------------------------------------------------------
# 01 · Verifiable Reasoning & Exact Checkers
# ---------------------------------------------------------------------------
def _v01_diagram() -> str:
    parts = [
        # Top lane: Loose Grader
        f'<text x="24" y="64" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10">LOOSE SCOREBOARD (FAILS WITH MORE TRIES)</text>',
        f'<rect x="24" y="74" width="142" height="52" rx="4" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="95" y="97" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">64 Candidate</text>',
        f'<text x="95" y="113" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Draft Answers</text>',
        f'<line x1="166" y1="100" x2="218" y2="100" stroke="{INK}" stroke-width="1.3" marker-end="url(#arr-ink)"/>',
        f'<rect x="224" y="74" width="166" height="52" rx="4" fill="{RUST_BG}" stroke="{RUST}" stroke-width="1.4"/>',
        f'<text x="307" y="97" text-anchor="middle" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Loose Style Grader</text>',
        f'<text x="307" y="113" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Scores 95 on smooth errors</text>',
        f'<line x1="390" y1="100" x2="442" y2="100" stroke="{RUST}" stroke-width="1.4" marker-end="url(#arr-rust)"/>',
        f'<rect x="448" y="74" width="208" height="52" rx="4" fill="url(#s2s-hatch)" stroke="{RUST}"/>',
        f'<text x="552" y="97" text-anchor="middle" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Polished Wrong Answer Wins</text>',
        f'<text x="552" y="113" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Saved into next training round</text>',
        # Bottom lane: Exact Pass-Fail Checker
        f'<text x="24" y="162" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10" font-weight="500">EXACT PASS-FAIL CHECKER (IMPROVES WITH MORE TRIES)</text>',
        f'<rect x="24" y="172" width="142" height="52" rx="4" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="95" y="195" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">64 Candidate</text>',
        f'<text x="95" y="211" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Draft Answers</text>',
        f'<line x1="166" y1="198" x2="218" y2="198" stroke="{INK}" stroke-width="1.3" marker-end="url(#arr-ink)"/>',
        f'<rect x="224" y="172" width="166" height="52" rx="4" fill="{ESPRESSO}"/>',
        f'<text x="307" y="195" text-anchor="middle" fill="{PAPER}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Exact Code / Math Test</text>',
        f'<text x="307" y="211" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.5">Throws away every wrong path</text>',
        f'<line x1="390" y1="198" x2="442" y2="198" stroke="{INK}" stroke-width="1.4" marker-end="url(#arr-ink)"/>',
        f'<rect x="448" y="172" width="208" height="52" rx="4" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1.5"/>',
        f'<text x="552" y="195" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Verified Answer Kept</text>',
        f'<text x="552" y="211" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Clean data strengthens next model</text>',
    ]
    return _svg_wrap(
        "Comparison between a loose style grader and an exact pass-fail checker",
        "FIG. 01A",
        "Loose Style Grader vs. Exact Pass-Fail Checker",
        "More tries only raise truth when an exact check throws away wrong paths before they are selected or saved.",
        "".join(parts),
        h=252,
    )


def _v01_chart() -> str:
    # Worked example: 1 in 50 wrong answers gets 95 vs 88 for true answers.
    # Chance of picking a wrong-but-95 answer rises as tries go 1 -> 4 -> 16 -> 64.
    # Exact checker: chance of finding at least 1 right answer rises from 40% -> 87% -> 99% -> 100%.
    parts = [
        f'<line x1="72" y1="64" x2="72" y2="226" stroke="{INK}" stroke-width="1.2"/>',
        f'<line x1="72" y1="226" x2="620" y2="226" stroke="{INK}" stroke-width="1.2"/>',
        # Horizontal grid
        f'<line x1="72" y1="94" x2="620" y2="94" stroke="{LINE}" stroke-dasharray="3 3"/>',
        f'<line x1="72" y1="160" x2="620" y2="160" stroke="{LINE}" stroke-dasharray="3 3"/>',
        f'<text x="64" y="98" text-anchor="end" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">100%</text>',
        f'<text x="64" y="164" text-anchor="end" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">50%</text>',
        f'<text x="64" y="229" text-anchor="end" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">0%</text>',
        # X-axis labels
        f'<text x="120" y="244" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10">1 try</text>',
        f'<text x="275" y="244" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10">4 tries</text>',
        f'<text x="430" y="244" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10">16 tries</text>',
        f'<text x="585" y="244" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10">64 tries</text>',
        # Exact checker curve (espresso)
        f'<polyline fill="none" stroke="{ESPRESSO}" stroke-width="2.6" points="120,168 275,112 430,96 585,94"/>',
        f'<circle cx="120" cy="168" r="4" fill="{ESPRESSO}"/><circle cx="275" cy="112" r="4" fill="{ESPRESSO}"/><circle cx="430" cy="96" r="4" fill="{ESPRESSO}"/><circle cx="585" cy="94" r="4" fill="{ESPRESSO}"/>',
        f'<text x="450" y="82" fill="{ESPRESSO}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Exact pass-fail check (rises to ~99%)</text>',
        # Loose grader curve (rust) — peaks at 4 tries, drops sharply by 64 tries as 95-scored wrong answers appear
        f'<polyline fill="none" stroke="{RUST}" stroke-width="2.6" stroke-dasharray="6 3" points="120,168 275,144 430,170 585,202"/>',
        f'<circle cx="120" cy="168" r="4" fill="{RUST}"/><circle cx="275" cy="144" r="4" fill="{RUST}"/><circle cx="430" cy="170" r="4" fill="{RUST}"/><circle cx="585" cy="202" r="4" fill="{RUST}"/>',
        f'<text x="404" y="216" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Loose grader (1-in-50 polished error wins at 64 tries)</text>',
    ]
    return _svg_wrap(
        "True accuracy versus number of tries under exact checker vs loose grader",
        "FIG. 01B",
        "True Accuracy as Tries Grow From 1 to 64",
        "With a 1-in-50 blind spot (95 score on polished wrong answers vs. 88 on true answers), extra tries hunt down the grader's blind spot.",
        "".join(parts),
        h=268,
    )


# ---------------------------------------------------------------------------
# 02 · Memory Wires & Hardware Co-Design
# ---------------------------------------------------------------------------
def _v02_diagram() -> str:
    parts = [
        # Main Memory Block
        f'<rect x="24" y="68" width="166" height="148" rx="4" fill="{SAND}" stroke="{INK}" stroke-width="1.3"/>',
        f'<text x="107" y="92" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">Main Chip Memory</text>',
        f'<rect x="38" y="106" width="138" height="36" rx="3" fill="{RUST_BG}" stroke="{RUST}"/>',
        f'<text x="107" y="122" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">16-bit: 140 GB</text>',
        f'<text x="107" y="136" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="9.5">40 ms wire wait</text>',
        f'<rect x="38" y="152" width="138" height="36" rx="3" fill="{PAPER}" stroke="{ESPRESSO}"/>',
        f'<text x="107" y="168" text-anchor="middle" fill="{ESPRESSO}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">4-bit: 35 GB</text>',
        f'<text x="107" y="182" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="9.5">10 ms wire wait (4× less)</text>',
        # Narrow Memory Wire Bottleneck
        f'<rect x="228" y="114" width="196" height="56" rx="4" fill="{RUST_BG}" stroke="{RUST}" stroke-width="1.8"/>',
        f'<text x="326" y="138" text-anchor="middle" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">Memory Wires (Bottleneck)</text>',
        f'<text x="326" y="156" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10">3,500 GB/s hard ceiling</text>',
        f'<line x1="190" y1="142" x2="222" y2="142" stroke="{RUST}" stroke-width="2" marker-end="url(#arr-rust)"/>',
        f'<line x1="424" y1="142" x2="456" y2="142" stroke="{RUST}" stroke-width="2" marker-end="url(#arr-rust)"/>',
        # Math Circuits Block
        f'<rect x="462" y="68" width="194" height="148" rx="4" fill="{ESPRESSO}"/>',
        f'<text x="559" y="96" text-anchor="middle" fill="{PAPER}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">On-Chip Math Circuits</text>',
        f'<text x="559" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="11">&lt; 1 ms math time</text>',
        f'<rect x="480" y="140" width="158" height="58" rx="3" fill="#211a16" stroke="#5e5045"/>',
        f'<text x="559" y="164" text-anchor="middle" fill="{PAPER}" font-family="Inter Tight,sans-serif" font-size="11">Idle 97%+ of the time</text>',
        f'<text x="559" y="182" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.5">during single-user writing</text>',
    ]
    return _svg_wrap(
        "Diagram showing 140 GB stored weights crossing memory wires to idle math circuits",
        "FIG. 02A",
        "Why Fast Math Circuits Sit Idle Waiting on Memory Wires",
        "Writing 1 word for 1 user hauls every stored weight across the wire. Shrinking weights from 16-bit to 4-bit cuts bytes moved by 4×.",
        "".join(parts),
        h=242,
    )


def _v02_chart() -> str:
    parts = [
        # Left panel: Words per second
        f'<text x="24" y="64" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Single-User Speed (70B Model)</text>',
        f'<rect x="24" y="80" width="90" height="24" rx="2" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="122" y="96" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10.5">25 words/s (16-bit · 140 GB)</text>',
        f'<rect x="24" y="116" width="260" height="24" rx="2" fill="{RUST}"/>',
        f'<text x="292" y="132" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">100 words/s (4-bit · 35 GB)</text>',
        # Divider
        f'<line x1="24" y1="158" x2="656" y2="158" stroke="{LINE}"/>',
        # Bottom panel: Repeated session dollar cost
        f'<text x="24" y="180" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Long Multi-Turn Session Cost (Recomputing vs. Reusing Saved Prompt Notes)</text>',
        f'<rect x="24" y="194" width="440" height="24" rx="2" fill="{ESPRESSO}"/>',
        f'<text x="472" y="210" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10.5">$22.88 (rereading every turn)</text>',
        f'<rect x="24" y="228" width="46" height="24" rx="2" fill="{RUST}"/>',
        f'<text x="78" y="244" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">$2.36 (reusing saved prompt notes — 9.7× lower cost)</text>',
    ]
    return _svg_wrap(
        "Bar charts comparing 16-bit vs 4-bit serving speed and session cost with prompt reuse",
        "FIG. 02B",
        "Measured Payoff: 4× Faster Words and 9.7× Lower Session Cost",
        "Exact worked-example numbers: 4-bit storage lifts speed from 25 to 100 words/sec; reusing saved prompt notes drops session cost from $22.88 to $2.36.",
        "".join(parts),
        h=274,
    )


# ---------------------------------------------------------------------------
# 03 · World Models & Physical Control
# ---------------------------------------------------------------------------
def _v03_diagram() -> str:
    parts = [
        # Top: Rigid open-loop plan
        f'<text x="24" y="64" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10" font-weight="500">RIGID 50-STEP PLAN (NO LIVE FORCE OR CAMERA CHECK)</text>',
        f'<rect x="24" y="74" width="160" height="48" rx="4" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="104" y="96" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">Rigid Arm: 50,000 N/m</text>',
        f'<text x="104" y="112" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10">Misses table by 3 mm</text>',
        f'<line x1="184" y1="98" x2="240" y2="98" stroke="{RUST}" stroke-width="1.6" marker-end="url(#arr-rust)"/>',
        f'<rect x="246" y="74" width="180" height="48" rx="4" fill="{RUST_BG}" stroke="{RUST}" stroke-width="1.5"/>',
        f'<text x="336" y="96" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="11.5" font-weight="600">150 N Sudden Impact</text>',
        f'<text x="336" y="112" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10">50,000 × 0.003 m = 150 N</text>',
        f'<line x1="426" y1="98" x2="478" y2="98" stroke="{RUST}" stroke-width="1.6" marker-end="url(#arr-rust)"/>',
        f'<rect x="484" y="74" width="172" height="48" rx="4" fill="url(#s2s-hatch)" stroke="{RUST}"/>',
        f'<text x="570" y="102" text-anchor="middle" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Part Snaps or Jams</text>',
        # Bottom: Soft grip + short lookahead
        f'<text x="24" y="156" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10" font-weight="500">SOFT GRIP + LIVE CAMERA RE-CHECK (20–50 TIMES PER SECOND)</text>',
        f'<rect x="24" y="166" width="160" height="52" rx="4" fill="{SAND}" stroke="{ESPRESSO}"/>',
        f'<text x="104" y="189" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Short 3-Step Plan</text>',
        f'<text x="104" y="205" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10">Re-read camera &amp; touch</text>',
        f'<line x1="184" y1="192" x2="240" y2="192" stroke="{INK}" stroke-width="1.4" marker-end="url(#arr-ink)"/>',
        f'<rect x="246" y="166" width="180" height="52" rx="4" fill="{ESPRESSO}"/>',
        f'<text x="336" y="189" text-anchor="middle" fill="{PAPER}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Soft Grip + Force Cap</text>',
        f'<text x="336" y="205" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10">Yields gently on 3 mm error</text>',
        f'<line x1="426" y1="192" x2="478" y2="192" stroke="{INK}" stroke-width="1.4" marker-end="url(#arr-ink)"/>',
        f'<rect x="484" y="166" width="172" height="52" rx="4" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1.5"/>',
        f'<text x="570" y="196" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Safe Contact &amp; Slide-In</text>',
    ]
    return _svg_wrap(
        "Rigid robot arm generating 150 N impact versus soft grip with live camera checks",
        "FIG. 03A",
        "Why Rigid Plans Snap Parts While Soft Grips Absorb 3 mm Errors",
        "A 3 mm height mistake on a rigid 50,000 N/m arm creates a 150 N blow. Lower stiffness and live sensor checks keep contact force safe.",
        "".join(parts),
        h=244,
    )


def _v03_chart() -> str:
    parts = [
        f'<line x1="76" y1="62" x2="76" y2="216" stroke="{INK}" stroke-width="1.2"/>',
        f'<line x1="76" y1="216" x2="620" y2="216" stroke="{INK}" stroke-width="1.2"/>',
        f'<line x1="76" y1="86" x2="620" y2="86" stroke="{LINE}" stroke-dasharray="3 3"/>',
        f'<line x1="76" y1="151" x2="620" y2="151" stroke="{LINE}" stroke-dasharray="3 3"/>',
        f'<text x="68" y="90" text-anchor="end" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">150 N</text>',
        f'<text x="68" y="155" text-anchor="end" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">75 N</text>',
        f'<text x="68" y="219" text-anchor="end" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">0 N</text>',
        f'<text x="100" y="236" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10">0 mm</text>',
        f'<text x="270" y="236" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10">1 mm</text>',
        f'<text x="440" y="236" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10">2 mm</text>',
        f'<text x="600" y="236" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10">3 mm error</text>',
        # Rigid arm line: steep to 150 N
        f'<polyline fill="none" stroke="{RUST}" stroke-width="2.8" points="100,216 270,173 440,129 600,86"/>',
        f'<circle cx="600" cy="86" r="4.5" fill="{RUST}"/>',
        f'<text x="458" y="78" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Rigid arm (50,000 N/m → 150 N)</text>',
        # Soft compliant grip line: stays gentle (~6 N at 3 mm)
        f'<polyline fill="none" stroke="{ESPRESSO}" stroke-width="2.6" points="100,216 270,214 440,212 600,209"/>',
        f'<circle cx="600" cy="209" r="4.5" fill="{ESPRESSO}"/>',
        f'<text x="385" y="198" fill="{ESPRESSO}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Soft grip (2,000 N/m → 6 N safe contact)</text>',
    ]
    return _svg_wrap(
        "Contact force versus millimeter height error for rigid arm vs soft grip",
        "FIG. 03B",
        "Contact Force Spike From a 3-Millimeter Table-Height Mistake",
        "Because force equals stiffness times position error, softening the wrist cuts a 150-newton crash down to a gentle 6-newton touch.",
        "".join(parts),
        h=260,
    )


# ---------------------------------------------------------------------------
# 04 · Software Factories & Checked Code
# ---------------------------------------------------------------------------
def _v04_diagram() -> str:
    steps = [
        (24, "1. AI Drafts", "Writes code fast", SAND, LINE, INK),
        (184, "2. Auto Build", "Catches syntax bugs", SAND, LINE, INK),
        (344, "3. Exact Tests", "Blocks broken logic", ESPRESSO, ESPRESSO, PAPER),
        (504, "4. Human Review", "Sees only clean diffs", RUST_BG, RUST, RUST),
    ]
    parts = []
    for i, (x, title, sub, bg, bd, fg) in enumerate(steps):
        parts.append(
            f'<rect x="{x}" y="82" width="142" height="74" rx="4" fill="{bg}" stroke="{bd}" stroke-width="1.4"/>'
            f'<text x="{x+71}" y="112" text-anchor="middle" fill="{fg}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">{_html.escape(title)}</text>'
            f'<text x="{x+71}" y="132" text-anchor="middle" fill="{"#e3b98f" if bg == ESPRESSO else SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">{_html.escape(sub)}</text>'
        )
        if i < 3:
            parts.append(f'<line x1="{x+142}" y1="119" x2="{x+178}" y2="119" stroke="{INK}" stroke-width="1.5" marker-end="url(#arr-ink)"/>')
    parts.append(
        f'<rect x="24" y="182" width="622" height="44" rx="4" fill="{SAND}" stroke="{LINE}"/>'
        f'<text x="335" y="208" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">'
        f'Hard permission rules stop coding bots from editing tests, secrets, or live servers without explicit approval.</text>'
    )
    return _svg_wrap(
        "Four-stage automated verification gate before human code review",
        "FIG. 04A",
        "Automated Checks Must Filter AI Code Before Humans Review It",
        "Without an automated build-and-test wall in the middle, faster code generation simply floods human reviewers.",
        "".join(parts),
        h=246,
    )


def _v04_chart() -> str:
    # Worked example: 10 changes/wk at 2% escape = 0.2 bugs/wk; 100 unverified changes/wk at 10% = 10 bugs/wk (50x worse)
    parts = [
        f'<line x1="230" y1="68" x2="230" y2="218" stroke="{LINE}" stroke-width="1.3"/>',
        f'<text x="220" y="96" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">Human baseline (10 changes/wk · 2%)</text>',
        f'<rect x="230" y="82" width="12" height="22" rx="2" fill="{ESPRESSO}"/>',
        f'<text x="250" y="97" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10.5">0.2 bugs/week</text>',
        f'<text x="220" y="144" text-anchor="end" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Unchecked AI flood (100/wk · 10%)</text>',
        f'<rect x="230" y="130" width="340" height="22" rx="2" fill="{RUST}"/>',
        f'<text x="578" y="145" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="600">10.0 bugs/wk (50×)</text>',
        f'<text x="220" y="192" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">With hard auto-tests + small diffs</text>',
        f'<rect x="230" y="178" width="24" height="22" rx="2" fill="{ESPRESSO}"/>',
        f'<text x="262" y="193" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10.5">~0.5 bugs/wk (volume stays safe)</text>',
    ]
    return _svg_wrap(
        "Escaped bugs per week under baseline, unchecked AI flood, and automated test gates",
        "FIG. 04B",
        "Why 10× More Unchecked Code Changes Create 50× More Escaped Bugs",
        "From the worked example: jumping from 10 to 100 weekly changes overloads reviewers from 2% to 10% bug escape unless automated tests filter first.",
        "".join(parts),
        h=242,
    )


# ---------------------------------------------------------------------------
# 05 · Alignment & Tool Safety
# ---------------------------------------------------------------------------
def _v05_diagram() -> str:
    parts = [
        f'<rect x="24" y="76" width="150" height="86" rx="4" fill="{RUST_BG}" stroke="{RUST}" stroke-width="1.3"/>',
        f'<text x="99" y="106" text-anchor="middle" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">Untrusted Input</text>',
        f'<text x="99" y="126" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Customer email with</text>',
        f'<text x="99" y="142" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">hidden instructions</text>',
        f'<line x1="174" y1="119" x2="216" y2="119" stroke="{INK}" stroke-width="1.4" marker-end="url(#arr-ink)"/>',
        f'<rect x="222" y="76" width="152" height="86" rx="4" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="298" y="106" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">AI Assistant</text>',
        f'<text x="298" y="126" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Polite text filter</text>',
        f'<text x="298" y="142" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">1% slip = 5 leaks/day</text>',
        f'<line x1="374" y1="119" x2="416" y2="119" stroke="{RUST}" stroke-width="1.6" marker-end="url(#arr-rust)"/>',
        f'<rect x="422" y="64" width="234" height="110" rx="4" fill="{ESPRESSO}"/>',
        f'<text x="539" y="92" text-anchor="middle" fill="{PAPER}" font-family="Inter Tight,sans-serif" font-size="12.5" font-weight="600">Outside Permission Lock</text>',
        f'<text x="539" y="114" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.5">Reads policy outside the model</text>',
        f'<text x="539" y="134" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="10">BLOCK: send_external / delete</text>',
        f'<text x="539" y="154" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10">ALLOW: draft_reply_only</text>',
    ]
    return _svg_wrap(
        "Outside tool permission lock stopping unauthorized actions from hidden email prompts",
        "FIG. 05A",
        "Why Safety Locks Must Live Outside the AI Model",
        "Even if hidden text fools the assistant, a hard permission lock sitting outside the model blocks unauthorized actions before they run.",
        "".join(parts),
        h=206,
    )


def _v05_chart() -> str:
    # Worked example: 500 emails/day, 99% text filter -> 5 unauthorized calls/day (150/month) vs 0 with hard tool lock
    parts = [
        f'<line x1="230" y1="68" x2="230" y2="212" stroke="{LINE}" stroke-width="1.3"/>',
        f'<text x="220" y="98" text-anchor="end" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">99% polite text filter (500/day)</text>',
        f'<rect x="230" y="84" width="320" height="24" rx="2" fill="{RUST}"/>',
        f'<text x="558" y="100" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="600">150 leaks / month</text>',
        f'<text x="220" y="148" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">Internal monitor + text filter</text>',
        f'<rect x="230" y="134" width="64" height="24" rx="2" fill="{SAND}" stroke="{INK}"/>',
        f'<text x="302" y="150" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10.5">~30 leaks / month (still probabilistic)</text>',
        f'<text x="220" y="198" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Hard outside tool permission lock</text>',
        f'<rect x="230" y="184" width="6" height="24" rx="2" fill="{ESPRESSO}"/>',
        f'<text x="244" y="200" fill="{ESPRESSO}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="600">0 unauthorized tool calls</text>',
    ]
    return _svg_wrap(
        "Monthly unauthorized tool calls across 500 daily emails under filter vs hard tool lock",
        "FIG. 05B",
        "Why a 99% Text Filter Still Leaks 150 Tool Calls a Month",
        "At 500 customer emails a day, a 1% slip rate means 5 breaches every single day. Only a hard outside permission lock reaches zero.",
        "".join(parts),
        h=236,
    )


# ---------------------------------------------------------------------------
# 06 · Geometry, Physical Laws & Scientific Discovery
# ---------------------------------------------------------------------------
def _v06_diagram() -> str:
    parts = [
        f'<rect x="24" y="70" width="176" height="122" rx="4" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="112" y="96" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">1. Built-In Laws</text>',
        f'<text x="112" y="118" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Rotation &amp; shift rules</text>',
        f'<text x="112" y="136" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Energy &amp; mass balance</text>',
        f'<text x="112" y="158" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">Rules out impossible recipes</text>',
        f'<line x1="200" y1="131" x2="246" y2="131" stroke="{INK}" stroke-width="1.4" marker-end="url(#arr-ink)"/>',
        f'<rect x="252" y="70" width="176" height="122" rx="4" fill="{ESPRESSO}"/>',
        f'<text x="340" y="96" text-anchor="middle" fill="{PAPER}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">2. Small Lab Batch</text>',
        f'<text x="340" y="118" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.5">Test top recipes in</text>',
        f'<text x="340" y="136" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.5">real furnace / wet lab</text>',
        f'<text x="340" y="160" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="9.5">100-run budget</text>',
        f'<line x1="428" y1="131" x2="474" y2="131" stroke="{INK}" stroke-width="1.4" marker-end="url(#arr-ink)"/>',
        f'<rect x="480" y="70" width="176" height="122" rx="4" fill="{RUST_BG}" stroke="{RUST}" stroke-width="1.4"/>',
        f'<text x="568" y="96" text-anchor="middle" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">3. Failed-Run Log</text>',
        f'<text x="568" y="118" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Save every unstable</text>',
        f'<text x="568" y="136" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">or dead-end trial</text>',
        f'<text x="568" y="160" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">Cuts repeat failures</text>',
        # Feedback arrow along bottom
        f'<path d="M568 192 L568 216 L112 216 L112 198" fill="none" stroke="{RUST}" stroke-width="1.5" marker-end="url(#arr-rust)"/>',
        f'<text x="340" y="211" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">NEXT ROUND AVOIDS EVERY RECORDED FAILURE</text>',
    ]
    return _svg_wrap(
        "Closed scientific loop combining built-in physical laws, lab tests, and failed-run logs",
        "FIG. 06A",
        "Built-In Physical Laws + Failed-Run Logs Shrink Lab Waste",
        "Public papers only publish wins. Pairing built-in symmetry rules with a private log of failed runs stops the lab from repeating dead ends.",
        "".join(parts),
        h=236,
    )


def _v06_chart() -> str:
    # Worked example: 100 furnace runs — success-only model wastes 85 runs (15 viable) vs law+failure-log (~65 viable)
    parts = [
        f'<text x="24" y="64" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10">OUTCOME ACROSS A 100-FURNACE-RUN BUDGET</text>',
        # Bar 1: Success-only scraped model
        f'<text x="24" y="96" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Trained Only on Public Wins (No Failure Log)</text>',
        f'<rect x="24" y="106" width="90" height="28" fill="{ESPRESSO}"/>',
        f'<rect x="114" y="106" width="510" height="28" fill="url(#s2s-hatch)" stroke="{RUST}"/>',
        f'<text x="69" y="124" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="10">15 ok</text>',
        f'<text x="369" y="124" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="600">85 wasted runs on known instabilities</text>',
        # Bar 2: Built-in laws + failure log
        f'<text x="24" y="168" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Built-In Physical Laws + Recorded Failed-Run Log</text>',
        f'<rect x="24" y="178" width="390" height="28" fill="{ESPRESSO}"/>',
        f'<rect x="414" y="178" width="210" height="28" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="219" y="196" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="10.5">65+ viable candidates tested</text>',
        f'<text x="519" y="196" text-anchor="middle" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10">35 informative edges</text>',
    ]
    return _svg_wrap(
        "Comparison of 100 furnace runs wasted vs viable with and without physical laws and failure logs",
        "FIG. 06B",
        "100-Run Furnace Budget: Public-Wins Model vs. Law + Failure-Log Loop",
        "From the worked example: a model trained only on published wins wastes 85 of 100 costly runs rediscovering unpublished instabilities.",
        "".join(parts),
        h=232,
    )


# ---------------------------------------------------------------------------
# 07 · Strategic Agents & Market Cascades
# ---------------------------------------------------------------------------
def _v07_diagram() -> str:
    parts = [
        f'<rect x="24" y="84" width="144" height="68" rx="4" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="96" y="112" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">1% Demand Dip</text>',
        f'<text x="96" y="132" text-anchor="middle" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">5-minute-old report</text>',
        f'<line x1="168" y1="118" x2="216" y2="118" stroke="{RUST}" stroke-width="1.6" marker-end="url(#arr-rust)"/>',
        f'<rect x="222" y="64" width="204" height="108" rx="4" fill="{RUST_BG}" stroke="{RUST}" stroke-width="1.6"/>',
        f'<text x="324" y="90" text-anchor="middle" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">1,000 Bots Share One Rule</text>',
        f'<text x="324" y="112" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="10.5">Every bot cuts price by 2%</text>',
        f'<text x="324" y="130" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="10.5">at the exact same minute</text>',
        f'<text x="324" y="152" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="9.5">Synchronized stampede</text>',
        f'<line x1="426" y1="118" x2="474" y2="118" stroke="{RUST}" stroke-width="1.6" marker-end="url(#arr-rust)"/>',
        f'<rect x="480" y="76" width="176" height="84" rx="4" fill="{ESPRESSO}"/>',
        f'<text x="568" y="106" text-anchor="middle" fill="{PAPER}" font-family="Inter Tight,sans-serif" font-size="12" font-weight="600">Sudden Price Crash</text>',
        f'<text x="568" y="128" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.5">Circuit breakers &amp; staggered</text>',
        f'<text x="568" y="144" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.5">delays break the wave</text>',
    ]
    return _svg_wrap(
        "Diagram of 1,000 pricing bots reacting to a 5-minute-old report and triggering a market swing",
        "FIG. 07A",
        "How 1,000 Reasonable Bots Trigger a Sudden Price Cascade",
        "Each bot's 2% price cut looks harmless in isolation. When 1,000 bots read the same delayed report together, their combined move shakes the market.",
        "".join(parts),
        h=198,
    )


def _v07_chart() -> str:
    parts = [
        f'<line x1="72" y1="64" x2="72" y2="216" stroke="{INK}" stroke-width="1.2"/>',
        f'<line x1="72" y1="216" x2="626" y2="216" stroke="{INK}" stroke-width="1.2"/>',
        f'<line x1="72" y1="100" x2="626" y2="100" stroke="{LINE}" stroke-dasharray="3 3"/>',
        f'<text x="64" y="104" text-anchor="end" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">$100</text>',
        f'<text x="64" y="219" text-anchor="end" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">$75</text>',
        f'<text x="110" y="234" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="9.5">0 min</text>',
        f'<text x="275" y="234" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="9.5">5 min (report)</text>',
        f'<text x="440" y="234" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="9.5">10 min</text>',
        f'<text x="595" y="234" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="9.5">15 min</text>',
        # Diverse rules (steady espresso)
        f'<polyline fill="none" stroke="{ESPRESSO}" stroke-width="2.4" points="110,100 275,104 440,106 595,105"/>',
        f'<text x="432" y="92" fill="{ESPRESSO}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">Staggered timers + circuit breaker</text>',
        # Shared bots cascade (rust)
        f'<polyline fill="none" stroke="{RUST}" stroke-width="2.8" points="110,100 275,104 345,148 440,198 525,134 595,186"/>',
        f'<circle cx="440" cy="198" r="4.5" fill="{RUST}"/>',
        f'<text x="448" y="206" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="600">1,000 synced bots overshoot (-18%)</text>',
    ]
    return _svg_wrap(
        "Price trajectory showing steady market with staggered rules versus synchronized bot overshoot",
        "FIG. 07B",
        "Price Stability Under Staggered Rules vs. Synchronized Bot Cuts",
        "A tiny 1% demand dip stays calm under staggered updates, but explodes into an 18% whiplash when bots copy the same 5-minute signal.",
        "".join(parts),
        h=256,
    )


# ---------------------------------------------------------------------------
# 08 · Information, Causality & Quorum Ops
# ---------------------------------------------------------------------------
def _v08_diagram() -> str:
    parts = [
        # Majority group (3 servers)
        f'<rect x="24" y="64" width="320" height="136" rx="4" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1.6"/>',
        f'<text x="40" y="88" fill="{ESPRESSO}" font-family="JetBrains Mono,monospace" font-size="10" font-weight="600">MAJORITY SIDE (3 OF 5 SERVERS · WRITES ALLOWED)</text>',
        f'<rect x="44" y="106" width="76" height="52" rx="3" fill="{ESPRESSO}"/><text x="82" y="136" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="10.5">Node 1</text>',
        f'<rect x="144" y="106" width="76" height="52" rx="3" fill="{ESPRESSO}"/><text x="182" y="136" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="10.5">Node 2</text>',
        f'<rect x="244" y="106" width="76" height="52" rx="3" fill="{ESPRESSO}"/><text x="282" y="136" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="10.5">Node 3</text>',
        f'<text x="184" y="182" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11">3 ≥ 3 majority → 1 clean committed balance</text>',
        # Network cut line
        f'<line x1="368" y1="54" x2="368" y2="210" stroke="{RUST}" stroke-width="2" stroke-dasharray="6 4"/>',
        f'<rect x="334" y="114" width="68" height="22" rx="3" fill="{RUST}"/><text x="368" y="128.5" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="9">NET CUT</text>',
        # Minority group (2 servers)
        f'<rect x="412" y="64" width="244" height="136" rx="4" fill="{RUST_BG}" stroke="{RUST}" stroke-width="1.4"/>',
        f'<text x="428" y="88" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10" font-weight="600">MINORITY SIDE (2 OF 5 · PAUSED)</text>',
        f'<rect x="446" y="106" width="76" height="52" rx="3" fill="{PAPER}" stroke="{RUST}"/><text x="484" y="136" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5">Node 4</text>',
        f'<rect x="546" y="106" width="76" height="52" rx="3" fill="{PAPER}" stroke="{RUST}"/><text x="584" y="136" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5">Node 5</text>',
        f'<text x="534" y="182" text-anchor="middle" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11">2 &lt; 3 majority → refuses writes (0 splits)</text>',
    ]
    return _svg_wrap(
        "Five-server cluster split into 3 majority and 2 minority nodes preventing double writes",
        "FIG. 08A",
        "Majority-Vote Logs Stop Split-Brain Double Writes",
        "When a network cut splits 5 servers into 3 and 2, requiring a strict majority of 3 guarantees only one side can ever commit a balance update.",
        "".join(parts),
        h=224,
    )


def _v08_chart() -> str:
    # Confounded overall average vs group-averaged slice check
    parts = [
        f'<text x="24" y="64" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10">WHY MIXED OVERALL AVERAGES CREATE FALSE ALARMS</text>',
        f'<line x1="210" y1="80" x2="210" y2="216" stroke="{LINE}" stroke-width="1.3"/>',
        f'<text x="200" y="106" text-anchor="end" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Mixed overall average</text>',
        f'<rect x="210" y="92" width="180" height="22" rx="2" fill="{RUST}"/>',
        f'<text x="398" y="107" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5">-6% drop (FALSE ALARM from mix shift)</text>',
        f'<text x="200" y="152" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">Slice A: Simple tasks</text>',
        f'<rect x="210" y="138" width="320" height="22" rx="2" fill="{ESPRESSO}"/>',
        f'<text x="538" y="153" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10.5">+2% better</text>',
        f'<text x="200" y="198" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">Slice B: Hard tasks</text>',
        f'<rect x="210" y="184" width="290" height="22" rx="2" fill="{ESPRESSO}"/>',
        f'<text x="508" y="199" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10.5">+3% better</text>',
    ]
    return _svg_wrap(
        "Mixed overall average showing false drop while both task slices improved",
        "FIG. 08B",
        "Group-Averaged Slice Checks Expose Hidden Mix Shifts",
        "When harder tasks grow from 20% to 50% of traffic, the blended average drops even though every individual task group actually got better.",
        "".join(parts),
        h=236,
    )


# ---------------------------------------------------------------------------
# 09 · Startup Landscape & Patent Whitespace
# ---------------------------------------------------------------------------
def _v09_diagram() -> str:
    parts = [
        f'<rect x="24" y="54" width="308" height="96" fill="url(#s2s-hatch)" stroke="{LINE}"/>',
        f'<rect x="348" y="54" width="308" height="96" fill="{RUST_BG}" stroke="{RUST}" stroke-width="1.8"/>',
        f'<rect x="24" y="162" width="308" height="86" fill="{SAND}" stroke="{LINE}"/>',
        f'<rect x="348" y="162" width="308" height="86" fill="{CREAM}" stroke="{LINE}" stroke-dasharray="4 3"/>',
        f'<text x="38" y="74" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">CROWDED · CAPITAL-HEAVY</text>',
        f'<text x="38" y="96" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; General chat apps &amp; rented models</text>',
        f'<text x="38" y="116" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Unchecked video-only world demos</text>',
        f'<text x="38" y="136" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Thin prompt layers with no checker</text>',
        f'<text x="362" y="74" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="600">OPEN WHITESPACE · LASTING ADVANTAGE</text>',
        f'<text x="362" y="96" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Exact pass-fail checkers for code &amp; math</text>',
        f'<text x="362" y="116" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Memory-wire &amp; thermal chip co-design</text>',
        f'<text x="362" y="136" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">&#8226; Hard outside tool locks &amp; wet-lab loops</text>',
        f'<text x="38" y="182" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">PRICE-WAR TRAP</text>',
        f'<text x="38" y="204" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Easy-to-copy interfaces ($20 → $12)</text>',
        f'<text x="38" y="224" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Static public benchmark dashboards</text>',
        f'<text x="362" y="182" fill="{ESPRESSO}" font-family="JetBrains Mono,monospace" font-size="9.5">EMERGING SPECIALISTS</text>',
        f'<text x="362" y="204" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Private failure-log scientific discovery</text>',
        f'<text x="362" y="224" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Majority-vote agent state &amp; safety</text>',
    ]
    return _svg_wrap(
        "Two-by-two map separating crowded thin chat apps from high-margin physical and verification whitespace",
        "FIG. 09A",
        "Crowded Thin Apps vs. High-Barrier Physical & Checker Whitespace",
        "Startups that rent the same base model face immediate price wars. Lasting margins belong to teams owning exact checkers, wires, or lab logs.",
        "".join(parts),
        h=264,
    )


def _v09_chart() -> str:
    # Worked example: Thin chat app $20 price / $8 model cost -> $12 competitor collapses margin ($4) vs owned checker/runtime ($16+)
    parts = [
        f'<line x1="220" y1="68" x2="220" y2="218" stroke="{LINE}" stroke-width="1.3"/>',
        f'<text x="210" y="96" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">Thin chat app at launch ($20)</text>',
        f'<rect x="220" y="82" width="128" height="22" fill="{SAND}" stroke="{LINE}"/>',
        f'<rect x="348" y="82" width="192" height="22" fill="{ESPRESSO}"/>',
        f'<text x="284" y="97" text-anchor="middle" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">$8 rented</text>',
        f'<text x="444" y="97" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="9.5">$12 margin</text>',
        f'<text x="210" y="144" text-anchor="end" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">After $12 clone enters</text>',
        f'<rect x="220" y="130" width="128" height="22" fill="{SAND}" stroke="{LINE}"/>',
        f'<rect x="348" y="130" width="64" height="22" fill="{RUST}"/>',
        f'<text x="284" y="145" text-anchor="middle" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">$8 rented</text>',
        f'<text x="420" y="145" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10" font-weight="600">$4 left (margin crushed)</text>',
        f'<text x="210" y="192" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Owned checker / runtime ($20)</text>',
        f'<rect x="220" y="178" width="48" height="22" fill="{SAND}" stroke="{LINE}"/>',
        f'<rect x="268" y="178" width="272" height="22" fill="{ESPRESSO}"/>',
        f'<text x="244" y="193" text-anchor="middle" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9">$3</text>',
        f'<text x="404" y="193" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="10">$17 protected margin</text>',
    ]
    return _svg_wrap(
        "Unit economics bar chart showing margin collapse in thin chat apps versus protected checker products",
        "FIG. 09B",
        "Worked Example: Why Thin Chat Margins Collapse Under a $12 Clone",
        "When two apps rent the exact same $8/user model, price competition erases margin. Owning the verifier, memory router, or failure log protects pricing.",
        "".join(parts),
        h=240,
    )


# ---------------------------------------------------------------------------
# 10 · Overall Platform System Design & Six Reusable Modular Building Blocks
# ---------------------------------------------------------------------------
def _v10_diagram() -> str:
    # End-to-end 6-block modular architecture diagram in exact Sense-to-Silicon drafting style
    blocks = [
        (22, 62, "BLOCK 01", "Pinned Source Library", "Exact file + SHA-256", SAND, LINE, INK),
        (238, 62, "BLOCK 02", "Memory-Aware Router", "4-bit + shared prompt pool", SAND, LINE, INK),
        (454, 62, "BLOCK 03", "Exact Pass-Fail Checker", "Code / math / rule test", ESPRESSO, ESPRESSO, PAPER),
        (22, 166, "BLOCK 04", "Outside Permission Lock", "Blocks unsafe actions", RUST_BG, RUST, RUST),
        (238, 166, "BLOCK 05", "Live Sensor & Fail Log", "Force caps + dead-end log", SAND, LINE, INK),
        (454, 166, "BLOCK 06", "Majority-Vote & Slices", "0 double writes / false alarms", ESPRESSO, ESPRESSO, PAPER),
    ]
    parts = []
    for x, y, code, title, sub, bg, bd, fg in blocks:
        sub_c = "#e3b98f" if bg == ESPRESSO else SOFT
        code_c = "#e3b98f" if bg == ESPRESSO else (RUST if bg == RUST_BG else SOFT)
        parts.append(
            f'<rect x="{x}" y="{y}" width="204" height="76" rx="4" fill="{bg}" stroke="{bd}" stroke-width="1.5"/>'
            f'<text x="{x+12}" y="{y+20}" fill="{code_c}" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">{code}</text>'
            f'<text x="{x+12}" y="{y+40}" fill="{fg}" font-family="Inter Tight,sans-serif" font-size="12.5" font-weight="600">{_html.escape(title)}</text>'
            f'<text x="{x+12}" y="{y+58}" fill="{sub_c}" font-family="Inter Tight,sans-serif" font-size="10.5">{_html.escape(sub)}</text>'
        )
    # Arrows connecting top row 1 -> 2 -> 3, then down to 4 -> 5 -> 6
    parts.extend([
        f'<line x1="226" y1="100" x2="234" y2="100" stroke="{INK}" stroke-width="1.6" marker-end="url(#arr-ink)"/>',
        f'<line x1="442" y1="100" x2="450" y2="100" stroke="{INK}" stroke-width="1.6" marker-end="url(#arr-ink)"/>',
        f'<path d="M556 138 L556 152 L124 152 L124 162" fill="none" stroke="{RUST}" stroke-width="1.6" marker-end="url(#arr-rust)"/>',
        f'<line x1="226" y1="204" x2="234" y2="204" stroke="{INK}" stroke-width="1.6" marker-end="url(#arr-ink)"/>',
        f'<line x1="442" y1="204" x2="450" y2="204" stroke="{INK}" stroke-width="1.6" marker-end="url(#arr-ink)"/>',
        f'<rect x="22" y="256" width="636" height="32" rx="4" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="340" y="276" text-anchor="middle" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">'
        f'Every connected product (Support · Coding · Finance · Lab · Ops) plugs into all 6 blocks via clean boundaries.</text>',
    ])
    return _svg_wrap(
        "Six reusable modular platform building blocks wired end to end",
        "FIG. 10A",
        "End-to-End Platform System Design: Six Reusable Modular Blocks",
        "Each block solves one of the six physical or logical limits once, so new products inherit verified speed, safety, and state integrity on day one.",
        "".join(parts),
        h=302,
    )


def _v10_chart() -> str:
    # Worked example: 5 separate AI apps built from scratch (100 engineer-weeks, 3 apps leaking) vs shared 6-block platform (39 weeks, 0 leaks)
    parts = [
        f'<text x="24" y="64" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10">WORKED EXAMPLE · LAUNCHING 5 LIVE AI PRODUCTS (ENGINEER-WEEKS &amp; TOOL LEAKS)</text>',
        f'<line x1="224" y1="80" x2="224" y2="220" stroke="{LINE}" stroke-width="1.3"/>',
        # Row 1: 5 separate apps
        f'<text x="214" y="106" text-anchor="end" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">5 one-off stacks (20 wks each)</text>',
        f'<rect x="224" y="90" width="320" height="24" rx="2" fill="{RUST}"/>',
        f'<text x="552" y="106" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="600">100 weeks</text>',
        f'<text x="234" y="128" fill="{SOFT}" font-family="Inter Tight,sans-serif" font-size="10.5">Result: 3 of 5 apps still leak 1% of untrusted tool calls</text>',
        # Row 2: Shared 6-block platform
        f'<text x="214" y="168" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">Shared 6-block platform</text>',
        f'<rect x="224" y="152" width="77" height="24" rx="2" fill="{ESPRESSO}"/>',
        f'<rect x="301" y="152" width="48" height="24" rx="2" fill="{SAND}" stroke="{ESPRESSO}"/>',
        f'<text x="357" y="168" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="600">39 weeks (24 core + 5×3 wiring · 61% less work)</text>',
        f'<text x="234" y="190" fill="{ESPRESSO}" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Result: 0 unauthorized tool calls across all 5 apps + shared prompt reuse</text>',
    ]
    return _svg_wrap(
        "Comparison of engineering weeks and safety leaks across 5 one-off stacks versus one shared six-block platform",
        "FIG. 10B",
        "Worked Example: 61% Less Engineering Work and Zero Tool Leaks Across 5 Apps",
        "Building six shared modular blocks once (24 weeks) and wiring five apps (3 weeks each) beats rebuilding five separate stacks (100 weeks).",
        "".join(parts),
        h=232,
    )


# ---------------------------------------------------------------------------
# 11 · State of the Field, Major Trends, Subtrends & 2026-2031 Keynote
# ---------------------------------------------------------------------------
def _v11_diagram() -> str:
    # 6 Major Trends & Subtrends Conference Map
    rows = [
        ("1. Verifiable Reasoning", "Exact code/math test rooms · Discard bad paths before saving", True),
        ("2. Memory-First Silicon", "4-bit weights · Shared prompt pools · Split read/write chips", True),
        ("3. Soft Physical Control", "Compliant grips · 20–50 Hz camera re-checks · Force caps", False),
        ("4. Checked Code & Locks", "Auto-test gates before review · Hard outside tool locks", True),
        ("5. Law-Guided Science", "Built-in rotation & energy laws · Private failed-run logs", False),
        ("6. Stable Agent Markets", "Staggered timers · Slice checks · Majority-vote logs", False),
    ]
    parts = [
        f'<text x="24" y="60" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">MAJOR FIELD TREND</text>',
        f'<text x="228" y="60" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="9.5">ACTIVE SUBTRENDS SHIPPING NOW</text>',
        f'<line x1="24" y1="68" x2="656" y2="68" stroke="{LINE}"/>',
    ]
    y = 78
    for trend, subs, focal in rows:
        bg = RUST_BG if focal else SAND
        bd = RUST if focal else LINE
        tc = RUST if focal else INK
        parts.append(
            f'<rect x="24" y="{y}" width="192" height="28" rx="3" fill="{bg}" stroke="{bd}"/>'
            f'<text x="34" y="{y+18}" fill="{tc}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">{_html.escape(trend)}</text>'
            f'<rect x="224" y="{y}" width="432" height="28" rx="3" fill="{PAPER}" stroke="{LINE}"/>'
            f'<text x="236" y="{y+18}" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11">{_html.escape(subs)}</text>'
        )
        y += 34
    return _svg_wrap(
        "Map of six major AI trends and concrete subtrends reshaping the field",
        "FIG. 11A",
        "State of the Field: Six Major Trends and Their Active Subtrends",
        "Rust highlights the three fastest-shipping commercial shifts today (exact checkers, memory-first serving, and outside tool locks).",
        "".join(parts),
        h=292,
    )


def _v11_chart() -> str:
    # Worked example: $10M spent on slightly larger raw model (71% -> 74%, 2x cost) vs $10M on 4-bit + checkers + locks (71% -> 92%, 4-9x lower cost)
    parts = [
        f'<text x="24" y="62" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10">WORKED EXAMPLE · HOW $10M SPEND MOVES VERIFIED PASS RATE &amp; UNIT COST</text>',
        f'<line x1="236" y1="78" x2="236" y2="218" stroke="{LINE}" stroke-width="1.3"/>',
        # Baseline
        f'<text x="226" y="104" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5">2026 baseline (unchecked)</text>',
        f'<rect x="236" y="90" width="178" height="22" rx="2" fill="{SAND}" stroke="{LINE}"/>',
        f'<text x="422" y="105" fill="{SOFT}" font-family="JetBrains Mono,monospace" font-size="10.5">71% pass · 1.0× cost</text>',
        # Spend $10M on bigger raw model
        f'<text x="226" y="148" text-anchor="end" fill="{RUST}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">$10M on bigger raw model</text>',
        f'<rect x="236" y="134" width="186" height="22" rx="2" fill="{RUST}"/>',
        f'<text x="430" y="149" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="600">74% pass · 2.0× cost</text>',
        # Spend $10M on checkers + memory-first + locks
        f'<text x="226" y="192" text-anchor="end" fill="{INK}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="600">$10M on checkers + 4-bit + locks</text>',
        f'<rect x="236" y="178" width="232" height="22" rx="2" fill="{ESPRESSO}"/>',
        f'<text x="476" y="193" fill="{ESPRESSO}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="600">92% pass · 4–9× less</text>',
        # Bottom roadmap bar
        f'<rect x="24" y="230" width="204" height="32" rx="3" fill="{SAND}" stroke="{LINE}"/>'
        f'<text x="126" y="250" text-anchor="middle" fill="{INK}" font-family="JetBrains Mono,monospace" font-size="9.5">2026–27: Memory &amp; Checkers</text>',
        f'<rect x="238" y="230" width="204" height="32" rx="3" fill="{RUST_BG}" stroke="{RUST}"/>'
        f'<text x="340" y="250" text-anchor="middle" fill="{RUST}" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="600">2028–29: Power &amp; Tool Locks</text>',
        f'<rect x="452" y="230" width="204" height="32" rx="3" fill="{ESPRESSO}"/>'
        f'<text x="554" y="250" text-anchor="middle" fill="{PAPER}" font-family="JetBrains Mono,monospace" font-size="9.5">2030–31: Closed-Loop Labs</text>',
    ]
    return _svg_wrap(
        "Comparison of $10M spent on larger raw models versus memory-first serving, exact checkers, and outside locks, plus 2026-2031 roadmap",
        "FIG. 11B",
        "Where $10M Delivers Real Gains — and the 2026–2031 Shift Roadmap",
        "Investing in exact checkers, 4-bit memory reuse, and outside permission locks lifts verified pass rate to 92% while cutting cost 4–9×.",
        "".join(parts),
        h=278,
    )


VISUALS_BY_CODE: dict[str, tuple[str, str]] = {
    "WP-00": (_v00_diagram(), _v00_chart()),
    "WP-01": (_v01_diagram(), _v01_chart()),
    "WP-02": (_v02_diagram(), _v02_chart()),
    "WP-03": (_v03_diagram(), _v03_chart()),
    "WP-04": (_v04_diagram(), _v04_chart()),
    "WP-05": (_v05_diagram(), _v05_chart()),
    "WP-06": (_v06_diagram(), _v06_chart()),
    "WP-07": (_v07_diagram(), _v07_chart()),
    "WP-08": (_v08_diagram(), _v08_chart()),
    "WP-09": (_v09_diagram(), _v09_chart()),
    "WP-10": (_v10_diagram(), _v10_chart()),
    "WP-11": (_v11_diagram(), _v11_chart()),
}


def get_visuals(code: str) -> tuple[str, str]:
    return VISUALS_BY_CODE.get(code, (_v00_diagram(), _v00_chart()))
