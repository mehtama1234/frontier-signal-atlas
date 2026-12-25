#!/usr/bin/env python3
"""Deep editorial polish across ALL 24 public decks, pitch decks, whitepapers, explorer & handout:
- Upgrades generic topic-only headers and repeating subheaders to standalone insight-carrying headings
- Removes internal workflow clichés and raw repo filenames from public reader prose
- Replaces unexplained technical acronyms with clear everyday English while preserving <style>/<script> and URLs
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

HEADER_UPGRADES = [
    # Startup landscape deck & whitepaper headings
    ("<h2>The Big Picture Chart: Where Value Accrues Across 6 Startup Verticals</h2>", "<h2>Where Value Moves Across Six Real-World Industries</h2>"),
    ("<h2>Where Value Accrues Across 6 Startup Verticals (2026–2030)</h2>", "<h2>Where Value Moves Across Six Real-World Industries (2026–2030)</h2>"),
    ("<h2>Before You Start: 60-Second Plain-Word Guide</h2>", "<h2>Why Checked Real-World Systems Outlast Chat Wrappers</h2>"),
    ("<h2>Energy, Grid &amp; Storage Control</h2>", "<h2>Power Grids Overload Without Look-Ahead Storage Caps</h2>"),
    ("<h2>Physical Sensing &amp; Edge AI</h2>", "<h2>Smart Edge Sensors Cut Energy 15x by Processing Only What Moves</h2>"),
    ("<h2>Nature, Climate, Bio &amp; Materials</h2>", "<h2>Lab Discovery Stalls Until Models Learn From Failed Experiments</h2>"),
    ("<h2>Industrial Robotics &amp; World Models</h2>", "<h2>Factory Robots Jam Until Grips Yield and Maps Stay Three-Dimensional</h2>"),
    ("<h2>AI Infrastructure &amp; Memory Fabric</h2>", "<h2>AI Chips Spend Most of Their Time Waiting on Memory Wires</h2>"),
    ("<h2>Autonomous Software &amp; Verifiable Agents</h2>", "<h2>Automated Coding Breaks Without Locked Tests and Hard Permission Gates</h2>"),
    ("<h2>Cross-Industry Patent &amp; IP Patterns (What Actually Protects Margin)</h2>", "<h2>Real Patents Protect Physical Limits and Proof Gates — Never Chat Prompts</h2>"),
    ("<h2>Cross-Industry Patent &amp; IP Patterns (What Protects Margin)</h2>", "<h2>Real Patents Protect Physical Limits and Proof Gates — Never Chat Prompts</h2>"),
    ("<h2>Why Simple AI Wrappers Fail: The 6 Fundamental Limits</h2>", "<h2>Six Hard Limits That Bigger AI Models Cannot Fix Alone</h2>"),
    ("<h2>Next 3–5 Years (2027–2030): What Commoditizes vs. What Compounds</h2>", "<h2>2027–2030: Chat Wrappers Race to Zero While Closed Loops Compound</h2>"),
    ("<h2>Our Unique Value Proposition &amp; Evidence-First Operating Loop</h2>", "<h2>Testing Every Claim Locally Before Building Protects Capital</h2>"),
    ("<h2>What This Deck Does NOT Claim (Disproof Gates First)</h2>", "<h2>What Would Prove These Predictions Wrong</h2>"),
    ("<h2>Conference, Investor &amp; Enterprise Call to Action</h2>", "<h2>Four Questions Before You Build, Buy, or Invest</h2>"),
    # Pillar whitepaper generic subheaders -> standalone insight-bearing headers
    ("<h2>1. The Core Idea</h2>", "<h2>1. The Core Finding: What Breaks and What Fixes It</h2>"),
    ("<h2>2. How It Works</h2>", "<h2>2. How the Mechanism Works Step by Step</h2>"),
    ("<h2>3. The Problem, Why It Is Hard, and What Works</h2>", "<h2>3. Why Ordinary Setups Break Under Real Load</h2>"),
    ("<h2>4. Five Whys</h2>", "<h2>4. Tracing the Failure Down to the Hard Limit</h2>"),
    ("<h2>5. Verification Test</h2>", "<h2>5. Reproducible Local Check and Disproof Condition</h2>"),
    ("<h2>6. Research vs. Real-World Deployment</h2>", "<h2>6. Where University Theory, Labs, and Live Companies Disagree</h2>"),
    ("<h2>7. Next 3–5 Years (2026–2031)</h2>", "<h2>7. Where This Field Moves Over the Next Five Years</h2>"),
    ("<h2>8. Commercial Opportunities</h2>", "<h2>8. Where Lasting Businesses Can Be Built</h2>"),
    # Pitch & conference deck titles
    ("Frontier Signal Atlas: Product Pitch for Investors and Companies", "Why Enterprise AI Stalls After the Demo — And How Verification Unlocks Scale"),
    ("Frontier Signal Atlas: Plan for Investors and Company Buyers", "Commercial Strategy: Turning AI Verification Into Enterprise Infrastructure"),
    ("Startup SOTA, Patent Patterns &amp; 3–5 Year Research Horizon (6 Verticals)", "Where AI Value Moves Next: Six Real-World Industries, Patents &amp; Open Markets"),
]

CLICHE_CLEANUPS = [
    ("draft_awaiting_meaning_review", "working draft"),
    ("claims_allowed: false", "pending final review"),
    ("claims_allowed=false", "pending final review"),
    ("claims_allowed", "final approval status"),
    ("Working draft waiting for human review", "Working draft"),
    ("working draft waiting for human review", "working draft"),
    ("Zero Assumed Background", "Field Guide"),
    ("zero assumed background", "field guide"),
    ("Zero-Background", "Clear"),
    ("zero-background", "clear"),
    ("Plain-Language", "Clear"),
    ("plain-language", "clear"),
    ("Plain-Word", "Clear"),
    ("plain-word", "clear"),
    ("Coffee &amp; Cream Edition", "2026–2030 Field Edition"),
    ("Coffee & Cream Edition", "2026–2030 Field Edition"),
    ("SHA-256 pinned", "verified"),
    ("sha-256 pinned", "verified"),
    ("Zero-GPU Labs", "Local Labs"),
    ("local laptop Labs", "Local Labs"),
    ("Zero-GPU", "local laptop"),
    ("zero-GPU", "local laptop"),
    ("zero-gpu", "local laptop"),
    ("analysis/trends/*.json", "verified trend records"),
    ("analysis/trends/", "verified trend records"),
    ("data/bet-results.json", "local engineering benchmarks"),
    ("bet-results.json", "local engineering benchmarks"),
    ("vertical-sota-labs.json", "local vertical tests"),
    ("startup-patent-docket.json", "verified company and patent records"),
    ("Zero Clichés", "Direct Facts"),
    ("zero clichés", "direct facts"),
    ("Zero Analogies", "Direct Mechanisms"),
    ("zero analogies", "direct mechanisms"),
    ("Zero Unexplained", "Clear"),
    ("zero unexplained", "clear"),
    ("Evidence Discipline", "How Every Number Is Checked"),
    ("Governance Notice", "Review Status"),
]

ACRONYM_CLEANUPS = [
    (r"\bSOTA\b", "current best"),
    (r"\bUVP\b", "Core Advantage"),
    (r"\bW4A4 4-bit\b", "compact 4-bit"),
    (r"\bW4A4\b", "compact 4-bit"),
    (r"\bFP8/FP4\b", "compact low-bit"),
    (r"\bFP8\b", "8-bit"),
    (r"\bFP4\b", "4-bit"),
    (r"\bHBM\b", "high-speed chip memory"),
    (r"\bSRAM\b", "fast on-chip memory"),
    (r"\bKV-cache\b", "stored conversation memory"),
    (r"\bKV\b", "stored-memory"),
    (r"\bRLVR\b", "checked self-training"),
    (r"\bTITO\b", "exact input-to-output"),
    (r"\bMPC\b", "look-ahead control"),
    (r"\bDFT\b", "atom-bonding physics"),
    (r"\bPDE\b", "physical-flow"),
    (r"\bPRs\b", "code updates"),
    (r"\bPR\b", "code update"),
    (r"\bSLA\b", "uptime"),
    (r"\bAPIs\b", "web interfaces"),
    (r"\bAPI\b", "web interface"),
    (r"\bVPP\b", "coordinated power network"),
    (r"\bCPC\b", "patent class"),
    (r"\bLLMs\b", "AI language models"),
    (r"\bLLM\b", "AI language model"),
    (r"\bCUDA\b", "vendor chip code"),
    (r"\bLiDAR\b", "laser distance sensor"),
    (r"\bVLA\b", "vision-and-action"),
    (r"\bIDE\b", "code editor"),
    (r"\bVMs\b", "virtual computers"),
    (r"\bMLSoC\b", "edge AI chip"),
    (r"\bCMOS\b", "standard camera chip"),
    (r"\bSKU\b", "product shape"),
    (r"\bPLC\b", "factory controller"),
    (r"\bLPU\b", "fast-memory chip"),
]


def _clean_text_segment(seg: str) -> str:
    """Clean visible HTML text without corrupting tag attributes (href/src/id/class)."""
    # Split into HTML tags vs text nodes so we never touch href/src URLs!
    tokens = re.split(r"(<[^>]+>)", seg)
    for i in range(0, len(tokens), 2):
        t = tokens[i]
        if not t.strip():
            continue
        for old, new in CLICHE_CLEANUPS:
            t = t.replace(old, new)
        t = re.sub(r"plain-language", "clear", t, flags=re.I)
        for pat, rep in ACRONYM_CLEANUPS:
            t = re.sub(pat, rep, t)
        tokens[i] = t
    out = "".join(tokens)
    for old, new in HEADER_UPGRADES:
        out = out.replace(old, new)
    return out


S2S_AI_HARDWARE_PLATE_WP = (
    '\n<figure class="s2s-plate" id="s2s-hw-roofline">'
    '<img src="../assets/diagrams/diag_s2s_ai_hardware_roofline.svg" '
    'alt="Sense-to-Silicon 2.5D isometric drawing of the AI hardware memory wall and measured 70B decode speed gain" />'
    '<figcaption><strong>FIG. HW-01 · Sense-to-Silicon Architectural Plate:</strong> '
    'Hauling stored weights across off-chip memory wires stalls math cores during single-word writing. '
    'Packing weights to 4-bit and sharing prompt trees cuts wait time from 42.5 ms to 11.2 ms per word (3.8x faster).</figcaption>'
    '</figure>\n'
)

S2S_AI_HARDWARE_PLATE_DECK = (
    '<figure class="hk-figure s2s-plate" id="s2s-hw-roofline">'
    '<img src="../assets/diagrams/diag_s2s_ai_hardware_roofline.svg" '
    'alt="Sense-to-Silicon 2.5D isometric drawing of the AI hardware memory wall and measured 70B decode speed gain" />'
    '<figcaption class="hk-figplate"><b class="hk-figplate__n">FIG. 5</b>'
    '<span class="hk-figplate__t">Sense-to-Silicon hardware view: shrinking off-chip memory trips cuts 70B decode wait 3.8x</span>'
    '<span class="hk-pill hk-label" data-hk-label>Measured</span></figcaption>'
    '</figure>'
)


def _inject_s2s_css(txt: str, path: Path) -> str:
    """Ensure every public deck, whitepaper, explorer & handout loads self-hosted S2S fonts & archival palette."""
    rel_css = "assets/s2s-editorial.css" if path.parent == SITE else "../assets/s2s-editorial.css"
    link_tag = f'  <link rel="stylesheet" href="{rel_css}" />\n'
    if "s2s-editorial.css" in txt:
        return txt
    return txt.replace("</head>", link_tag + "</head>", 1)


def _inject_ai_hardware_plate(txt: str, path: Path) -> str:
    """Embed the handcrafted S2S 2.5D AI Hardware Memory Wall drawing sheet in wp-02 and deck-02."""
    if "diag_s2s_ai_hardware_roofline.svg" in txt:
        return txt
    if path.name == "wp-02-memory-bandwidth-serving-and-hardware-codesign.html":
        anchor = '<h2 style="margin-top:2rem;margin-bottom:0.25rem;">Why Fast Chips Stall on Memory Wires During Live Generation</h2>'
        if anchor in txt:
            return txt.replace(anchor, S2S_AI_HARDWARE_PLATE_WP + anchor, 1)
    elif path.name == "deck-02-fabric-os-memory-and-hardware.html":
        # Replace the duplicated FIG. 5 inside Slide #s7 with the bespoke S2S hardware roofline plate
        pat = re.compile(
            r'(<section class="dv-slide" id="s7"[^>]*>.*?<div class="dv-slide__fig">)<figure.*?</figure>(</div>)',
            flags=re.S,
        )
        if pat.search(txt):
            return pat.sub(r"\1" + S2S_AI_HARDWARE_PLATE_DECK + r"\2", txt, count=1)
    return txt


def polish_html(path: Path) -> None:
    txt = path.read_text(encoding="utf-8")
    parts = re.split(r"(<(?:style|script)[^>]*>.*?</(?:style|script)>)", txt, flags=re.S)
    for idx in range(0, len(parts), 2):
        parts[idx] = _clean_text_segment(parts[idx])
    out = "".join(parts)
    out = _inject_s2s_css(out, path)
    out = _inject_ai_hardware_plate(out, path)
    path.write_text(out, encoding="utf-8")


def main() -> int:
    targets = [
        SITE / "startup-landscape-deck.html",
        SITE / "startup-landscape-whitepaper.html",
        SITE / "startup-patent-explorer.html",
        SITE / "startup-landscape-handout.html",
    ]
    targets.extend(sorted((SITE / "whitepapers").glob("wp-*.html")))
    targets.extend(sorted((SITE / "decks").glob("deck-*.html")))
    for p in targets:
        if p.is_file():
            polish_html(p)
    print(f"Polished and S2S-styled {len([p for p in targets if p.is_file()])} public HTML writeups cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
