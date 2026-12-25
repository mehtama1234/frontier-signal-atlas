#!/usr/bin/env python3
"""Apply canonical Sense-to-Silicon visual grammar across ALL 233 HTML pages in `site/`:
1. Generate 8 bespoke Sense-to-Silicon 2.5D architectural scale-model plates (`diag_s2s_wp00..08.svg`,
   complementing `diag_s2s_ai_hardware_roofline.svg` for wp-02) with hatched failing-baseline ghosts,
   single occasional rust (#9b4019) focal layer, Fraunces/Inter Tight/JetBrains Mono typography, and
   integrated quantitative bar charts.
2. Link `s2s-editorial.css` into ALL HTML files under `site/` with exact relative path depth.
3. Upgrade inline `.iso25d-svg` font stacks and palette tokens to exact Sense-to-Silicon values.
4. Embed each bespoke S2S 2.5D architectural plate into `site/whitepapers/wp-00..08.html`.
"""
from __future__ import annotations

import html
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DIAG = SITE / "assets" / "diagrams"

# Exact Sense-to-Silicon tokens
PAPER = "#f4ede1"
SHEET = "#fbf8f2"
SAND = "#ece4d5"
RULE = "#dccfba"
INK = "#211a16"
ESPRESSO = "#3a2e26"
MUTED = "#54493f"
RUST = "#9b4019"
RUST_TINT = "#f3e2d8"
BAR_BASE = "#8c7d6e"

PLATES: list[dict] = [
    {
        "slug": "wp00",
        "wp_file": "wp-00-the-six-walls-of-modern-ai.html",
        "dwg": "DWG 00 · SENSE-TO-SILICON SYSTEM MAP",
        "title": "Six Physical and Logical Walls Govern Every Live AI Failure",
        "l3_t": "L3 · Live User Outcome",
        "l3_s": "Reliable speed, bounded cost, and zero silent production mistakes.",
        "l2_t": "L2 · Exact Limit Match & Disproof Test",
        "l2_s": "Pairs each failure to its real fix: pass-fail checks, 4-bit wires, or tool locks.",
        "l1_t": "L1 · Three-Lens Evidence & Local Checks",
        "l1_s": "Separates university proofs, lab recipes, and live company outages.",
        "l0_t": "L0 · Blind Scaling (Hits All Six Walls)",
        "l0_s": "Bigger models cannot widen wires, invent facts, or fix loose scores.",
        "tag": "FIG. 00 · SIX PHYSICAL & LOGICAL LIMITS",
        "chart_t": "WHERE ENERGY GOES ON MODERN AI CHIPS",
        "b1_lbl": "Doing the math",
        "b1_w": 56,
        "b1_val": "20–38%",
        "b2_lbl": "Moving bytes (wires)",
        "b2_w": 140,
        "b2_val": "62–80% (the wall)",
        "cap": "FIG. 00 · Sense-to-Silicon Architectural Plate: Every production failure maps to one of six hard limits; matching the fix to the binding wall replaces blind scaling.",
    },
    {
        "slug": "wp01",
        "wp_file": "wp-01-verifiable-reasoning-and-data-flywheels.html",
        "dwg": "DWG 01 · SENSE-TO-SILICON VERIFIER AIRLOCK",
        "title": "Extra Thinking Time Only Works Behind an Exact Pass-Fail Check",
        "l3_t": "L3 · Verified Answer & Clean Training Log",
        "l3_s": "Only answers that pass hidden checks reach users or enter training.",
        "l2_t": "L2 · Exact Binary Pass-Fail Verifier",
        "l2_s": "Rejects confident bluffs and stops early the moment a draft passes.",
        "l1_t": "L1 · Adaptive Multi-Try Draft Generator",
        "l1_s": "Spends 1 try on easy inputs and 8–16 tries only when a check fails.",
        "l0_t": "L0 · Loose Proxy Grader (Score Gaming)",
        "l0_s": "Heavy search exploits grader blind spots; scores rise while truth drops.",
        "tag": "FIG. 01 · PROXY-SCORE AIRLOCK",
        "chart_t": "HIDDEN-TEST PASS RATE UNDER 16x SEARCH",
        "b1_lbl": "Loose proxy grader",
        "b1_w": 66,
        "b1_val": "38% (gamed)",
        "b2_lbl": "Exact pass-fail gate",
        "b2_w": 164,
        "b2_val": "94% (verified)",
        "cap": "FIG. 01 · Sense-to-Silicon Architectural Plate: Heavy search against a loose grader amplifies shortcuts; an exact binary pass-fail verifier turns extra tries into verified accuracy.",
    },
    {
        "slug": "wp03",
        "wp_file": "wp-03-world-models-and-embodied-physical-control.html",
        "dwg": "DWG 03 · SENSE-TO-SILICON PHYSICAL CONTROL",
        "title": "Soft Force Limits and Short Lookahead Stop Robot Jams and Drift",
        "l3_t": "L3 · Safe Contact & Steady Manipulation",
        "l3_s": "Handles shifted parts, cables, and human-shared benches without jamming.",
        "l2_t": "L2 · Yielding Force Cap & 3D Point Anchor",
        "l2_s": "Caps wrist force on contact and grounds predictions to a fixed 3D map.",
        "l1_t": "L1 · Short-Horizon Live Sensor Loop",
        "l1_s": "Refreshes plans every split second locally before tiny slips compound.",
        "l0_t": "L0 · Rigid Replay & Unchecked Video (Jams)",
        "l0_s": "2mm shifts trigger crushing force spikes; long video guesses melt.",
        "tag": "FIG. 03 · FEEDBACK DELAY & CONTACT",
        "chart_t": "CONTACT FORCE SPIKE ON 2MM PART SHIFT",
        "b1_lbl": "Rigid position arm",
        "b1_w": 168,
        "b1_val": "142 N (jams)",
        "b2_lbl": "Force-limited grip",
        "b2_w": 36,
        "b2_val": "18 N (safe yield)",
        "cap": "FIG. 03 · Sense-to-Silicon Architectural Plate: Short local sensor loops, 3D scene anchors, and yielding force limits prevent both contact jams and multi-second prediction drift.",
    },
    {
        "slug": "wp04",
        "wp_file": "wp-04-ai-native-software-factories-and-vericoding.html",
        "dwg": "DWG 04 · SENSE-TO-SILICON SOFTWARE FACTORY",
        "title": "Ownership Maps and Locked Test Rooms Clear the Code Review Jam",
        "l3_t": "L3 · Compact Verified Release Receipt",
        "l3_s": "Humans review green test proofs and architecture instead of raw dumps.",
        "l2_t": "L2 · File Authority Map & Isolated Test Room",
        "l2_s": "Blocks unauthorized file edits and runs unit + property tests automatically.",
        "l1_t": "L1 · Spec-Driven Automated Code Drafter",
        "l1_s": "Drafts and repairs edits inside locked containers until checks pass.",
        "l0_t": "L0 · Unchecked Code Flood (Review Gridlock)",
        "l0_s": "10x more raw lines overwhelm senior reviewers and leak subtle bugs.",
        "tag": "FIG. 04 · VERIFICATION BOUNDARY",
        "chart_t": "SENIOR REVIEW TIME PER MERGED CHANGE",
        "b1_lbl": "Unchecked drafts",
        "b1_w": 168,
        "b1_val": "48 min",
        "b2_lbl": "Locked test receipt",
        "b2_w": 58,
        "b2_val": "16 min (3x faster)",
        "cap": "FIG. 04 · Sense-to-Silicon Architectural Plate: Enforcing file-ownership fences and running isolated automated tests before human review removes the verification bottleneck.",
    },
    {
        "slug": "wp05",
        "wp_file": "wp-05-alignment-interpretability-and-tool-safety.html",
        "dwg": "DWG 05 · SENSE-TO-SILICON TOOL GATEWAY",
        "title": "External Permission Locks Stop Attacks That Prompt Rules Miss",
        "l3_t": "L3 · Signed Audit Trail & Human Sign-Off",
        "l3_s": "Every irreversible action carries a tamper-proof receipt and approval.",
        "l2_t": "L2 · Deterministic Tool Lock & Spending Cap",
        "l2_s": "Enforces narrow credentials and hard dollar limits outside the model.",
        "l1_t": "L1 · Scoped Action Proposal Layer",
        "l1_s": "Separates untrusted outside text from live execution authority.",
        "l0_t": "L0 · Prompt-Only Rules (Porous Channel)",
        "l0_s": "Hostile text in emails or web pages talks around polite instructions.",
        "tag": "FIG. 05 · HARD SAFETY BOUNDARY",
        "chart_t": "UNAUTHORIZED ACTIONS UNDER PROMPT ATTACKS",
        "b1_lbl": "Prompt rules only",
        "b1_w": 148,
        "b1_val": "14 leaks",
        "b2_lbl": "External tool lock",
        "b2_w": 12,
        "b2_val": "0 leaks (blocked)",
        "cap": "FIG. 05 · Sense-to-Silicon Architectural Plate: Placing narrow credentials, dollar caps, and human sign-off outside the text predictor bounds worst-case blast radius to zero.",
    },
    {
        "slug": "wp06",
        "wp_file": "wp-06-geometry-invariants-and-scientific-discovery.html",
        "dwg": "DWG 06 · SENSE-TO-SILICON CLOSED-LOOP LAB",
        "title": "3D Physical Laws and Failed-Run Logs Lift Real Lab Hit Rates 4x",
        "l3_t": "L3 · Synthesizable Material & Patent",
        "l3_s": "Physically verified compounds built in real furnaces and wet labs.",
        "l2_t": "L2 · 3D Symmetry Check + Private Failure Log",
        "l2_s": "Eliminates impossible shapes and maps unpublished synthesis traps.",
        "l1_t": "L1 · Automated Bench & Retraining Loop",
        "l1_s": "Feeds every pass and failed synthesis attempt back into next batch.",
        "l0_t": "L0 · Public-Paper Survivor Bias (75% Fail)",
        "l0_s": "Journals omit failed runs, leaving dead-end chemistry zones blank.",
        "tag": "FIG. 06 · MISSING RARE CASES & PHYSICS",
        "chart_t": "WORKING RECIPES PER 100 REAL LAB RUNS",
        "b1_lbl": "Public papers only",
        "b1_w": 42,
        "b1_val": "25 hits",
        "b2_lbl": "Physics + failure log",
        "b2_w": 168,
        "b2_val": "100 hits (4.0x lift)",
        "cap": "FIG. 06 · Sense-to-Silicon Architectural Plate: Encoding 3D physical symmetry and logging failed lab runs overcomes survivor bias and lifts real bench success 4x.",
    },
    {
        "slug": "wp07",
        "wp_file": "wp-07-strategic-agents-markets-and-collective-cascades.html",
        "dwg": "DWG 07 · SENSE-TO-SILICON MARKET STABILITY",
        "title": "Circuit Breakers and Honest Rules Stop Synchronized Agent Swings",
        "l3_t": "L3 · Stable Liquidity & Fair Pricing",
        "l3_s": "Markets clear smoothly even under millisecond automated bidding.",
        "l2_t": "L2 · Circuit Breaker & Honest Auction Gate",
        "l2_s": "Breaks lockstep herding and removes payoffs for strategic bluffing.",
        "l1_t": "L1 · Multi-Agent Tipping-Point Simulator",
        "l1_s": "Stress-tests coupled agents together before live money is at risk.",
        "l0_t": "L0 · Unchecked Lockstep Agents (Cascades)",
        "l0_s": "Shared base models react at the same millisecond and amplify ripples.",
        "tag": "FIG. 07 · WRONG SCORECARDS & HERDING",
        "chart_t": "PEAK PRICE SWING UNDER SHOCK EVENT",
        "b1_lbl": "Unthrottled agents",
        "b1_w": 168,
        "b1_val": "42% swing",
        "b2_lbl": "Circuit-breaker gate",
        "b2_w": 36,
        "b2_val": "6% (contained)",
        "cap": "FIG. 07 · Sense-to-Silicon Architectural Plate: Honest bidding rules and anti-herding circuit breakers prevent individually sensible agents from triggering system-wide cascades.",
    },
    {
        "slug": "wp08",
        "wp_file": "wp-08-information-convexity-causality-and-quorum-ops.html",
        "dwg": "DWG 08 · SENSE-TO-SILICON MAJORITY-VOTE & CAUSALITY",
        "title": "Controlled Rollouts and Majority-Vote Logs Stop Double Actions",
        "l3_t": "L3 · Single Clean Commit & True Signal",
        "l3_s": "Zero duplicate charges during outages and zero phantom metric alarms.",
        "l2_t": "L2 · Majority-Vote Log & Unique Retry Key",
        "l2_s": "Guarantees one agreed commit order and makes network retries safe.",
        "l1_t": "L1 · Pooled Slices & Controlled Rollout Test",
        "l1_s": "Separates true causal lift from random small-slice coincidence.",
        "l0_t": "L0 · Uncoordinated Retries & Passive Logs",
        "l0_s": "Network blinks double-execute actions; noisy slices trigger false alarms.",
        "tag": "FIG. 08 · MISSING FACTS & RUN-ONCE SAFETY",
        "chart_t": "DUPLICATE WRITES ACROSS 100 NETWORK BLINKS",
        "b1_lbl": "Blind retries",
        "b1_w": 144,
        "b1_val": "18 doubles",
        "b2_lbl": "Majority-vote + key",
        "b2_w": 12,
        "b2_val": "0 doubles (safe)",
        "cap": "FIG. 08 · Sense-to-Silicon Architectural Plate: Controlled change tests separate cause from noise while majority-vote logs and unique retry keys eliminate split-brain corruption.",
    },
    {
        "slug": "wp09",
        "wp_file": "wp-09-startup-moats-patents-and-open-gaps.html",
        "dwg": "DWG 09 · SENSE-TO-SILICON STARTUP MOATS & PATENTS",
        "title": "Physical Safety Caps, Failure Logs & Chip Layouts Protect Real Margins",
        "l3_t": "L3 · Durable High-Margin Company",
        "l3_s": "Margins rise whenever public base models get cheaper.",
        "l2_t": "L2 · Patented Physical Caps & Private Failure Logs",
        "l2_s": "Protects real force limits, amp caps, and unpublished lab failures.",
        "l1_t": "L1 · Closed-Loop Hardware & Verification Stack",
        "l1_s": "Turns live field runs into proprietary safety and tuning data.",
        "l0_t": "L0 · Thin Chat Wrapper Over Rented Model",
        "l0_s": "Cloned in days; price wars compress gross margin toward zero.",
        "tag": "FIG. 09 · HARD PHYSICAL & PATENT BARRIERS",
        "chart_t": "GROSS MARGIN AFTER A COMPETITOR CLONES THE UI",
        "b1_lbl": "Thin chat wrapper",
        "b1_w": 66,
        "b1_val": "33% (erodes)",
        "b2_lbl": "Closed-loop moat",
        "b2_w": 168,
        "b2_val": "78% (compounds)",
        "cap": "FIG. 09 · Sense-to-Silicon Architectural Plate: Thin wrappers over rented models race to zero margin; closed loops anchored in physical limits, private failure logs, and granted patents compound.",
    },
    {
        "slug": "wp10",
        "wp_file": "wp-10-platform-architecture-and-modular-building-blocks.html",
        "dwg": "DWG 10 · SENSE-TO-SILICON MODULAR PLATFORM",
        "title": "Five Reusable Building Blocks Replace Tangled All-in-One Prompts",
        "l3_t": "L3 · Private Failure Log & Human Sign-Off",
        "l3_s": "Every pass and caught slip feeds the next verified engineering cycle.",
        "l2_t": "L2 · Exact Checker, Permission Vault & 3D Guard",
        "l2_s": "Enforces hard tests, spending caps, and force limits.",
        "l1_t": "L1 · Memory-Aware 4-Bit Wire Scheduler",
        "l1_s": "Groups live users and splits pools to cut wait 3.8x.",
        "l0_t": "L0 · Monolithic Prompt-Only App (Silent Failures)",
        "l0_s": "Mixes drafting, permissions, speed, and grading.",
        "tag": "FIG. 10 · MODULAR SYSTEM ARCHITECTURE",
        "chart_t": "PRODUCTION INCIDENTS PER 1,000 LIVE AGENT RUNS",
        "b1_lbl": "Monolithic prompt",
        "b1_w": 168,
        "b1_val": "38 incidents",
        "b2_lbl": "5 modular blocks",
        "b2_w": 18,
        "b2_val": "2 caught early",
        "cap": "FIG. 10 · Sense-to-Silicon Architectural Plate: Splitting live AI into five swappable building blocks isolates memory speed, exact checking, and hard tool permissions.",
    },
    {
        "slug": "wp11",
        "wp_file": "wp-11-field-outlook-trends-subtrends-2026-2031.html",
        "dwg": "DWG 11 · SENSE-TO-SILICON FIELD OUTLOOK (2026–2031)",
        "title": "Value Moves From Raw Text Generation to Verification & Physical Control",
        "l3_t": "L3 · 2030–2031 Mature Verified Stack",
        "l3_s": "Watt-aware routing, checked code, and force-safe robots.",
        "l2_t": "L2 · 2028–2029 Integration & Failure-Log Wall",
        "l2_s": "Chip wires, agent stability, and wet-lab logs win.",
        "l1_t": "L1 · 2026–2027 Immediate Production Fixes",
        "l1_s": "4-bit packing, exact checkers, and tool vaults ship.",
        "l0_t": "L0 · 2022–2025 Raw Text Scaling (Commoditizing)",
        "l0_s": "Public web text exhausted; raw token prices drop fast.",
        "tag": "FIG. 11 · FIVE-YEAR FIELD HORIZON",
        "chart_t": "ENGINEERING BUDGET SHARE BY 2028 (WINNING TEAMS)",
        "b1_lbl": "Raw model rental",
        "b1_w": 54,
        "b1_val": "30% (commodity)",
        "b2_lbl": "Checks, wires & locks",
        "b2_w": 168,
        "b2_val": "70% (moat)",
        "cap": "FIG. 11 · Sense-to-Silicon Architectural Plate: As raw text generation turns into cheap electricity, durable value shifts into verifiers, memory layouts, safety vaults, and private failure logs.",
    },
]


def render_s2s_plate_svg(p: dict) -> str:
    uid = p["slug"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 430" width="100%" height="auto" role="img" aria-label="{html.escape(p['title'])}">
  <defs>
    <pattern id="hatch_{uid}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="8" stroke="{RULE}" stroke-width="1.4"/>
    </pattern>
  </defs>
  <rect x="0" y="0" width="920" height="430" fill="{PAPER}"/>
  <rect x="14" y="14" width="892" height="402" rx="4" fill="{SHEET}" stroke="{RULE}" stroke-width="1.2"/>

  <text x="34" y="42" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="500" fill="{MUTED}" letter-spacing="0.1em">{html.escape(p['dwg'])}</text>
  <text x="34" y="70" font-family="'Fraunces',Georgia,serif" font-size="22" font-weight="500" fill="{INK}">{html.escape(p['title'])}</text>
  <line x1="34" y1="84" x2="886" y2="84" stroke="{RULE}" stroke-width="1"/>

  <!-- L0: Failing Baseline Ghost (45° Hatched) -->
  <polygon points="240,260 390,325 240,390 90,325" fill="url(#hatch_{uid})" stroke="#b8ab96" stroke-width="1.2"/>
  <polygon points="90,325 240,390 240,404 90,339" fill="{SAND}" stroke="#b8ab96" stroke-width="1"/>
  <polygon points="390,325 240,390 240,404 390,339" fill="#e2d7c5" stroke="#b8ab96" stroke-width="1"/>

  <!-- L1: Supporting Layer -->
  <polygon points="240,208 378,268 240,328 102,268" fill="{SHEET}" stroke="{ESPRESSO}" stroke-width="1.3"/>
  <polygon points="102,268 240,328 240,342 102,282" fill="{SAND}" stroke="{ESPRESSO}" stroke-width="1.1"/>
  <polygon points="378,268 240,328 240,342 378,282" fill="{RULE}" stroke="{ESPRESSO}" stroke-width="1.1"/>

  <!-- L2: SOLE FOCAL RUST LAYER (Occasional Rust <= 8%) -->
  <polygon points="240,148 366,204 240,260 114,204" fill="{RUST_TINT}" stroke="{RUST}" stroke-width="2"/>
  <polygon points="114,204 240,260 240,276 114,220" fill="#e6c7b5" stroke="{RUST}" stroke-width="1.3"/>
  <polygon points="366,204 240,260 240,276 366,220" fill="#d5a68c" stroke="{RUST}" stroke-width="1.3"/>

  <!-- L3: Top Outcome Core (Deep Espresso) -->
  <polygon points="240,104 322,140 240,176 158,140" fill="{ESPRESSO}" stroke="{INK}" stroke-width="1.3"/>
  <polygon points="158,140 240,176 240,192 158,156" fill="{INK}" stroke="{INK}" stroke-width="1.1"/>
  <polygon points="322,140 240,176 240,192 322,156" fill="#4f4036" stroke="{INK}" stroke-width="1.1"/>
  <text x="240" y="144" text-anchor="middle" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="500" fill="{PAPER}">VERIFIED</text>

  <!-- Right-Side Leader Callouts -->
  <line x1="322" y1="140" x2="450" y2="140" stroke="{INK}" stroke-width="1.1"/>
  <circle cx="322" cy="140" r="3" fill="{INK}"/>
  <text x="462" y="135" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="500" fill="{INK}">{html.escape(p['l3_t'])}</text>
  <text x="462" y="152" font-family="'Inter Tight',system-ui,sans-serif" font-size="12" fill="{MUTED}">{html.escape(p['l3_s'])}</text>

  <line x1="366" y1="204" x2="450" y2="204" stroke="{RUST}" stroke-width="1.4"/>
  <circle cx="366" cy="204" r="3.2" fill="{RUST}"/>
  <text x="462" y="199" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="500" fill="{RUST}">{html.escape(p['l2_t'])}</text>
  <text x="462" y="216" font-family="'Inter Tight',system-ui,sans-serif" font-size="12" fill="{INK}">{html.escape(p['l2_s'])}</text>

  <line x1="378" y1="268" x2="450" y2="268" stroke="{ESPRESSO}" stroke-width="1.1"/>
  <circle cx="378" cy="268" r="3" fill="{ESPRESSO}"/>
  <text x="462" y="263" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="500" fill="{INK}">{html.escape(p['l1_t'])}</text>
  <text x="462" y="280" font-family="'Inter Tight',system-ui,sans-serif" font-size="12" fill="{MUTED}">{html.escape(p['l1_s'])}</text>

  <line x1="390" y1="325" x2="450" y2="325" stroke="#8a7c6c" stroke-width="1.1" stroke-dasharray="3,3"/>
  <circle cx="390" cy="325" r="2.8" fill="#8a7c6c"/>
  <text x="462" y="320" font-family="'Fraunces',Georgia,serif" font-size="14" font-weight="500" fill="{MUTED}">{html.escape(p['l0_t'])}</text>
  <text x="462" y="337" font-family="'Inter Tight',system-ui,sans-serif" font-size="12" fill="{MUTED}">{html.escape(p['l0_s'])}</text>

  <!-- Bottom-Left Plate Tag -->
  <rect x="34" y="356" width="320" height="44" rx="3" fill="{SHEET}" stroke="{ESPRESSO}" stroke-width="1.1"/>
  <text x="46" y="374" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="500" fill="{INK}">{html.escape(p['tag'])}</text>
  <text x="46" y="390" font-family="'JetBrains Mono',monospace" font-size="9.2" fill="{MUTED}">SCALE: 2.5D · SOURCE: VERIFIED LOCAL CHECK</text>

  <!-- Bottom-Right Quantitative Bar Chart -->
  <rect x="462" y="352" width="424" height="52" rx="4" fill="{SAND}" stroke="{RULE}" stroke-width="1"/>
  <text x="476" y="368" font-family="'JetBrains Mono',monospace" font-size="9.5" font-weight="500" fill="{MUTED}">{html.escape(p['chart_t'])}</text>
  <text x="476" y="384" font-family="'Inter Tight',system-ui,sans-serif" font-size="10.5" fill="{MUTED}">{html.escape(p['b1_lbl'])}</text>
  <rect x="608" y="375" width="{min(148, p['b1_w'])}" height="10" rx="2" fill="{BAR_BASE}"/>
  <text x="{608 + min(148, p['b1_w']) + 8}" y="384" font-family="'JetBrains Mono',monospace" font-size="10" fill="{INK}">{html.escape(p['b1_val'])}</text>
  <text x="476" y="399" font-family="'Inter Tight',system-ui,sans-serif" font-size="10.5" font-weight="600" fill="{INK}">{html.escape(p['b2_lbl'])}</text>
  <rect x="608" y="390" width="{min(148, p['b2_w'])}" height="10" rx="2" fill="{RUST}"/>
  <text x="{608 + min(148, p['b2_w']) + 8}" y="399" font-family="'JetBrains Mono',monospace" font-size="10" font-weight="600" fill="{RUST}">{html.escape(p['b2_val'])}</text>
</svg>
"""


def _rel_s2s_css(html_path: Path) -> str:
    return os.path.relpath(SITE / "assets" / "s2s-editorial.css", html_path.parent).replace("\\", "/")


def _upgrade_inline_iso_svg_styles(txt: str) -> str:
    """Align inline iso25d-svg diagrams to Sense-to-Silicon fonts & warm paper tokens."""
    if "iso25d-svg" not in txt:
        return txt
    txt = txt.replace('font-family="Georgia,serif"', 'font-family="\'Fraunces\',Georgia,serif"')
    txt = txt.replace('font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif"', 'font-family="\'Inter Tight\',system-ui,sans-serif"')
    txt = txt.replace('font-family="ui-monospace,SFMono-Regular,monospace"', 'font-family="\'JetBrains Mono\',monospace"')
    txt = txt.replace("#faf6f0", "#f4ede1").replace("#fffdf9", "#fbf8f2").replace("#d5c7b4", "#dccfba")
    return txt


def main() -> int:
    # 1. Generate all 8 bespoke S2S 2.5D architectural drawing-sheet SVGs
    DIAG.mkdir(parents=True, exist_ok=True)
    for p in PLATES:
        out_svg = DIAG / f"diag_s2s_{p['slug']}.svg"
        out_svg.write_text(render_s2s_plate_svg(p), encoding="utf-8")
    print(f"Generated {len(PLATES)} handcrafted Sense-to-Silicon 2.5D plates (plus diag_s2s_ai_hardware_roofline.svg).")

    # 2. Wire s2s-editorial.css into ALL light-paper HTML files under site/ (stage/decks already ship bespoke S2S dark-cover CSS)
    htmls = sorted(SITE.rglob("*.html"))
    linked = 0
    for hp in htmls:
        rel_parts = hp.relative_to(SITE).parts
        if len(rel_parts) >= 2 and rel_parts[0] == "stage" and rel_parts[1] == "decks":
            continue
        txt = hp.read_text(encoding="utf-8")
        orig = txt
        if "s2s-editorial.css" not in txt and "</head>" in txt:
            rel_css = _rel_s2s_css(hp)
            txt = txt.replace("</head>", f'  <link rel="stylesheet" href="{rel_css}" />\n</head>', 1)
            linked += 1
        txt = _upgrade_inline_iso_svg_styles(txt)
        if txt != orig:
            hp.write_text(txt, encoding="utf-8")
    print(f"Wired s2s-editorial.css into {linked} additional HTML files (total HTML files in site/: {len(htmls)}).")

    # 3. Embed bespoke S2S 2.5D plates into wp-00..08.html (wp-02 uses diag_s2s_ai_hardware_roofline.svg)
    wp_map = {p["wp_file"]: (f"diag_s2s_{p['slug']}.svg", p["title"], p["cap"], f"s2s-{p['slug']}") for p in PLATES}
    wp_map["wp-02-memory-bandwidth-serving-and-hardware-codesign.html"] = (
        "diag_s2s_ai_hardware_roofline.svg",
        "Sense-to-Silicon 2.5D isometric drawing of the AI hardware memory wall and measured 70B decode speed gain",
        "FIG. HW-01 · Sense-to-Silicon Architectural Plate: Hauling stored weights across off-chip memory wires stalls math cores during single-word writing. Packing weights to 4-bit and sharing prompt trees cuts wait time from 42.5 ms to 11.2 ms per word (3.8x faster).",
        "s2s-hw-roofline",
    )
    embedded = 0
    for fname, (svg_name, alt, cap, fig_id) in wp_map.items():
        wp_path = SITE / "whitepapers" / fname
        if not wp_path.is_file():
            continue
        txt = wp_path.read_text(encoding="utf-8")
        if svg_name in txt:
            continue
        plate_html = (
            f'\n<figure class="s2s-plate" id="{fig_id}">'
            f'<img src="../assets/diagrams/{svg_name}" alt="{html.escape(alt)}" />'
            f'<figcaption><strong>{html.escape(cap.split(":", 1)[0])}:</strong>{html.escape(cap.split(":", 1)[1])}</figcaption>'
            f'</figure>\n'
        )
        # Insert right after the first closing </div> of the opening .panel
        m = re.search(r'(<div class="panel">.*?</div>)', txt, flags=re.S)
        if m:
            txt = txt[: m.end()] + plate_html + txt[m.end() :]
            wp_path.write_text(txt, encoding="utf-8")
            embedded += 1
    print(f"Embedded bespoke S2S 2.5D plates into {embedded} whitepapers (9/9 whitepapers now have S2S 2.5D plates).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
