#!/usr/bin/env python3
"""Single-Source-of-Truth Renderer: Canonical First-Principles MD -> S2S Keynote Deck, Whitepaper & PDFs.

Pulls 100% of headlines, subheaders, deep why-questions, mechanisms, disproof tests,
and takeaways directly from content/first-principles-canonical.md and renders them
using the official Sense-to-Silicon (s2s) design kit (Fraunces + Inter Tight +
JetBrains Mono self-hosted fonts and s2s-tokens.css).
"""
from __future__ import annotations

import html
import json
import math
import re
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ATLAS = Path(__file__).resolve().parents[1]
S2S_SRC = Path(r"C:\Users\mehta\.gemini\antigravity\scratch\rl-first-principles\site\s2s")
S2S_DST = ATLAS / "site" / "s2s"
MD_PATH = ATLAS / "content" / "first-principles-canonical.md"
SCRATCH_DATA = Path(r"C:\Users\mehta\.gemini\antigravity\brain\8f6afb12-ef5c-4bb9-913b-8257b61acedd\scratch\master_deck_data.json")
DATA = json.loads(SCRATCH_DATA.read_text(encoding="utf-8"))

# Ensure official s2s fonts & tokens exist in frontier-signal-atlas/site/s2s/
for sub in ("fonts", "kit"):
    src_d = S2S_SRC / sub
    dst_d = S2S_DST / sub
    dst_d.mkdir(parents=True, exist_ok=True)
    if src_d.is_dir():
        for f in src_d.glob("*"):
            if f.is_file():
                shutil.copy2(f, dst_d / f.name)

FONT_FACES = """
    @font-face { font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
"""

ICONS = {
    "grid": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z"/></svg>',
    "verify": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/></svg>',
    "research": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4.2-4.2"/><path d="M11 8v6M8 11h6"/></svg>',
    "gap": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="8" height="8"/><rect x="13" y="13" width="8" height="8" stroke-dasharray="2 2"/><path d="M13 7h8M17 3v8"/></svg>',
    "patent": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6l7-3z"/><path d="M9.5 12l2 2 3.5-4"/></svg>',
    "capital": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="13" width="4" height="8"/><rect x="10" y="9" width="4" height="12"/><rect x="17" y="4" width="4" height="17"/></svg>',
}


def parse_canonical_md() -> tuple[str, str, list[dict]]:
    raw = MD_PATH.read_text(encoding="utf-8")
    h1 = re.search(r"^# (.+)$", raw, flags=re.M).group(1).strip()
    lead_sub = re.search(r"^> (.+)$", raw, flags=re.M).group(1).strip()
    blocks = re.split(r"\n## ", raw)[1:]
    sections = []
    for blk in blocks:
        lines = blk.splitlines()
        head_raw = lines[0].strip()
        m_num = re.match(r"^(\d+)\s*·\s*(.+)$", head_raw)
        num = m_num.group(1) if m_num else "00"
        title = m_num.group(2).strip() if m_num else head_raw
        sub = ""
        fields = {}
        paragraphs = []
        in_expl = False
        for ln in lines[1:]:
            if ln.startswith("> "):
                sub = ln[2:].strip()
            else:
                fm = re.match(r"^- \*\*([^:*]+):\*\*\s*(.+)$", ln)
                if fm:
                    fields[fm.group(1).strip().lower().replace(" ", "_").replace("-", "_")] = fm.group(2).strip()
        sections.append({"num": num, "title": title, "sub": sub, **fields})
    return h1, lead_sub, sections


# S2S-Palette SVG Charts (exact tokens: #fbf8f2 paper, #ece4d5 sand, #dccfba line, #211a16 ink, #54493f muted, #3a2e26 espresso, #9b4019 rust)
def svg_sota():
    rows = [("Speech & Audio", 5043, False), ("Robotics & Autonomy", 3589, False), ("Energy / Compute / Sensing", 305, True), ("Embodied Robot Learning", 55, False), ("Safety & Uncertainty", 35, False), ("Action Representation", 32, False), ("World Models & Memory", 17, False)]
    bars, y = [], 48
    for lbl, val, focal in rows:
        w = max(18, int((math.log10(val + 1) / math.log10(5200)) * 340))
        fill = "#9b4019" if focal else "#3a2e26"
        bars.append(f'<text x="196" y="{y+13}" text-anchor="end" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">{html.escape(lbl)}</text><rect x="206" y="{y}" width="{w}" height="17" rx="3" fill="{fill}"/><text x="{214+w}" y="{y+13}" fill="{fill}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">{val:,}</text>')
        y += 27
    return f'<svg viewBox="0 0 680 260" width="100%" role="img" aria-label="9,142 industry-SOTA Records" style="max-width:680px;height:auto;display:block;margin:6px auto;background:#fbf8f2;border:1.5px solid #dccfba;border-radius:6px;"><text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">industry-SOTA Corpus: 9,142 Records (5,198 Confirmed · 937 Full Papers)</text><line x1="206" y1="38" x2="206" y2="236" stroke="#dccfba" stroke-width="1.5"/>{"".join(bars)}<text x="20" y="252" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Log-scaled · Rust highlights Energy, Compute &amp; Sensing (305) · Source: industry-SOTA/data/atlas-summary.json</text></svg>'


def svg_limits():
    rows = [("waiting_or_movement", 42, "Memory wall, 800V grids, I/O", True), ("information", 38, "Missing facts, signal folding, noise", False), ("feedback_or_delay", 37, "Slow silicon tests, audit lag", False), ("boundary_constraint", 35, "Thermal/voltage caps, shields", False), ("incentive_or_proxy_gap", 34, "Reward hacking, blind agreement", False), ("sample_support", 26, "Unseen cells & physical edges", False)]
    bars, y = [], 48
    for lim, cnt, desc, focal in rows:
        w = int((cnt / 45.0) * 190)
        fill = "#9b4019" if focal else "#3a2e26"
        bars.append(f'<text x="172" y="{y+13}" text-anchor="end" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="10">{lim}</text><rect x="180" y="{y}" width="{w}" height="17" rx="3" fill="{fill}"/><text x="{188+w}" y="{y+13}" fill="{fill}" font-family="JetBrains Mono,monospace" font-size="10.5">{cnt}</text><text x="415" y="{y+13}" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11">{html.escape(desc)}</text>')
        y += 28
    return f'<svg viewBox="0 0 680 238" width="100%" role="img" aria-label="Six Physical Limits Across AI and Systems" style="max-width:680px;height:auto;display:block;margin:6px auto;background:#fbf8f2;border:1.5px solid #dccfba;border-radius:6px;"><text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Six Physical Limits Driving Real-World Bottlenecks</text><line x1="180" y1="38" x2="180" y2="216" stroke="#dccfba" stroke-width="1.5"/>{"".join(bars)}<text x="20" y="230" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Relative concentration across engineering &amp; physical-AI domains</text></svg>'


def svg_labs():
    rows = [("AI4SYS Lab 06 · GPU Co-Design", "+64.1%", "124.3 -> 203.9 TFLOP/s", 82, True), ("AI4SYS Lab 05 · Pre-Review Gate", "94.0%", "Up from 22.2% precision", 94, False), ("RL Lab 09 · Dr. GRPO Debias", "-45.1%", "Wrong-answer tokens cut", 68, False), ("RL Lab 10 · Exact RLVR Check", "0.0%", "Hacks (vs 24.5% proxy)", 96, True), ("Oxford Lab 05 · Socratic Hint", "+7.8 pts", "Closed-book vs -10.7", 78, False), ("Oxford Lab 07 · Sandbag Probe", "14.0x", "Faster catch (94% vs 18%)", 90, False)]
    bars, y = [], 48
    for lbl, stat, note, pct, focal in rows:
        w = int((pct / 100.0) * 180)
        fill = "#9b4019" if focal else "#3a2e26"
        bars.append(f'<text x="206" y="{y+13}" text-anchor="end" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">{html.escape(lbl)}</text><rect x="214" y="{y}" width="{w}" height="17" rx="3" fill="{fill}"/><text x="{222+w}" y="{y+13}" fill="{fill}" font-family="JetBrains Mono,monospace" font-size="10.5">{html.escape(stat)}</text><text x="480" y="{y+13}" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">{html.escape(note)}</text>')
        y += 28
    return f'<svg viewBox="0 0 680 238" width="100%" role="img" aria-label="Measured Laptop Lab Proof Scorecard" style="max-width:680px;height:auto;display:block;margin:6px auto;background:#fbf8f2;border:1.5px solid #dccfba;border-radius:6px;"><text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Measured Laptop Lab Scorecard [Lab Check]</text><line x1="214" y1="38" x2="214" y2="216" stroke="#dccfba" stroke-width="1.5"/>{"".join(bars)}<text x="20" y="230" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Exact repeatable CPU checks across reproducible laptop benchmarks</text></svg>'


def svg_funding():
    rows = [("C7 · Eng & Physics Sim", 12.78, True), ("C2 · Biomolecular Models", 5.64, False), ("C1 · Research Agents", 2.32, False), ("C6 · Materials & Chem", 0.63, False), ("C8 · Math, Twins & Wx", 0.57, False), ("C3 · Small Mol & Enzymes", 0.50, False), ("C5 · Autonomous Wet Labs", 0.45, False), ("C4 · Virtual Cells", 0.25, False)]
    bars, y = [], 46
    for lbl, val, focal in rows:
        w = max(14, int((val / 13.0) * 340))
        fill = "#9b4019" if focal else "#3a2e26"
        bars.append(f'<text x="196" y="{y+13}" text-anchor="end" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">{html.escape(lbl)}</text><rect x="206" y="{y}" width="{w}" height="17" rx="3" fill="{fill}"/><text x="{214+w}" y="{y+13}" fill="{fill}" font-family="JetBrains Mono,monospace" font-size="10.5">${val:.2f}B</text>')
        y += 26
    return f'<svg viewBox="0 0 680 276" width="100%" role="img" aria-label="$23.14B Capital Flow Across 8 Clusters" style="max-width:680px;height:auto;display:block;margin:6px auto;background:#fbf8f2;border:1.5px solid #dccfba;border-radius:6px;"><text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Latest-Round Capital Across 40 AI-for-R&amp;D Startups ($23.14B Total)</text><line x1="206" y1="36" x2="206" y2="254" stroke="#dccfba" stroke-width="1.5"/>{"".join(bars)}<text x="20" y="268" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Source: ai-for-rd-40-startups/MASTER_MATRIX.md (Eng &amp; Biomol = 79.6%)</text></svg>'


SVG_WHITESPACE = '<svg viewBox="0 0 680 264" width="100%" role="img" aria-label="Crowded Plazas vs Uncrowded White Space" style="max-width:680px;height:auto;display:block;margin:6px auto;background:#fbf8f2;border:1.5px solid #dccfba;border-radius:6px;"><defs><pattern id="hS2S" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8" stroke="#dccfba" stroke-width="1.5"/></pattern></defs><text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Startup Landscape: Crowded Plazas vs. Lasting-Edge White Space</text><rect x="24" y="38" width="310" height="98" fill="url(#hS2S)" stroke="#dccfba"/><rect x="344" y="38" width="312" height="98" fill="#f7ebe3" stroke="#9b4019" stroke-width="2"/><rect x="24" y="144" width="310" height="92" fill="#ece4d5" stroke="#dccfba"/><rect x="344" y="144" width="312" height="92" fill="#f4ede1" stroke="#dccfba" stroke-dasharray="5 3"/><text x="38" y="58" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">CROWDED · CAPITAL-HEAVY</text><text x="38" y="79" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; General Chat &amp; Generic Model Weights</text><text x="38" y="99" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Unverified Pure-Video World Demos</text><text x="38" y="119" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Open-Ended Multi-Agent Thin Shells</text><text x="358" y="58" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10">PRIME WHITE SPACE · LASTING EDGE</text><text x="358" y="79" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Exact Pass-Fail Checker Factories (RLVR/Lean)</text><text x="358" y="99" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Thermal-Coupled 800V &amp; CXL Silicon</text><text x="358" y="119" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Pre-Execution Agent Finality &amp; Wet Labs</text><text x="38" y="166" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">COMMODITY TRAP</text><text x="38" y="188" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Thin Prompt Shells Without Checkers</text><text x="38" y="208" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Static Public Benchmark Dashboards</text><text x="358" y="166" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10">EMERGING SPECIALIST NICHES</text><text x="358" y="188" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Socratic Retention &amp; Socioaffective Audits</text><text x="358" y="208" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Nagoya Bio-Origin &amp; Clinical Trial Twins</text><text x="340" y="254" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">Weak Edge / Crowded &#8594; Strong Physical &amp; Checker Edge / Uncrowded</text></svg>'

SVG_PATENTS = '<svg viewBox="0 0 680 256" width="100%" role="img" aria-label="Incumbent Patent Walls vs 24 Patent-Forge IDPs" style="max-width:680px;height:auto;display:block;margin:6px auto;background:#fbf8f2;border:1.5px solid #dccfba;border-radius:6px;"><text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">IP Landscape: Incumbent Patent Walls vs. 24 Patent-Forge Disclosures</text><rect x="20" y="38" width="308" height="192" rx="6" fill="#ece4d5" stroke="#dccfba"/><rect x="344" y="38" width="316" height="192" rx="6" fill="#f7ebe3" stroke="#9b4019" stroke-width="2"/><text x="34" y="60" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10">DENSE INCUMBENT PATENT WALLS</text><text x="34" y="84" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Base GPU Matrix Units &amp; Transceivers</text><text x="34" y="106" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Standard Transformer Attention Blocks</text><text x="34" y="128" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Generic Cloud Autoscaling</text><text x="34" y="150" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Liquid-Handler Hardware Mechanics</text><text x="34" y="186" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">High FTO friction · 22 expiring tracked</text><text x="34" y="204" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Source: patent-landscape-atlas</text><text x="358" y="60" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10">OPEN WHITE-SPACE CORRIDORS (24 IDPs)</text><text x="358" y="84" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Silicon/Thermal: IDP-001, 004, 006, 010</text><text x="358" y="106" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Closed-Loop Science: IDP-002, 015</text><text x="358" y="128" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Physical-AI Safety: IDP-003, 008, 009</text><text x="358" y="150" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">&#8226; Agent Finality: IDP-011, 012, 014</text><text x="358" y="186" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Not yet stamped · Waiting on Counsel</text><text x="358" y="204" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Technical signal; not legal FTO advice.</text><text x="20" y="246" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Source: patent-forge/disclosures/ (24 IDPs) + strategy_radar.json</text></svg>'


def visual_for_section(sec: dict) -> str:
    v = sec.get("visual", "")
    if v == "steps":
        return """<div class="kpi-strip">
          <div class="kpi"><div class="kv s2s-num">6</div><div class="kl" data-plain="Physical &amp; Logical Walls" data-tech="Fundamental Limits">Physical &amp; Logical Walls</div></div>
          <div class="kpi"><div class="kv s2s-num">9,142</div><div class="kl" data-plain="Verified Research Records" data-tech="industry-SOTA Corpus">Verified Research Records</div></div>
          <div class="kpi"><div class="kv s2s-num">$23.14B</div><div class="kl" data-plain="40 AI-for-R&amp;D Startups" data-tech="8 R&amp;D Clusters">40 AI-for-R&amp;D Startups</div></div>
          <div class="kpi focal"><div class="kv s2s-num">24</div><div class="kl" data-plain="Patent Whitespace Drafts" data-tech="Patent-Forge IDPs">Patent Whitespace Drafts</div></div>
        </div>"""
    if v == "plate1":
        return '<img class="plate-img" src="assets/master/master_plate1_sota_convergence.jpg" alt="Architectural convergence pavilion">'
    if v == "plate2":
        return '<img class="plate-img" src="assets/master/master_plate2_startup_whitespace.jpg" alt="Capital towers vs open white space">'
    if v == "plate3":
        return '<img class="plate-img" src="assets/master/master_plate3_patent_moats.jpg" alt="Patent walls vs open IP vault">'
    if v == "plate4":
        return '<img class="plate-img" src="assets/master/master_plate4_commercial_flywheel.jpg" alt="2027-2031 commercial flywheel">'
    if v == "chart_sota":
        return svg_sota()
    if v == "chart_limits":
        return svg_limits()
    if v == "chart_labs":
        return svg_labs()
    if v == "chart_funding":
        return svg_funding()
    if v == "chart_whitespace":
        return SVG_WHITESPACE
    if v == "chart_patents":
        return SVG_PATENTS
    if v == "table_c1_4":
        return '<table class="clean-tbl"><thead><tr><th>Cluster</th><th>Leaders</th><th>Core Problem &amp; Value</th><th>Missing Primitive</th></tr></thead><tbody><tr><td><strong>C1 · Agents</strong> <code>$2.32B</code></td><td>Discovery Loop, Mirendil, Edison</td><td>Multi-day code &amp; literature search</td><td>Shared dead-end graph + audit</td></tr><tr><td><strong>C2 · Biomol</strong> <code>$5.64B</code></td><td>Isomorphic, Chai, Boltz</td><td>Co-folding &amp; de novo antibodies</td><td>Managed FEP + cryo-EM gates</td></tr><tr><td><strong>C3 · Mol/Enz</strong> <code>$0.50B</code></td><td>Enveda, Proxima, Fathom</td><td>Metabolomics, glues &amp; peptides</td><td>Native LC-MS/MS source tracking</td></tr><tr><td><strong>C4 · VirtCell</strong> <code>$0.25B</code></td><td>Basecamp, Orakl, Relation</td><td>Pre-trial cell test shifts</td><td>Out-of-cell + Nagoya origin checks</td></tr></tbody></table>'
    if v == "table_c5_8":
        return '<table class="clean-tbl"><thead><tr><th>Cluster</th><th>Leaders</th><th>Core Problem &amp; Value</th><th>Missing Primitive</th></tr></thead><tbody><tr><td><strong>C5 · Wet Labs</strong> <code>$0.45B</code></td><td>Warp, BigHat, Chemify, Medra</td><td>Robotic chemistry &amp; VLA arms</td><td>Standard χDL/MCP + biosecurity</td></tr><tr><td><strong>C6 · Materials</strong> <code>$0.63B</code></td><td>CuspAI, Albert, Orbital</td><td>Inverse materials &amp; MLIPs</td><td>Mixture ontology + negative RL</td></tr><tr><td><strong>C7 · Eng/Phys</strong> <code>$12.78B</code></td><td>Prometheus, PhysicsX, Vinci</td><td>3D mesh stand-in models &amp; IC thermal</td><td>Hard PDE residual fallbacks</td></tr><tr><td><strong>C8 · Math/Wx</strong> <code>$0.57B</code></td><td>Tomorrow.io, Axiom, JuliaHub</td><td>Lean 4 provers &amp; DO-178C twins</td><td>Parallel chip-program checkers</td></tr></tbody></table>'
    if v == "table_idps":
        return '<table class="clean-tbl"><thead><tr><th>IDP</th><th>Plain-English Mechanism</th><th>Bottleneck Solved</th><th>Specialist Sign-Off</th></tr></thead><tbody><tr><td><code>IDP-001/004</code></td><td>Thermal-coupled CXL memory migration</td><td>Stops 250+ kW rack throttling</td><td><span class="st-wait">Waiting on Patent Counsel</span></td></tr><tr><td><code>IDP-002/015</code></td><td>Closed-loop lab + conformal bounds</td><td>Cuts wasted wet-lab assays</td><td><span class="st-wait">Waiting on Patent Counsel</span></td></tr><tr><td><code>IDP-003/009</code></td><td>Physical-AI 3-link safety shield</td><td>Zero robot collision breaches</td><td><span class="st-wait">Waiting on Patent Counsel</span></td></tr><tr><td><code>IDP-010</code></td><td>Predictive microfluidic cooling</td><td>Cuts cooling water &amp; heat spikes</td><td><span class="st-wait">Waiting on Patent Counsel</span></td></tr><tr><td><code>IDP-012/014</code></td><td>Pre-execution tool finality gate</td><td>Stops rogue agent side effects</td><td><span class="st-wait">Waiting on Patent Counsel</span></td></tr></tbody></table>'
    if v == "links_room":
        return '<div class="link-grid"><a class="lbtn" href="master-whitepaper.html">Illustrated Master Whitepaper</a><a class="lbtn" href="fleet.html">Course &amp; Research Hub</a><a class="lbtn" href="search.html">Cross-Course Master Search</a><a class="lbtn" href="opportunities-radar.html">2027–2031 Commercial Opportunity Radar</a></div>'
    # Clean 4-card plain-English first-principles mechanism grid for icon/Q&A slides
    return f"""<div class="fp-grid">
      <div class="fp-card"><div class="fhead">{ICONS['research']}<strong>What happens</strong></div><p>{html.escape(sec.get('what_happens',''))}</p></div>
      <div class="fp-card"><div class="fhead">{ICONS['verify']}<strong>Why it works</strong></div><p>{html.escape(sec.get('why_it_works',''))}</p></div>
      <div class="fp-card"><div class="fhead">{ICONS['gap']}<strong>Why it breaks</strong></div><p>{html.escape(sec.get('why_it_breaks',''))}</p></div>
      <div class="fp-card"><div class="fhead">{ICONS['patent']}<strong>How to prove it wrong</strong></div><p>{html.escape(sec.get('how_to_prove_it_wrong',''))}</p></div>
    </div>"""


def render_keynote(h1: str, lead_sub: str, sections: list[dict]):
    slides_html = []
    for idx, s in enumerate(sections):
        act = " active" if idx == 0 else ""
        vis = visual_for_section(s)
        slides_html.append(f"""    <section class="slide{act}" data-idx="{idx}">
      <div class="s-meta"><span class="s2s-eyebrow">Slide {s['num']} of {len(sections)} · {html.escape(s.get('limit',''))}</span><span class="s-tag">{html.escape(s.get('tag',''))}</span></div>
      <hr class="double-rule">
      <h1>{html.escape(s['title'])}</h1>
      <p class="subhead">{html.escape(s['sub'])}</p>
      <div class="why-q"><strong>Why-Question:</strong> {html.escape(s.get('why_question',''))}</div>
      <div class="s-body">{vis}</div>
      <div class="exec-strip"><strong>Takeaway:</strong> {html.escape(s.get('takeaway',''))}</div>
      <aside class="notes"><strong>Verified Proof:</strong> {html.escape(s.get('verified_proof',''))} | <strong>Disproof Test:</strong> {html.escape(s.get('how_to_prove_it_wrong',''))}</aside>
    </section>""")

    page = f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Signal-Desk OS · Sense-to-Silicon Master Keynote</title>
  <link rel="stylesheet" href="s2s/kit/s2s-tokens.css">
  <style>
{FONT_FACES}
    body.projector-mode {{ --s2s-page:#fbf8f2; --s2s-paper:#fbf8f2; --s2s-sand:#f4ede1; --s2s-ink:#000000; --s2s-espresso:#000000; --s2s-muted:#222222; --s2s-line:#111111; }}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; height:48px; padding:0 16px; display:flex; align-items:center; justify-content:space-between; gap:10px; white-space:nowrap; overflow-x:auto; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; letter-spacing:0.01em; }}
    .ctrls {{ display:flex; align-items:center; gap:6px; }}
    .ctrls a, .ctrls button, .ctrls select {{ font-family:var(--s2s-mono); color:#f4ede1; background:transparent; border:1px solid #6b5b4f; border-radius:var(--s2s-radius); padding:4px 8px; font-size:0.75rem; text-decoration:none; cursor:pointer; }}
    .ctrls button.on {{ background:var(--s2s-rust); border-color:var(--s2s-rust); color:#fbf8f2; }}
    .ctrls select {{ background:var(--s2s-espresso); max-width:170px; }}
    .prog-track {{ height:3px; background:#473d35; width:100%; }}
    .prog-fill {{ height:3px; background:var(--s2s-rust); width:5%; transition:width 0.2s var(--s2s-ease); }}
    .stage {{ max-width:1090px; margin:18px auto; padding:0 16px 36px; }}
    .slide {{ display:none; background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-top:4px solid var(--s2s-rust); border-radius:var(--s2s-radius); padding:22px 28px; min-height:560px; box-shadow:0 10px 26px -12px var(--s2s-plate-shadow); }}
    .slide.active {{ display:flex; flex-direction:column; justify-content:space-between; }}
    .stage.grid-mode {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:16px; max-width:1320px; }}
    .stage.grid-mode .slide {{ display:block; min-height:auto; cursor:pointer; }}
    .s-meta {{ display:flex; justify-content:space-between; align-items:center; color:var(--s2s-muted); }}
    .s-tag {{ font-family:var(--s2s-mono); font-size:0.72rem; background:var(--s2s-sand); color:var(--s2s-ink); padding:2px 9px; border-radius:999px; }}
    .double-rule {{ border:none; border-top:1px solid var(--s2s-line); border-bottom:1px solid var(--s2s-line); height:3px; margin:7px 0 11px; }}
    h1 {{ margin:0 0 5px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.38rem,2.4vw,1.95rem); color:var(--s2s-ink); line-height:1.18; }}
    .subhead {{ margin:0 0 10px; font-family:var(--s2s-serif); font-style:italic; font-size:0.98rem; color:var(--s2s-muted); line-height:1.4; }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:7px 11px; border-radius:4px; font-size:0.88rem; margin-bottom:12px; color:var(--s2s-ink); }}
    .s-body {{ font-size:0.94rem; line-height:1.5; flex:1; }}
    .exec-strip {{ margin-top:12px; padding:8px 12px; background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); border-radius:4px; font-size:0.86rem; color:var(--s2s-ink); }}
    .kpi-strip {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:12px; margin:14px 0; }}
    .kpi {{ background:var(--s2s-sand); border:1.5px solid var(--s2s-line); border-radius:var(--s2s-radius); padding:14px; }}
    .kpi.focal {{ border:2px solid var(--s2s-rust); background:var(--s2s-paper); }}
    .kpi .kv {{ font-family:var(--s2s-serif); font-size:1.95rem; color:var(--s2s-ink); }}
    .kpi.focal .kv {{ color:var(--s2s-rust); }}
    .kpi .kl {{ font-size:0.82rem; color:var(--s2s-muted); margin-top:3px; }}
    .plate-img {{ max-height:330px; width:auto; max-width:100%; height:auto; margin:4px auto; border-radius:var(--s2s-radius); border:1.5px solid var(--s2s-line); display:block; }}
    .fp-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(290px,1fr)); gap:11px; }}
    .fp-card {{ background:var(--s2s-page); border:1.5px solid var(--s2s-line); border-radius:var(--s2s-radius); padding:12px; }}
    .fhead {{ display:flex; align-items:center; gap:7px; color:var(--s2s-rust); margin-bottom:4px; }}
    .fhead strong {{ color:var(--s2s-ink); font-size:0.9rem; }}
    .fp-card p {{ margin:0; font-size:0.88rem; }}
    .clean-tbl {{ width:100%; border-collapse:collapse; font-size:0.83rem; }}
    .clean-tbl th, .clean-tbl td {{ border-bottom:1px solid var(--s2s-line); padding:7px 6px; text-align:left; vertical-align:top; }}
    .clean-tbl th {{ font-family:var(--s2s-mono); font-size:0.74rem; background:var(--s2s-sand); color:var(--s2s-ink); }}
    .st-wait {{ display:inline-block; font-family:var(--s2s-mono); font-size:0.72rem; padding:2px 7px; border:1px dashed var(--s2s-rust); color:var(--s2s-rust); border-radius:4px; }}
    .link-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:12px; margin-top:10px; }}
    .lbtn {{ display:block; background:var(--s2s-sand); border:1.5px solid var(--s2s-line); border-left:4px solid var(--s2s-rust); color:var(--s2s-ink); text-decoration:none; padding:14px; border-radius:var(--s2s-radius); font-weight:600; }}
    code {{ font-family:var(--s2s-mono); background:var(--s2s-sand); padding:1px 5px; border-radius:4px; font-size:0.78rem; }}
    .notes {{ display:none; margin-top:10px; padding:10px 12px; background:var(--s2s-page); border:1px dashed var(--s2s-line); border-radius:var(--s2s-radius); font-size:0.82rem; color:var(--s2s-muted); }}
    body.show-notes .notes {{ display:block; }}
    @media (max-width:640px) {{ .slide {{ padding:16px; }} .clean-tbl {{ display:block; overflow-x:auto; }} }}
    @media print {{ .topbar, .prog-track {{ display:none; }} .slide {{ display:block !important; page-break-after:always; min-height:auto; box-shadow:none; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">Sense-to-Silicon · Master First-Principles Keynote</div>
    <div class="ctrls">
      <a href="fleet.html">Fleet</a>
      <a href="master-whitepaper.html">Whitepaper</a>
      <select id="jumpSel" aria-label="Jump to slide"></select>
      <button id="prevBtn" type="button">&larr;</button>
      <button id="nextBtn" type="button">&rarr;</button>
      <button id="langBtn" type="button">Plain &#8596; Tech</button>
      <button id="notesBtn" type="button">Notes</button>
      <button id="gridBtn" type="button">Grid</button>
      <button id="darkBtn" type="button">Dark</button>
      <button id="projBtn" type="button">Projector</button>
      <button id="timerBtn" type="button">30:00 &gt;</button>
      <button onclick="window.print()" type="button">PDF</button>
    </div>
  </header>
  <div class="prog-track"><div class="prog-fill" id="progFill"></div></div>
  <main class="stage" id="stage">{chr(10).join(slides_html)}</main>
  <script>
    (function () {{
      const slides=Array.from(document.querySelectorAll('.slide')), stage=document.getElementById('stage'), jump=document.getElementById('jumpSel'), prog=document.getElementById('progFill');
      let cur=0, tech=false;
      slides.forEach((s,i)=>{{ const o=document.createElement('option'); o.value=i; const h=s.querySelector('h1'); o.textContent=(i+1)+' · '+(h?h.textContent.slice(0,26):'Slide'); jump.appendChild(o); }});
      function show(i){{ cur=(i+slides.length)%slides.length; slides.forEach((s,idx)=>s.classList.toggle('active',idx===cur)); jump.value=String(cur); prog.style.width=(((cur+1)/slides.length)*100).toFixed(1)+'%'; }}
      document.getElementById('prevBtn').addEventListener('click',()=>show(cur-1));
      document.getElementById('nextBtn').addEventListener('click',()=>show(cur+1));
      jump.addEventListener('change',()=>show(parseInt(jump.value,10)));
      document.getElementById('notesBtn').addEventListener('click',e=>{{ document.body.classList.toggle('show-notes'); e.target.classList.toggle('on'); }});
      document.getElementById('gridBtn').addEventListener('click',e=>{{ stage.classList.toggle('grid-mode'); e.target.classList.toggle('on'); }});
      document.getElementById('darkBtn').addEventListener('click',e=>{{ const r=document.documentElement; const nxt=r.getAttribute('data-theme')==='dark'?'light':'dark'; r.setAttribute('data-theme',nxt); e.target.classList.toggle('on',nxt==='dark'); }});
      document.getElementById('projBtn').addEventListener('click',e=>{{ document.body.classList.toggle('projector-mode'); e.target.classList.toggle('on'); }});
      document.getElementById('langBtn').addEventListener('click',e=>{{ tech=!tech; e.target.classList.toggle('on',tech); document.querySelectorAll('[data-plain][data-tech]').forEach(el=>el.textContent=tech?el.dataset.tech:el.dataset.plain); }});
      const tBtn=document.getElementById('timerBtn'); let sec=1800, tid=null;
      function drawT(){{ tBtn.textContent=String(Math.floor(sec/60)).padStart(2,'0')+':'+String(sec%60).padStart(2,'0')+(tid?' ||':' >'); }}
      tBtn.addEventListener('click',()=>{{ if(tid){{clearInterval(tid);tid=null;drawT();}}else{{tid=setInterval(()=>{{if(sec>0)sec--;drawT();}},1000);drawT();}} }});
      slides.forEach((s,idx)=>s.addEventListener('click',()=>{{ if(stage.classList.contains('grid-mode')){{stage.classList.remove('grid-mode');show(idx);}} }}));
      document.addEventListener('keydown',e=>{{ if(e.target&&(e.target.tagName==='SELECT'||e.target.tagName==='INPUT'))return; if(e.key==='ArrowRight'||e.key===' ')show(cur+1); else if(e.key==='ArrowLeft')show(cur-1); else if(e.key.toLowerCase()==='n')document.getElementById('notesBtn').click(); else if(e.key.toLowerCase()==='g')document.getElementById('gridBtn').click(); else if(e.key.toLowerCase()==='p')document.getElementById('projBtn').click(); else if(e.key.toLowerCase()==='d')document.getElementById('darkBtn').click(); }});
      show(0);
    }})();
  </script>
</body>
</html>"""
    from plain_text_rewriter import rewrite_html_visible

    (ATLAS / "site" / "master-keynote.html").write_text(rewrite_html_visible(page), encoding="utf-8")


def render_whitepaper(h1: str, lead_sub: str, sections: list[dict]):
    sec_html = []
    for s in sections:
        vis = visual_for_section(s) if s.get("visual") in ("plate1", "plate2", "plate3", "plate4", "chart_sota", "chart_limits", "chart_labs", "chart_funding", "chart_whitespace", "chart_patents") else ""
        sec_html.append(f"""    <section class="sec">
      <div class="meta-row"><span class="s2s-eyebrow">{s['num']} · {html.escape(s.get('tag',''))}</span><span class="tag">{html.escape(s.get('limit',''))}</span></div>
      <h2>{html.escape(s['title'])}</h2>
      <p class="subhead">{html.escape(s['sub'])}</p>
      <div class="why-q"><strong>Deep Why-Question:</strong> {html.escape(s.get('why_question',''))}</div>
      {vis}
      <div class="fp-grid" style="margin-top:10px;">
        <div class="fp-card"><strong>What happens</strong><p>{html.escape(s.get('what_happens',''))}</p></div>
        <div class="fp-card"><strong>Why it works</strong><p>{html.escape(s.get('why_it_works',''))}</p></div>
        <div class="fp-card"><strong>Why it breaks</strong><p>{html.escape(s.get('why_it_breaks',''))}</p></div>
        <div class="fp-card"><strong>How to prove it wrong</strong><p>{html.escape(s.get('how_to_prove_it_wrong',''))}</p></div>
      </div>
      <div class="exec-strip"><strong>Verified Proof:</strong> {html.escape(s.get('verified_proof',''))}</div>
    </section>""")

    startup_rows = []
    for st in DATA["startups"]:
        tc = st["tech"].replace("live-notebook", "live-session")
        blob = html.escape(f"{st['name']} {st['cluster']} {tc} {st['gap']}".lower())
        startup_rows.append(f'<tr class="s-row" data-cluster="{html.escape(st["cluster"])}" data-search="{blob}"><td><strong>#{st["rank"]:02d} {html.escape(st["name"])}</strong></td><td><code>{html.escape(st["round_str"])}</code></td><td>{html.escape(st["cluster"])}</td><td>{html.escape(tc)}</td><td>{html.escape(st["gap"])}</td></tr>')
    idp_rows = "".join(f'<tr><td><code>{html.escape(d["id"])}</code></td><td>{html.escape(d["title"])}</td><td><span class="st-wait">Waiting on Patent Counsel</span></td></tr>' for d in DATA["patent_forge_idps"])
    c_pills = ['<button class="pill" type="button" data-c="all" aria-pressed="true">All 40 Startups</button>'] + [f'<button class="pill" type="button" data-c="{html.escape(c)}" aria-pressed="false">{html.escape(c)}</button>' for c in sorted(DATA["cluster_totals"].keys())]

    page = f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Signal-Desk OS · Sense-to-Silicon Master Whitepaper</title>
  <link rel="stylesheet" href="s2s/kit/s2s-tokens.css">
  <style>
{FONT_FACES}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); line-height:1.58; overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; height:48px; padding:0 18px; display:flex; align-items:center; justify-content:space-between; gap:12px; white-space:nowrap; overflow-x:auto; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; }}
    .topbar nav {{ display:flex; gap:14px; font-family:var(--s2s-mono); font-size:0.78rem; }}
    .topbar nav a {{ color:var(--s2s-peach); text-decoration:none; }}
    .topbar nav a.active {{ color:#fbf8f2; text-decoration:underline; }}
    .wrap {{ max-width:1020px; margin:0 auto; padding:26px 20px 64px; }}
    .hero, .sec {{ background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-radius:var(--s2s-radius); padding:24px 28px; margin-bottom:20px; }}
    .hero {{ border-top:5px solid var(--s2s-rust); }}
    h1 {{ margin:0 0 8px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.6rem,3vw,2.28rem); color:var(--s2s-ink); line-height:1.18; }}
    h2 {{ margin:4px 0 6px; font-family:var(--s2s-serif); font-weight:400; font-size:1.32rem; color:var(--s2s-ink); line-height:1.22; }}
    .subhead {{ margin:0 0 12px; font-family:var(--s2s-serif); font-style:italic; font-size:0.97rem; color:var(--s2s-muted); }}
    .meta-row {{ display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; color:var(--s2s-muted); }}
    .tag {{ font-family:var(--s2s-mono); font-size:0.74rem; padding:2px 8px; border-radius:999px; background:var(--s2s-sand); color:var(--s2s-ink); }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:8px 12px; border-radius:4px; font-size:0.9rem; margin-bottom:12px; }}
    .fp-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:10px; }}
    .fp-card {{ background:var(--s2s-page); border:1px solid var(--s2s-line); border-radius:var(--s2s-radius); padding:11px; font-size:0.87rem; }}
    .fp-card strong {{ display:block; color:var(--s2s-rust); font-family:var(--s2s-mono); font-size:0.74rem; text-transform:uppercase; margin-bottom:4px; }}
    .fp-card p {{ margin:0; }}
    .exec-strip {{ margin-top:12px; padding:8px 12px; background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); border-radius:4px; font-size:0.84rem; }}
    .plate-img {{ max-height:360px; width:auto; max-width:100%; height:auto; margin:8px auto; border-radius:var(--s2s-radius); border:1.5px solid var(--s2s-line); display:block; }}
    .fbar {{ display:flex; flex-wrap:wrap; gap:6px; margin:10px 0; }}
    .pill {{ font-family:var(--s2s-mono); background:var(--s2s-page); border:1px solid var(--s2s-line); color:var(--s2s-ink); padding:5px 10px; border-radius:999px; cursor:pointer; font-size:0.76rem; }}
    .pill[aria-pressed="true"] {{ background:var(--s2s-rust); color:#fbf8f2; border-color:var(--s2s-rust); }}
    .sbox {{ width:100%; max-width:420px; padding:8px 12px; border:1.5px solid var(--s2s-line); border-radius:var(--s2s-radius); background:var(--s2s-page); font-size:0.9rem; margin-bottom:8px; }}
    .twrap {{ overflow-x:auto; }}
    table {{ width:100%; border-collapse:collapse; font-size:0.82rem; }}
    th, td {{ border-bottom:1px solid var(--s2s-line); padding:8px 6px; text-align:left; vertical-align:top; }}
    th {{ font-family:var(--s2s-mono); font-size:0.74rem; background:var(--s2s-sand); }}
    tr.hidden {{ display:none; }}
    .st-wait {{ display:inline-block; font-family:var(--s2s-mono); font-size:0.72rem; padding:2px 7px; border:1px dashed var(--s2s-rust); color:var(--s2s-rust); border-radius:4px; }}
    code {{ font-family:var(--s2s-mono); background:var(--s2s-sand); padding:1px 5px; border-radius:4px; font-size:0.78rem; }}
    .site-footer {{ background:var(--s2s-espresso); color:var(--s2s-peach); padding:16px 24px; font-size:0.82rem; display:flex; flex-wrap:wrap; justify-content:space-between; gap:10px; }}
    @media print {{ .topbar, .fbar, .sbox {{ display:none; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">Sense-to-Silicon · Master First-Principles Whitepaper</div>
    <nav><a href="fleet.html">Fleet</a><a href="search.html">Search</a><a href="master-keynote.html">20-Slide Keynote</a><a href="master-whitepaper.html" class="active">Whitepaper</a><a href="opportunities-radar.html">Opportunities</a></nav>
  </header>
  <main class="wrap">
    <section class="hero">
      <p class="s2s-eyebrow" style="color:var(--s2s-rust);margin:0 0 6px;">Generated From content/first-principles-canonical.md · review_status: "draft_awaiting_meaning_review" · claims_allowed: false</p>
      <h1>{html.escape(h1)}</h1>
      <p class="subhead">{html.escape(lead_sub)}</p>
    </section>
{chr(10).join(sec_html)}
    <section class="sec">
      <h2>Appendix A · All 40 AI-for-R&amp;D Startups ($23.14B) &amp; Missing Primitives</h2>
      <p class="subhead">Filter by cluster or keyword to inspect each startup's latest round, core technology, and open engineering gap.</p>
      <input id="sBox" class="sbox" type="search" placeholder="Filter 40 startups..." aria-label="Filter startups">
      <div class="fbar">{"".join(c_pills)}</div>
      <div class="twrap"><table><thead><tr><th>Startup</th><th>Round</th><th>Cluster</th><th>Core Tech</th><th>Missing Primitive</th></tr></thead><tbody>{"".join(startup_rows)}</tbody></table></div>
    </section>
    <section class="sec">
      <h2>Appendix B · All 24 Patent-Forge Invention Disclosure Packages</h2>
      <p class="subhead">Technical signal only, not legal freedom-to-operate advice; every item awaits formal Patent Counsel sign-off.</p>
      <div class="twrap"><table><thead><tr><th>IDP</th><th>Disclosure Title</th><th>Specialist Review State</th></tr></thead><tbody>{idp_rows}</tbody></table></div>
    </section>
  </main>
  <footer class="site-footer"><span>Signal-Desk Research Atlas · Sense-to-Silicon Design Kit · Single Source of Truth: content/first-principles-canonical.md</span><span><a href="master-keynote.html" style="color:#fbf8f2;">Open 20-Slide Keynote</a></span></footer>
  <script>
    (function () {{
      let cl='all'; const box=document.getElementById('sBox'), pills=document.querySelectorAll('.pill'), rows=document.querySelectorAll('.s-row');
      function apply(){{ const q=(box.value||'').trim().toLowerCase(); rows.forEach(r=>r.classList.toggle('hidden', !((cl==='all'||r.dataset.cluster===cl)&&(!q||r.dataset.search.indexOf(q)!==-1)))); }}
      pills.forEach(p=>p.addEventListener('click',()=>{{ cl=p.dataset.c; pills.forEach(o=>o.setAttribute('aria-pressed',String(o===p))); apply(); }}));
      box.addEventListener('input', apply);
    }})();
  </script>
</body>
</html>"""
    from plain_text_rewriter import rewrite_html_visible

    (ATLAS / "site" / "master-whitepaper.html").write_text(rewrite_html_visible(page), encoding="utf-8")


def export_pdfs_and_verify():
    brain = Path(r"C:\Users\mehta\.gemini\antigravity\brain\8f6afb12-ef5c-4bb9-913b-8257b61acedd")
    out_dir = ATLAS / "exports" / "master-conference-pack"
    out_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        for kind, fname, land in [("keynote", "master-keynote.html", True), ("whitepaper", "master-whitepaper.html", False)]:
            for lbl, vw, vh in [("desktop", 1440, 900), ("mobile", 390, 844)]:
                ctx = br.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=2)
                pg = ctx.new_page()
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                pg.goto((ATLAS / "site" / fname).as_uri(), wait_until="networkidle")
                ov = pg.evaluate("() => Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)")
                imgs_ok = pg.evaluate("() => Array.from(document.querySelectorAll('img')).every(i => i.complete && i.naturalWidth > 0)")
                print(f"  S2S {fname} [{lbl}]: ov={ov}px, imgsOk={imgs_ok}, errs={len(errs)}")
                if ov > 0 or not imgs_ok or errs:
                    raise RuntimeError(f"Audit failed on {fname} [{lbl}]: {errs}")
                if lbl == "desktop":
                    if fname == "master-keynote.html":
                        pg.screenshot(path=str(brain / "showcase_slide01_cover.png"))
                        pg.select_option("#jumpSel", "3")
                        pg.screenshot(path=str(brain / "showcase_slide05_limits.png"))
                    else:
                        pg.screenshot(path=str(brain / "showcase_master_whitepaper.png"))
                    pg.pdf(path=str(out_dir / f"signal-desk-master-investor-{kind}.pdf"), format="Letter", landscape=land, print_background=True, margin={"top": "0.35in", "bottom": "0.35in", "left": "0.35in", "right": "0.35in"})
                ctx.close()
        br.close()
    print("S2S RENDER + DPR-2 AUDIT + PDF EXPORTS PASSED 100%!")


if __name__ == "__main__":
    h1, lead_sub, secs = parse_canonical_md()
    render_keynote(h1, lead_sub, secs)
    render_whitepaper(h1, lead_sub, secs)
    export_pdfs_and_verify()


def render_derived_markdown(doc_title, doc_meta, sections, slug):
    wp_dir = ATLAS / "whitepaper"
    sl_dir = ATLAS / "slides"
    wp_dir.mkdir(parents=True, exist_ok=True)
    sl_dir.mkdir(parents=True, exist_ok=True)

    notice = "<!-- AUTO-GENERATED FROM content/first-principles-canonical.md — DO NOT EDIT BY HAND -->"
    # 1. Derived Whitepaper Markdown
    wp_lines = [
        notice,
        f"# {doc_title} — Whitepaper",
        "",
        f"> {doc_meta}",
        "",
        "**Single Source of Truth:** `content/first-principles-canonical.md`",
        "",
        "---",
        "",
    ]
    for s in sections:
        f = s["fields"]
        wp_lines.extend([
            f"## {s['num']} · {s['head']}",
            "",
            f"*{s['sub']}*",
            "",
            f"**Deep Why-Question:** {f.get('Why-Question', '')}",
            "",
            *[p + "\n" for p in s.get("paragraphs", [])],
            f"- **What happens:** {f.get('What happens', '')}",
            f"- **Why it works:** {f.get('Why it works', '')}",
            f"- **Why it breaks:** {f.get('Why it breaks', '')}",
            f"- **How to prove it wrong:** {f.get('How to prove it wrong', '')}",
            f"- **Verified proof:** {f.get('Verified proof', '')}",
            f"- **Takeaway:** {f.get('Takeaway', '')}",
            "",
        ])
    wp_out = wp_dir / f"{slug}-whitepaper.md"
    wp_out.write_text("\n".join(wp_lines), encoding="utf-8")

    # 2. Derived Slide Deck Markdown
    sl_lines = [
        notice,
        f"# {doc_title} — Keynote Slide Deck",
        "",
        f"> {doc_meta}",
        "",
        "---",
        "",
        f"## Slide 01 · {doc_title}",
        "",
        f"*{sections[0]['sub'] if sections else ''}*",
        "",
        "- **Source of Truth:** `content/first-principles-canonical.md`",
        f"- **Scope:** {len(sections)} first-principles modules with verified local lab checks",
        "",
        "<!-- Speaker Notes: Open by stating the core physical limit before showing any math or architecture names. -->",
        "",
    ]
    for idx, s in enumerate(sections, 2):
        f = s["fields"]
        sl_lines.extend([
            "---",
            "",
            f"## Slide {idx:02d} · {s['head']}",
            "",
            f"*{s['sub']}*",
            "",
            f"**Why-Question:** {f.get('Why-Question', '')}",
            "",
            f"- **What happens:** {f.get('What happens', '')}",
            f"- **Why it works:** {f.get('Why it works', '')}",
            f"- **Why it breaks:** {f.get('Why it breaks', '')}",
            f"- **Disproof test:** {f.get('How to prove it wrong', '')}",
            f"- **Verified proof:** {f.get('Verified proof', '')}",
            f"- **Takeaway:** {f.get('Takeaway', '')}",
            "",
            f"<!-- Speaker Notes: {f.get('Speaker note', f.get('Takeaway', ''))} -->",
            "",
        ])
    sl_out = sl_dir / f"{slug}-keynote-deck.md"
    sl_out.write_text("\n".join(sl_lines), encoding="utf-8")
    return wp_out, sl_out
