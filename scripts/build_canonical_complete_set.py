#!/usr/bin/env python3
"""Ensure EVERY canonical Markdown document (`content/canonical/00..11*.md`) has BOTH:
  - A full Sense-to-Silicon styled Whitepaper (`whitepapers/*.md` + `site/whitepapers/*.html`)
  - A full Sense-to-Silicon styled Slide Deck (`decks/*.md` + `site/decks/*.html`)
and generate bespoke handcrafted Sense-to-Silicon SVG architectural blueprints & field-horizon
charts (`diag_s2s_platform_blocks.svg`, `diag_s2s_field_horizon.svg`) in pure Cream, Coffee,
Espresso & Rust (`Fraunces` / `Inter Tight` / `JetBrains Mono`).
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
DIAG = SITE / "assets" / "diagrams"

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
        sec_body = re.sub(r"<!--.*?-->", "", sec_body, flags=re.S).strip()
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


def write_handcrafted_platform_and_horizon_svgs() -> None:
    DIAG.mkdir(parents=True, exist_ok=True)

    # 1. Handcrafted 5-Module Reusable Platform Architecture & Request-Flow Diagram
    platform_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 420" width="100%" height="auto" role="img" aria-label="Five Reusable Modular Building Blocks Request Flow">
  <rect x="0" y="0" width="920" height="420" fill="#f4ede1"/>
  <rect x="14" y="14" width="892" height="392" rx="4" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>
  <text x="34" y="42" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="500" fill="#54493f" letter-spacing="0.1em">SYSTEM BLUEPRINT · REUSABLE MODULAR BUILDING BLOCKS</text>
  <text x="34" y="70" font-family="'Fraunces',Georgia,serif" font-size="22" font-weight="500" fill="#211a16">How One Live Request Flows Through Five Swappable Blocks</text>
  <line x1="34" y1="84" x2="886" y2="84" stroke="#dccfba" stroke-width="1"/>

  <!-- Five modular blocks -->
  <rect x="34" y="112" width="154" height="148" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.4"/>
  <rect x="34" y="112" width="154" height="28" rx="6" fill="#ece4d5"/>
  <text x="46" y="130" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="600" fill="#211a16">BLOCK 01</text>
  <text x="46" y="160" font-family="'Fraunces',Georgia,serif" font-size="14.5" font-weight="600" fill="#211a16">Wire Scheduler</text>
  <text x="46" y="182" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">4-bit weights, user</text>
  <text x="46" y="198" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">grouping, split read</text>
  <text x="46" y="214" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">and write pools.</text>
  <text x="46" y="244" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="600" fill="#9b4019">3.8x less wait</text>

  <line x1="188" y1="186" x2="206" y2="186" stroke="#3a2e26" stroke-width="1.6"/>
  <polygon points="206,181 214,186 206,191" fill="#3a2e26"/>

  <rect x="214" y="112" width="154" height="148" rx="6" fill="#f3e2d8" stroke="#9b4019" stroke-width="1.8"/>
  <rect x="214" y="112" width="154" height="28" rx="6" fill="#9b4019"/>
  <text x="226" y="130" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="600" fill="#fbf8f2">BLOCK 02 · GATE</text>
  <text x="226" y="160" font-family="'Fraunces',Georgia,serif" font-size="14.5" font-weight="600" fill="#211a16">Pass-Fail Check</text>
  <text x="226" y="182" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#3a2e26">Exact unit tests,</text>
  <text x="226" y="198" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#3a2e26">solvers, and proof</text>
  <text x="226" y="214" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#3a2e26">checks before output.</text>
  <text x="226" y="244" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="600" fill="#9b4019">50% fewer bugs</text>

  <line x1="368" y1="186" x2="386" y2="186" stroke="#3a2e26" stroke-width="1.6"/>
  <polygon points="386,181 394,186 386,191" fill="#3a2e26"/>

  <rect x="394" y="112" width="154" height="148" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.4"/>
  <rect x="394" y="112" width="154" height="28" rx="6" fill="#211a16"/>
  <text x="406" y="130" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="600" fill="#fbf8f2">BLOCK 03 · LOCK</text>
  <text x="406" y="160" font-family="'Fraunces',Georgia,serif" font-size="14.5" font-weight="600" fill="#211a16">Permission Vault</text>
  <text x="406" y="182" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">Narrow keys, hard</text>
  <text x="406" y="198" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">dollar caps, file</text>
  <text x="406" y="214" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">ownership outside AI.</text>
  <text x="406" y="244" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="600" fill="#9b4019">0 tool leaks</text>

  <line x1="548" y1="186" x2="566" y2="186" stroke="#3a2e26" stroke-width="1.6"/>
  <polygon points="566,181 574,186 566,191" fill="#3a2e26"/>

  <rect x="574" y="112" width="154" height="148" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.4"/>
  <rect x="574" y="112" width="154" height="28" rx="6" fill="#ece4d5"/>
  <text x="586" y="130" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="600" fill="#211a16">BLOCK 04</text>
  <text x="586" y="160" font-family="'Fraunces',Georgia,serif" font-size="14.5" font-weight="600" fill="#211a16">3D &amp; Force Guard</text>
  <text x="586" y="182" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">Short lookahead,</text>
  <text x="586" y="198" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">soft wrist caps,</text>
  <text x="586" y="214" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">fixed 3D map anchor.</text>
  <text x="586" y="244" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="600" fill="#9b4019">18 N safe cap</text>

  <line x1="728" y1="186" x2="746" y2="186" stroke="#3a2e26" stroke-width="1.6"/>
  <polygon points="746,181 754,186 746,191" fill="#3a2e26"/>

  <rect x="754" y="112" width="132" height="148" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.4"/>
  <rect x="754" y="112" width="132" height="28" rx="6" fill="#ece4d5"/>
  <text x="764" y="130" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="600" fill="#211a16">BLOCK 05</text>
  <text x="764" y="160" font-family="'Fraunces',Georgia,serif" font-size="14.5" font-weight="600" fill="#211a16">Failure Log</text>
  <text x="764" y="182" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">Records passes,</text>
  <text x="764" y="198" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">slips &amp; human</text>
  <text x="764" y="214" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#54493f">sign-off trail.</text>
  <text x="764" y="244" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="600" fill="#9b4019">4x lab lift</text>

  <!-- Feedback return rail -->
  <path d="M 820 260 L 820 296 L 111 296 L 111 268" fill="none" stroke="#9b4019" stroke-width="1.5" stroke-dasharray="5,4"/>
  <polygon points="106,270 111,260 116,270" fill="#9b4019"/>
  <rect x="300" y="283" width="320" height="24" rx="12" fill="#f3e2d8" stroke="#9b4019" stroke-width="1"/>
  <text x="460" y="299" text-anchor="middle" font-family="'Inter Tight',sans-serif" font-size="11.5" font-weight="600" fill="#9b4019">Closed-Loop Learning: Every Caught Slip Hardens the Stack</text>

  <!-- Bottom cross-industry bar -->
  <rect x="34" y="326" width="852" height="62" rx="6" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>
  <text x="50" y="348" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="600" fill="#54493f" letter-spacing="0.08em">REUSED ACROSS SIX INDUSTRIES WITH ZERO REWRITE</text>
  <text x="50" y="372" font-family="'Inter Tight',sans-serif" font-size="12.5" font-weight="600" fill="#211a16">Power Grids  ·  Edge Sensors  ·  Wet Labs &amp; Materials  ·  Physical Robots  ·  Fast AI Chips  ·  Checked Software Factories</text>
</svg>
"""
    (DIAG / "diag_s2s_platform_blocks.svg").write_text(platform_svg, encoding="utf-8")

    # 2. Handcrafted 2026-2031 Six-Wave Field Horizon & Margin Shift Chart
    horizon_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 430" width="100%" height="auto" role="img" aria-label="2026 to 2031 Six-Wave Field Horizon and Margin Shift">
  <rect x="0" y="0" width="920" height="430" fill="#f4ede1"/>
  <rect x="14" y="14" width="892" height="402" rx="4" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>
  <text x="34" y="42" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="500" fill="#54493f" letter-spacing="0.1em">FIELD HORIZON · SIX WAVES FROM 2026 TO 2031</text>
  <text x="34" y="70" font-family="'Fraunces',Georgia,serif" font-size="22" font-weight="500" fill="#211a16">What Ships Now, What Hits the Next Wall, and Where Margins Settle</text>
  <line x1="34" y1="84" x2="886" y2="84" stroke="#dccfba" stroke-width="1"/>

  <!-- Three horizon columns -->
  <rect x="34" y="102" width="268" height="236" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>
  <rect x="34" y="102" width="268" height="32" rx="6" fill="#ece4d5"/>
  <text x="48" y="122" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="600" fill="#211a16">2026–2027 · Immediate Fixes</text>
  <text x="48" y="156" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• 4-bit memory packing</text>
  <text x="58" y="172" font-family="'Inter Tight',sans-serif" font-size="11" fill="#54493f">Cuts chip wait time 3.8x today</text>
  <text x="48" y="198" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• Exact code &amp; math checkers</text>
  <text x="58" y="214" font-family="'Inter Tight',sans-serif" font-size="11" fill="#54493f">Replaces loose opinion scores</text>
  <text x="48" y="240" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• External tool vaults</text>
  <text x="58" y="256" font-family="'Inter Tight',sans-serif" font-size="11" fill="#54493f">Hard keys &amp; caps outside AI</text>
  <text x="48" y="282" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• Look-ahead grid battery caps</text>
  <text x="58" y="298" font-family="'Inter Tight',sans-serif" font-size="11" fill="#54493f">Stops transformer heat trips</text>
  <text x="48" y="324" font-family="'JetBrains Mono',monospace" font-size="10" fill="#8c7d6e">BASE TEXT: RAPID PRICE DROP</text>

  <rect x="326" y="102" width="268" height="236" rx="6" fill="#f3e2d8" stroke="#9b4019" stroke-width="1.8"/>
  <rect x="326" y="102" width="268" height="32" rx="6" fill="#9b4019"/>
  <text x="340" y="122" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="600" fill="#fbf8f2">2028–2029 · Integration Wall</text>
  <text x="340" y="156" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• Inter-chip wire &amp; optical limits</text>
  <text x="350" y="172" font-family="'Inter Tight',sans-serif" font-size="11" fill="#3a2e26">Memory fabric beats raw math</text>
  <text x="340" y="198" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• Private wet-lab failure logs</text>
  <text x="350" y="214" font-family="'Inter Tight',sans-serif" font-size="11" fill="#3a2e26">4x real synthesis hit rate</text>
  <text x="340" y="240" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• Multi-agent circuit breakers</text>
  <text x="350" y="256" font-family="'Inter Tight',sans-serif" font-size="11" fill="#3a2e26">Stops synchronized price swings</text>
  <text x="340" y="282" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• Change-only edge vision chips</text>
  <text x="350" y="298" font-family="'Inter Tight',sans-serif" font-size="11" fill="#3a2e26">Runs inside 256 KB chip RAM</text>
  <text x="340" y="324" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="600" fill="#9b4019">MOAT FORMS IN CLOSED LOOPS</text>

  <rect x="618" y="102" width="268" height="236" rx="6" fill="#fbf8f2" stroke="#211a16" stroke-width="1.4"/>
  <rect x="618" y="102" width="268" height="32" rx="6" fill="#211a16"/>
  <text x="632" y="122" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="600" fill="#fbf8f2">2030–2031 · Verified Stack</text>
  <text x="632" y="156" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• Watt-aware chip routing</text>
  <text x="642" y="172" font-family="'Inter Tight',sans-serif" font-size="11" fill="#54493f">Matches task to exact watt cap</text>
  <text x="632" y="198" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• Self-checking code factories</text>
  <text x="642" y="214" font-family="'Inter Tight',sans-serif" font-size="11" fill="#54493f">Humans review green proofs</text>
  <text x="632" y="240" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• Force-safe physical robotics</text>
  <text x="642" y="256" font-family="'Inter Tight',sans-serif" font-size="11" fill="#54493f">Soft grips + 3D map grounding</text>
  <text x="632" y="282" font-family="'Inter Tight',sans-serif" font-size="12" font-weight="700" fill="#211a16">• Run-once majority-vote ops</text>
  <text x="642" y="298" font-family="'Inter Tight',sans-serif" font-size="11" fill="#54493f">Zero duplicate live actions</text>
  <text x="632" y="324" font-family="'JetBrains Mono',monospace" font-size="10" fill="#211a16">DURABLE INFRASTRUCTURE</text>

  <!-- Arrows -->
  <line x1="302" y1="220" x2="318" y2="220" stroke="#9b4019" stroke-width="2"/>
  <polygon points="318,215 326,220 318,225" fill="#9b4019"/>
  <line x1="594" y1="220" x2="610" y2="220" stroke="#211a16" stroke-width="2"/>
  <polygon points="610,215 618,220 610,225" fill="#211a16"/>

  <!-- Bottom margin-shift bar -->
  <rect x="34" y="352" width="852" height="48" rx="6" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>
  <text x="50" y="372" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="600" fill="#54493f">MARGIN SHIFT ACROSS THE 5-YEAR CURVE</text>
  <rect x="310" y="362" width="140" height="12" rx="2" fill="#8c7d6e"/>
  <text x="458" y="372" font-family="'Inter Tight',sans-serif" font-size="11" fill="#54493f">Thin chat apps (compress)</text>
  <rect x="612" y="362" width="160" height="12" rx="2" fill="#9b4019"/>
  <text x="780" y="372" font-family="'Inter Tight',sans-serif" font-size="11" font-weight="700" fill="#9b4019">Verifiers &amp; hardware</text>
  <text x="50" y="391" font-family="'Inter Tight',sans-serif" font-size="11.5" fill="#211a16">As raw text generation turns into cheap electricity, pricing power settles in exact checks, physical caps, and private failure logs.</text>
</svg>
"""
    (DIAG / "diag_s2s_field_horizon.svg").write_text(horizon_svg, encoding="utf-8")
    print("Generated handcrafted Sense-to-Silicon blueprints: diag_s2s_platform_blocks.svg, diag_s2s_field_horizon.svg")


def build_canonical_whitepaper(
    canon_file: str,
    wp_slug: str,
    deck_slug: str,
    plate_svg: str,
    plate_caption: str,
    arch_focus: str,
    extra_svg: tuple[str, str] | None = None,
) -> None:
    src = CANON / canon_file
    doc = parse_canonical_md(src)
    wall = WALL_HUMAN.get(doc["meta"].get("fundamental_limit", ""), "Hard Safety & Physics Rules")

    # 1. Write canonical Markdown whitepaper
    (WP_DIR / f"{wp_slug}.md").write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

    # 2. Write Sense-to-Silicon styled HTML whitepaper
    sec_html = []
    for idx, sec in enumerate(doc["sections"]):
        sub = f'<p class="lede" style="font-style:italic;color:var(--mute);margin-top:-0.25rem;">{esc(sec["subhead"])}</p>' if sec["subhead"] else ""
        extra_fig = ""
        if extra_svg and idx == 1:
            esvg, ecap = extra_svg
            extra_fig = (
                f'<figure class="s2s-plate-wrap" style="margin:1.25rem 0;">'
                f'<img src="../assets/diagrams/{esvg}" alt="{esc(ecap)}" '
                f'style="width:100%;height:auto;border-radius:10px;border:1px solid #dccfba;display:block;"/>'
                f'<figcaption style="font-size:0.86rem;color:#54493f;margin-top:0.5rem;">{esc(ecap)}</figcaption></figure>'
            )
        sec_html.append(
            f'<section class="panel" style="margin-bottom:1.25rem;">'
            f'<h2>{esc(sec["heading"])}</h2>{sub}{extra_fig}{render_md_body_html(sec["body"])}</section>'
        )

    plate_html = (
        f'<figure class="s2s-plate-wrap" style="margin:1.5rem 0;">'
        f'<img src="../assets/diagrams/{plate_svg}" alt="{esc(doc["title"])}" '
        f'style="width:100%;height:auto;border-radius:10px;border:1px solid #dccfba;display:block;"/>'
        f'<figcaption style="font-size:0.86rem;color:#54493f;margin-top:0.5rem;">{esc(plate_caption)}</figcaption></figure>'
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
        <a class="pill active" href="../decks/{deck_slug}.html">Open Companion Slide Deck</a>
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
    (SITE / "whitepapers" / f"{wp_slug}.html").write_text(page_html, encoding="utf-8")

    # Add to whitepapers/INDEX.md if missing
    wp_idx = WP_DIR / "INDEX.md"
    idx_txt = wp_idx.read_text(encoding="utf-8")
    if wp_slug not in idx_txt:
        idx_txt = idx_txt.rstrip() + f"\n| [{doc['title']}]({wp_slug}.md) | {wall} | {arch_focus} |\n"
        wp_idx.write_text(idx_txt, encoding="utf-8")

    # Add card to site/whitepapers.html if missing
    wp_hub = SITE / "whitepapers.html"
    hub_txt = wp_hub.read_text(encoding="utf-8")
    if wp_slug not in hub_txt:
        card_html = (
            f'<article class="card"><div class="eyebrow">{esc(wall)}</div>'
            f'<h3><a href="whitepapers/{wp_slug}.html">{esc(doc["title"])}</a></h3>'
            f'<p>{esc(doc["subtitle"])}</p>'
            f'<p style="margin-top:0.6rem;"><a class="pill active" href="whitepapers/{wp_slug}.html">Read Whitepaper</a> '
            f'<a class="pill" href="decks/{deck_slug}.html">Companion Deck</a></p>'
            f'</article>'
        )
        hub_txt = re.sub(r'(</article>\s*</div>\s*</section>)', r'</article>' + card_html + r'</div></section>', hub_txt, count=1)
        wp_hub.write_text(hub_txt, encoding="utf-8")
    print(f"Built canonical whitepaper: {wp_slug}")


def build_canonical_deck(
    canon_file: str,
    deck_slug: str,
    wp_slug: str,
    plate_svg: str,
    extra_slide_svg: tuple[int, str, str] | None = None,
    is_keynote: bool = False,
) -> dict:
    src = CANON / canon_file
    doc = parse_canonical_md(src)
    wall = WALL_HUMAN.get(doc["meta"].get("fundamental_limit", ""), "Hard Safety & Physics Rules")

    slides = [
        {
            "kicker": "Conference Keynote" if is_keynote else wall,
            "title": doc["title"],
            "subtitle": doc["subtitle"],
            "body_html": f'<p class="dv-opening">{esc(doc["subtitle"])}</p><p>Every claim below is written in plain everyday words and stays under human review until independently verified.</p>',
            "plate": f"../assets/diagrams/{plate_svg}",
            "plate_cap": "Sense-to-Silicon Architectural Scale Model & Quantitative Comparison",
        }
    ]
    for idx, sec in enumerate(doc["sections"], start=2):
        p_svg = ""
        p_cap = ""
        if extra_slide_svg and extra_slide_svg[0] == idx:
            p_svg = f"../assets/diagrams/{extra_slide_svg[1]}"
            p_cap = extra_slide_svg[2]
        slides.append(
            {
                "kicker": wall,
                "title": sec["heading"],
                "subtitle": sec["subhead"],
                "body_html": render_md_body_html(sec["body"]),
                "plate": p_svg,
                "plate_cap": p_cap,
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
                f'<span class="hk-figplate__t">{esc(sl["plate_cap"])}</span>'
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
    return {"slug": deck_slug, "title": doc["title"], "subtitle": doc["subtitle"], "wall": wall, "wp_slug": wp_slug, "is_keynote": is_keynote}


def wire_decks_and_home(new_decks: list[dict]) -> None:
    # 1. Add new decks to decks/INDEX.md
    idx_path = DECK_DIR / "INDEX.md"
    idx_txt = idx_path.read_text(encoding="utf-8")
    for d in new_decks:
        if d["slug"] not in idx_txt:
            row = f"| [{d['title']}]({d['slug']}.md) | {d['wall']} |\n"
            idx_txt = idx_txt.replace("\n*Drafts under human review.*", f"\n{row}\n*Drafts under human review.*")
    idx_path.write_text(idx_txt, encoding="utf-8")

    # 2. Add new deck cards to site/decks.html
    hub = SITE / "decks.html"
    hub_txt = hub.read_text(encoding="utf-8")
    keynote_cards, track_cards = [], []
    for d in new_decks:
        if d["slug"] in hub_txt:
            continue
        kicker = "Conference Keynote" if d["is_keynote"] else d["wall"]
        card = (
            f'<li class="dv-card">'
            f'<p class="hk-kicker"><span>{esc(kicker)}</span></p>'
            f'<h3><a href="decks/{d["slug"]}.html">{esc(d["title"])}</a></h3>'
            f'<p>{esc(d["subtitle"])}</p>'
            f'<p class="dv-card__links"><a href="decks/{d["slug"]}.html">Open slides</a>'
            f'<a href="whitepapers/{d["wp_slug"]}.html">Read whitepaper</a></p></li>'
        )
        if d["is_keynote"]:
            keynote_cards.append(card)
        else:
            track_cards.append(card)

    if keynote_cards:
        hub_txt = re.sub(
            r'(<section class="dv-sec" aria-labelledby="start-h".*?<ul class="dv-cards[^"]*">)(.*?)(</ul>)',
            lambda m: m.group(1) + m.group(2) + "".join(keynote_cards) + m.group(3),
            hub_txt,
            count=1,
            flags=re.S,
        )
    if track_cards:
        hub_txt = re.sub(
            r'(<section class="dv-sec" id="tracks".*?<ul class="dv-cards">)(.*?)(</ul>)',
            lambda m: m.group(1) + m.group(2) + "".join(track_cards) + m.group(3),
            hub_txt,
            count=1,
            flags=re.S,
        )
    hub.write_text(hub_txt, encoding="utf-8")

    # 3. Embed handcrafted Sense-to-Silicon master plate on site/index.html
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


def main() -> int:
    write_handcrafted_platform_and_horizon_svgs()

    build_canonical_whitepaper(
        "09-startup-sota-and-patents.md",
        "wp-09-startup-moats-patents-and-open-gaps",
        "deck-07-research-frontier-startup-landscape-and-whitespace",
        "diag_s2s_wp09.svg",
        "Sense-to-Silicon Architectural Plate: Thin wrappers over rented models race to zero margin; closed loops anchored in physical limits, private failure logs, and granted patents compound.",
        "Startup Moats, Physical Caps & Patents",
    )
    build_canonical_whitepaper(
        "10-platform-architecture-and-modular-building-blocks.md",
        "wp-10-platform-architecture-and-modular-building-blocks",
        "deck-11-platform-architecture-and-modular-building-blocks",
        "diag_s2s_wp10.svg",
        "Sense-to-Silicon Architectural Plate: Splitting live AI into five swappable building blocks isolates memory speed, exact checking, and hard tool permissions.",
        "Modular Platform System Design & Five Reusable Building Blocks",
        extra_svg=("diag_s2s_platform_blocks.svg", "How one live request flows through five swappable building blocks across six industries."),
    )
    build_canonical_whitepaper(
        "11-field-outlook-trends-subtrends-2026-2031.md",
        "wp-11-field-outlook-trends-subtrends-2026-2031",
        "deck-12-field-outlook-trends-subtrends-keynote",
        "diag_s2s_wp11.svg",
        "Sense-to-Silicon Architectural Plate: As raw text generation turns into cheap electricity, durable value shifts into verifiers, memory layouts, safety vaults, and private failure logs.",
        "Broader Field Outlook, Trends & Subtrends (2026–2031)",
        extra_svg=("diag_s2s_field_horizon.svg", "Three-stage horizon from 2026 to 2031 showing what ships now, what hits the next wall, and where margins settle."),
    )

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
        build_canonical_deck(
            "10-platform-architecture-and-modular-building-blocks.md",
            "deck-11-platform-architecture-and-modular-building-blocks",
            "wp-10-platform-architecture-and-modular-building-blocks",
            "diag_s2s_wp10.svg",
            extra_slide_svg=(3, "diag_s2s_platform_blocks.svg", "Five Reusable Building Blocks Request Flow"),
            is_keynote=True,
        ),
        build_canonical_deck(
            "11-field-outlook-trends-subtrends-2026-2031.md",
            "deck-12-field-outlook-trends-subtrends-keynote",
            "wp-11-field-outlook-trends-subtrends-2026-2031",
            "diag_s2s_wp11.svg",
            extra_slide_svg=(4, "diag_s2s_field_horizon.svg", "Six-Wave Field Horizon & Margin Shift (2026–2031)"),
            is_keynote=True,
        ),
    ]
    wire_decks_and_home(new_decks)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
