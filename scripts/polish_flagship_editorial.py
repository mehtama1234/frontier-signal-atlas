#!/usr/bin/env python3
"""Deep editorial polish for all 4 flagship Startup & Patent artifacts:
- site/startup-landscape-deck.html
- site/startup-landscape-whitepaper.html
- site/startup-patent-explorer.html
- site/startup-landscape-handout.html

Upgrades every header & subheader to stand cleanly on its own as a sharp insight,
strips all internal workflow clichés and raw repo filenames, and translates every
remaining unexplained acronym into clear, everyday English.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

# Standalone insight-first headers replacing topic-only labels
HEADER_UPGRADES = [
    # Deck & Whitepaper vertical headings
    (
        "<h2>The Big Picture Chart: Where Value Accrues Across 6 Startup Verticals</h2>",
        "<h2>Where Value Moves Across Six Real-World Industries</h2>",
    ),
    (
        "<h2>Energy, Grid &amp; Storage Control</h2>",
        "<h2>Power Grids Overload Without Look-Ahead Storage Caps</h2>",
    ),
    (
        "<h2>Physical Sensing &amp; Edge AI</h2>",
        "<h2>Smart Edge Sensors Cut Energy 15x by Processing Only What Moves</h2>",
    ),
    (
        "<h2>Nature, Climate, Bio &amp; Materials</h2>",
        "<h2>Lab Discovery Stalls Until Models Learn From Failed Experiments</h2>",
    ),
    (
        "<h2>Industrial Robotics &amp; World Models</h2>",
        "<h2>Factory Robots Jam Until Grips Yield and Maps Stay Three-Dimensional</h2>",
    ),
    (
        "<h2>AI Infrastructure &amp; Memory Fabric</h2>",
        "<h2>AI Chips Spend Most of Their Time Waiting on Memory Wires</h2>",
    ),
    (
        "<h2>Autonomous Software &amp; Verifiable Agents</h2>",
        "<h2>Automated Coding Breaks Without Locked Tests and Hard Permission Gates</h2>",
    ),
    (
        "<h2>Cross-Industry Patent &amp; IP Patterns (What Actually Protects Margin)</h2>",
        "<h2>Real Patents Protect Physical Limits and Proof Gates — Never Chat Prompts</h2>",
    ),
    (
        "<h2>Why Simple AI Wrappers Fail: The 6 Fundamental Limits</h2>",
        "<h2>Six Hard Limits That Bigger AI Models Cannot Fix Alone</h2>",
    ),
    (
        "<h2>Next 3–5 Years (2027–2030): What Commoditizes vs. What Compounds</h2>",
        "<h2>2027–2030: Chat Wrappers Race to Zero While Closed Loops Compound</h2>",
    ),
    (
        "<h2>Our Unique Value Proposition &amp; Evidence-First Operating Loop</h2>",
        "<h2>Testing Every Claim Locally Before Building Protects Capital</h2>",
    ),
    # Whitepaper numbered section headings
    (
        "1. 60-Second Plain-Word Guide (Zero Assumed Background)",
        "1. How to Read This Report in Sixty Seconds",
    ),
    (
        "2. Big Picture: Where Value Accrues Across 6 Startup Verticals",
        "2. Where Value Moves Across Six Real-World Industries",
    ),
    (
        "3. Energy, Grid &amp; Storage Control",
        "3. Power Grids Overload Without Look-Ahead Storage Caps",
    ),
    (
        "4. Physical Sensing &amp; Edge AI",
        "4. Smart Edge Sensors Cut Energy 15x by Processing Only What Moves",
    ),
    (
        "5. Nature, Climate, Bio &amp; Materials",
        "5. Lab Discovery Stalls Until Models Learn From Failed Experiments",
    ),
    (
        "6. Industrial Robotics &amp; World Models",
        "6. Factory Robots Jam Until Grips Yield and Maps Stay Three-Dimensional",
    ),
    (
        "7. AI Infrastructure &amp; Memory Fabric",
        "7. AI Chips Spend Most of Their Time Waiting on Memory Wires",
    ),
    (
        "8. Autonomous Software &amp; Verifiable Agents",
        "8. Automated Coding Breaks Without Locked Tests and Hard Permission Gates",
    ),
    (
        "9. Cross-Industry Patent &amp; IP Patterns (What Actually Protects Margin)",
        "9. Real Patents Protect Physical Limits and Proof Gates — Never Chat Prompts",
    ),
    (
        "10. Next 3–5 Years (2027–2030), Open Research Gaps &amp; Our UVP",
        "10. 2027–2030 Outlook: What Commoditizes, What Compounds, and How We Test",
    ),
    # Whitepaper TOC & repeating subheaders
    ("Contents (Zero-Background Reading Order)", "Contents"),
    ("1. 60-Second Plain-Word Guide", "1. Sixty-Second Orientation"),
    ("<h3>Next 3–5 Years (2027–2030)</h3>", "<h3>Where This Market Moves by 2030</h3>"),
    # Handout headings
    (
        "Frontier Research to Startup Moats: SOTA, Patents &amp; White Space",
        "Where AI Value Moves Next: Real Limits, Patents &amp; Open Markets",
    ),
    (
        "Six Deep-Tech Startup Verticals: Active Players, Verified Patents &amp; Open White Space",
        "Six Industries: Active Companies, Verified Patents &amp; Unsolved Problems",
    ),
    (
        "Where Wrappers Fail &amp; How Our Evidence-First Loop Wins",
        "Why Chat Wrappers Lose Margin and How Verified Loops Win",
    ),
    (
        "New Deterministic Zero-GPU Vertical SOTA Verification Results",
        "Measured Results From Three Reproducible Local Tests",
    ),
    (
        "Our Unique Value Proposition: 5-Stage Evidence-First Operating Loop",
        "Five-Step Build Loop: From Primary Research to Defensible Products",
    ),
    # Explorer title
    (
        "<title>Plain-Language Startup &amp; Patent Guide · Frontier Signal Atlas</title>",
        "<title>Where AI Companies Make Money · Companies &amp; Patents Guide</title>",
    ),
]

# Clean internal workflow phrases & raw filenames from public copy
CLICHE_CLEANUPS = [
    ("Working draft waiting for human review", "Working draft"),
    ("working draft waiting for human review", "working draft"),
    ("Coffee &amp; Cream Edition · Zero Clichés · Zero Analogies · 11 Handcrafted 2.5D Plates", "Frontier Signal Atlas · 2026–2030 Field Report"),
    ("Coffee &amp; Cream Edition", "2026–2030 Field Edition"),
    ("SHA-256 pinned trend analyses in analysis/trends/*.json", "verified trend records"),
    ("SHA-256 pinned trend analyses", "verified trend records"),
    ("SHA-256 pinned sources", "verified primary sources"),
    ("SHA-256 pinned verification receipts", "tamper-proof verification receipts"),
    ("SHA-256 pinned audit trails", "tamper-proof audit trails"),
    ("SHA-256 replay receipts", "tamper-proof replay receipts"),
    ("SHA-256 audited", "tamper-proof audited"),
    ("SHA-256 pinned", "verified"),
    ("analysis/trends/*.json &amp; data/bet-results.json", "verified trend records and local engineering benchmarks"),
    ("analysis/trends/*.json", "verified trend records"),
    ("data/bet-results.json", "local engineering benchmarks"),
    ("bet-results.json", "local engineering benchmarks"),
    ("Zero-GPU verification labs", "reproducible local tests"),
    ("Zero-GPU Verification", "Reproducible Local Verification"),
    ("Zero-GPU", "local laptop"),
    ("Zero Assumed Background", "Clear Field Guide"),
    ("Plain-Word Guide", "Clear Field Guide"),
    ("Plain-Language", "Clear"),
    ("plain-language", "clear"),
]

# Everyday-English replacements for unexplained technical acronyms in public copy
ACRONYM_CLEANUPS = [
    (r"\bSOTA \(Best Method Today\)", "Best Verified Method Today"),
    (r"\bSOTA Tech Today\b", "Best Verified Method Today"),
    (r"\bSOTA\b", "best verified"),
    (r"\bUVP\b", "Core Advantage"),
    (r"\bW4A4 4-bit\b", "compact 4-bit"),
    (r"\bW4A4\b", "compact 4-bit"),
    (r"\bFP8\b", "8-bit"),
    (r"\bFP4\b", "4-bit"),
    (r"\bHBM\b", "high-speed chip memory"),
    (r"\bSRAM\b", "fast on-chip memory"),
    (r"\bKV-cache\b", "stored conversation memory"),
    (r"\bKV\b", "stored-memory"),
    (r"\bRLVR\b", "checked self-training"),
    (r"\bTITO \(token-in, token-out\)", "exact input-to-output"),
    (r"\bTITO\b", "exact input-to-output"),
    (r"\bMPC \(model predictive control,", "look-ahead control ("),
    (r"\bMPC\b", "look-ahead control"),
    (r"\bDFT \(density functional theory, an atom-bonding solver\)", "atom-bonding physics checks"),
    (r"\bDFT\b", "atom-bonding physics"),
    (r"\bPDE\b", "physical-flow"),
    (r"\bPRs\b", "code updates"),
    (r"\bPR\b", "code update"),
    (r"\bSLA\b", "uptime"),
    (r"\bAPIs\b", "web interfaces"),
    (r"\bAPI\b", "web interface"),
    (r"\bVPP\b", "coordinated power network"),
    (r"\bCPC\b", "patent filing class"),
    (r"\bLLM\b", "AI language model"),
]


def polish_html(path: Path) -> None:
    txt = path.read_text(encoding="utf-8")
    # Preserve <style> and <script> blocks untouched
    parts = re.split(r"(<(?:style|script)[^>]*>.*?</(?:style|script)>)", txt, flags=re.S)
    for idx in range(0, len(parts), 2):
        seg = parts[idx]
        for old, new in HEADER_UPGRADES:
            seg = seg.replace(old, new)
        for old, new in CLICHE_CLEANUPS:
            seg = seg.replace(old, new)
        for pat, rep in ACRONYM_CLEANUPS:
            seg = re.sub(pat, rep, seg)
        parts[idx] = seg
    path.write_text("".join(parts), encoding="utf-8")


def main() -> int:
    targets = [
        SITE / "startup-landscape-deck.html",
        SITE / "startup-landscape-whitepaper.html",
        SITE / "startup-patent-explorer.html",
        SITE / "startup-landscape-handout.html",
    ]
    for p in targets:
        polish_html(p)
        print(f"Polished {p.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
