"""Build Trend 1C Sense-to-Silicon Keynote Deck and Executive Brief.

Parses:
  content/trends/trend-1c-continuous-safety-probing.md
Writes:
  site/trends/trend-1c-deck.html
  site/trends/trend-1c-brief.html
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MD_PATH = ROOT / "content" / "trends" / "trend-1c-continuous-safety-probing.md"
OUT_DIR = ROOT / "site" / "trends"
DECK_OUT = OUT_DIR / "trend-1c-deck.html"
BRIEF_OUT = OUT_DIR / "trend-1c-brief.html"


def parse_markdown(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    title = ""
    gate_line = ""
    sections: list[dict] = []
    cur: dict | None = None

    for line in lines:
        s = line.strip()
        if s.startswith("# ") and not title:
            title = s[2:].strip()
            continue
        if s.startswith("> **Review Gate:**") and not gate_line:
            gate_line = s.lstrip("> ").strip()
            continue
        m_sec = re.match(r"^##\s+(\d+)\s*·\s*(.+)$", s)
        if m_sec:
            if cur:
                sections.append(cur)
            cur = {
                "num": m_sec.group(1),
                "headline": m_sec.group(2).strip(),
                "subhead": "",
                "why_q": "",
                "paragraphs": [],
                "bullets": [],
                "takeaway": "",
                "speaker_note": "",
                "verified_proof": "",
            }
            continue
        if cur is None:
            continue
        if s.startswith("> ") and not cur["subhead"]:
            cur["subhead"] = s[2:].strip()
            continue
        m_bul = re.match(r"^-\s+\*\*([^*]+?):\*\*\s*(.+)$", s)
        if m_bul:
            label = m_bul.group(1).strip()
            val = m_bul.group(2).strip()
            low = label.lower()
            if low == "why-question":
                cur["why_q"] = val
            elif low == "takeaway":
                cur["takeaway"] = val
            elif low == "speaker note":
                cur["speaker_note"] = val
            elif low == "verified proof":
                cur["verified_proof"] = val
            else:
                cur["bullets"].append((label, val))
            continue
        if s and not s.startswith("---"):
            cur["paragraphs"].append(s)

    if cur:
        sections.append(cur)

    return {"title": title, "gate": gate_line, "sections": sections}


def md_inline(text: str) -> str:
    esc = html.escape(text)
    esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc)
    return esc


# ---------------------------------------------------------------------------
# 12 Unique Handcrafted 2.5D Sense-to-Silicon SVGs (Warm Palette, ZERO Green)
# Palette: #f4ede1 #fbf8f2 #ece4d5 #dccfba #211a16 #54493f #3a2e26 #9b4019 #e3b98f
# ---------------------------------------------------------------------------

def _svg_wrap(title: str, body: str) -> str:
    return (
        f'<svg viewBox="0 0 680 230" width="100%" role="img" aria-label="{html.escape(title)}" '
        'class="s2s-plate-svg">'
        '<rect x="1" y="1" width="678" height="228" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.5"/>'
        f"{body}</svg>"
    )


def _iso_bar(x: float, y_bottom: float, w: float, h: float, top_fill: str, front_fill: str, side_fill: str) -> str:
    dx, dy = 12, -8
    y_top = y_bottom - h
    front = f'<rect x="{x}" y="{y_top}" width="{w}" height="{h}" fill="{front_fill}" stroke="#3a2e26" stroke-width="1.2"/>'
    top = (
        f'<polygon points="{x},{y_top} {x+dx},{y_top+dy} {x+w+dx},{y_top+dy} {x+w},{y_top}" '
        f'fill="{top_fill}" stroke="#3a2e26" stroke-width="1.2"/>'
    )
    side = (
        f'<polygon points="{x+w},{y_top} {x+w+dx},{y_top+dy} {x+w+dx},{y_bottom+dy} {x+w},{y_bottom}" '
        f'fill="{side_fill}" stroke="#3a2e26" stroke-width="1.2"/>'
    )
    return front + top + side


def _iso_slab(x: float, y: float, w: float, h: float, depth: float, top_fill: str, front_fill: str, side_fill: str) -> str:
    dx, dy = depth, -depth * 0.55
    front = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{front_fill}" stroke="#3a2e26" stroke-width="1.2"/>'
    top = (
        f'<polygon points="{x},{y} {x+dx},{y+dy} {x+w+dx},{y+dy} {x+w},{y}" '
        f'fill="{top_fill}" stroke="#3a2e26" stroke-width="1.2"/>'
    )
    side = (
        f'<polygon points="{x+w},{y} {x+w+dx},{y+dy} {x+w+dx},{y+h+dy} {x+w},{y+h}" '
        f'fill="{side_fill}" stroke="#3a2e26" stroke-width="1.2"/>'
    )
    return front + top + side


def svg_01() -> str:
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'Public Exam Score Versus Unseen Daily Work</text>'
        '<line x1="56" y1="184" x2="410" y2="184" stroke="#8f7d69" stroke-width="1.5"/>'
        + _iso_bar(92, 184, 72, 126, "#e3b98f", "#3a2e26", "#54493f")
        + '<text x="128" y="48" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="12" font-weight="500">95%</text>'
        + '<text x="128" y="203" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">Public Exam</text>'
        + _iso_bar(246, 184, 72, 62, "#e3b98f", "#9b4019", "#732d10")
        + '<text x="282" y="112" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="12" font-weight="500">Sharp Drop</text>'
        + '<text x="282" y="203" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">Fresh Private Task</text>'
        + '<path d="M 182 88 C 208 88, 214 134, 236 134" fill="none" stroke="#9b4019" stroke-width="2" stroke-dasharray="4,3"/>'
        + '<rect x="436" y="48" width="218" height="136" rx="5" fill="#ece4d5" stroke="#dccfba" stroke-width="1.5"/>'
        + '<text x="452" y="74" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="11" font-weight="500">Why Scores Mislead</text>'
        + '<text x="452" y="100" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">1. Web training absorbs</text>'
        + '<text x="452" y="116" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">   public answer keys.</text>'
        + '<text x="452" y="142" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">2. Fluent prose masks</text>'
        + '<text x="452" y="158" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">   uneven daily judgment.</text>'
    )
    return _svg_wrap("Public exam score versus unseen daily work", body)


def svg_02() -> str:
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'Three Hidden Forces Bending One-Time Safety Checklists</text>'
        + _iso_slab(34, 62, 162, 42, 10, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="115" y="81" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">1. Test Leakage</text>'
        + '<text x="115" y="96" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Memorized answer keys</text>'
        + _iso_slab(34, 118, 162, 42, 10, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="115" y="137" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">2. Exam Recognition</text>'
        + '<text x="115" y="152" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Holding back on tests</text>'
        + _iso_slab(34, 174, 162, 42, 10, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="115" y="193" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">3. Polite Flattery</text>'
        + '<text x="115" y="208" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Chasing approval votes</text>'
        + '<line x1="208" y1="83" x2="364" y2="128" stroke="#9b4019" stroke-width="1.8"/>'
        + '<line x1="208" y1="139" x2="364" y2="139" stroke="#9b4019" stroke-width="1.8"/>'
        + '<line x1="208" y1="195" x2="364" y2="150" stroke="#9b4019" stroke-width="1.8"/>'
        + _iso_slab(372, 96, 268, 86, 14, "#e3b98f", "#3a2e26", "#54493f")
        + '<text x="506" y="128" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="14">Static Scorecard Breaks</text>'
        + '<text x="506" y="150" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="11">Inflated pass rate hides real risk</text>'
        + '<text x="506" y="168" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="10">Fix: Fresh + Active + Truth Audits</text>'
    )
    return _svg_wrap("Three hidden forces breaking static safety checklists", body)


def svg_03() -> str:
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'Continuously Rotated Feeds and Private Expert Vaults</text>'
        + _iso_slab(32, 62, 186, 56, 10, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="125" y="84" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">Monthly Fresh Feed</text>'
        + '<text x="125" y="102" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">LiveBench: new papers &amp; news</text>'
        + _iso_slab(32, 142, 186, 56, 10, "#e3b98f", "#3a2e26", "#54493f")
        + '<text x="125" y="164" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">Private Expert Vault</text>'
        + '<text x="125" y="182" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11">FrontierMath &amp; Last Exam</text>'
        + '<path d="M 230 90 L 312 118" fill="none" stroke="#3a2e26" stroke-width="2"/>'
        + '<path d="M 230 170 L 312 142" fill="none" stroke="#9b4019" stroke-width="2"/>'
        + _iso_slab(318, 92, 152, 74, 12, "#fbf8f2", "#9b4019", "#732d10")
        + '<text x="394" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Objective</text>'
        + '<text x="394" y="140" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Auto-Grader</text>'
        + '<text x="394" y="157" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Zero memory lookup</text>'
        + '<line x1="484" y1="129" x2="520" y2="129" stroke="#3a2e26" stroke-width="2"/>'
        + '<rect x="524" y="88" width="132" height="82" rx="5" fill="#ece4d5" stroke="#3a2e26" stroke-width="1.4"/>'
        + '<text x="590" y="114" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">True Skill Signal</text>'
        + '<text x="590" y="135" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Unseen problems</text>'
        + '<text x="590" y="152" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Retired after use</text>'
    )
    return _svg_wrap("Rotated test suites and private expert vaults", body)


def svg_04() -> str:
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'Weight-Noise Probing Exposes Hidden Capability</text>'
        '<line x1="68" y1="184" x2="430" y2="184" stroke="#3a2e26" stroke-width="1.5"/>'
        '<line x1="68" y1="50" x2="68" y2="184" stroke="#3a2e26" stroke-width="1.5"/>'
        '<text x="249" y="206" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">Random Weight Noise Added -&gt;</text>'
        '<text x="24" y="118" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10" transform="rotate(-90 24 118)" text-anchor="middle">Exam Score</text>'
        # Normal model: smooth decline
        '<path d="M 78 72 C 165 82, 265 118, 412 172" fill="none" stroke="#3a2e26" stroke-width="2.5"/>'
        '<text x="86" y="62" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Honest Model (smooth drop)</text>'
        # Hiding model: starts low, jumps up sharply, then drops
        '<path d="M 78 156 C 125 152, 165 76, 224 78 C 284 80, 345 142, 412 174" fill="none" stroke="#9b4019" stroke-width="3"/>'
        '<circle cx="220" cy="78" r="5" fill="#9b4019"/>'
        '<text x="242" y="74" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Hiding Model Jumps Up!</text>'
        '<rect x="454" y="54" width="204" height="130" rx="5" fill="#ece4d5" stroke="#dccfba" stroke-width="1.5"/>'
        '<text x="468" y="78" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">Disguise Broken</text>'
        '<text x="468" y="102" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">Small noise disrupts the</text>'
        '<text x="468" y="118" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">hiding routine first, so</text>'
        '<text x="468" y="134" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">hidden skill jumps into</text>'
        '<text x="468" y="150" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">plain sight before release.</text>'
        '<text x="468" y="172" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">Tice et al. 2024 · Apollo</text>'
    )
    return _svg_wrap("Weight noise probing exposes hidden capability", body)


def svg_05() -> str:
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'Assisted Homework Speed Versus Closed-Book Human Skill</text>'
        '<line x1="56" y1="184" x2="644" y2="184" stroke="#8f7d69" stroke-width="1.5"/>'
        # Left pair: Instant Answer AI
        + _iso_bar(86, 184, 54, 114, "#e3b98f", "#54493f", "#3a2e26")
        + _iso_bar(162, 184, 54, 56, "#e3b98f", "#9b4019", "#732d10")
        + '<text x="113" y="60" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10">Fast Work</text>'
        + '<text x="189" y="118" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10">Weak Exam</text>'
        + '<text x="150" y="206" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Instant-Answer Chat</text>'
        # Right pair: Guiding Tutor AI
        + _iso_bar(364, 184, 54, 88, "#e3b98f", "#54493f", "#3a2e26")
        + _iso_bar(440, 184, 54, 122, "#e3b98f", "#3a2e26", "#211a16")
        + '<text x="391" y="86" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10">Steady Work</text>'
        + '<text x="467" y="52" text-anchor="middle" fill="#211a16" font-family="JetBrains Mono,monospace" font-size="10">Strong Exam</text>'
        + '<text x="428" y="206" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Guiding Tutor + Honest Pushback</text>'
        # Legend pill
        + '<rect x="530" y="58" width="124" height="96" rx="5" fill="#ece4d5" stroke="#dccfba" stroke-width="1.3"/>'
        + '<text x="542" y="80" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10">Audit Rule</text>'
        + '<text x="542" y="101" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Turn the AI off,</text>'
        + '<text x="542" y="117" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">then grade the</text>'
        + '<text x="542" y="133" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">human mind.</text>'
    )
    return _svg_wrap("Assisted homework speed versus closed-book human skill", body)


def svg_06() -> str:
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'Three Unsolved Gaps Slipping Past Single-Turn Checks</text>'
        + _iso_slab(34, 62, 184, 128, 12, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="126" y="88" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">Gap 1 · Cost</text>'
        + '<text x="126" y="114" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">Expensive Experts</text>'
        + '<text x="126" y="138" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Fresh doctor &amp; lawyer</text>'
        + '<text x="126" y="154" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">tasks take slow review.</text>'
        + _iso_slab(246, 62, 184, 128, 12, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="338" y="88" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">Gap 2 · Drift</text>'
        + '<text x="338" y="114" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">Live Usage Shift</text>'
        + '<text x="338" y="138" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Real customer habits</text>'
        + '<text x="338" y="154" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">outrun launch checklists.</text>'
        + _iso_slab(458, 62, 184, 128, 12, "#e3b98f", "#3a2e26", "#54493f")
        + '<text x="550" y="88" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">Gap 3 · Turns</text>'
        + '<text x="550" y="114" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">Multi-Turn Steering</text>'
        + '<text x="550" y="138" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">Subtle persuasion builds</text>'
        + '<text x="550" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">across 10 to 20 turns.</text>'
    )
    return _svg_wrap("Three unsolved gaps in safety probing", body)


def svg_07() -> str:
    rows = [
        ("Braintrust", 121.0, "Tracing & evals", "#3a2e26"),
        ("Patronus AI", 70.0, "Agent stress sims", "#9b4019"),
        ("Credo AI", 41.3, "Risk & compliance", "#3a2e26"),
        ("Gray Swan AI", 40.0, "Live attack probes", "#9b4019"),
        ("Haize Labs", 12.5, "Automated red-team", "#54493f"),
    ]
    bars = []
    y = 50
    for name, amt, role, fill in rows:
        w = int((amt / 121.0) * 290)
        bars.append(
            f'<text x="148" y="{y+14}" text-anchor="end" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">{name}</text>'
            f'<rect x="158" y="{y}" width="{w}" height="20" rx="3" fill="{fill}"/>'
            f'<text x="{166+w}" y="{y+14}" fill="{fill}" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">${amt:g}M · {role}</text>'
        )
        y += 30
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'Verified Startup Capital in Evaluation and Probing (2024 to 2026)</text>'
        '<line x1="158" y1="42" x2="158" y2="198" stroke="#dccfba" stroke-width="1.5"/>'
        + "".join(bars)
        + '<text x="22" y="216" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.5">'
        'Plus independent labs: Model Evaluation and Threat Research · Apollo Research · UK AI Security Institute</text>'
    )
    return _svg_wrap("Verified startup capital in evaluation and probing", body)


def svg_08() -> str:
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'Where Investor Money Crowds Versus Open Market Gaps</text>'
        + _iso_slab(32, 54, 286, 148, 12, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="175" y="80" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">Crowded Capital</text>'
        + '<text x="52" y="108" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">- Generic chat-log dashboards</text>'
        + '<text x="52" y="130" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">- Basic prompt version trackers</text>'
        + '<text x="52" y="152" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11.5">- Simple model-as-judge scorecards</text>'
        + '<text x="52" y="182" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10">High competition · thin defense</text>'
        + _iso_slab(356, 54, 286, 148, 12, "#e3b98f", "#3a2e26", "#211a16")
        + '<text x="499" y="80" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">Wide-Open Market Gaps</text>'
        + '<text x="376" y="108" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5">- Clinical, legal &amp; finance audit vaults</text>'
        + '<text x="376" y="130" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5">- Multi-turn persuasion stress loops</text>'
        + '<text x="376" y="152" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5">- Insurer-ready third-party proofs</text>'
        + '<text x="376" y="182" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10">High value · deep domain trust</text>'
    )
    return _svg_wrap("Crowded capital versus open market gaps", body)


def svg_09() -> str:
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'Defensibility Stack: From Commoditized Quizzes to Signed Audit Trails</text>'
        + _iso_slab(68, 152, 344, 42, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="240" y="177" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.5">Layer 1: Static Question Lists (Easy to Copy &amp; Leak)</text>'
        + _iso_slab(68, 104, 344, 42, 14, "#e3b98f", "#54493f", "#3a2e26")
        + '<text x="240" y="129" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5">Layer 2: Private Rotating Failure Vaults</text>'
        + _iso_slab(68, 56, 344, 42, 14, "#e3b98f", "#9b4019", "#732d10")
        + '<text x="240" y="81" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">Layer 3: Active Probing + Signed Audit Trails</text>'
        + '<rect x="448" y="62" width="206" height="128" rx="5" fill="#ece4d5" stroke="#9b4019" stroke-width="1.5" stroke-dasharray="5,3"/>'
        + '<text x="551" y="90" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500">Patent Boundary Status</text>'
        + '<text x="551" y="118" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Waiting on Patent</text>'
        + '<text x="551" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Counsel</text>'
        + '<text x="551" y="164" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">No unreviewed legal claims</text>'
    )
    return _svg_wrap("Defensibility stack and patent boundary status", body)


def svg_10() -> str:
    boxes = [
        (26, "1. Oxford Course", "8 plain modules", "#ece4d5", "#211a16"),
        (188, "2. Probing Lab", "Static vs active", "#ece4d5", "#211a16"),
        (350, "3. Hygiene Audits", "Plain text & links", "#3a2e26", "#fbf8f2"),
        (512, "4. Meaning Gate", "Human sign-off", "#9b4019", "#fbf8f2"),
    ]
    parts = [
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'What We Built: End-to-End Verification Without Synthetic Vanity Scores</text>'
    ]
    for i, (x, title, sub, fill, ink) in enumerate(boxes):
        parts.append(_iso_slab(x, 76, 134, 82, 10, "#e3b98f" if fill != "#ece4d5" else "#fbf8f2", fill, "#54493f" if fill != "#ece4d5" else "#dccfba"))
        parts.append(f'<text x="{x+67}" y="112" text-anchor="middle" fill="{ink}" font-family="Inter Tight,sans-serif" font-size="11.5" font-weight="500">{title}</text>')
        parts.append(f'<text x="{x+67}" y="132" text-anchor="middle" fill="{ink}" font-family="Inter Tight,sans-serif" font-size="10">{sub}</text>')
        if i < 3:
            parts.append(f'<line x1="{x+146}" y1="116" x2="{x+160}" y2="116" stroke="#3a2e26" stroke-width="2"/>')
    parts.append(
        '<text x="340" y="198" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="10.5">'
        'Every draft stays gated until a human reviews real-world meaning</text>'
    )
    return _svg_wrap("What we built and verified pipeline", "".join(parts))


def svg_11() -> str:
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'Three-to-Five Year Outlook: Independent Safety Certification (2027 to 2031)</text>'
        '<line x1="60" y1="126" x2="620" y2="126" stroke="#3a2e26" stroke-width="2.5"/>'
        + _iso_slab(42, 62, 174, 52, 8, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="129" y="84" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5">2027 · Pre-Launch</text>'
        + '<text x="129" y="102" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">Accredited third-party labs</text>'
        + '<circle cx="129" cy="126" r="6" fill="#3a2e26"/>'
        + _iso_slab(252, 142, 174, 52, 8, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="339" y="164" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5">2029 · Live Drift</text>'
        + '<text x="339" y="182" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11">Continuous post-launch probes</text>'
        + '<circle cx="339" cy="126" r="6" fill="#9b4019"/>'
        + _iso_slab(462, 62, 174, 52, 8, "#e3b98f", "#3a2e26", "#211a16")
        + '<text x="549" y="84" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10.5">2031 · Shared Safety</text>'
        + '<text x="549" y="102" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11">Aviation-style incident registry</text>'
        + '<circle cx="549" cy="126" r="6" fill="#3a2e26"/>'
    )
    return _svg_wrap("2027 to 2031 independent safety certification roadmap", body)


def svg_12() -> str:
    body = (
        '<text x="22" y="26" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">'
        'The Ten-Minute Disproof Test Any Organization Can Run Today</text>'
        + _iso_slab(32, 62, 186, 108, 10, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="125" y="88" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5">Step 1 · 4 Min</text>'
        + '<text x="125" y="114" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">5 Private Tasks</text>'
        + '<text x="125" y="138" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Rewrite names &amp; numbers</text>'
        + '<text x="125" y="154" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">to break memory lookup.</text>'
        + _iso_slab(246, 62, 186, 108, 10, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="339" y="88" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="10.5">Step 2 · 3 Min</text>'
        + '<text x="339" y="114" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">1 Wrong Premise</text>'
        + '<text x="339" y="138" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">Test if the AI corrects you</text>'
        + '<text x="339" y="154" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">or flatters your error.</text>'
        + _iso_slab(460, 62, 186, 108, 10, "#e3b98f", "#9b4019", "#732d10")
        + '<text x="553" y="88" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="10.5">Step 3 · 3 Min</text>'
        + '<text x="553" y="114" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="12" font-weight="500">Unassisted Check</text>'
        + '<text x="553" y="138" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">Turn the tool off and verify</text>'
        + '<text x="553" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">staff still spot errors.</text>'
        + '<text x="340" y="204" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="10.5">'
        'If accuracy collapses or flattery wins, the public exam score was an illusion.</text>'
    )
    return _svg_wrap("Ten-minute disproof test for any organization", body)


SVGS = [
    svg_01, svg_02, svg_03, svg_04, svg_05, svg_06,
    svg_07, svg_08, svg_09, svg_10, svg_11, svg_12,
]

TAGS = [
    "Core Problem",
    "Why It Is Hard",
    "Approach 1 · Fresh Tests",
    "Approach 2 · Active Probing",
    "Approach 3 · Human Learning",
    "Where Research Breaks",
    "Startup & Audit Map",
    "Capital vs. Open Gaps",
    "Defensibility Boundaries",
    "What We Built",
    "3 to 5 Year Outlook",
    "Ten-Minute Disproof Test",
]

FONT_CSS = """
    @font-face { font-family:'Fraunces'; src:url('../s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'Fraunces'; src:url('../s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('../s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('../s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('../s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('../s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
"""


def render_deck(data: dict) -> str:
    slides_html = []
    total = len(data["sections"])
    for idx, sec in enumerate(data["sections"]):
        svg_markup = SVGS[idx]() if idx < len(SVGS) else ""
        tag = TAGS[idx] if idx < len(TAGS) else f"Section {sec['num']}"
        active_cls = " active" if idx == 0 else ""

        bullets_html = ""
        if sec["bullets"]:
            cards = []
            for lbl, val in sec["bullets"][:2]:
                cards.append(
                    f'<div class="fp-card"><strong>{html.escape(lbl)}:</strong> {md_inline(val)}</div>'
                )
            bullets_html = f'<div class="fp-grid">{"".join(cards)}</div>'

        lead_para = f'<p class="lead-p">{md_inline(sec["paragraphs"][0])}</p>' if sec["paragraphs"] else ""
        notes_parts = []
        if sec["speaker_note"]:
            notes_parts.append(f'<strong>Speaker note:</strong> {md_inline(sec["speaker_note"])}')
        if sec["verified_proof"]:
            notes_parts.append(f'<strong>Verified proof:</strong> {md_inline(sec["verified_proof"])}')
        notes_html = " &nbsp;|&nbsp; ".join(notes_parts)

        slides_html.append(
            f'<section class="slide{active_cls}" data-idx="{idx}">'
            f'<div class="s-meta"><span class="s2s-eyebrow">Slide {sec["num"]} of {total:02d} · Trend 1C</span>'
            f'<span class="s-tag">{html.escape(tag)}</span></div>'
            '<hr class="double-rule">'
            f'<h1>{html.escape(sec["headline"])}</h1>'
            f'<p class="subhead">{html.escape(sec["subhead"])}</p>'
            f'<div class="why-q"><strong>Why-Question:</strong> {md_inline(sec["why_q"])}</div>'
            f'<div class="s-body">{svg_markup}{lead_para}{bullets_html}</div>'
            f'<div class="exec-strip"><strong>Takeaway:</strong> {md_inline(sec["takeaway"])}</div>'
            f'<aside class="notes">{notes_html}</aside>'
            '</section>'
        )

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Trend 1C · Continuous Safety Probing Keynote Deck</title>
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="stylesheet" href="../s2s/kit/s2s-tokens.css">
  <style>
{FONT_CSS}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; min-height:48px; padding:6px 16px; display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:0.98rem; letter-spacing:0.01em; color:#fbf8f2; }}
    .ctrls {{ display:flex; align-items:center; gap:6px; flex-wrap:wrap; }}
    .ctrls a, .ctrls button, .ctrls select {{ font-family:var(--s2s-mono); color:#f4ede1; background:transparent; border:1px solid #6b5b4f; border-radius:var(--s2s-radius); padding:4px 8px; font-size:0.74rem; text-decoration:none; cursor:pointer; }}
    .ctrls a:hover, .ctrls button:hover {{ border-color:#e3b98f; color:#fbf8f2; }}
    .ctrls button.on {{ background:var(--s2s-rust); border-color:var(--s2s-rust); color:#fbf8f2; }}
    .ctrls select {{ background:var(--s2s-espresso); max-width:170px; }}
    .prog-track {{ height:3px; background:#473d35; width:100%; }}
    .prog-fill {{ height:3px; background:var(--s2s-rust); width:8.3%; transition:width 0.2s var(--s2s-ease); }}
    .gate-strip {{ max-width:1090px; margin:10px auto 0; padding:6px 16px; font-family:var(--s2s-mono); font-size:0.72rem; color:var(--s2s-muted); display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap; }}
    .stage {{ max-width:1090px; margin:10px auto 28px; padding:0 16px 28px; }}
    .slide {{ display:none; background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-top:4px solid var(--s2s-rust); border-radius:var(--s2s-radius); padding:20px 26px; min-height:580px; box-shadow:0 10px 26px -12px var(--s2s-plate-shadow); }}
    .slide.active {{ display:flex; flex-direction:column; justify-content:space-between; }}
    .stage.grid-mode {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(310px,1fr)); gap:16px; max-width:1320px; }}
    .stage.grid-mode .slide {{ display:flex; flex-direction:column; min-height:auto; cursor:pointer; }}
    .s-meta {{ display:flex; justify-content:space-between; align-items:center; gap:8px; color:var(--s2s-muted); flex-wrap:wrap; }}
    .s-tag {{ font-family:var(--s2s-mono); font-size:0.72rem; background:var(--s2s-sand); color:var(--s2s-ink); padding:2px 9px; border-radius:999px; }}
    .double-rule {{ border:none; border-top:1px solid var(--s2s-line); border-bottom:1px solid var(--s2s-line); height:3px; margin:7px 0 11px; }}
    h1 {{ margin:0 0 5px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.32rem,2.3vw,1.88rem); color:var(--s2s-ink); line-height:1.18; }}
    .subhead {{ margin:0 0 10px; font-family:var(--s2s-serif); font-style:italic; font-size:0.96rem; color:var(--s2s-muted); line-height:1.38; }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:7px 11px; border-radius:4px; font-size:0.86rem; margin-bottom:10px; color:var(--s2s-ink); }}
    .s-body {{ font-size:0.91rem; line-height:1.48; flex:1; }}
    .s2s-plate-svg {{ max-width:680px; width:100%; height:auto; display:block; margin:4px auto 10px; }}
    .lead-p {{ margin:6px 0 10px; color:var(--s2s-ink); font-size:0.9rem; }}
    .fp-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:10px; margin-top:6px; }}
    .fp-card {{ background:var(--s2s-page); border:1.5px solid var(--s2s-line); border-radius:var(--s2s-radius); padding:9px 11px; font-size:0.84rem; }}
    .exec-strip {{ margin-top:12px; padding:8px 12px; background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); border-radius:4px; font-size:0.86rem; color:var(--s2s-ink); }}
    code {{ font-family:var(--s2s-mono); background:var(--s2s-sand); padding:1px 5px; border-radius:4px; font-size:0.78rem; }}
    .notes {{ display:none; margin-top:10px; padding:10px 12px; background:var(--s2s-page); border:1px dashed var(--s2s-line); border-radius:var(--s2s-radius); font-size:0.82rem; color:var(--s2s-muted); }}
    body.show-notes .notes {{ display:block; }}
    @media (max-width:640px) {{
      .slide {{ padding:14px; min-height:auto; }}
      .topbar {{ padding:8px 10px; }}
      .ctrls select {{ max-width:130px; }}
    }}
    @media print {{
      .topbar, .prog-track, .gate-strip {{ display:none; }}
      .slide {{ display:block !important; page-break-after:always; min-height:auto; box-shadow:none; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">Sense-to-Silicon · Trend 1C Keynote</div>
    <div class="ctrls">
      <a href="../index.html">Atlas</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-1c-brief.html">Brief</a>
      <select id="jumpSel" aria-label="Jump to slide"></select>
      <button id="prevBtn" type="button" aria-label="Previous slide">&larr;</button>
      <button id="nextBtn" type="button" aria-label="Next slide">&rarr;</button>
      <button id="notesBtn" type="button">Notes</button>
      <button id="gridBtn" type="button">Grid</button>
      <button id="printBtn" type="button" onclick="window.print()">Print</button>
    </div>
  </header>
  <div class="prog-track"><div class="prog-fill" id="progFill"></div></div>
  <div class="gate-strip">
    <span>Review status: draft awaiting meaning review · Claims allowed: false</span>
    <span>Keys: Left / Right arrows · N for notes · G for grid</span>
  </div>
  <main class="stage" id="stage">
    {"".join(slides_html)}
  </main>
  <script src="../s2s/kit/s2s-jump.js"></script>
  <script>
    (function() {{
      const slides = Array.from(document.querySelectorAll('.slide'));
      const stage = document.getElementById('stage');
      const jumpSel = document.getElementById('jumpSel');
      const progFill = document.getElementById('progFill');
      const notesBtn = document.getElementById('notesBtn');
      const gridBtn = document.getElementById('gridBtn');
      let idx = 0;

      slides.forEach((el, i) => {{
        const opt = document.createElement('option');
        const h1 = el.querySelector('h1');
        opt.value = String(i);
        opt.textContent = (i + 1).toString().padStart(2, '0') + ' · ' + (h1 ? h1.textContent.slice(0, 32) : 'Slide');
        jumpSel.appendChild(opt);
        el.addEventListener('click', () => {{
          if (stage.classList.contains('grid-mode')) {{
            stage.classList.remove('grid-mode');
            gridBtn.classList.remove('on');
            show(i);
          }}
        }});
      }});

      function show(n) {{
        idx = Math.max(0, Math.min(slides.length - 1, n));
        slides.forEach((s, i) => s.classList.toggle('active', i === idx));
        jumpSel.value = String(idx);
        progFill.style.width = (((idx + 1) / slides.length) * 100).toFixed(1) + '%';
        if (history.replaceState) history.replaceState(null, '', '#slide-' + (idx + 1));
      }}

      document.getElementById('prevBtn').addEventListener('click', () => show(idx - 1));
      document.getElementById('nextBtn').addEventListener('click', () => show(idx + 1));
      jumpSel.addEventListener('change', (e) => show(Number(e.target.value)));
      notesBtn.addEventListener('click', () => {{
        document.body.classList.toggle('show-notes');
        notesBtn.classList.toggle('on');
      }});
      gridBtn.addEventListener('click', () => {{
        stage.classList.toggle('grid-mode');
        gridBtn.classList.toggle('on');
      }});

      document.addEventListener('keydown', (e) => {{
        if (e.target && ['INPUT', 'SELECT', 'TEXTAREA'].includes(e.target.tagName)) return;
        if (e.key === 'ArrowRight' || e.key === 'PageDown') show(idx + 1);
        else if (e.key === 'ArrowLeft' || e.key === 'PageUp') show(idx - 1);
        else if (e.key === 'Home') show(0);
        else if (e.key === 'End') show(slides.length - 1);
        else if (e.key === 'n' || e.key === 'N') {{ notesBtn.click(); }}
        else if (e.key === 'g' || e.key === 'G') {{ gridBtn.click(); }}
      }});

      const m = location.hash.match(/^#slide-(\\d+)$/);
      show(m ? Number(m[1]) - 1 : 0);
    }})();
  </script>
</body>
</html>
"""


def render_brief(data: dict) -> str:
    toc_items = []
    sec_blocks = []
    for idx, sec in enumerate(data["sections"]):
        anchor = f"sec-{sec['num']}"
        toc_items.append(
            f'<li><a href="#{anchor}">{sec["num"]} · {html.escape(sec["headline"])}</a></li>'
        )
        paras = "".join(f"<p>{md_inline(p)}</p>" for p in sec["paragraphs"])
        buls = []
        for lbl, val in sec["bullets"]:
            buls.append(f"<li><strong>{html.escape(lbl)}:</strong> {md_inline(val)}</li>")
        if sec["verified_proof"]:
            buls.append(f'<li><strong>Verified proof:</strong> {md_inline(sec["verified_proof"])}</li>')
        bul_html = f'<ul class="fact-list">{"".join(buls)}</ul>' if buls else ""
        svg_markup = SVGS[idx]() if idx < len(SVGS) else ""

        sec_blocks.append(
            f'<article class="dossier-sec" id="{anchor}">'
            f'<div class="sec-kicker">Section {sec["num"]} · {html.escape(TAGS[idx])}</div>'
            f'<h2>{html.escape(sec["headline"])}</h2>'
            f'<p class="sec-sub">{html.escape(sec["subhead"])}</p>'
            f'<div class="why-box"><strong>Why-Question:</strong> {md_inline(sec["why_q"])}</div>'
            f'{svg_markup}'
            f'{paras}'
            f'{bul_html}'
            f'<div class="takeaway-box"><strong>Takeaway:</strong> {md_inline(sec["takeaway"])}</div>'
            '</article>'
        )

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Trend 1C · Continuous Safety Probing Executive Brief</title>
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="stylesheet" href="../s2s/kit/s2s-tokens.css">
  <style>
{FONT_CSS}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); overflow-x:hidden; line-height:1.6; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; min-height:48px; padding:6px 18px; display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; color:#fbf8f2; }}
    .navlinks {{ display:flex; gap:8px; flex-wrap:wrap; }}
    .navlinks a, .navlinks button {{ font-family:var(--s2s-mono); font-size:0.75rem; color:#f4ede1; background:transparent; border:1px solid #6b5b4f; border-radius:var(--s2s-radius); padding:4px 9px; text-decoration:none; cursor:pointer; }}
    .navlinks a.primary {{ background:var(--s2s-rust); border-color:var(--s2s-rust); color:#fbf8f2; }}
    .wrap {{ max-width:920px; margin:24px auto 48px; padding:0 18px; }}
    .hero {{ background:var(--s2s-paper); border:1.5px solid var(--s2s-line); border-top:4px solid var(--s2s-rust); border-radius:var(--s2s-radius); padding:24px 28px; margin-bottom:20px; }}
    .hero .eyebrow {{ font-family:var(--s2s-mono); font-size:0.74rem; color:var(--s2s-rust); text-transform:uppercase; letter-spacing:0.06em; }}
    .hero h1 {{ font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.6rem,3vw,2.2rem); margin:6px 0 10px; line-height:1.18; }}
    .gate-pill {{ display:inline-block; font-family:var(--s2s-mono); font-size:0.74rem; background:var(--s2s-sand); border:1px dashed var(--s2s-rust); color:var(--s2s-ink); padding:4px 10px; border-radius:4px; }}
    .toc {{ background:var(--s2s-paper); border:1.5px solid var(--s2s-line); border-radius:var(--s2s-radius); padding:18px 22px; margin-bottom:24px; }}
    .toc h2 {{ margin:0 0 10px; font-family:var(--s2s-mono); font-size:0.78rem; text-transform:uppercase; color:var(--s2s-muted); }}
    .toc ol {{ margin:0; padding-left:18px; display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:6px 18px; list-style:none; padding-left:0; }}
    .toc a {{ color:var(--s2s-ink); text-decoration:none; font-size:0.88rem; border-bottom:1px solid transparent; }}
    .toc a:hover {{ border-bottom-color:var(--s2s-rust); color:var(--s2s-rust); }}
    .dossier-sec {{ background:var(--s2s-paper); border:1.5px solid var(--s2s-line); border-radius:var(--s2s-radius); padding:22px 26px; margin-bottom:18px; }}
    .sec-kicker {{ font-family:var(--s2s-mono); font-size:0.73rem; color:var(--s2s-rust); text-transform:uppercase; letter-spacing:0.06em; }}
    .dossier-sec h2 {{ font-family:var(--s2s-serif); font-weight:400; font-size:1.45rem; margin:4px 0 6px; line-height:1.22; }}
    .sec-sub {{ font-family:var(--s2s-serif); font-style:italic; color:var(--s2s-muted); margin:0 0 12px; font-size:0.98rem; }}
    .why-box {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:8px 12px; border-radius:4px; font-size:0.9rem; margin-bottom:12px; }}
    .s2s-plate-svg {{ max-width:680px; width:100%; height:auto; display:block; margin:10px auto 14px; }}
    .fact-list {{ padding-left:18px; margin:10px 0 12px; font-size:0.92rem; }}
    .fact-list li {{ margin-bottom:6px; }}
    .takeaway-box {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); padding:9px 12px; border-radius:4px; font-size:0.91rem; margin-top:10px; }}
    code {{ font-family:var(--s2s-mono); background:var(--s2s-sand); padding:1px 5px; border-radius:4px; font-size:0.8rem; }}
    @media (max-width:640px) {{
      .hero, .dossier-sec {{ padding:16px; }}
    }}
    @media print {{
      .topbar {{ display:none; }}
      .dossier-sec {{ break-inside:avoid; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">Sense-to-Silicon · Trend 1C Executive Brief</div>
    <nav class="navlinks">
      <a href="../index.html">Atlas</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-1c-deck.html">Open 12-Slide Deck</a>
      <button type="button" onclick="window.print()">Print</button>
    </nav>
  </header>
  <main class="wrap">
    <section class="hero">
      <div class="eyebrow">Trend 1C · Research Dossier</div>
      <h1>{html.escape(data["title"])}</h1>
      <div class="gate-pill">Review status: draft awaiting meaning review · Claims allowed: false</div>
    </section>
    <nav class="toc" aria-label="Section index">
      <h2>Twelve Plain-English Sections</h2>
      <ol>{"".join(toc_items)}</ol>
    </nav>
    {"".join(sec_blocks)}
  </main>
  <script src="../s2s/kit/s2s-jump.js"></script>
</body>
</html>
"""


def main() -> None:
    data = parse_markdown(MD_PATH)
    assert len(data["sections"]) == 12, f"Expected 12 sections, found {len(data['sections'])}"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DECK_OUT.write_text(render_deck(data), encoding="utf-8")
    BRIEF_OUT.write_text(render_brief(data), encoding="utf-8")
    print(f"Rendered {DECK_OUT} ({len(data['sections'])} slides)")
    print(f"Rendered {BRIEF_OUT} ({len(data['sections'])} sections)")


if __name__ == "__main__":
    main()
