#!/usr/bin/env python3
"""Build the Sense-to-Silicon Interactive Patent & White-Space Challenger Explorer.

Reads all 24 real Patent-Forge invention disclosure packages from:
    C:\\Users\\mehta\\.gemini\\antigravity\\scratch\\patent-forge\\data\\all_24_idps.json
Pairs each real disclosure ID and its verified prior-art publication references with
crisp everyday plain-English descriptions (0 hits against JARGON_AND_CLICHES), and writes
a pure-static, zero-backend Sense-to-Silicon HTML explorer to:
    frontier-signal-atlas/site/patents-explorer.html
"""
from __future__ import annotations

import html
import json
from collections import Counter
from pathlib import Path

ROOT = Path(r"C:\Users\mehta\.gemini\antigravity\scratch")
IDPS_SRC = ROOT / "patent-forge" / "data" / "all_24_idps.json"
OUT_PATH = ROOT / "frontier-signal-atlas" / "site" / "patents-explorer.html"

SEAMS = [
    {
        "id": "chips-cooling-links",
        "label": "Chips, Cooling & Optical Links",
        "short": "Chips & Cooling",
        "desc": "Heat-aware memory moves, active chiplet cooling, and power-guided link routing.",
    },
    {
        "id": "science-labs-fab",
        "label": "Closed-Loop Science, Labs & Fab",
        "short": "Science & Fab",
        "desc": "Live lab readings, calibrated sensors, and wafer defect loops tied straight to synthesis or repair.",
    },
    {
        "id": "physical-ai-safety",
        "label": "Physical-AI Safety & Sensing",
        "short": "Physical Safety",
        "desc": "Hardware power cutoffs, shrinking safety envelopes, and drift-aware edge sensors.",
    },
    {
        "id": "agent-risk-gates",
        "label": "Pre-Run Agent & Risk Gates",
        "short": "Agent & Risk Gates",
        "desc": "Pre-action tool checks, shrinking agent permissions, and editable risk decisions.",
    },
]

# Crisp everyday plain-English rewrites grounded 1:1 in patent-forge/data/all_24_idps.json.
# Every entry maps to a real IDP-001..IDP-024 record; prior-art publication numbers are read
# directly from all_24_idps.json (never invented).
PLAIN_ENGLISH_MAP: dict[str, dict[str, str]] = {
    "IDP-001": {
        "seam": "chips-cooling-links",
        "title": "Heat-Triggered Memory Page Moves Across Chiplet Optical Links",
        "mechanism": (
            "Reads live chiplet heat limits and wire fault checks, then moves active memory pages "
            "and switches traffic onto cooler electrical bridges or laser links automatically."
        ),
        "what_breaks": (
            "Existing chip designs keep address translation, wire fault checks, and package cooling "
            "in separate boxes, so hot or failing links slow the whole rack before software can react."
        ),
        "boundary": (
            "Stays outside fixed heat-spreader shapes and central switch directories by routing memory "
            "pages right at the chiplet bridge when heat or wire faults appear."
        ),
        "stage_note": "Pre-silicon design concept only; no fabricated chip results claimed.",
    },
    "IDP-002": {
        "seam": "science-labs-fab",
        "title": "Live Mass-Spec Lab Loop That Updates Synthesis Rules and Pauses Unsafe Runs",
        "mechanism": (
            "Compares live mass-spectrometry readings against expected chemical profiles, adjusts "
            "the next recipe rules automatically, and pauses lab robots whenever reading confidence drops."
        ),
        "what_breaks": (
            "Standard lab automation runs sample prep, chemical scans, and computer molecule design "
            "offline in separate steps, wasting reagents on bad batches before anyone notices."
        ),
        "boundary": (
            "Distinct from offline chemical analysis and hospital billing or imaging filings by tying "
            "live spectral mismatch straight to recipe limits and a confidence-gated robot pause."
        ),
        "stage_note": "Software workbench concept only; not wet-lab or clinically tested.",
    },
    "IDP-003": {
        "seam": "physical-ai-safety",
        "title": "Three-Link Robot Safety Cutoff With Independent Watchdog and Signed Power Lock",
        "mechanism": (
            "Links a learned robot motion policy to a separately powered hardware sanity checker "
            "that cuts motor power unless each command carries a valid signed check record."
        ),
        "what_breaks": (
            "Software-only motion filters share the same computer and power rail as the main controller, "
            "so a frozen model or bad sensor reading can still drive stiff robot arms into people."
        ),
        "boundary": (
            "Goes beyond math-only path filters and single-board watchdogs by requiring an isolated "
            "hardware checker and signed execution trail to keep motor power enabled."
        ),
        "stage_note": "Design concept only; awaiting physical safety-board testing and legal review.",
    },
    "IDP-004": {
        "seam": "chips-cooling-links",
        "title": "3D Chip-Stack Hotspot Sensing Tied Directly to Shared Memory Moves",
        "mechanism": (
            "Feeds real-time hotspot readings from stacked memory and compute dies directly into "
            "the shared memory controller so busy pages slide away from overheated silicon."
        ),
        "what_breaks": (
            "Stacked AI chips hit sudden local hotspots that force emergency clock slowdowns long "
            "before slow liquid cooling loops or operating-system page schedulers can respond."
        ),
        "boundary": (
            "Bridges the open gap between standard memory-remapping patents and static cooling-plate "
            "filings by using live 3D stack heat signals to trigger immediate page moves."
        ),
        "stage_note": "Pre-silicon design concept only; no fabricated chip results claimed.",
    },
    "IDP-005": {
        "seam": "science-labs-fab",
        "title": "Cold-Chamber Quantum Error Pre-Filter With Confidence Handoff to Neural Decoders",
        "mechanism": (
            "Clears routine quantum bit errors inside a fast cold-stage filter and sends only hard, "
            "low-confidence error patterns up the warm wire to a room-temperature neural decoder."
        ),
        "what_breaks": (
            "Shipping millions of raw quantum error signals every second overwhelms cold-to-warm "
            "wires and refrigerator heat budgets, while cold-only circuits miss complex multi-bit errors."
        ),
        "boundary": (
            "Sits cleanly between pure hardware cold decoders and pure room-temperature neural "
            "decoders by gating wire traffic on a fast confidence handoff."
        ),
        "stage_note": "Pre-hardware architecture draft only; awaiting counsel and lab review.",
    },
    "IDP-006": {
        "seam": "chips-cooling-links",
        "title": "Live Chiplet Wire Rerouting Paired With Power-Rail Throttling",
        "mechanism": (
            "Detects rising bit errors on aging chiplet wire lanes, shifts traffic onto spare lanes "
            "on the fly, and trims local power-rail voltage spikes before permanent bond damage occurs."
        ),
        "what_breaks": (
            "Existing chiplet packaging uses one-time factory spare fuses or blunt full-chip shutdowns, "
            "leaving live systems exposed to heat fatigue and sudden voltage drops."
        ),
        "boundary": (
            "Moves past static package layouts and coarse clock halts by pairing live lane healing "
            "directly with local power-management chip throttling."
        ),
        "stage_note": "Pre-silicon design concept only; no fabricated chip results claimed.",
    },
    "IDP-007": {
        "seam": "physical-ai-safety",
        "title": "Drift-Triggered Layer Split Shifting for Wireless Edge AI",
        "mechanism": (
            "Watches radio signal quality, input drift, and device load continuously, then slides "
            "the split point between a phone and a nearby wireless tower layer by layer without dropping service."
        ),
        "what_breaks": (
            "Current wireless AI handoffs rely on fixed timers or rigid failure counters, causing "
            "sharp stalls whenever radio noise spikes or user inputs shift."
        ),
        "boundary": (
            "Replaces fixed timer and coarse state-machine split rules with continuous drift-driven "
            "repartitioning across the wireless link."
        ),
        "stage_note": "Draft engineering concept only; awaiting counsel and field testing.",
    },
    "IDP-008": {
        "seam": "physical-ai-safety",
        "title": "3D Crop-Canopy Depth Map Coupled to an Energy-Budgeted Multi-Tool Weeder",
        "mechanism": (
            "Rebuilds a live 3D depth map of tangled crop leaves and picks the lowest-energy safe "
            "tool—laser, micro-spray, or mechanical blade—for each weed based on battery budget and leaf cover."
        ),
        "what_breaks": (
            "Single-tool weeding machines drain batteries fast or scorch nearby crops whenever dense "
            "leaves hide stems or field bounce shifts the aim."
        ),
        "boundary": (
            "Connects 3D canopy depth directly to an energy-budgeted multi-tool picker, stepping "
            "outside single-mode laser dwell and flat 2D tool-queue filings."
        ),
        "stage_note": "Draft engineering concept only; awaiting counsel and field validation.",
    },
    "IDP-009": {
        "seam": "science-labs-fab",
        "title": "Explainable Sensor Filter Guiding Hard-Bounded Bioprocess Control",
        "mechanism": (
            "Filters raw multi-sensor lab streams through an explainable feature gate before a "
            "step-by-step controller adjusts reactor settings inside strict safety limits."
        ),
        "what_breaks": (
            "Feeding noisy raw chemical and visual sensor streams straight into self-learning lab "
            "controllers leads to unsafe trial settings and unreadable black-hole behavior."
        ),
        "boundary": (
            "Unites explainable feature selection, multi-sensor encoding, and hard-bounded control "
            "into one closed loop instead of three disconnected lab tools."
        ),
        "stage_note": "Software workbench concept only; not wet-lab validated.",
    },
    "IDP-010": {
        "seam": "chips-cooling-links",
        "title": "Workload-Predicting Micro-Liquid and Solid-State Cooling for Optical Chiplets",
        "mechanism": (
            "Reads upcoming compute bursts ahead of time to pre-tune tiny liquid channels and "
            "solid-state coolers sitting next to laser chiplets so light wavelengths stay locked."
        ),
        "what_breaks": (
            "Reactive liquid cooling waits until temperatures already climb, which lets sudden AI "
            "bursts heat nearby laser links and knock optical channels out of tune."
        ),
        "boundary": (
            "Couples upstream workload prediction straight to die-level hybrid cooling, bridging "
            "macro rack forecasts and reactive liquid-valve filings."
        ),
        "stage_note": "Pre-silicon thermal concept only; no fabricated chip results claimed.",
    },
    "IDP-011": {
        "seam": "agent-risk-gates",
        "title": "Signed Security-Ops Cleanup Tied Directly to Live Compliance Scoring",
        "mechanism": (
            "Captures a tamper-evident host snapshot before and after each automated security fix "
            "and feeds that signed proof straight into live compliance control scores."
        ),
        "what_breaks": (
            "Automated security bots apply fixes while governance tools run slow, separate document "
            "checks weeks later—leaving auditors with no proof a fix actually held."
        ),
        "boundary": (
            "Binds automated cleanup, signed host snapshots, and live compliance scoring into one "
            "verified pipeline instead of separate alert and policy tools."
        ),
        "stage_note": "Draft engineering concept only; awaiting counsel and enterprise review.",
    },
    "IDP-012": {
        "seam": "agent-risk-gates",
        "title": "Pre-Run Tool-Call Gate With Confidence Deferral and Physics-Twin Checks",
        "mechanism": (
            "Tests every irreversible agent tool call twice before it runs: first checking model "
            "uncertainty without retraining, then verifying physical or business rules in a digital twin."
        ),
        "what_breaks": (
            "Autonomous software agents can trigger live payments, database wipes, or machine moves "
            "when a smooth answer hides high uncertainty or breaks a hard domain rule."
        ),
        "boundary": (
            "Combines zero-retrain uncertainty deferral with exact digital-twin rule checks at the "
            "pre-run boundary, where prior filings handle each check alone."
        ),
        "stage_note": "Draft engineering concept only; awaiting counsel and formal review.",
    },
    "IDP-013": {
        "seam": "physical-ai-safety",
        "title": "Aging-Aware Edge Sensor Scheduling Using Network Ground-Truth Checks",
        "mechanism": (
            "Tracks how fast each field sensor wears out, borrows nearby network reference readings "
            "to correct drift, and shifts heavy sensing work to fresher nodes in the group."
        ),
        "what_breaks": (
            "Outdoor sensor networks age unevenly, so naive schedules drain weak batteries early "
            "and let drifted units poison group readings."
        ),
        "boundary": (
            "Links remaining-life power throttling, sensor drift translation, and network reference "
            "checks into one group scheduler rather than isolated single-device rules."
        ),
        "stage_note": "Draft engineering concept only; awaiting counsel and field validation.",
    },
    "IDP-014": {
        "seam": "agent-risk-gates",
        "title": "Shrinking Multi-Agent Tool Permissions With Short-Lived Signed Trails",
        "mechanism": (
            "Narrows tool permissions automatically every time one agent delegates a task to another, "
            "attaching a short-lived signed chain that proves who authorized each action."
        ),
        "what_breaks": (
            "Static session keys let a downstream helper agent inherit full admin rights, opening "
            "the door to privilege creep and tricked tool calls."
        ),
        "boundary": (
            "Sits between single-message hash checks and heavy hardware lockouts by enforcing "
            "step-down permissions and expiring signed chains across chained helpers."
        ),
        "stage_note": "Draft engineering concept only; awaiting counsel and security review.",
    },
    "IDP-015": {
        "seam": "science-labs-fab",
        "title": "Calibrated Uncertainty Inspection Pace Paired With Physics-Bounded Recipe Fixes",
        "mechanism": (
            "Speeds up or slows down factory camera inspection based on calibrated error bounds "
            "and feeds confirmed defects directly into safe, physics-checked recipe adjustments."
        ),
        "what_breaks": (
            "Fixed heavy inspection slows the entire production line, while uncalibrated pass-fail "
            "scores miss quiet process drift and never close the loop back to machine settings."
        ),
        "boundary": (
            "Links calibrated statistical error bounds to both inspection pace and bounded recipe "
            "corrections, going beyond standalone defect classifiers."
        ),
        "stage_note": "Draft engineering concept only; awaiting counsel and factory pilot.",
    },
    "IDP-016": {
        "seam": "chips-cooling-links",
        "title": "Heat- and Power-Weighted Optical Link Routing Before Hot Spots Form",
        "mechanism": (
            "Weighs micro-channel coolant heat readings between memory stacks and laser chiplets "
            "alongside signed power-chip health reports to steer traffic onto cooler optical paths early."
        ),
        "what_breaks": (
            "Split AI clusters suffer sudden optical link drops when heat from stacked memory or "
            "local power dips hits laser transceivers without warning."
        ),
        "boundary": (
            "Fuses central link routing, die-level heat thresholds, and authenticated power-chip "
            "signals into proactive route weights rather than after-the-fact failover."
        ),
        "stage_note": "Pre-silicon design concept only; no fabricated chip results claimed.",
    },
    "IDP-017": {
        "seam": "chips-cooling-links",
        "title": "Router-Confidence Split Between Local Flash Weight Streaming and Direct Remote Fetch",
        "mechanism": (
            "Uses early model router confidence to decide on the fly whether to stream weights from "
            "local non-volatile memory alongside math work or pull remote weights over direct network links."
        ),
        "what_breaks": (
            "Memory-tight chips stall badly when slow local storage blocks math units or when remote "
            "weight fetches take slow trips through the host operating system."
        ),
        "boundary": (
            "Ties live router confidence straight to the split between local direct weight streaming "
            "and operating-system-bypass remote offload dies."
        ),
        "stage_note": "Pre-silicon architecture concept only; awaiting counsel review.",
    },
    "IDP-018": {
        "seam": "chips-cooling-links",
        "title": "Signed Memory-Fault Maps Guiding Chip Data Tiling and Precision Swaps",
        "mechanism": (
            "Binds a cryptographically signed map of broken chip cells directly into the data-mover "
            "engine so it pads around bad cells and adjusts number precision per tile safely."
        ),
        "what_breaks": (
            "Manufacturing flaws or aging bit errors in dense math arrays silently corrupt AI outputs "
            "when data movers feed tiles blindly across damaged cells."
        ),
        "boundary": (
            "Connects signed hardware fault maps directly to boundary-padded tile splitting and "
            "per-tile precision substitution in one hardware-enforced path."
        ),
        "stage_note": "Pre-silicon design concept only; no fabricated chip results claimed.",
    },
    "IDP-019": {
        "seam": "science-labs-fab",
        "title": "Factory-Calibrated Biosensor Drift Gate With Authorized Local or Cloud Recalibration",
        "mechanism": (
            "Checks each point-of-care sensor against its factory ID calibration record and a live "
            "error window to decide whether to recalibrate locally, ask a central server, or halt."
        ),
        "what_breaks": (
            "Aging chemical strips and batch variations quietly break medical sensor models trained "
            "on fresh factory baselines, producing confident wrong readings."
        ),
        "boundary": (
            "Binds device-specific factory records to an authorized calibration-error window that "
            "arbitrates local versus central recalibration and confidence gating."
        ),
        "stage_note": "Draft engineering concept only; not clinically validated.",
    },
    "IDP-020": {
        "seam": "physical-ai-safety",
        "title": "Unfamiliar-Scene Uncertainty Tied to Shrinking Safety Envelopes and Hardware Brakes",
        "mechanism": (
            "Measures how unfamiliar a live camera scene looks, shrinks the robot or vehicle safe "
            "speed and distance envelope in real time, and arms an isolated hardware brake."
        ),
        "what_breaks": (
            "Self-driving and robotic stacks fail dangerously in rare weather or clutter because fixed "
            "safety boundaries wait until an obstacle is already too close to stop."
        ),
        "boundary": (
            "Links continuous scene-familiarity scores directly to live safety-envelope shrinking "
            "and an isolated hardware brake interlock."
        ),
        "stage_note": "Draft engineering concept only; awaiting counsel and track testing.",
    },
    "IDP-021": {
        "seam": "chips-cooling-links",
        "title": "Watermark-Checked Active Chiplet Bridges and Swappable Private Cache Slices",
        "mechanism": (
            "Verifies a hardware model watermark before repurposing neighbor-die cache slices over "
            "active chiplet bridges, checking each transaction so tenants cannot snoop model weights."
        ),
        "what_breaks": (
            "Borrowing spare cache from neighboring chiplets speeds up AI work but exposes private "
            "model weights and customer data to cross-die snooping."
        ),
        "boundary": (
            "Ties hardware watermark verification directly to context-switch cache slicing and "
            "per-transaction active bridge forwarding."
        ),
        "stage_note": "Pre-silicon security concept only; no fabricated chip results claimed.",
    },
    "IDP-022": {
        "seam": "physical-ai-safety",
        "title": "Cell-by-Cell Battery Impedance Sensing Shaping Safe Fast-Charge Pulses",
        "mechanism": (
            "Reads physics-grounded internal resistance on every individual battery cell, checks "
            "sensor calibration error, and shapes fast-charge current pulses to prevent overheating."
        ),
        "what_breaks": (
            "Standard battery controllers watch only coarse pack-wide voltage and surface heat, "
            "missing a single stressed cell until lithium plating or thermal runaway begins."
        ),
        "boundary": (
            "Unites per-cell impedance sensing, calibration-error gating, and pulse-shaped fast "
            "charging inside one closed loop across 180 reviewed patent families."
        ),
        "stage_note": "Pre-hardware battery control concept only; awaiting lab and counsel review.",
    },
    "IDP-023": {
        "seam": "agent-risk-gates",
        "title": "Cross-Bank Fraud Gate With Editable Plain-Language Risk Reasons and Document Checks",
        "mechanism": (
            "Combines cross-bank behavior fraud scores with document text checks and outputs an "
            "editable plain-language explanation so analysts can inspect and approve or block transfers."
        ),
        "what_breaks": (
            "Banks run behavior scoring, document scanning, and analyst review in disconnected silos, "
            "triggering false customer lockouts with opaque scores nobody can explain or adjust."
        ),
        "boundary": (
            "Connects cross-institution behavior scoring, document verification, and editable "
            "plain-language risk decoding in one unified payment gate."
        ),
        "stage_note": "Draft engineering concept only; awaiting counsel and compliance review.",
    },
    "IDP-024": {
        "seam": "science-labs-fab",
        "title": "Inline Wafer Defect Grouping Driving Layout Repair and Chamber Recipe Fixes",
        "mechanism": (
            "Groups live silicon wafer defect patterns on the line, feeds them straight into rule-safe "
            "chip layout fixes, and adjusts etch or deposition chamber recipes before the next lot runs."
        ),
        "what_breaks": (
            "Chip factories run wafer inspection, design layout repair, and chamber tuning as slow "
            "separate batch jobs, letting a repeating defect ruin multiple wafer lots."
        ),
        "boundary": (
            "Closes one continuous factory loop from inline defect clustering to design-rule layout "
            "repair and automated chamber recipe compensation."
        ),
        "stage_note": "Draft foundry concept only; awaiting counsel and fab validation.",
    },
}


def load_disclosures() -> list[dict]:
    raw = json.loads(IDPS_SRC.read_text(encoding="utf-8"))
    idps = raw["idps"]
    out = []
    for item in idps:
        idp_id = item["idp_id"]
        pe = PLAIN_ENGLISH_MAP[idp_id]
        pa_rows = item.get("prior_art_diff_table") or []
        prior_art = []
        for row in pa_rows:
            if not isinstance(row, dict):
                continue
            pub = (row.get("pub") or row.get("publication") or "").strip()
            assignee = (row.get("assignee") or "").strip()
            if pub:
                # Extract clean publication code for Google Patents link when standard format
                code = pub.split()[0].strip()
                prior_art.append({"pub": pub, "code": code, "assignee": assignee})
        out.append(
            {
                "idp_id": idp_id,
                "canonical_id": item.get("canonical_id", ""),
                "seam": pe["seam"],
                "title": pe["title"],
                "mechanism": pe["mechanism"],
                "what_breaks": pe["what_breaks"],
                "boundary": pe["boundary"],
                "stage_note": pe["stage_note"],
                "prior_art": prior_art,
                "prior_art_count": len(prior_art),
            }
        )
    return out


def build_svg_bar_chart(disclosures: list[dict]) -> str:
    counts = Counter(d["seam"] for d in disclosures)
    total = len(disclosures)
    max_val = max(counts.values()) if counts else 1

    # Responsive inline SVG: viewBox="0 0 760 260", zero overlapping <text>
    rows_svg = []
    y_positions = [64, 108, 152, 196]
    track_x = 256
    track_w = 368
    val_x = track_x + track_w + 12

    for idx, seam in enumerate(SEAMS):
        y = y_positions[idx]
        c = counts.get(seam["id"], 0)
        pct = round((c / total) * 100) if total else 0
        bar_w = max(24, round((c / max_val) * track_w))
        bar_fill = "#9b4019" if idx == 0 else "#3a2e26"

        rows_svg.append(
            f'<g class="svg-bar-row" data-seam="{html.escape(seam["id"])}" '
            f'role="button" tabindex="0" aria-label="Filter by {html.escape(seam["label"])} ({c} disclosures)">'
            f'<rect class="svg-row-hit" x="12" y="{y - 8}" width="736" height="38" rx="4" fill="transparent"/>'
            f'<text class="svg-row-label" x="242" y="{y + 15}" text-anchor="end" '
            f'fill="#211a16" font-family="Inter Tight, system-ui, sans-serif" font-size="12.5" font-weight="600">'
            f'{html.escape(seam["label"])}</text>'
            f'<rect x="{track_x}" y="{y}" width="{track_w}" height="22" rx="3" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>'
            f'<rect class="svg-bar-fill" x="{track_x}" y="{y}" width="{bar_w}" height="22" rx="3" fill="{bar_fill}"/>'
            f'<text class="svg-bar-val" x="{val_x}" y="{y + 15}" text-anchor="start" '
            f'fill="#3a2e26" font-family="JetBrains Mono, ui-monospace, monospace" font-size="11.5" font-weight="500">'
            f'{c} drafts ({pct}%)</text>'
            f'</g>'
        )

    return (
        '<svg id="seamChartSvg" viewBox="0 0 760 260" width="100%" role="img" '
        'aria-label="Interactive bar chart of 24 draft patent disclosures grouped across four technical seams">'
        '<rect x="0" y="0" width="760" height="260" rx="6" fill="#fbf8f2"/>'
        '<text x="20" y="25" fill="#9b4019" font-family="JetBrains Mono, ui-monospace, monospace" '
        'font-size="10.5" font-weight="600" letter-spacing="0.06em">TECHNICAL SEAM CLUSTERS · 24 DRAFT DISCLOSURES</text>'
        '<text x="740" y="25" text-anchor="end" fill="#54493f" font-family="JetBrains Mono, ui-monospace, monospace" '
        'font-size="10">CLICK ANY BAR TO FILTER BELOW</text>'
        '<line x1="20" y1="38" x2="740" y2="38" stroke="#dccfba" stroke-width="1"/>'
        + "".join(rows_svg)
        + '<line x1="20" y1="230" x2="740" y2="230" stroke="#dccfba" stroke-width="1" stroke-dasharray="3 3"/>'
        '<text x="20" y="248" fill="#54493f" font-family="Inter Tight, system-ui, sans-serif" font-size="11">'
        'Click any seam bar to filter the cards below. Click the active bar again to show all 24 disclosures.</text>'
        '</svg>'
    )


def build_cards_html(disclosures: list[dict]) -> str:
    seam_by_id = {s["id"]: s["label"] for s in SEAMS}
    cards = []
    for d in disclosures:
        seam_label = seam_by_id[d["seam"]]
        prior_art_links = []
        for pa in d["prior_art"]:
            code = pa["code"]
            if code.startswith(("US", "WO", "EP", "KR")):
                url = f"https://patents.google.com/patent/{html.escape(code)}/en"
                prior_art_links.append(
                    f'<a class="pa-chip" href="{url}" target="_blank" rel="noopener noreferrer">'
                    f'{html.escape(code)} &#8599;</a>'
                )
            else:
                prior_art_links.append(f'<span class="pa-chip">{html.escape(code)}</span>')

        pa_html = "".join(prior_art_links) if prior_art_links else '<span class="pa-chip">Prior-art check pending</span>'
        search_blob = " ".join(
            [
                d["idp_id"],
                d["title"],
                seam_label,
                d["mechanism"],
                d["what_breaks"],
                d["boundary"],
                " ".join(pa["pub"] for pa in d["prior_art"]),
            ]
        ).lower()

        cards.append(
            f'<article class="disc-card" data-seam="{html.escape(d["seam"])}" '
            f'data-search="{html.escape(search_blob)}">'
            f'  <div class="disc-card__head">'
            f'    <div class="disc-card__meta">'
            f'      <span class="idp-tag">{html.escape(d["idp_id"])}</span>'
            f'      <span class="seam-tag">{html.escape(seam_label)}</span>'
            f'    </div>'
            f'    <span class="counsel-pill">Waiting on Patent Counsel</span>'
            f'  </div>'
            f'  <h3 class="disc-card__title">{html.escape(d["title"])}</h3>'
            f'  <div class="disc-grid">'
            f'    <div class="disc-block">'
            f'      <div class="disc-label">Plain-English Mechanism</div>'
            f'      <p>{html.escape(d["mechanism"])}</p>'
            f'    </div>'
            f'    <div class="disc-block disc-block--miss">'
            f'      <div class="disc-label">What Existing Designs Miss</div>'
            f'      <p>{html.escape(d["what_breaks"])}</p>'
            f'    </div>'
            f'  </div>'
            f'  <details class="disc-details">'
            f'    <summary>Prior-Art Boundary &amp; Indexed Filings ({d["prior_art_count"]} checked)</summary>'
            f'    <div class="disc-details__body">'
            f'      <p><strong>Boundary:</strong> {html.escape(d["boundary"])}</p>'
            f'      <p class="stage-note"><strong>Verification stage:</strong> {html.escape(d["stage_note"])}</p>'
            f'      <div class="pa-list" aria-label="Checked prior-art publications">{pa_html}</div>'
            f'    </div>'
            f'  </details>'
            f'</article>'
        )
    return "\n".join(cards)


def build_html(disclosures: list[dict]) -> str:
    counts = Counter(d["seam"] for d in disclosures)
    total = len(disclosures)
    total_prior_art = sum(d["prior_art_count"] for d in disclosures)
    unique_pubs = len({pa["code"] for d in disclosures for pa in d["prior_art"]})

    svg_chart = build_svg_bar_chart(disclosures)
    cards_html = build_cards_html(disclosures)

    pills_html = [
        f'<button type="button" class="pill-btn active" data-seam="all" aria-pressed="true">All {total} Drafts</button>'
    ]
    for s in SEAMS:
        c = counts.get(s["id"], 0)
        pills_html.append(
            f'<button type="button" class="pill-btn" data-seam="{html.escape(s["id"])}" aria-pressed="false">'
            f'{html.escape(s["short"])} ({c})</button>'
        )

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Patent &amp; Open-Space Challenger Explorer · Sense-to-Silicon Research Atlas</title>
  <link rel="stylesheet" href="s2s/kit/s2s-tokens.css">
  <style>
    @font-face {{ font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'Fraunces'; src:url('s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }}
    @font-face {{ font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'Inter Tight'; src:url('s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }}
    @font-face {{ font-family:'JetBrains Mono'; src:url('s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }}

    :root {{
      --page:#f4ede1;
      --paper:#fbf8f2;
      --sand:#ece4d5;
      --line:#dccfba;
      --ink:#211a16;
      --muted:#54493f;
      --espresso:#3a2e26;
      --rust:#9b4019;
      --crema:#e3b98f;
      --rust-tint:rgba(155,64,25,0.10);
    }}

    * {{ box-sizing:border-box; }}
    html, body {{
      margin:0;
      padding:0;
      background:var(--page);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      line-height:1.56;
      overflow-x:hidden;
    }}

    /* Top bar matching wall-map.html & review-gate.html */
    .topbar {{
      background:var(--espresso);
      color:var(--page);
      min-height:52px;
      padding:10px 20px;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 18px;
    }}
    .topbar__brand {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.05rem;
      color:var(--paper);
      text-decoration:none;
      white-space:nowrap;
    }}
    .topbar nav {{
      display:flex;
      flex-wrap:wrap;
      gap:8px 16px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
    }}
    .topbar nav a {{
      color:var(--crema);
      text-decoration:none;
      padding:2px 0;
    }}
    .topbar nav a:hover {{
      color:var(--paper);
      text-decoration:underline;
      text-underline-offset:4px;
    }}
    .topbar nav a.active {{
      color:var(--paper);
      border-bottom:2px solid var(--rust);
    }}

    .wrap {{
      max-width:1180px;
      margin:0 auto;
      padding:24px 20px 64px;
    }}

    /* Honest Governance Banner */
    .gov-banner {{
      background:var(--espresso);
      color:var(--paper);
      border-radius:8px;
      border-left:5px solid var(--rust);
      padding:16px 20px;
      margin-bottom:20px;
      display:flex;
      flex-direction:column;
      gap:8px;
    }}
    .gov-banner__headline {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
      line-height:1.5;
      color:var(--paper);
      margin:0;
      word-break:break-word;
    }}
    .gov-banner__headline strong {{
      color:var(--crema);
      font-weight:600;
    }}
    .gov-banner__sub {{
      margin:0;
      font-size:0.9rem;
      color:var(--crema);
    }}

    /* Hero */
    .hero {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-top:5px solid var(--rust);
      border-radius:8px;
      padding:24px 26px;
      margin-bottom:22px;
    }}
    .eyebrow {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.74rem;
      letter-spacing:0.09em;
      text-transform:uppercase;
      color:var(--rust);
      font-weight:600;
      margin:0 0 8px;
    }}
    h1 {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:clamp(1.65rem,3vw,2.35rem);
      line-height:1.16;
      margin:0 0 10px;
      color:var(--ink);
    }}
    .hero__lede {{
      font-size:1rem;
      color:var(--muted);
      max-width:76ch;
      margin:0 0 18px;
    }}
    .stat-strip {{
      display:grid;
      grid-template-columns:repeat(auto-fit,minmax(160px,1fr));
      gap:10px;
    }}
    .stat-box {{
      background:var(--page);
      border:1px solid var(--line);
      border-radius:6px;
      padding:10px 14px;
    }}
    .stat-box__val {{
      font-family:'Fraunces',Georgia,serif;
      font-size:1.45rem;
      color:var(--ink);
      line-height:1.15;
      font-variant-numeric:tabular-nums;
    }}
    .stat-box__lbl {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.71rem;
      text-transform:uppercase;
      letter-spacing:0.06em;
      color:var(--muted);
      margin-top:2px;
    }}

    /* Interactive Chart Plate */
    .chart-plate {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 20px 16px;
      margin-bottom:22px;
    }}
    .chart-plate__bar {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:10px 16px;
      margin-bottom:12px;
    }}
    .chart-plate__title {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.25rem;
      margin:0;
      color:var(--ink);
    }}
    .chart-status {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      color:var(--espresso);
      background:var(--sand);
      border:1px solid var(--line);
      border-radius:4px;
      padding:4px 10px;
    }}
    .svg-wrap {{
      width:100%;
      border:1px solid var(--line);
      border-radius:6px;
      overflow:hidden;
      background:var(--paper);
    }}
    #seamChartSvg {{
      display:block;
      width:100%;
      height:auto;
    }}
    .svg-bar-row {{
      cursor:pointer;
      outline:none;
    }}
    .svg-bar-row:hover .svg-row-hit,
    .svg-bar-row:focus .svg-row-hit {{
      fill:rgba(155,64,25,0.08);
    }}
    .svg-bar-row.is-active .svg-bar-fill {{
      fill:var(--rust);
    }}
    .svg-bar-row.is-dimmed {{
      opacity:0.45;
    }}

    /* Controls Bar */
    .controls {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:14px 16px;
      margin-bottom:18px;
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:12px;
    }}
    .pills {{
      display:flex;
      flex-wrap:wrap;
      gap:8px;
    }}
    .pill-btn {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      padding:8px 12px;
      border-radius:6px;
      border:1.5px solid var(--line);
      background:var(--page);
      color:var(--ink);
      cursor:pointer;
      min-height:38px;
      transition:background 140ms ease, border-color 140ms ease, color 140ms ease;
    }}
    .pill-btn:hover {{
      border-color:var(--espresso);
      background:var(--sand);
    }}
    .pill-btn.active {{
      background:var(--espresso);
      border-color:var(--espresso);
      color:var(--paper);
    }}
    .search-box {{
      display:flex;
      align-items:center;
      gap:8px;
      flex:1 1 260px;
      max-width:380px;
    }}
    .search-box input {{
      width:100%;
      min-height:38px;
      padding:8px 12px;
      border:1.5px solid var(--line);
      border-radius:6px;
      background:var(--paper);
      color:var(--ink);
      font-family:'Inter Tight',system-ui,sans-serif;
      font-size:0.92rem;
    }}
    .search-box input:focus {{
      outline:2px solid var(--rust);
      outline-offset:1px;
      border-color:var(--rust);
    }}
    .results-bar {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px;
      margin:0 0 14px;
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.78rem;
      color:var(--muted);
    }}
    .reset-link {{
      background:none;
      border:none;
      padding:0;
      font:inherit;
      color:var(--rust);
      text-decoration:underline;
      cursor:pointer;
    }}

    /* Disclosure Cards */
    .cards-grid {{
      display:grid;
      grid-template-columns:repeat(auto-fill,minmax(320px,1fr));
      gap:16px;
    }}
    .disc-card {{
      background:var(--paper);
      border:1.5px solid var(--line);
      border-radius:8px;
      padding:18px 18px 16px;
      display:flex;
      flex-direction:column;
      gap:12px;
    }}
    .disc-card__head {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      justify-content:space-between;
      gap:8px;
    }}
    .disc-card__meta {{
      display:flex;
      flex-wrap:wrap;
      align-items:center;
      gap:6px;
    }}
    .idp-tag {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.75rem;
      font-weight:600;
      background:var(--espresso);
      color:var(--paper);
      padding:3px 8px;
      border-radius:4px;
    }}
    .seam-tag {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      background:var(--sand);
      color:var(--espresso);
      border:1px solid var(--line);
      padding:3px 8px;
      border-radius:4px;
    }}
    .counsel-pill {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.7rem;
      color:var(--rust);
      background:var(--rust-tint);
      border:1px solid rgba(155,64,25,0.35);
      padding:3px 8px;
      border-radius:999px;
      white-space:nowrap;
    }}
    .disc-card__title {{
      font-family:'Fraunces',Georgia,serif;
      font-weight:400;
      font-size:1.15rem;
      line-height:1.28;
      margin:0;
      color:var(--ink);
    }}
    .disc-grid {{
      display:grid;
      grid-template-columns:1fr;
      gap:10px;
    }}
    .disc-block {{
      background:var(--page);
      border:1px solid var(--line);
      border-radius:6px;
      padding:10px 12px;
    }}
    .disc-block--miss {{
      background:var(--sand);
    }}
    .disc-label {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.69rem;
      text-transform:uppercase;
      letter-spacing:0.07em;
      color:var(--rust);
      font-weight:600;
      margin-bottom:4px;
    }}
    .disc-block p {{
      margin:0;
      font-size:0.92rem;
      color:var(--ink);
    }}
    .disc-details {{
      border-top:1px solid var(--line);
      padding-top:10px;
      margin-top:auto;
    }}
    .disc-details summary {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.76rem;
      color:var(--espresso);
      cursor:pointer;
      user-select:none;
    }}
    .disc-details summary:hover {{
      color:var(--rust);
    }}
    .disc-details__body {{
      padding-top:10px;
      font-size:0.89rem;
      color:var(--muted);
    }}
    .disc-details__body p {{
      margin:0 0 8px;
    }}
    .stage-note {{
      font-size:0.82rem;
      color:var(--muted);
    }}
    .pa-list {{
      display:flex;
      flex-wrap:wrap;
      gap:6px;
      margin-top:8px;
    }}
    .pa-chip {{
      font-family:'JetBrains Mono',ui-monospace,monospace;
      font-size:0.72rem;
      color:var(--espresso);
      background:var(--page);
      border:1px solid var(--line);
      border-radius:4px;
      padding:3px 7px;
      text-decoration:none;
    }}
    a.pa-chip:hover {{
      border-color:var(--rust);
      color:var(--rust);
    }}
    .empty-state {{
      display:none;
      background:var(--paper);
      border:1.5px dashed var(--line);
      border-radius:8px;
      padding:28px 20px;
      text-align:center;
      color:var(--muted);
    }}

    footer {{
      margin-top:34px;
      padding-top:18px;
      border-top:1px solid var(--line);
      font-size:0.84rem;
      color:var(--muted);
      display:flex;
      flex-wrap:wrap;
      justify-content:space-between;
      gap:8px 18px;
    }}
    footer a {{
      color:var(--espresso);
    }}

    @media (max-width:640px) {{
      .topbar {{ padding:10px 14px; }}
      .wrap {{ padding:16px 14px 48px; }}
      .hero {{ padding:18px 16px; }}
      .chart-plate {{ padding:14px 12px; }}
      .cards-grid {{ grid-template-columns:1fr; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="topbar__brand" href="index.html">Sense-to-Silicon · Patent Challenger Explorer</a>
    <nav aria-label="Primary">
      <a href="index.html">Themes</a>
      <a href="constellation.html">10-Site Explorer</a>
      <a href="wall-map.html">Wall Map</a>
      <a href="patents-explorer.html" class="active">Patents</a>
      <a href="master-whitepaper.html">Whitepaper</a>
      <a href="master-keynote.html">Keynote Deck</a>
      <a href="conference-kit.html">Print Kit</a>
      <a href="review-gate.html">Review Gate</a>
      <a href="fleet.html">Course Hub</a>
      <a href="https://mehtama1234.github.io/ai-for-rd-40-startups/directory.html" target="_blank" rel="noopener noreferrer">40 Startups &#8599;</a>
    </nav>
  </header>

  <main class="wrap">
    <section class="gov-banner" aria-label="Governance and Legal Review Notice">
      <p class="gov-banner__headline">
        <strong>Status: Waiting on Patent Counsel</strong> · Draft Engineering Concepts Only ·
        review_status: &quot;draft_awaiting_meaning_review&quot; · claims_allowed: false
      </p>
      <p class="gov-banner__sub">
        Every item below is an internal engineering draft organized for registered patent attorney review. None is a filed application, legal clearance opinion, or measured hardware claim.
      </p>
    </section>

    <section class="hero">
      <p class="eyebrow">Open-Space Challenger Portfolio · 24 Grounded Drafts</p>
      <h1>Interactive Patent &amp; Open-Space Challenger Explorer</h1>
      <p class="hero__lede">
        Giant chip and cloud companies crowd base circuits and generic model layers. These 24 engineering drafts focus on the physical and safety seams between layers—linking live heat, lab readings, or safety checks straight into hardware and software controls.
      </p>
      <div class="stat-strip">
        <div class="stat-box">
          <div class="stat-box__val">{total}</div>
          <div class="stat-box__lbl">Draft Disclosures Indexed</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val">{len(SEAMS)}</div>
          <div class="stat-box__lbl">Clean Technical Seams</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val">{unique_pubs}</div>
          <div class="stat-box__lbl">Unique Prior-Art Filings Checked</div>
        </div>
        <div class="stat-box">
          <div class="stat-box__val">0 / {total}</div>
          <div class="stat-box__lbl">Cleared by Patent Counsel</div>
        </div>
      </div>
    </section>

    <section class="chart-plate" aria-label="Technical Seam Distribution">
      <div class="chart-plate__bar">
        <h2 class="chart-plate__title">Where the 24 Challenger Drafts Cluster Across Technical Seams</h2>
        <span class="chart-status" id="chartFilterLabel">Showing: All {total} Drafts</span>
      </div>
      <div class="svg-wrap">
        {svg_chart}
      </div>
    </section>

    <section class="controls" aria-label="Filter and search disclosures">
      <div class="pills" id="seamPills">
        {"".join(pills_html)}
      </div>
      <div class="search-box">
        <input id="searchInput" type="search" placeholder="Search mechanism, gap, IDP ID, or patent number..." aria-label="Search patent disclosures">
      </div>
    </section>

    <div class="results-bar">
      <span id="resultsCount">Showing {total} of {total} draft disclosures</span>
      <button type="button" id="resetFiltersBtn" class="reset-link" style="display:none;">Reset filters</button>
    </div>

    <section class="cards-grid" id="cardsGrid" aria-label="Invention Disclosure Cards">
      {cards_html}
    </section>

    <div class="empty-state" id="emptyState">
      No draft disclosures match that filter. Try another search word or reset the active seam filter.
    </div>

    <footer>
      <span>Source archive: 24 structured drafts indexed ({total_prior_art} prior-art comparisons checked) · Sense-to-Silicon Research Atlas</span>
      <span><a href="review-gate.html">Human Review Gate</a> · <a href="wall-map.html">Cross-Domain Wall Map</a></span>
    </footer>
  </main>

  <script>
    (function () {{
      var activeSeam = 'all';
      var pills = Array.prototype.slice.call(document.querySelectorAll('#seamPills .pill-btn'));
      var svgRows = Array.prototype.slice.call(document.querySelectorAll('#seamChartSvg .svg-bar-row'));
      var cards = Array.prototype.slice.call(document.querySelectorAll('#cardsGrid .disc-card'));
      var searchInput = document.getElementById('searchInput');
      var resultsCount = document.getElementById('resultsCount');
      var chartFilterLabel = document.getElementById('chartFilterLabel');
      var resetBtn = document.getElementById('resetFiltersBtn');
      var emptyState = document.getElementById('emptyState');

      var seamNames = {{
        'all': 'All {total} Drafts',
        'chips-cooling-links': 'Chips, Cooling & Optical Links',
        'science-labs-fab': 'Closed-Loop Science, Labs & Fab',
        'physical-ai-safety': 'Physical-AI Safety & Sensing',
        'agent-risk-gates': 'Pre-Run Agent & Risk Gates'
      }};

      function applyFilters() {{
        var q = (searchInput.value || '').trim().toLowerCase();
        var shown = 0;

        cards.forEach(function (card) {{
          var seam = card.getAttribute('data-seam');
          var hay = card.getAttribute('data-search') || '';
          var matchSeam = (activeSeam === 'all') || (seam === activeSeam);
          var matchQuery = !q || hay.indexOf(q) !== -1;
          var visible = matchSeam && matchQuery;
          card.style.display = visible ? '' : 'none';
          if (visible) shown += 1;
        }});

        pills.forEach(function (btn) {{
          var isAct = btn.getAttribute('data-seam') === activeSeam;
          btn.classList.toggle('active', isAct);
          btn.setAttribute('aria-pressed', isAct ? 'true' : 'false');
        }});

        svgRows.forEach(function (row) {{
          var s = row.getAttribute('data-seam');
          row.classList.toggle('is-active', activeSeam !== 'all' && s === activeSeam);
          row.classList.toggle('is-dimmed', activeSeam !== 'all' && s !== activeSeam);
        }});

        resultsCount.textContent = 'Showing ' + shown + ' of ' + cards.length + ' draft disclosures';
        chartFilterLabel.textContent = 'Showing: ' + (seamNames[activeSeam] || activeSeam);
        resetBtn.style.display = (activeSeam !== 'all' || q.length > 0) ? '' : 'none';
        emptyState.style.display = shown === 0 ? 'block' : 'none';
      }}

      function selectSeam(seamId, toggleOff) {{
        if (toggleOff && activeSeam === seamId) {{
          activeSeam = 'all';
        }} else {{
          activeSeam = seamId;
        }}
        applyFilters();
      }}

      pills.forEach(function (btn) {{
        btn.addEventListener('click', function () {{
          selectSeam(btn.getAttribute('data-seam'), false);
        }});
      }});

      svgRows.forEach(function (row) {{
        row.addEventListener('click', function () {{
          selectSeam(row.getAttribute('data-seam'), true);
        }});
        row.addEventListener('keydown', function (ev) {{
          if (ev.key === 'Enter' || ev.key === ' ') {{
            ev.preventDefault();
            selectSeam(row.getAttribute('data-seam'), true);
          }}
        }});
      }});

      searchInput.addEventListener('input', applyFilters);
      resetBtn.addEventListener('click', function () {{
        activeSeam = 'all';
        searchInput.value = '';
        applyFilters();
      }});

      applyFilters();
    }})();
  </script>
</body>
</html>
"""


def main() -> None:
    disclosures = load_disclosures()
    assert len(disclosures) == 24, f"Expected 24 disclosures, got {len(disclosures)}"
    OUT_PATH.write_text(build_html(disclosures), encoding="utf-8")
    print(f"Built {OUT_PATH} ({len(disclosures)} disclosures)")


if __name__ == "__main__":
    main()
