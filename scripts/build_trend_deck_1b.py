"""Build Trend 1B Sense-to-Silicon Keynote Deck and Executive Brief from canonical Markdown."""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(r"C:\Users\mehta\.gemini\antigravity\scratch\frontier-signal-atlas")
MD_PATH = ROOT / "content" / "trends" / "trend-1b-bounded-agent-workflows.md"
DECK_OUT = ROOT / "site" / "trends" / "trend-1b-deck.html"
BRIEF_OUT = ROOT / "site" / "trends" / "trend-1b-brief.html"

SECTION_TAGS = [
    "Core Problem",
    "Error Math & Risk",
    "Leading Method 1",
    "Leading Method 2",
    "Leading Method 3",
    "Where Research Breaks",
    "Startup Landscape",
    "Capital vs. Open Gaps",
    "Patent Boundaries",
    "What We Built",
    "3-to-5-Year Outlook",
    "30-Minute Disproof Test",
]


def parse_markdown(md_text: str) -> dict:
    lines = md_text.splitlines()
    doc_title = ""
    review_line = ""
    sections: list[dict] = []
    cur: dict | None = None
    in_expl = False

    for raw in lines:
        line = raw.rstrip()
        if line.startswith("# ") and not doc_title:
            doc_title = line[2:].strip()
            continue
        if line.startswith("> **Review Gate:**"):
            review_line = line[2:].strip()
            continue
        m_sec = re.match(r"^##\s+(\d+)\s+·\s+(.+)$", line)
        if m_sec:
            if cur:
                sections.append(cur)
            cur = {
                "num": m_sec.group(1),
                "title": m_sec.group(2).strip(),
                "subhead": "",
                "why": "",
                "explanation": [],
                "bullets": [],
                "takeaway": "",
                "speaker_note": "",
                "verified_proof": "",
            }
            in_expl = False
            continue
        if cur is None:
            continue
        if line.startswith("> ") and not cur["subhead"]:
            cur["subhead"] = line[2:].strip()
            continue
        if line.startswith("- **Why-Question:**"):
            cur["why"] = line.split("**Why-Question:**", 1)[1].strip()
            continue
        if line.startswith("### Explanation"):
            in_expl = True
            continue
        m_bul = re.match(r"^- \*\*([^:*]+):\*\*\s*(.+)$", line)
        if m_bul:
            in_expl = False
            k = m_bul.group(1).strip()
            v = m_bul.group(2).strip()
            kl = k.lower()
            if kl == "takeaway":
                cur["takeaway"] = v
            elif kl == "speaker note":
                cur["speaker_note"] = v
            elif kl == "verified proof":
                cur["verified_proof"] = v
            else:
                cur["bullets"].append((k, v))
            continue
        if in_expl and line.strip():
            cur["explanation"].append(line.strip())

    if cur:
        sections.append(cur)

    return {"title": doc_title, "review": review_line, "sections": sections}


def fmt_inline(text: str) -> str:
    esc = html.escape(text)
    esc = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc)
    esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
    return esc


def svg_wrap(label: str, inner: str, height: int = 248) -> str:
    return (
        f'<svg viewBox="0 0 680 {height}" width="100%" role="img" aria-label="{html.escape(label)}" '
        f'style="max-width:680px;height:auto;display:block;margin:4px auto;background:#fbf8f2;'
        f'border:1.5px solid #dccfba;border-radius:6px;">'
        f'<defs>'
        f'<pattern id="hatchWarm" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="0" y1="0" x2="0" y2="8" stroke="#dccfba" stroke-width="1.5"/></pattern>'
        f'<marker id="arrDark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M1,1 L9,5 L1,9 z" fill="#3a2e26"/></marker>'
        f'<marker id="arrRust" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M1,1 L9,5 L1,9 z" fill="#9b4019"/></marker>'
        f'</defs>'
        f'{inner}</svg>'
    )


def iso_block(x: float, y: float, w: float, h: float, d: float, top: str = "#fbf8f2", left: str = "#ece4d5", right: str = "#dccfba", stroke: str = "#3a2e26", sw: float = 1.4) -> str:
    """Draw a clean 2.5D extruded architectural block."""
    p_top = f"{x},{y} {x+d},{y-d*0.55:.1f} {x+w+d},{y-d*0.55:.1f} {x+w},{y}"
    p_right = f"{x+w},{y} {x+w+d},{y-d*0.55:.1f} {x+w+d},{y+h-d*0.55:.1f} {x+w},{y+h}"
    return (
        f'<polygon points="{p_top}" fill="{top}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
        f'<polygon points="{p_right}" fill="{right}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{left}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )


def slide_svg(idx: int) -> str:
    """Return a unique handcrafted 2.5D Sense-to-Silicon diagram for each slide (0..11)."""
    if idx == 0:
        # Slide 01: 3-step demo vs 20-step corporate pipeline cracking at step 4
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Three-Step Chat Demo vs. Twenty-Step Live Company Run</text>',
            '<rect x="20" y="40" width="215" height="170" rx="6" fill="#f4ede1" stroke="#dccfba" stroke-width="1.4"/>',
            '<text x="34" y="60" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">Short Demo (3 steps)</text>',
            iso_block(38, 86, 44, 34, 10, "#fbf8f2", "#ece4d5", "#dccfba"),
            '<text x="60" y="107" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="10">S1</text>',
            iso_block(104, 86, 44, 34, 10, "#fbf8f2", "#ece4d5", "#dccfba"),
            '<text x="126" y="107" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="10">S2</text>',
            iso_block(170, 86, 44, 34, 10, "#fbf8f2", "#e3b98f", "#dccfba"),
            '<text x="192" y="107" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="10">S3</text>',
            '<line x1="88" y1="103" x2="100" y2="103" stroke="#3a2e26" stroke-width="1.5" marker-end="url(#arrDark)"/>',
            '<line x1="154" y1="103" x2="166" y2="103" stroke="#3a2e26" stroke-width="1.5" marker-end="url(#arrDark)"/>',
            '<text x="34" y="152" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">Human watches every turn.</text>',
            '<text x="34" y="170" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11">Small slips fixed in 2 seconds.</text>',
            '<text x="34" y="194" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10">Looks effortless on stage</text>',
            '<rect x="252" y="40" width="408" height="170" rx="6" fill="#f7ebe3" stroke="#9b4019" stroke-width="1.6"/>',
            '<text x="268" y="60" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10">Live Company Run (20 unchecked steps)</text>',
        ]
        xs = [270, 326, 382, 438, 494, 550, 606]
        labels = ["S1", "S4", "S8", "S12", "S16", "S20"]
        for i, lbl in enumerate(labels):
            bx = 268 + i * 62
            is_bad = i >= 1
            parts.append(
                iso_block(
                    bx, 88, 42, 34, 9,
                    "#f7ebe3" if is_bad else "#fbf8f2",
                    "#e3b98f" if i == 1 else ("#9b4019" if i == 5 else "#ece4d5"),
                    "#dccfba",
                    "#9b4019" if is_bad else "#3a2e26",
                )
            )
            txt_c = "#fbf8f2" if i == 5 else "#211a16"
            parts.append(f'<text x="{bx+21}" y="109" text-anchor="middle" fill="{txt_c}" font-family="JetBrains Mono,monospace" font-size="10">{lbl}</text>')
            if i < len(labels) - 1:
                parts.append(f'<line x1="{bx+47}" y1="105" x2="{bx+58}" y2="105" stroke="{"#9b4019" if is_bad else "#3a2e26"}" stroke-width="1.5" marker-end="url(#{"arrRust" if is_bad else "arrDark"})"/>')
        parts.extend([
            '<text x="351" y="142" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">1 slip here</text>',
            '<line x1="351" y1="124" x2="351" y2="132" stroke="#9b4019" stroke-width="1.4"/>',
            '<text x="268" y="166" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">Wrong invoice ID on step 4 spreads through steps 5 to 20.</text>',
            '<text x="268" y="186" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Wrong email sent, wrong account changed, ticket marked done.</text>',
            '<text x="20" y="232" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Source: Tau-bench multi-turn failure audits (Sierra, 2024)</text>',
        ])
        return svg_wrap("Three-Step Demo vs Twenty-Step Company Run", "".join(parts))

    if idx == 1:
        # Slide 02: 0.95^n decay curve + prompt injection inset
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Why 95% Per-Step Accuracy Collapses to 35.8% Over 20 Steps</text>',
            '<line x1="62" y1="46" x2="62" y2="196" stroke="#8f7d69" stroke-width="1.4"/>',
            '<line x1="62" y1="196" x2="412" y2="196" stroke="#8f7d69" stroke-width="1.4"/>',
            '<text x="54" y="54" text-anchor="end" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">100%</text>',
            '<text x="54" y="124" text-anchor="end" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">50%</text>',
            '<text x="54" y="196" text-anchor="end" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">0%</text>',
            '<line x1="62" y1="121" x2="412" y2="121" stroke="#dccfba" stroke-width="1" stroke-dasharray="4 3"/>',
        ]
        pts = [(1, 95.0), (5, 77.4), (10, 59.9), (15, 46.3), (20, 35.8)]
        bar_x = [82, 148, 214, 280, 346]
        for (st, val), bx in zip(pts, bar_x):
            bh = val * 1.45
            by = 196 - bh
            col = "#9b4019" if st == 20 else ("#e3b98f" if st >= 10 else "#3a2e26")
            parts.append(iso_block(bx, by, 38, bh, 8, "#fbf8f2", col, "#dccfba", "#3a2e26", 1.2))
            parts.append(f'<text x="{bx+19}" y="{by-9:.1f}" text-anchor="middle" fill="{"#9b4019" if st==20 else "#211a16"}" font-family="JetBrains Mono,monospace" font-size="10">{val:.1f}%</text>')
            parts.append(f'<text x="{bx+19}" y="212" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Step {st}</text>')
        parts.extend([
            '<rect x="434" y="44" width="226" height="164" rx="6" fill="#f4ede1" stroke="#9b4019" stroke-width="1.5"/>',
            '<text x="448" y="65" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10">Second Trap: Mixed Text</text>',
            iso_block(448, 82, 188, 34, 8, "#fbf8f2", "#ece4d5", "#dccfba"),
            '<text x="542" y="103" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">Outside Email + Hidden Command</text>',
            '<line x1="542" y1="120" x2="542" y2="140" stroke="#9b4019" stroke-width="1.8" marker-end="url(#arrRust)"/>',
            iso_block(448, 146, 188, 42, 8, "#f7ebe3", "#9b4019", "#3a2e26", "#9b4019"),
            '<text x="542" y="165" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11">Unchecked Live Tool Fires</text>',
            '<text x="542" y="180" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Cannot undo sent payout</text>',
            '<text x="20" y="234" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Exact probability: 0.95^20 = 35.8% clean finish · Nearly 2 in 3 runs fail</text>',
        ])
        return svg_wrap("Multiplying Error Curve and Mixed Text Trap", "".join(parts))

    if idx == 2:
        # Slide 03: Open-ended swarm vs Bounded step graph
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Free-Roaming Agent Swarm vs. Code-Checked Step Graph</text>',
            '<rect x="20" y="40" width="236" height="172" rx="6" fill="url(#hatchWarm)" stroke="#dccfba" stroke-width="1.4"/>',
            '<text x="34" y="60" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">Open Swarm (all 50 tools)</text>',
            '<circle cx="92" cy="112" r="20" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.5"/>',
            '<text x="92" y="116" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">A1</text>',
            '<circle cx="192" cy="100" r="20" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.5"/>',
            '<text x="192" y="104" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">A2</text>',
            '<circle cx="144" cy="166" r="20" fill="#e3b98f" stroke="#9b4019" stroke-width="1.5"/>',
            '<text x="144" y="170" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">A3</text>',
            '<path d="M112,106 Q142,84 171,96" fill="none" stroke="#9b4019" stroke-width="1.4" marker-end="url(#arrRust)"/>',
            '<path d="M180,118 Q170,146 162,150" fill="none" stroke="#9b4019" stroke-width="1.4" marker-end="url(#arrRust)"/>',
            '<path d="M124,160 Q100,148 96,133" fill="none" stroke="#9b4019" stroke-width="1.4" marker-end="url(#arrRust)"/>',
            '<text x="34" y="201" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="11">Loops, skipped checks, high bill</text>',
            '<rect x="274" y="40" width="386" height="172" rx="6" fill="#f4ede1" stroke="#3a2e26" stroke-width="1.6"/>',
            '<text x="290" y="60" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10">Bounded Step Graph (narrow tools per step)</text>',
        ]
        steps = [("1. Read", "1 tool"), ("2. Draft", "0 writes"), ("3. Check", "Code test"), ("4. Save", "1 write")]
        for i, (st, sub) in enumerate(steps):
            bx = 290 + i * 90
            col = "#9b4019" if i == 2 else ("#e3b98f" if i == 3 else "#ece4d5")
            tc = "#fbf8f2" if i == 2 else "#211a16"
            parts.append(iso_block(bx, 92, 68, 56, 9, "#fbf8f2", col, "#dccfba", "#3a2e26"))
            parts.append(f'<text x="{bx+34}" y="116" text-anchor="middle" fill="{tc}" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">{st}</text>')
            parts.append(f'<text x="{bx+34}" y="135" text-anchor="middle" fill="{"#e3b98f" if i==2 else "#54493f"}" font-family="JetBrains Mono,monospace" font-size="9">{sub}</text>')
            if i < 3:
                parts.append(f'<line x1="{bx+74}" y1="118" x2="{bx+86}" y2="118" stroke="#3a2e26" stroke-width="1.6" marker-end="url(#arrDark)"/>')
        parts.extend([
            '<text x="290" y="182" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">Fixed code controls step order and narrows helper rights at every handoff.</text>',
            '<text x="20" y="234" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Source: Anthropic "Building Effective Agents" (Dec 2024) + Harness Audits</text>',
        ])
        return svg_wrap("Open Swarm vs Bounded Step Graph", "".join(parts))

    if idx == 3:
        # Slide 04: Dual-model capability wall (CaMeL) + Finality lock
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Dual-Model Capability Wall and Pre-Run Finality Lock</text>',
            iso_block(26, 56, 178, 64, 10, "#fbf8f2", "#ece4d5", "#dccfba"),
            '<text x="115" y="79" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Privileged Planner</text>',
            '<text x="115" y="96" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Trusted user goal only</text>',
            '<text x="115" y="111" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9">Writes fixed step plan</text>',
            iso_block(26, 146, 178, 64, 10, "#f7ebe3", "#e3b98f", "#dccfba", "#9b4019"),
            '<text x="115" y="169" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Quarantined Reader</text>',
            '<text x="115" y="186" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Reads messy emails</text>',
            '<text x="115" y="201" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9">Zero tool permissions</text>',
            '<line x1="214" y1="88" x2="262" y2="112" stroke="#3a2e26" stroke-width="1.6" marker-end="url(#arrDark)"/>',
            '<line x1="214" y1="178" x2="262" y2="152" stroke="#9b4019" stroke-width="1.6" stroke-dasharray="4 3" marker-end="url(#arrRust)"/>',
            iso_block(270, 88, 174, 88, 12, "#f7ebe3", "#9b4019", "#3a2e26", "#9b4019", 1.8),
            '<text x="357" y="114" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">Pre-Run Safety Gate</text>',
            '<text x="357" y="134" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Checks origin tags</text>',
            '<text x="357" y="150" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Blocks untrusted writes</text>',
            '<text x="357" y="166" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Pauses for human lock</text>',
            '<line x1="458" y1="132" x2="500" y2="132" stroke="#3a2e26" stroke-width="1.8" marker-end="url(#arrDark)"/>',
            iso_block(508, 92, 142, 80, 10, "#fbf8f2", "#3a2e26", "#8f7d69"),
            '<text x="579" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Approved Action</text>',
            '<text x="579" y="141" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Exact preview signed</text>',
            '<text x="579" y="157" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Safe live commit</text>',
            '<text x="20" y="234" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Source: CaMeL capability isolation (Google DeepMind &amp; Zurich, 2025)</text>',
        ]
        return svg_wrap("Dual-Model Capability Wall and Finality Lock", "".join(parts))

    if idx == 4:
        # Slide 05: Sealed sandbox + Fingerprint check + Rollback loop
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Sealed Sandbox, Exact File Fingerprints and Fast Rollback</text>',
            iso_block(26, 66, 174, 114, 12, "#fbf8f2", "#ece4d5", "#dccfba"),
            '<text x="113" y="92" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">Throwaway Sandbox</text>',
            '<text x="113" y="114" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">No outside network</text>',
            '<text x="113" y="132" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Read-only secrets</text>',
            '<text x="113" y="150" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Trimmed error logs</text>',
            '<line x1="214" y1="122" x2="252" y2="122" stroke="#3a2e26" stroke-width="1.8" marker-end="url(#arrDark)"/>',
            iso_block(260, 66, 184, 114, 12, "#f7ebe3", "#9b4019", "#3a2e26", "#9b4019"),
            '<text x="352" y="92" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">Fingerprint Check</text>',
            '<text x="352" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Read tag == Live tag?</text>',
            '<text x="352" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Match: save cleanly</text>',
            '<text x="352" y="154" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="10.5">Drift: block stale write</text>',
            '<line x1="458" y1="122" x2="494" y2="122" stroke="#3a2e26" stroke-width="1.8" marker-end="url(#arrDark)"/>',
            iso_block(502, 66, 148, 114, 12, "#fbf8f2", "#e3b98f", "#dccfba"),
            '<text x="576" y="96" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">Restore Point</text>',
            '<text x="576" y="118" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Snapshot saved</text>',
            '<text x="576" y="138" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">1-click undo</text>',
            '<text x="576" y="156" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Under 10 seconds</text>',
            '<path d="M576,184 C576,214 113,214 113,186" fill="none" stroke="#9b4019" stroke-width="1.5" stroke-dasharray="5 3" marker-end="url(#arrRust)"/>',
            '<text x="345" y="210" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Instant rollback turns bad edits into cheap retries</text>',
            '<text x="20" y="236" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Exact version checks stop silent stale-memory overwrites</text>',
        ]
        return svg_wrap("Sealed Sandbox Fingerprint Check and Rollback", "".join(parts))

    if idx == 5:
        # Slide 06: Benchmark reality gap (OSWorld vs Tau-bench pass^8)
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Single-Run Benchmark Peaks Hide Multi-Trial Consistency Drops</text>',
            '<line x1="210" y1="42" x2="210" y2="190" stroke="#dccfba" stroke-width="1.5"/>',
        ]
        rows = [
            ("OSWorld Early 2024", 12, "#8f7d69", "12% baseline"),
            ("OSWorld Human Line", 72, "#3a2e26", "72% reference"),
            ("OSWorld Late 2025 Short", 78, "#e3b98f", "~78% single run"),
            ("Tau-bench Single Run", 48, "#3a2e26", "< 50% baseline"),
            ("Tau-bench 8 Trials in a Row", 24, "#9b4019", "< 25% pass^8"),
        ]
        for i, (lbl, pct, col, note) in enumerate(rows):
            y = 52 + i * 28
            bw = pct * 3.4
            parts.append(f'<text x="200" y="{y+13}" text-anchor="end" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">{lbl}</text>')
            parts.append(f'<rect x="210" y="{y}" width="{bw:.1f}" height="17" rx="3" fill="{col}"/>')
            parts.append(f'<text x="{218+bw:.1f}" y="{y+13}" fill="{"#9b4019" if col=="#9b4019" else "#3a2e26"}" font-family="JetBrains Mono,monospace" font-size="10">{note}</text>')
        parts.extend([
            '<rect x="24" y="198" width="632" height="34" rx="5" fill="#f4ede1" stroke="#dccfba"/>',
            '<text x="340" y="219" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">Three live breaks: noisy log rot  ·  infinite retry loops  ·  partial database writes</text>',
        ])
        return svg_wrap("Benchmark Reality Gap Chart", "".join(parts))

    if idx == 6:
        # Slide 07: 4-Layer Startup Stack
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Four Specialized Startup Layers Behind Safe Bounded Agents</text>',
        ]
        layers = [
            ("Layer 4 · Runtime Security Shields", "Lakera & tool-guard teams", "Block prompt hijacking & data leaks", "#9b4019", "#fbf8f2", "#e3b98f"),
            ("Layer 3 · Coding Harnesses", "Cognition · Factory", "File tools, test loops & review gates", "#3a2e26", "#fbf8f2", "#e3b98f"),
            ("Layer 2 · Durable Step Graphs", "Temporal · LangGraph", "Checked state, retries & timeouts", "#e3b98f", "#211a16", "#3a2e26"),
            ("Layer 1 · Disposable Sandboxes", "E2B · Modal", "Millisecond micro-boxes & isolation", "#ece4d5", "#211a16", "#54493f"),
        ]
        for i, (title, vendors, role, fill, tc, sc) in enumerate(layers):
            y = 44 + i * 44
            parts.append(iso_block(34, y, 598, 34, 12, "#fbf8f2", fill, "#dccfba", "#3a2e26", 1.3))
            parts.append(f'<text x="48" y="{y+21}" fill="{tc}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">{title}</text>')
            parts.append(f'<text x="286" y="{y+21}" fill="{sc}" font-family="JetBrains Mono,monospace" font-size="10">{vendors}</text>')
            parts.append(f'<text x="618" y="{y+21}" text-anchor="end" fill="{tc}" font-family="Inter Tight,sans-serif" font-size="10.5">{role}</text>')
        parts.append('<text x="20" y="236" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Durable infrastructure vendors sell isolation, step state, and pre-run safety — not raw chat</text>')
        return svg_wrap("Four-Layer Startup Stack", "".join(parts))

    if idx == 7:
        # Slide 08: 2x2 Capital Crowding vs Open Market Gaps
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Capital Map: Crowded Agent Shells vs. Open Finality Gates</text>',
            '<rect x="24" y="40" width="308" height="88" fill="url(#hatchWarm)" stroke="#dccfba"/>',
            '<rect x="344" y="40" width="312" height="88" fill="#f7ebe3" stroke="#9b4019" stroke-width="2"/>',
            '<rect x="24" y="136" width="308" height="82" fill="#ece4d5" stroke="#dccfba"/>',
            '<rect x="344" y="136" width="312" height="82" fill="#f4ede1" stroke="#dccfba" stroke-dasharray="5 3"/>',
            '<text x="38" y="60" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">Crowded · Margin Squeeze</text>',
            '<text x="38" y="82" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">• Generic 50-connector agent builders</text>',
            '<text x="38" y="102" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">• Unchecked multi-agent chat shells</text>',
            '<text x="358" y="60" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10">Open Market · High Buyer Urgency</text>',
            '<text x="358" y="82" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">• Pre-run finality &amp; payout approval locks</text>',
            '<text x="358" y="102" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">• Signed cross-tool audit &amp; rollback ledgers</text>',
            '<text x="38" y="156" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">Absorbed by Model Labs</text>',
            '<text x="38" y="178" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11">• Basic prompt routing &amp; retry glue</text>',
            '<text x="38" y="198" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11">• Static single-run demo scoreboards</text>',
            '<text x="358" y="156" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10">Specialist Verticals</text>',
            '<text x="358" y="178" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">• Regulated finance &amp; health tool gates</text>',
            '<text x="358" y="198" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">• Hardware-isolated enterprise sandboxes</text>',
            '<text x="340" y="236" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="9.5">Weak Defense / Crowded  &#8594;  Strong Runtime Gate / Uncrowded</text>',
        ]
        return svg_wrap("Capital Crowding vs Open Finality Gates", "".join(parts))

    if idx == 8:
        # Slide 09: Patent seams blueprint
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Defensible Runtime Seams vs. Crowded Prompt Prior Art</text>',
            '<rect x="24" y="44" width="212" height="164" rx="6" fill="url(#hatchWarm)" stroke="#8f7d69" stroke-width="1.5"/>',
            '<text x="38" y="66" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">Dense Prior Art</text>',
            '<text x="38" y="92" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">• Generic tool calling</text>',
            '<text x="38" y="114" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">• Clever prompt templates</text>',
            '<text x="38" y="136" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">• Open chat orchestration</text>',
            '<text x="38" y="186" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Zero lasting defense</text>',
            '<rect x="254" y="44" width="402" height="164" rx="6" fill="#f4ede1" stroke="#9b4019" stroke-width="1.6"/>',
            '<text x="270" y="66" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10">Concrete Enforcement Seams (Waiting on Patent Counsel)</text>',
            iso_block(270, 84, 112, 86, 8, "#fbf8f2", "#ece4d5", "#dccfba"),
            '<text x="326" y="114" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Fingerprint</text>',
            '<text x="326" y="130" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Write Gate</text>',
            '<text x="326" y="152" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Blocks stale edit</text>',
            iso_block(398, 84, 112, 86, 8, "#f7ebe3", "#9b4019", "#3a2e26", "#9b4019"),
            '<text x="454" y="114" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Single-Use</text>',
            '<text x="454" y="130" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Action Token</text>',
            '<text x="454" y="152" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Exact dollar cap</text>',
            iso_block(526, 84, 112, 86, 8, "#fbf8f2", "#e3b98f", "#dccfba"),
            '<text x="582" y="114" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Finality Lock</text>',
            '<text x="582" y="130" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">&amp; Undo Handle</text>',
            '<text x="582" y="152" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9">Pre-run sign-off</text>',
            '<text x="270" y="196" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Status: Waiting on Patent Counsel · Zero live legal claims allowed</text>',
            '<text x="20" y="234" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Grounded in verifiable runtime state checks, never vague model behavior</text>',
        ]
        return svg_wrap("Patent Boundaries and Runtime Seams", "".join(parts))

    if idx == 9:
        # Slide 10: What we built pipeline
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">What We Built and Verified Locally (Zero Synthetic Scores)</text>',
        ]
        mods = [
            ("1. Harness Course", "10 plain chapters", "Scoped tools & logs", "#ece4d5", "#211a16", "#54493f"),
            ("2. Failure Lab", "Toggle guards off", "Watch drift live", "#e3b98f", "#211a16", "#3a2e26"),
            ("3. Meaning Gate", "Human review lock", "Claims held false", "#3a2e26", "#fbf8f2", "#e3b98f"),
            ("4. Build Sentinels", "Plain-word + layout", "Zero overlap check", "#9b4019", "#fbf8f2", "#e3b98f"),
        ]
        for i, (t, s1, s2, col, tc, sc) in enumerate(mods):
            bx = 24 + i * 160
            parts.append(iso_block(bx, 74, 134, 108, 10, "#fbf8f2", col, "#dccfba", "#3a2e26"))
            parts.append(f'<text x="{bx+67}" y="106" text-anchor="middle" fill="{tc}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">{t}</text>')
            parts.append(f'<text x="{bx+67}" y="132" text-anchor="middle" fill="{sc}" font-family="JetBrains Mono,monospace" font-size="9.5">{s1}</text>')
            parts.append(f'<text x="{bx+67}" y="152" text-anchor="middle" fill="{sc}" font-family="JetBrains Mono,monospace" font-size="9.5">{s2}</text>')
            if i < 3:
                parts.append(f'<line x1="{bx+140}" y1="128" x2="{bx+156}" y2="128" stroke="#3a2e26" stroke-width="1.6" marker-end="url(#arrDark)"/>')
        parts.extend([
            '<rect x="24" y="198" width="632" height="32" rx="5" fill="#f4ede1" stroke="#dccfba"/>',
            '<text x="340" y="218" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="10">Verified locally: 0 jargon hits · 0 acronym hits · 0 layout overlaps · claims_allowed: false</text>',
        ])
        return svg_wrap("What We Built and Verified Locally", "".join(parts))

    if idx == 10:
        # Slide 11: 3-5 year cross-company certified action ledger
        parts = [
            '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">2027 to 2031: Certified Action Ledgers Across Company Borders</text>',
            iso_block(26, 56, 128, 52, 9, "#fbf8f2", "#ece4d5", "#dccfba"),
            '<text x="90" y="82" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Buyer Firm</text>',
            '<text x="90" y="98" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Sets dollar cap</text>',
            iso_block(26, 146, 128, 52, 9, "#fbf8f2", "#ece4d5", "#dccfba"),
            '<text x="90" y="172" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Supplier Firm</text>',
            '<text x="90" y="188" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Verifies stock</text>',
            iso_block(514, 56, 128, 52, 9, "#fbf8f2", "#ece4d5", "#dccfba"),
            '<text x="578" y="82" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Shipper</text>',
            '<text x="578" y="98" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Books transit</text>',
            iso_block(514, 146, 128, 52, 9, "#fbf8f2", "#ece4d5", "#dccfba"),
            '<text x="578" y="172" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Bank / Insurer</text>',
            '<text x="578" y="188" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Audits receipt</text>',
            iso_block(224, 82, 220, 92, 12, "#f7ebe3", "#9b4019", "#3a2e26", "#9b4019", 1.8),
            '<text x="334" y="109" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">Certified Action Ledger</text>',
            '<text x="334" y="129" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Scoped expiring tickets</text>',
            '<text x="334" y="146" text-anchor="middle" fill="#fbf8f2" font-family="JetBrains Mono,monospace" font-size="9.5">Zero shared master keys</text>',
            '<text x="334" y="163" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Signed policy + fingerprint</text>',
            '<line x1="164" y1="84" x2="218" y2="112" stroke="#3a2e26" stroke-width="1.5" marker-end="url(#arrDark)"/>',
            '<line x1="164" y1="172" x2="218" y2="144" stroke="#3a2e26" stroke-width="1.5" marker-end="url(#arrDark)"/>',
            '<line x1="458" y1="112" x2="508" y2="84" stroke="#3a2e26" stroke-width="1.5" marker-end="url(#arrDark)"/>',
            '<line x1="458" y1="144" x2="508" y2="172" stroke="#3a2e26" stroke-width="1.5" marker-end="url(#arrDark)"/>',
            '<text x="20" y="234" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">[3-5 Year Outlook] Shared permission standards enable safe cross-company automation</text>',
        ]
        return svg_wrap("Certified Action Ledger Cross-Company Bridge", "".join(parts))

    # Slide 12: 30-Minute Bad-Reply Disproof Test
    parts = [
        '<text x="20" y="24" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">The 30-Minute Bad-Reply Vendor Disproof Test</text>',
        iso_block(24, 62, 166, 98, 10, "#f7ebe3", "#9b4019", "#3a2e26", "#9b4019"),
        '<text x="107" y="89" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Test 1 · Min 0–10</text>',
        '<text x="107" y="110" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Inject poisoned reply</text>',
        '<text x="107" y="128" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Does pre-run gate</text>',
        '<text x="107" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">block it cold?</text>',
        '<line x1="204" y1="112" x2="232" y2="112" stroke="#3a2e26" stroke-width="1.6" marker-end="url(#arrDark)"/>',
        iso_block(240, 62, 166, 98, 10, "#fbf8f2", "#3a2e26", "#8f7d69"),
        '<text x="323" y="89" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Test 2 · Min 10–20</text>',
        '<text x="323" y="110" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Edit file mid-run</text>',
        '<text x="323" y="128" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">Does fingerprint</text>',
        '<text x="323" y="144" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">stop stale write?</text>',
        '<line x1="420" y1="112" x2="448" y2="112" stroke="#3a2e26" stroke-width="1.6" marker-end="url(#arrDark)"/>',
        iso_block(456, 62, 186, 98, 10, "#fbf8f2", "#e3b98f", "#dccfba"),
        '<text x="549" y="89" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Test 3 · Min 20–30</text>',
        '<text x="549" y="110" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Trigger full undo</text>',
        '<text x="549" y="128" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Does state restore</text>',
        '<text x="549" y="144" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">cleanly in &lt; 10s?</text>',
        '<rect x="24" y="182" width="308" height="44" rx="5" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.5"/>',
        '<text x="178" y="201" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="10">All 3 Pass: Enterprise Ready</text>',
        '<text x="178" y="217" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Safe to pilot on real company workflows</text>',
        '<rect x="348" y="182" width="304" height="44" rx="5" fill="#f7ebe3" stroke="#9b4019" stroke-width="1.5"/>',
        '<text x="500" y="201" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10">Any 1 Fails: Fragile Demo</text>',
        '<text x="500" y="217" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Keep away from live accounts and funds</text>',
    ]
    return svg_wrap("30-Minute Bad-Reply Vendor Disproof Test", "".join(parts))


FONT_CSS = """
    @font-face { font-family:'Fraunces'; src:url('../s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'Fraunces'; src:url('../s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('../s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('../s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('../s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('../s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
"""


def build_deck(doc: dict) -> str:
    sections = doc["sections"]
    total = len(sections)
    slide_blocks = []

    for i, sec in enumerate(sections):
        tag = SECTION_TAGS[i] if i < len(SECTION_TAGS) else "Research Dossier"
        active_cls = " active" if i == 0 else ""
        diagram = slide_svg(i)
        cards = []
        for k, v in sec["bullets"][:4]:
            cards.append(
                f'<div class="fp-card"><div class="fhead"><strong>{html.escape(k)}</strong></div>'
                f'<p>{fmt_inline(v)}</p></div>'
            )
        cards_html = '<div class="fp-grid">' + "".join(cards) + "</div>"
        slide_blocks.append(f"""    <section class="slide{active_cls}" data-idx="{i}">
      <div class="s-meta"><span class="s2s-eyebrow">Slide {sec['num']} of {total:02d} · Trend 1B</span><span class="s-tag">{html.escape(tag)}</span></div>
      <hr class="double-rule">
      <h1>{fmt_inline(sec['title'])}</h1>
      <p class="subhead">{fmt_inline(sec['subhead'])}</p>
      <div class="why-q"><strong>Why-Question:</strong> {fmt_inline(sec['why'])}</div>
      <div class="s-body">
        <div class="s-viz">{diagram}</div>
        {cards_html}
      </div>
      <div class="exec-strip"><strong>Takeaway:</strong> {fmt_inline(sec['takeaway'])}</div>
      <aside class="notes"><strong>Speaker Note:</strong> {fmt_inline(sec['speaker_note'])} | <strong>Verified Proof:</strong> {fmt_inline(sec['verified_proof'])}</aside>
    </section>""")

    slides_joined = "\n".join(slide_blocks)
    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Trend 1B · Bounded Agent Workflows Keynote Deck</title>
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="stylesheet" href="../s2s/kit/s2s-tokens.css">
  <style>{FONT_CSS}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; min-height:48px; padding:6px 16px; display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; letter-spacing:0.01em; color:#f4ede1; }}
    .ctrls {{ display:flex; align-items:center; gap:6px; flex-wrap:wrap; }}
    .ctrls a, .ctrls button, .ctrls select {{ font-family:var(--s2s-mono); color:#f4ede1; background:transparent; border:1px solid #6b5b4f; border-radius:var(--s2s-radius); padding:4px 8px; font-size:0.74rem; text-decoration:none; cursor:pointer; }}
    .ctrls a:hover, .ctrls button:hover {{ border-color:var(--s2s-peach); color:var(--s2s-peach); }}
    .ctrls button.on {{ background:var(--s2s-rust); border-color:var(--s2s-rust); color:#fbf8f2; }}
    .ctrls select {{ background:var(--s2s-espresso); max-width:190px; }}
    .prog-track {{ height:3px; background:#473d35; width:100%; }}
    .prog-fill {{ height:3px; background:var(--s2s-rust); width:8.3%; transition:width 0.2s var(--s2s-ease); }}
    .stage {{ max-width:1090px; margin:16px auto; padding:0 16px 40px; }}
    .slide {{ display:none; background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-top:4px solid var(--s2s-rust); border-radius:var(--s2s-radius); padding:20px 26px; min-height:600px; box-shadow:0 10px 26px -12px var(--s2s-plate-shadow); }}
    .slide.active {{ display:flex; flex-direction:column; justify-content:space-between; }}
    .stage.grid-mode {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:16px; max-width:1320px; }}
    .stage.grid-mode .slide {{ display:block; min-height:auto; cursor:pointer; }}
    .s-meta {{ display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; color:var(--s2s-muted); }}
    .s-tag {{ font-family:var(--s2s-mono); font-size:0.72rem; background:var(--s2s-sand); color:var(--s2s-ink); padding:2px 9px; border-radius:999px; }}
    .double-rule {{ border:none; border-top:1px solid var(--s2s-line); border-bottom:1px solid var(--s2s-line); height:3px; margin:7px 0 10px; }}
    h1 {{ margin:0 0 5px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.28rem,2.3vw,1.82rem); color:var(--s2s-ink); line-height:1.18; }}
    .subhead {{ margin:0 0 9px; font-family:var(--s2s-serif); font-style:italic; font-size:0.96rem; color:var(--s2s-muted); line-height:1.38; }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:7px 11px; border-radius:4px; font-size:0.86rem; margin-bottom:10px; color:var(--s2s-ink); }}
    .s-body {{ font-size:0.9rem; line-height:1.46; flex:1; display:flex; flex-direction:column; gap:10px; }}
    .s-viz {{ width:100%; }}
    .fp-grid {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:9px; }}
    .fp-card {{ background:var(--s2s-page); border:1.2px solid var(--s2s-line); border-radius:var(--s2s-radius); padding:9px 11px; }}
    .fhead strong {{ display:block; color:var(--s2s-rust); font-family:var(--s2s-mono); font-size:0.72rem; text-transform:uppercase; margin-bottom:3px; }}
    .fp-card p {{ margin:0; font-size:0.84rem; color:var(--s2s-ink); }}
    .exec-strip {{ margin-top:10px; padding:8px 12px; background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); border-radius:4px; font-size:0.85rem; color:var(--s2s-ink); }}
    code {{ font-family:var(--s2s-mono); background:var(--s2s-sand); padding:1px 5px; border-radius:4px; font-size:0.78rem; }}
    .notes {{ display:none; margin-top:10px; padding:9px 12px; background:var(--s2s-page); border:1px dashed var(--s2s-line); border-radius:var(--s2s-radius); font-size:0.8rem; color:var(--s2s-muted); }}
    body.show-notes .notes {{ display:block; }}
    .foot-meta {{ max-width:1090px; margin:0 auto 24px; padding:0 16px; font-family:var(--s2s-mono); font-size:0.74rem; color:var(--s2s-muted); display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; }}
    @media (max-width:680px) {{ .slide {{ padding:14px; min-height:auto; }} .fp-grid {{ grid-template-columns:1fr; }} }}
    @media print {{ .topbar, .prog-track, .foot-meta {{ display:none; }} .slide {{ display:block !important; page-break-after:always; min-height:auto; box-shadow:none; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">Sense-to-Silicon · Trend 1B Keynote</div>
    <div class="ctrls">
      <a href="../index.html">Atlas</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Deck</a>
      <a href="trend-1b-brief.html">Brief</a>
      <select id="jumpSel" aria-label="Jump to slide"></select>
      <button id="prevBtn" type="button" aria-label="Previous slide">&larr;</button>
      <button id="nextBtn" type="button" aria-label="Next slide">&rarr;</button>
      <button id="notesBtn" type="button">Notes</button>
      <button id="gridBtn" type="button">Grid</button>
      <button onclick="window.print()" type="button">Print</button>
    </div>
  </header>
  <div class="prog-track"><div class="prog-fill" id="progFill"></div></div>
  <main class="stage" id="stage">
{slides_joined}
  </main>
  <footer class="foot-meta">
    <span>Review Gate: draft awaiting meaning review · Claims held false</span>
    <span>Arrow keys to navigate · Press N for speaker notes</span>
  </footer>
  <script>
    (function () {{
      var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
      var sel = document.getElementById('jumpSel');
      var prog = document.getElementById('progFill');
      var stage = document.getElementById('stage');
      var notesBtn = document.getElementById('notesBtn');
      var gridBtn = document.getElementById('gridBtn');
      var cur = 0;

      slides.forEach(function (s, idx) {{
        var opt = document.createElement('option');
        opt.value = idx;
        var h1 = s.querySelector('h1');
        var label = h1 ? h1.textContent.slice(0, 42) : ('Slide ' + (idx + 1));
        opt.textContent = (idx < 9 ? '0' : '') + (idx + 1) + ' · ' + label;
        sel.appendChild(opt);
        s.addEventListener('click', function () {{
          if (stage.classList.contains('grid-mode')) {{
            stage.classList.remove('grid-mode');
            gridBtn.classList.remove('on');
            show(idx);
          }}
        }});
      }});

      function show(idx) {{
        cur = (idx + slides.length) % slides.length;
        slides.forEach(function (s, i) {{ s.classList.toggle('active', i === cur); }});
        sel.value = String(cur);
        prog.style.width = (((cur + 1) / slides.length) * 100).toFixed(1) + '%';
        window.scrollTo({{ top: 0, behavior: 'smooth' }});
      }}

      document.getElementById('prevBtn').addEventListener('click', function () {{ show(cur - 1); }});
      document.getElementById('nextBtn').addEventListener('click', function () {{ show(cur + 1); }});
      sel.addEventListener('change', function () {{ show(parseInt(sel.value, 10) || 0); }});
      notesBtn.addEventListener('click', function () {{
        document.body.classList.toggle('show-notes');
        notesBtn.classList.toggle('on');
      }});
      gridBtn.addEventListener('click', function () {{
        stage.classList.toggle('grid-mode');
        gridBtn.classList.toggle('on');
      }});

      document.addEventListener('keydown', function (e) {{
        if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT' || e.target.tagName === 'TEXTAREA')) return;
        if (e.key === 'ArrowRight' || e.key === 'PageDown') {{ e.preventDefault(); show(cur + 1); }}
        else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); show(cur - 1); }}
        else if (e.key === 'Home') {{ e.preventDefault(); show(0); }}
        else if (e.key === 'End') {{ e.preventDefault(); show(slides.length - 1); }}
        else if (e.key === 'n' || e.key === 'N') {{
          document.body.classList.toggle('show-notes');
          notesBtn.classList.toggle('on');
        }}
      }});
      show(0);
    }})();
  </script>
  <script defer src="../s2s/kit/s2s-jump.js"></script>
</body>
</html>
"""


def build_brief(doc: dict) -> str:
    sections = doc["sections"]
    sec_html = []
    for i, sec in enumerate(sections):
        tag = SECTION_TAGS[i] if i < len(SECTION_TAGS) else "Research Dossier"
        expl_paras = "".join(f"<p>{fmt_inline(p)}</p>" for p in sec["explanation"])
        cards = "".join(
            f'<div class="fp-card"><strong>{html.escape(k)}</strong><p>{fmt_inline(v)}</p></div>'
            for k, v in sec["bullets"]
        )
        sec_html.append(f"""    <section class="sec" id="sec-{sec['num']}">
      <div class="meta-row"><span class="s2s-eyebrow">{sec['num']} · {html.escape(tag)}</span><span class="tag">Trend 1B</span></div>
      <h2>{fmt_inline(sec['title'])}</h2>
      <p class="subhead">{fmt_inline(sec['subhead'])}</p>
      <div class="why-q"><strong>Why-Question:</strong> {fmt_inline(sec['why'])}</div>
      <div class="expl">{expl_paras}</div>
      <div class="viz-box">{slide_svg(i)}</div>
      <div class="fp-grid">{cards}</div>
      <div class="exec-strip"><strong>Verified Proof:</strong> {fmt_inline(sec['verified_proof'])}</div>
      <div class="take-strip"><strong>Takeaway:</strong> {fmt_inline(sec['takeaway'])}</div>
    </section>""")

    toc_links = "".join(
        f'<a href="#sec-{s["num"]}">{s["num"]} · {html.escape(SECTION_TAGS[i])}</a>'
        for i, s in enumerate(sections)
    )
    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Trend 1B · Bounded Agent Workflows Executive Brief</title>
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="stylesheet" href="../s2s/kit/s2s-tokens.css">
  <style>{FONT_CSS}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); line-height:1.58; overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; min-height:48px; padding:6px 18px; display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; }}
    .topbar nav {{ display:flex; gap:12px; flex-wrap:wrap; font-family:var(--s2s-mono); font-size:0.76rem; align-items:center; }}
    .topbar nav a {{ color:var(--s2s-peach); text-decoration:none; }}
    .topbar nav a.active {{ color:#fbf8f2; text-decoration:underline; }}
    .topbar button {{ font-family:var(--s2s-mono); color:#f4ede1; background:transparent; border:1px solid #6b5b4f; border-radius:var(--s2s-radius); padding:4px 9px; font-size:0.74rem; cursor:pointer; }}
    .wrap {{ max-width:980px; margin:0 auto; padding:24px 18px 60px; }}
    .hero, .sec {{ background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-radius:var(--s2s-radius); padding:22px 26px; margin-bottom:20px; }}
    .hero {{ border-top:5px solid var(--s2s-rust); }}
    h1 {{ margin:0 0 8px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.5rem,2.8vw,2.15rem); color:var(--s2s-ink); line-height:1.18; }}
    h2 {{ margin:6px 0 6px; font-family:var(--s2s-serif); font-weight:400; font-size:1.3rem; color:var(--s2s-ink); line-height:1.22; }}
    .subhead {{ margin:0 0 12px; font-family:var(--s2s-serif); font-style:italic; font-size:0.97rem; color:var(--s2s-muted); }}
    .toc {{ display:flex; flex-wrap:wrap; gap:6px; margin-top:12px; }}
    .toc a {{ font-family:var(--s2s-mono); font-size:0.72rem; color:var(--s2s-ink); background:var(--s2s-sand); border:1px solid var(--s2s-line); border-radius:999px; padding:3px 9px; text-decoration:none; }}
    .toc a:hover {{ border-color:var(--s2s-rust); color:var(--s2s-rust); }}
    .meta-row {{ display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; color:var(--s2s-muted); }}
    .tag {{ font-family:var(--s2s-mono); font-size:0.72rem; padding:2px 8px; border-radius:999px; background:var(--s2s-sand); color:var(--s2s-ink); }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:8px 12px; border-radius:4px; font-size:0.9rem; margin-bottom:12px; }}
    .expl p {{ margin:0 0 10px; font-size:0.95rem; color:var(--s2s-ink); }}
    .viz-box {{ margin:12px 0; }}
    .fp-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:10px; margin-top:10px; }}
    .fp-card {{ background:var(--s2s-page); border:1px solid var(--s2s-line); border-radius:var(--s2s-radius); padding:10px 12px; font-size:0.86rem; }}
    .fp-card strong {{ display:block; color:var(--s2s-rust); font-family:var(--s2s-mono); font-size:0.72rem; text-transform:uppercase; margin-bottom:4px; }}
    .fp-card p {{ margin:0; }}
    .exec-strip {{ margin-top:10px; padding:8px 12px; background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); border-radius:4px; font-size:0.84rem; }}
    .take-strip {{ margin-top:8px; padding:8px 12px; background:var(--s2s-page); border-left:3px solid var(--s2s-rust); border-radius:4px; font-size:0.86rem; }}
    code {{ font-family:var(--s2s-mono); background:var(--s2s-sand); padding:1px 5px; border-radius:4px; font-size:0.78rem; }}
    .site-footer {{ background:var(--s2s-espresso); color:var(--s2s-peach); padding:16px 24px; font-size:0.8rem; display:flex; flex-wrap:wrap; justify-content:space-between; gap:10px; }}
    @media (max-width:640px) {{ .hero, .sec {{ padding:16px; }} }}
    @media print {{ .topbar, .toc {{ display:none; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">Sense-to-Silicon · Trend 1B Executive Brief</div>
    <nav>
      <a href="../index.html">Atlas</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-1b-deck.html">12-Slide Deck</a>
      <a href="trend-1b-brief.html" class="active">Brief</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <main class="wrap">
    <section class="hero">
      <p class="s2s-eyebrow" style="color:var(--s2s-rust);margin:0 0 6px;">Trend 1B Research Dossier · Draft Awaiting Meaning Review · Claims Held False</p>
      <h1>{fmt_inline(doc['title'])}</h1>
      <p class="subhead">Why three-step chat demos break on twenty-step company jobs, and how bounded step graphs, pre-run safety gates, and exact file fingerprints make agents trustworthy.</p>
      <div class="toc">{toc_links}</div>
    </section>
{"".join(sec_html)}
  </main>
  <footer class="site-footer">
    <span>Trend 1B · Bounded Agent Workflows and Pre-Run Safety Gates</span>
    <span>Review Gate: draft awaiting meaning review · Claims held false</span>
  </footer>
  <script defer src="../s2s/kit/s2s-jump.js"></script>
</body>
</html>
"""


def main() -> None:
    md_text = MD_PATH.read_text(encoding="utf-8")
    doc = parse_markdown(md_text)
    assert len(doc["sections"]) == 12, f"Expected 12 sections, found {len(doc['sections'])}"
    DECK_OUT.parent.mkdir(parents=True, exist_ok=True)
    DECK_OUT.write_text(build_deck(doc), encoding="utf-8")
    BRIEF_OUT.write_text(build_brief(doc), encoding="utf-8")
    print(f"Wrote {DECK_OUT} ({DECK_OUT.stat().st_size} bytes)")
    print(f"Wrote {BRIEF_OUT} ({BRIEF_OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
