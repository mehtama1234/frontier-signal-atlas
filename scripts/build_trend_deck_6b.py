#!/usr/bin/env python3
"""Build Trend 6B Sense-to-Silicon Keynote Deck and Executive Brief.

Reads:
  content/trends/trend-6b-hardware-root-of-trust-and-ai-security.md

Writes:
  site/trends/trend-6b-deck.html   (12-slide interactive Sense-to-Silicon keynote deck)
  site/trends/trend-6b-brief.html  (Executive dossier brief with all 12 figures)

Visual standard:
  - Warm Sense-to-Silicon palette ONLY (#f4ede1, #fbf8f2, #ece4d5, #dccfba, #3a2e26, #9b4019, #e3b98f).
  - ZERO green anywhere.
  - Self-hosted fonts from ../s2s/fonts/ and tokens from ../s2s/kit/s2s-tokens.css.
  - Unique handcrafted 2.5D Sense-to-Silicon SVG diagram on every single slide.
  - Plain English throughout (0 jargon, 0 unexplained acronyms).
"""
from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC_MD = ROOT / "content" / "trends" / "trend-6b-hardware-root-of-trust-and-ai-security.md"
OUT_DECK = ROOT / "site" / "trends" / "trend-6b-deck.html"
OUT_BRIEF = ROOT / "site" / "trends" / "trend-6b-brief.html"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def render_inline_md(text: str) -> str:
    """Convert **bold** and `code` safely to HTML."""
    s = esc(text)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def parse_dossier(md_path: Path) -> dict[str, Any]:
    raw = md_path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    doc_title = "Trend 6B · Hardware Root-of-Trust and AI Security"
    review_gate = ""
    sections: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None
    in_expl = False

    for line in lines:
        s = line.strip()
        if s.startswith("# ") and not s.startswith("## "):
            doc_title = s[2:].strip()
            continue
        if s.startswith("> **Review Gate:**"):
            review_gate = s.lstrip("> ").strip()
            continue
        m_sec = re.match(r"^##\s+(\d{2})\s*[·\-]\s*(.+)$", s)
        if m_sec:
            if cur:
                sections.append(cur)
            cur = {
                "num": m_sec.group(1),
                "idx": int(m_sec.group(1)),
                "title": m_sec.group(2).strip(),
                "subhead": "",
                "why_q": "",
                "paragraphs": [],
                "bullets": {},
                "bullet_order": [],
            }
            in_expl = False
            continue
        if cur is None:
            continue
        if s.startswith("> ") and not cur["subhead"]:
            cur["subhead"] = s[2:].strip()
            continue
        if s.startswith("### Explanation"):
            in_expl = True
            continue
        m_bul = re.match(r"^- \*\*([^:*]+):\*\*\s*(.+)$", s)
        if m_bul:
            in_expl = False
            k = m_bul.group(1).strip()
            v = m_bul.group(2).strip()
            if k == "Why-Question":
                cur["why_q"] = v
            else:
                cur["bullets"][k] = v
                cur["bullet_order"].append(k)
            continue
        if in_expl and s:
            cur["paragraphs"].append(s)

    if cur:
        sections.append(cur)

    assert len(sections) == 12, f"Expected 12 sections, found {len(sections)}"
    return {
        "title": doc_title,
        "review_gate": review_gate,
        "sections": sections,
    }


# ---------------------------------------------------------------------------
# Handcrafted 2.5D Sense-to-Silicon SVG Builders (12 unique diagrams, ZERO green)
# ---------------------------------------------------------------------------

def _svg_wrap(title: str, tag: str, body: str, caption: str) -> str:
    return f"""<svg viewBox="0 0 620 320" width="100%" role="img" aria-label="{esc(title)}" class="s2s-plate" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg-warm" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fbf8f2"/>
      <stop offset="100%" stop-color="#f1e8d9"/>
    </linearGradient>
    <marker id="arr-dark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1,1 L9,5 L1,9 z" fill="#3a2e26"/>
    </marker>
    <marker id="arr-rust" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1,1 L9,5 L1,9 z" fill="#9b4019"/>
    </marker>
  </defs>
  <rect x="0" y="0" width="620" height="320" rx="8" fill="url(#bg-warm)" stroke="#dccfba" stroke-width="1.5"/>
  <rect x="16" y="13" width="194" height="20" rx="10" fill="#ece4d5" stroke="#dccfba" stroke-width="1"/>
  <text x="113" y="26.5" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5" font-weight="500">{esc(tag)}</text>
  <text x="602" y="26.5" text-anchor="end" fill="#54493f" font-family="Fraunces,Georgia,serif" font-size="11.5">{esc(title)}</text>
  <line x1="16" y1="42" x2="604" y2="42" stroke="#dccfba" stroke-width="1"/>
  {body}
  <line x1="16" y1="292" x2="604" y2="292" stroke="#dccfba" stroke-width="1"/>
  <text x="18" y="309" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9.2">{esc(caption)}</text>
</svg>"""


def _iso_box(x: float, y: float, w: float, h: float, d: float,
             top: str = "#fbf8f2", front: str = "#ece4d5", side: str = "#dccfba",
             stroke: str = "#3a2e26") -> str:
    """Clean 2.5D architectural block with top, front, and right-depth faces."""
    dx, dy = d * 0.65, -d * 0.42
    top_pts = f"{x},{y} {x+dx:.1f},{y+dy:.1f} {x+w+dx:.1f},{y+dy:.1f} {x+w},{y}"
    side_pts = f"{x+w},{y} {x+w+dx:.1f},{y+dy:.1f} {x+w+dx:.1f},{y+h+dy:.1f} {x+w},{y+h}"
    return (
        f'<polygon points="{top_pts}" fill="{top}" stroke="{stroke}" stroke-width="1.2" stroke-linejoin="round"/>'
        f'<polygon points="{side_pts}" fill="{side}" stroke="{stroke}" stroke-width="1.2" stroke-linejoin="round"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{front}" stroke="{stroke}" stroke-width="1.2" stroke-linejoin="round"/>'
    )


def build_svg_for_slide(idx: int) -> str:
    if idx == 1:
        # Slide 01: Soft Cloud Privacy & Fragile Pixel Watermarks Fail
        body = (
            # Left card: Exposed cloud memory
            '<rect x="22" y="54" width="276" height="226" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="36" y="75" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Soft Cloud Policy (Exposed)</text>'
            + _iso_box(42, 96, 224, 56, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="154" y="120" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Plain Server Chip Memory</text>'
            '<text x="154" y="138" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="9">Medical note sits readable</text>'
            '<line x1="154" y1="158" x2="154" y2="190" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(42, 198, 224, 58, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="154" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Host Admin or Bug Dumps Text</text>'
            '<text x="154" y="240" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Policy cannot block hardware read</text>'
            # Right card: Fragile pixel watermark
            '<rect x="318" y="54" width="280" height="226" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="332" y="75" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Pixel Watermark (Fragile)</text>'
            + _iso_box(338, 96, 226, 56, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="451" y="120" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Faint Statistical Pixel Pattern</text>'
            '<text x="451" y="138" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Hidden inside raw image</text>'
            '<line x1="451" y1="158" x2="451" y2="190" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            + _iso_box(338, 198, 226, 58, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="451" y="222" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Crop, Screenshot, or Rewrite</text>'
            '<text x="451" y="240" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9">Signal vanishes in seconds</text>'
        )
        return _svg_wrap("Soft Promises vs. Real Attackers", "Slide 01 · The Problem", body,
                         "Plain server memory leaks to host admins, and one quick crop erases pixel watermarks.")

    if idx == 2:
        # Slide 02: Three Physical Attack Surfaces
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three Physical Surfaces Where Soft Locks Break</text>'
            # Surface 1
            + _iso_box(26, 94, 170, 170, 15, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="111" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Surface 1</text>'
            '<text x="111" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Board Wires</text>'
            '<line x1="46" y1="154" x2="176" y2="154" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="111" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Host owns server bus</text>'
            '<text x="111" y="198" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">Data travels clear</text>'
            '<text x="111" y="218" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5">between chips</text>'
            '<text x="111" y="246" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Bus snooping risk</text>'
            # Surface 2
            + _iso_box(220, 94, 170, 170, 15, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="305" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Surface 2</text>'
            '<text x="305" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Side Channels</text>'
            '<line x1="240" y1="154" x2="370" y2="154" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="305" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5">Tiny timing shifts</text>'
            '<text x="305" y="198" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10.5">Power &amp; cache clues</text>'
            '<text x="305" y="218" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10.5">leak secret length</text>'
            '<text x="305" y="246" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">No cipher break needed</text>'
            # Surface 3
            + _iso_box(414, 94, 170, 170, 15, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="499" y="120" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Surface 3</text>'
            '<text x="499" y="142" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Stripped Tags</text>'
            '<line x1="434" y1="154" x2="564" y2="154" stroke="#dccfba"/>'
            '<text x="499" y="178" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="10.5">Social apps compress</text>'
            '<text x="499" y="198" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">and erase attached</text>'
            '<text x="499" y="218" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.5">origin headers</text>'
            '<text x="499" y="246" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Broken trust chain</text>'
        )
        return _svg_wrap("Three Physical Attack Surfaces", "Slide 02 · Why It Is Hard", body,
                         "Real security must survive untrusted server hosts, timing leaks, and lossy web uploads.")

    if idx == 3:
        # Slide 03: Encrypted Chip Enclave + Hardware-Signed Attestation
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Hopper &amp; Blackwell Encrypted Enclave + Silicon Receipt</text>'
            # Left: Customer Laptop
            + _iso_box(24, 114, 128, 120, 14, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="88" y="140" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9">Customer</text>'
            '<text x="88" y="160" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Client Check</text>'
            '<text x="88" y="184" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">1. Verify chip key</text>'
            '<text x="88" y="202" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">2. Send encrypted</text>'
            '<text x="88" y="218" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">private prompt</text>'
            # Arrows between client and chip
            '<line x1="162" y1="146" x2="218" y2="146" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            '<text x="190" y="138" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.5">Locked</text>'
            '<line x1="218" y1="202" x2="162" y2="202" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'
            '<text x="190" y="218" text-anchor="middle" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="8.5">Receipt</text>'
            # Center: Encrypted Silicon Enclave
            + _iso_box(224, 92, 188, 166, 18, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="318" y="118" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Graphics Chip Die</text>'
            '<text x="318" y="140" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="14">Encrypted Enclave</text>'
            '<rect x="242" y="152" width="152" height="40" rx="4" fill="#6d2b0f" stroke="#e3b98f" stroke-width="1"/>'
            '<text x="318" y="169" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.2">Prompts &amp; model weights</text>'
            '<text x="318" y="184" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.8">decrypt inside die only</text>'
            '<rect x="242" y="202" width="152" height="40" rx="4" fill="#3a2e26" stroke="#e3b98f" stroke-width="1"/>'
            '<text x="318" y="219" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.2">Factory-Burned Key</text>'
            '<text x="318" y="234" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.8">Signs exact code hash</text>'
            # Right: Blind Cloud Host
            '<line x1="426" y1="174" x2="454" y2="174" stroke="#8f7d69" stroke-width="2" stroke-dasharray="4 3" marker-end="url(#arr-dark)"/>'
            + _iso_box(460, 120, 132, 108, 14, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="526" y="146" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9">Cloud Host</text>'
            '<text x="526" y="168" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13">Sees Noise</text>'
            '<text x="526" y="192" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Scrambled bytes</text>'
            '<text x="526" y="210" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">in host memory</text>'
        )
        return _svg_wrap("Encrypted Enclave & Hardware Receipt", "Slide 03 · Chip Enclave", body,
                         "Data decrypts only inside silicon while factory keys sign a live proof of the exact software.")

    if idx == 4:
        # Slide 04: Cryptographic Origin Signing Chain
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Content Credentials: Signed Chain From Capture to Viewer</text>'
            # Step 1: Sensor or AI Generator
            + _iso_box(24, 96, 118, 72, 13, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="83" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Camera Chip</text>'
            '<text x="83" y="140" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Signs raw file</text>'
            '<text x="83" y="156" text-anchor="middle" fill="#dccfba" font-family="JetBrains Mono,monospace" font-size="8.8">at birth</text>'
            '<line x1="152" y1="132" x2="176" y2="132" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            # Step 2: Signed Origin Record
            + _iso_box(182, 96, 122, 72, 13, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="243" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Signed Record</text>'
            '<text x="243" y="140" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Time + device</text>'
            '<text x="243" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">locked to bits</text>'
            '<line x1="314" y1="132" x2="338" y2="132" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
            # Step 3: Logged Edit
            + _iso_box(344, 96, 120, 72, 13, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="404" y="122" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Logged Edit</text>'
            '<text x="404" y="140" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="9.5">Crop or color</text>'
            '<text x="404" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">appends entry</text>'
            '<line x1="474" y1="132" x2="496" y2="132" stroke="#3a2e26" stroke-width="2.2" marker-end="url(#arr-dark)"/>'
            # Step 4: Viewer Badge
            + _iso_box(502, 96, 94, 72, 13, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="549" y="122" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Browser</text>'
            '<text x="549" y="140" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="9.8" font-weight="500">Verified</text>'
            '<text x="549" y="156" text-anchor="middle" fill="#54493f" font-family="JetBrains Mono,monospace" font-size="8.8">Full history</text>'
            # Bottom contrast strip: Tampered edit vs Honest chain
            '<rect x="24" y="194" width="572" height="82" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="40" y="216" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12">What Happens When Someone Tampers With One Pixel?</text>'
            '<rect x="40" y="228" width="256" height="36" rx="4" fill="#ece4d5" stroke="#dccfba"/>'
            '<text x="168" y="250" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.2">Unlogged pixel edit breaks file hash</text>'
            '<line x1="302" y1="246" x2="326" y2="246" stroke="#9b4019" stroke-width="2" marker-end="url(#arr-rust)"/>'
            '<rect x="332" y="228" width="248" height="36" rx="4" fill="#9b4019"/>'
            '<text x="456" y="250" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.2" font-weight="500">Viewer flags tamper immediately</text>'
        )
        return _svg_wrap("Cryptographic Origin Signing Chain", "Slide 04 · Origin Signing", body,
                         "Hardware-signed Content Credentials prove exact bit integrity from sensor capture to browser.")

    if idx == 5:
        # Slide 05: Model-Weight Locks + Verifiable Execution Proofs
        body = (
            # Left: Model-Weight Access Lock
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">1. Model-Weight Access Lock</text>'
            + _iso_box(26, 86, 256, 118, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="154" y="112" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">Protects Model Builder</text>'
            '<text x="154" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Encrypted Weight Vault</text>'
            '<text x="154" y="158" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10.2">Weights stay encrypted on disk</text>'
            '<text x="154" y="176" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10.2">Decrypt only inside approved chips</text>'
            '<text x="154" y="194" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Blocks bulk theft (Rand 2024)</text>'
            # Right: Verifiable Execution Proof
            '<text x="322" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">2. Verifiable Execution Proof</text>'
            + _iso_box(322, 86, 260, 118, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="452" y="112" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Protects High-Stakes Buyer</text>'
            '<text x="452" y="134" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Cryptographic Receipt</text>'
            '<text x="452" y="158" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.2">Proves exact unedited model ran</text>'
            '<text x="452" y="176" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.2">Keeps health &amp; bank inputs hidden</text>'
            '<text x="452" y="194" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Blocks silent model downgrades</text>'
            # Bottom shared bridge
            '<rect x="26" y="226" width="566" height="48" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="309" y="247" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Dual Protection: Builder keeps weights safe · Buyer verifies honest execution</text>'
            '<text x="309" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.2">Trade-off today: full math proofs for giant models still run much slower than raw chips</text>'
        )
        return _svg_wrap("Weight Locks & Execution Proofs", "Slide 05 · Dual Proof", body,
                         "Hardware locks stop weight theft while cryptographic receipts prove the exact model ran.")

    if idx == 6:
        # Slide 06: Where Production Still Breaks
        body = (
            # Left chart: Multi-chip cluster encryption slowdown
            '<rect x="22" y="54" width="302" height="224" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="38" y="76" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Multi-Chip Encryption Overhead</text>'
            '<line x1="56" y1="240" x2="304" y2="240" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="56" y1="98" x2="56" y2="240" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="180" y="262" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Cluster size (1 chip to 64 chips)</text>'
            # Native speed baseline
            '<path d="M62,222 L296,214" fill="none" stroke="#8f7d69" stroke-width="2.2" stroke-dasharray="5 4"/>'
            '<text x="200" y="206" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.8">Unencrypted link delay</text>'
            # Encrypted cross-chip overhead rising
            '<path d="M62,216 C125,204 195,168 296,112" fill="none" stroke="#9b4019" stroke-width="3"/>'
            '<circle cx="296" cy="112" r="4.5" fill="#9b4019"/>'
            '<text x="160" y="122" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Cross-chip check tax</text>'
            # Right: Two remaining cracks
            '<text x="346" y="74" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Two Other Real Cracks</text>'
            + _iso_box(348, 92, 236, 74, 15, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="466" y="118" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.2" font-weight="500">Social Platforms Strip Tags</text>'
            '<text x="466" y="138" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Re-encoding drops signed headers</text>'
            '<text x="466" y="155" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Viewers lose origin badge</text>'
            + _iso_box(348, 190, 236, 74, 15, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="466" y="216" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11.2" font-weight="500">Timing Side Channels</text>'
            '<text x="466" y="236" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Unpadded lengths &amp; shared caches</text>'
            '<text x="466" y="253" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Leak coarse prompt clues</text>'
        )
        return _svg_wrap("Where Hardware Security Still Breaks", "Slide 06 · Real Limits", body,
                         "Multi-chip check overhead, stripped web headers, and timing leaks remain active hurdles.")

    if idx == 7:
        # Slide 07: Startup & Industry Landscape (4 Layers)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Four Builder Layers Anchoring AI Trust in Hardware</text>'
            # Layer 1
            + _iso_box(22, 92, 130, 174, 12, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="87" y="116" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="8.8">Layer 1</text>'
            '<text x="87" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Silicon</text>'
            '<line x1="36" y1="148" x2="138" y2="148" stroke="#e3b98f" stroke-opacity="0.4"/>'
            '<text x="87" y="172" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Nvidia</text>'
            '<text x="87" y="190" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Hopper &amp; Blackwell</text>'
            '<text x="87" y="206" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Confidential</text>'
            '<text x="87" y="222" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="9.5">Computing</text>'
            # Layer 2
            + _iso_box(168, 92, 146, 174, 12, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="241" y="116" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="8.8">Layer 2</text>'
            '<text x="241" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="12.5">Private Serving</text>'
            '<line x1="182" y1="148" x2="300" y2="148" stroke="#e3b98f" stroke-opacity="0.5"/>'
            '<text x="241" y="170" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Tinfoil · Opaque</text>'
            '<text x="241" y="192" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Mithril · Edgeless</text>'
            '<text x="241" y="214" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Phala</text>'
            '<text x="241" y="242" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.3">Attested enclaves</text>'
            # Layer 3
            + _iso_box(330, 92, 124, 174, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="392" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Layer 3</text>'
            '<text x="392" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Origin</text>'
            '<line x1="344" y1="148" x2="440" y2="148" stroke="#dccfba"/>'
            '<text x="392" y="174" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Truepic</text>'
            '<text x="392" y="194" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Hardware camera</text>'
            '<text x="392" y="210" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">&amp; Content</text>'
            '<text x="392" y="226" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Credentials</text>'
            # Layer 4
            + _iso_box(470, 92, 124, 174, 12, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="532" y="116" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="8.8">Layer 4</text>'
            '<text x="532" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Proofs</text>'
            '<line x1="484" y1="148" x2="580" y2="148" stroke="#dccfba"/>'
            '<text x="532" y="174" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Lagrange</text>'
            '<text x="532" y="194" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">Cryptographic</text>'
            '<text x="532" y="210" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">execution proofs</text>'
            '<text x="532" y="226" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="9.5">for AI outputs</text>'
        )
        return _svg_wrap("Hardware Security Builder Landscape", "Slide 07 · Market Map", body,
                         "Real companies now cover silicon enclaves, private serving, camera origin, and compute proofs.")

    if idx == 8:
        # Slide 08: Capital Crowding vs Open Market Gaps
        body = (
            '<rect x="24" y="54" width="572" height="224" rx="6" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
            '<text x="42" y="78" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13">Durable Value: Surface Prompt Filters vs. Hardware-Verified Trust</text>'
            '<line x1="66" y1="240" x2="564" y2="240" stroke="#8f7d69" stroke-width="1.2"/>'
            '<line x1="66" y1="98" x2="66" y2="240" stroke="#8f7d69" stroke-width="1.2"/>'
            '<text x="315" y="262" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Enterprise &amp; regulated adoption timeline (2025 to 2030)</text>'
            # Falling crowded curve
            '<path d="M74,116 C185,128 320,186 554,224" fill="none" stroke="#8f7d69" stroke-width="2.6" stroke-dasharray="6 4"/>'
            '<circle cx="554" cy="224" r="4.5" fill="#8f7d69"/>'
            '<text x="336" y="216" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10.2">Surface prompt filters (crowded, bundled free)</text>'
            # Rising deep-gap curve
            '<path d="M74,218 C195,196 340,144 554,106" fill="none" stroke="#9b4019" stroke-width="3.2"/>'
            '<circle cx="554" cy="106" r="5" fill="#9b4019"/>'
            '<text x="300" y="114" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10.8" font-weight="500">Hardware-attested serving &amp; origin chains (open gap)</text>'
            # Crossover marker
            '<circle cx="248" cy="166" r="6" fill="#3a2e26"/>'
            '<line x1="248" y1="172" x2="248" y2="240" stroke="#3a2e26" stroke-width="1" stroke-dasharray="3 3"/>'
            '<text x="260" y="162" text-anchor="start" fill="#3a2e26" font-family="JetBrains Mono,monospace" font-size="9.5">Trust shift</text>'
        )
        return _svg_wrap("Crowded Filters vs. Open Silicon Gaps", "Slide 08 · Capital vs. Gaps", body,
                         "Surface chat filters commoditize fast while hardware-verified privacy and origin stay wide open.")

    if idx == 9:
        # Slide 09: Patent & Defensibility Seams (Waiting on Patent Counsel)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Public Ciphers vs. Hardware-Attested Boundary Seams</text>'
            # Open public base
            + _iso_box(34, 214, 536, 48, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="302" y="236" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="11.2" font-weight="500">Public Prior Art · Standard Encryption Ciphers &amp; Basic Enclaves</text>'
            '<text x="302" y="252" text-anchor="middle" fill="#8f7d69" font-family="JetBrains Mono,monospace" font-size="9">Decades-old math · Not defensible as broad claims</text>'
            # Three defensible rust seams stacked above
            + _iso_box(34, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="117" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 1</text>'
            '<text x="117" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Multi-Chip Bus</text>'
            '<text x="117" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Key Rotation</text>'
            + _iso_box(218, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="301" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 2</text>'
            '<text x="301" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Client-Side Live</text>'
            '<text x="301" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Receipt Gate</text>'
            + _iso_box(402, 108, 166, 86, 14, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="485" y="136" text-anchor="middle" fill="#fbf8f2" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Seam 3</text>'
            '<text x="485" y="154" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Hybrid Enclave &amp;</text>'
            '<text x="485" y="170" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Proof Receipt</text>'
            # Status stamp
            '<rect x="382" y="54" width="212" height="24" rx="4" fill="#fbf8f2" stroke="#9b4019" stroke-width="1.2" stroke-dasharray="4 3"/>'
            '<text x="488" y="70" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Waiting on Patent Counsel</text>'
        )
        return _svg_wrap("Hardware-Attested Boundary Seams", "Slide 09 · Patent Room", body,
                         "Engineering notes only (Waiting on Patent Counsel): concrete hardware-to-client seams matter.")

    if idx == 10:
        # Slide 10: What We Built and Verified (Zero Synthetic Scores)
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Cryptographic File-Fingerprint Ledgers &amp; Live Disk-Hash Gate</text>'
            + _iso_box(28, 94, 256, 114, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="156" y="120" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.2">All 14 Atlas Domains</text>'
            '<text x="156" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Source Fingerprint Ledger</text>'
            '<text x="156" y="166" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Exact cryptographic hash per file</text>'
            '<text x="156" y="184" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Flags any silent edit immediately</text>'
            + _iso_box(322, 94, 256, 114, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="450" y="120" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.2">Publishing Safeguard</text>'
            '<text x="450" y="142" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Meaning-Review Gate</text>'
            '<text x="450" y="166" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Live disk-hash verification</text>'
            '<text x="450" y="184" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Automated route &amp; clarity sentinels</text>'
            # Bottom verification seal
            '<rect x="28" y="228" width="560" height="44" rx="6" fill="#fbf8f2" stroke="#3a2e26" stroke-width="1.3"/>'
            '<text x="308" y="248" text-anchor="middle" fill="#211a16" font-family="Inter Tight,sans-serif" font-size="11" font-weight="500">Claims remain gated until a human verifies the live disk hash</text>'
            '<text x="308" y="264" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.3">Honest engineering record · Zero invented or synthetic security scores</text>'
        )
        return _svg_wrap("What We Built and Verified", "Slide 10 · Built Proof", body,
                         "Fourteen-domain file-fingerprint ledgers, live disk-hash gates, and automated sentinel audits.")

    if idx == 11:
        # Slide 11: 3-5 Year Outlook
        body = (
            '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Three-to-Five-Year Path to Default Verified AI</text>'
            # Stage 1
            + _iso_box(28, 174, 166, 92, 16, "#e3b98f", "#9b4019", "#6d2b0f")
            + '<text x="111" y="198" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Today · Opt-In</text>'
            '<text x="111" y="220" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Single Nodes</text>'
            '<text x="111" y="242" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Manual client checks</text>'
            '<line x1="206" y1="200" x2="224" y2="178" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 2
            + _iso_box(224, 132, 166, 134, 16, "#fbf8f2", "#3a2e26", "#211a16")
            + '<text x="307" y="156" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">2027–2028 · Clusters</text>'
            '<text x="307" y="178" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Wire-Speed Links</text>'
            '<text x="307" y="202" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Silicon-encrypted links</text>'
            '<text x="307" y="220" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Auto client receipts</text>'
            '<text x="307" y="244" text-anchor="middle" fill="#e3b98f" font-family="Inter Tight,sans-serif" font-size="9.5">Near-zero speed tax</text>'
            '<line x1="402" y1="158" x2="420" y2="136" stroke="#3a2e26" stroke-width="2" marker-end="url(#arr-dark)"/>'
            # Stage 3
            + _iso_box(420, 90, 166, 176, 16, "#fbf8f2", "#ece4d5", "#dccfba")
            + '<text x="503" y="114" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">2029–2031 · Default</text>'
            '<text x="503" y="136" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Universal Trust</text>'
            '<text x="503" y="162" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Default encrypted cloud</text>'
            '<text x="503" y="182" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Durable origin registries</text>'
            '<text x="503" y="202" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Phone &amp; browser badges</text>'
            '<text x="503" y="240" text-anchor="middle" fill="#9b4019" font-family="Inter Tight,sans-serif" font-size="10" font-weight="500">Zero extra clicks</text>'
        )
        return _svg_wrap("3–5 Year Outlook: Default Verified AI", "Slide 11 · 3-5 Yr Outlook", body,
                         "Wire-speed multi-chip encryption and durable browser origin registries make trust default.")

    # Slide 12: Ten-Minute Security Officer Disproof Test
    body = (
        '<text x="26" y="68" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="12.5">Ten-Minute Security Officer Audit: Three Live Gates</text>'
        + _iso_box(28, 96, 166, 132, 14, "#fbf8f2", "#3a2e26", "#211a16")
        + '<text x="111" y="122" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 1 · Demand</text>'
        '<text x="111" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Live Receipt</text>'
        '<text x="111" y="168" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">Signed by active chip</text>'
        '<text x="111" y="186" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">during your test call</text>'
        '<text x="111" y="204" text-anchor="middle" fill="#dccfba" font-family="Inter Tight,sans-serif" font-size="10">No static slide decks</text>'
        '<line x1="204" y1="162" x2="222" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(226, 96, 166, 132, 14, "#e3b98f", "#9b4019", "#6d2b0f")
        + '<text x="309" y="122" text-anchor="middle" fill="#f4ede1" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 2 · Verify</text>'
        '<text x="309" y="144" text-anchor="middle" fill="#fbf8f2" font-family="Fraunces,Georgia,serif" font-size="13.5">Root Key Check</text>'
        '<text x="309" y="168" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Use independent client</text>'
        '<text x="309" y="186" text-anchor="middle" fill="#f4ede1" font-family="Inter Tight,sans-serif" font-size="10">Check chip maker root</text>'
        '<text x="309" y="204" text-anchor="middle" fill="#e3b98f" font-family="JetBrains Mono,monospace" font-size="9.5">Skip vendor screen</text>'
        '<line x1="402" y1="162" x2="420" y2="162" stroke="#9b4019" stroke-width="2.2" marker-end="url(#arr-rust)"/>'
        + _iso_box(424, 96, 166, 132, 14, "#fbf8f2", "#ece4d5", "#dccfba")
        + '<text x="507" y="122" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">Gate 3 · Match</text>'
        '<text x="507" y="144" text-anchor="middle" fill="#211a16" font-family="Fraunces,Georgia,serif" font-size="13.5">Code &amp; Links</text>'
        '<text x="507" y="168" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Match open code hash</text>'
        '<text x="507" y="186" text-anchor="middle" fill="#54493f" font-family="Inter Tight,sans-serif" font-size="10">Audit multi-chip links</text>'
        '<text x="507" y="204" text-anchor="middle" fill="#9b4019" font-family="JetBrains Mono,monospace" font-size="9.5">No receipt = Soft only</text>'
        '<rect x="28" y="244" width="562" height="32" rx="5" fill="#fbf8f2" stroke="#dccfba" stroke-width="1.2"/>'
        '<text x="309" y="264" text-anchor="middle" fill="#3a2e26" font-family="Inter Tight,sans-serif" font-size="10.5" font-weight="500">Trust live silicon receipts you verify yourself—never uncheckable cloud privacy promises.</text>'
    )
    return _svg_wrap("Ten-Minute Security Officer Audit", "Slide 12 · Disproof Test", body,
                     "Ask for a live chip-signed receipt, check it against the maker root key, and match the code hash.")


FONT_CSS = """
    @font-face { font-family:'Fraunces'; src:url('../s2s/fonts/fraunces-latin-400-normal.woff2') format('woff2'); font-weight:400 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'Fraunces'; src:url('../s2s/fonts/fraunces-latin-400-italic.woff2') format('woff2'); font-weight:400 700; font-style:italic; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('../s2s/fonts/inter-tight-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'Inter Tight'; src:url('../s2s/fonts/inter-tight-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('../s2s/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight:400; font-style:normal; font-display:swap; }
    @font-face { font-family:'JetBrains Mono'; src:url('../s2s/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight:500 700; font-style:normal; font-display:swap; }
"""


def build_deck_html(data: dict[str, Any]) -> str:
    slides_html: list[str] = []
    options_html: list[str] = []
    total = len(data["sections"])

    for i, sec in enumerate(data["sections"]):
        num = sec["num"]
        idx = sec["idx"]
        active = " active" if i == 0 else ""
        options_html.append(f'<option value="{i}">{num} · {esc(sec["title"][:44])}</option>')

        lead_p = render_inline_md(sec["paragraphs"][0]) if sec["paragraphs"] else ""
        second_p = render_inline_md(sec["paragraphs"][1]) if len(sec["paragraphs"]) > 1 else ""

        fact_items = []
        for k in sec["bullet_order"]:
            if k in ("Takeaway", "Speaker note"):
                continue
            fact_items.append(f'<li><strong>{esc(k)}:</strong> {render_inline_md(sec["bullets"][k])}</li>')
        facts_ul = f'<ul class="fact-list">{"".join(fact_items)}</ul>' if fact_items else ""

        takeaway = render_inline_md(sec["bullets"].get("Takeaway", ""))
        speaker = render_inline_md(sec["bullets"].get("Speaker note", ""))
        svg_plate = build_svg_for_slide(idx)

        slides_html.append(f"""    <section class="slide{active}" data-idx="{i}">
      <div class="s-meta">
        <span class="s2s-eyebrow">Slide {num} of {total:02d} · Trend 6B</span>
        <span class="s-tag">Hardware Root-of-Trust &amp; AI Security</span>
      </div>
      <hr class="double-rule">
      <h1>{esc(sec["title"])}</h1>
      <p class="subhead">{esc(sec["subhead"])}</p>
      <div class="why-q"><strong>Why-Question:</strong> {render_inline_md(sec["why_q"])}</div>
      <div class="slide-grid">
        <div class="slide-copy">
          <p class="lead-p">{lead_p}</p>
          {f'<p class="lead-p">{second_p}</p>' if second_p else ''}
          {facts_ul}
        </div>
        <div class="slide-visual">
          {svg_plate}
        </div>
      </div>
      <div class="exec-strip"><strong>Takeaway:</strong> {takeaway}</div>
      <aside class="notes"><strong>Speaker Note:</strong> {speaker}</aside>
    </section>""")

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Trend 6B · Hardware Root-of-Trust and AI Security · Keynote Deck</title>
  <link rel="stylesheet" href="../s2s/kit/s2s-tokens.css">
  <script defer src="../s2s/kit/s2s-jump.js"></script>
  <style>
{FONT_CSS}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; min-height:48px; padding:6px 16px; display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; letter-spacing:0.01em; color:#f4ede1; text-decoration:none; }}
    .ctrls {{ display:flex; align-items:center; gap:6px; flex-wrap:wrap; }}
    .ctrls a, .ctrls button, .ctrls select {{ font-family:var(--s2s-mono); color:#f4ede1; background:transparent; border:1px solid #6b5b4f; border-radius:var(--s2s-radius); padding:4px 8px; font-size:0.74rem; text-decoration:none; cursor:pointer; }}
    .ctrls a:hover, .ctrls button:hover {{ border-color:#e3b98f; color:#e3b98f; }}
    .ctrls button.on {{ background:var(--s2s-rust); border-color:var(--s2s-rust); color:#fbf8f2; }}
    .ctrls select {{ background:var(--s2s-espresso); max-width:190px; }}
    .prog-track {{ height:3px; background:#473d35; width:100%; }}
    .prog-fill {{ height:3px; background:var(--s2s-rust); width:8.3%; transition:width 0.2s var(--s2s-ease); }}
    .stage {{ max-width:1180px; margin:18px auto; padding:0 16px 40px; }}
    .slide {{ display:none; background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-top:4px solid var(--s2s-rust); border-radius:var(--s2s-radius); padding:22px 26px; min-height:600px; box-shadow:0 10px 26px -12px var(--s2s-plate-shadow); }}
    .slide.active {{ display:flex; flex-direction:column; justify-content:space-between; }}
    .stage.grid-mode {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:16px; max-width:1360px; }}
    .stage.grid-mode .slide {{ display:flex; flex-direction:column; min-height:auto; cursor:pointer; }}
    .stage.grid-mode .slide-grid {{ grid-template-columns:1fr; }}
    .s2s-eyebrow {{ text-transform:none; }}
    .s-meta {{ display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; color:var(--s2s-muted); }}
    .s-tag {{ font-family:var(--s2s-mono); font-size:0.72rem; background:var(--s2s-sand); color:var(--s2s-ink); padding:2px 9px; border-radius:999px; }}
    .double-rule {{ border:none; border-top:1px solid var(--s2s-line); border-bottom:1px solid var(--s2s-line); height:3px; margin:7px 0 11px; }}
    h1 {{ margin:0 0 6px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.32rem,2.3vw,1.88rem); color:var(--s2s-ink); line-height:1.18; }}
    .subhead {{ margin:0 0 10px; font-family:var(--s2s-serif); font-style:italic; font-size:0.98rem; color:var(--s2s-muted); line-height:1.4; }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:8px 12px; border-radius:4px; font-size:0.88rem; margin-bottom:14px; color:var(--s2s-ink); }}
    .slide-grid {{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.12fr); gap:20px; align-items:start; flex:1; }}
    .slide-copy {{ font-size:0.9rem; line-height:1.5; }}
    .lead-p {{ margin:0 0 10px; color:var(--s2s-ink); }}
    .fact-list {{ margin:8px 0 0; padding-left:18px; display:flex; flex-direction:column; gap:6px; font-size:0.86rem; color:var(--s2s-ink); }}
    .slide-visual {{ width:100%; }}
    .s2s-plate {{ width:100%; height:auto; display:block; border-radius:8px; }}
    .exec-strip {{ margin-top:14px; padding:9px 13px; background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); border-radius:4px; font-size:0.88rem; color:var(--s2s-ink); }}
    .notes {{ display:none; margin-top:10px; padding:10px 12px; background:var(--s2s-page); border:1px dashed var(--s2s-line); border-radius:var(--s2s-radius); font-size:0.82rem; color:var(--s2s-muted); }}
    body.show-notes .notes {{ display:block; }}
    .foot-note {{ max-width:1180px; margin:0 auto 24px; padding:0 16px; font-family:var(--s2s-mono); font-size:0.74rem; color:var(--s2s-muted); display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; }}
    @media (max-width:860px) {{ .slide-grid {{ grid-template-columns:1fr; }} .slide {{ padding:16px; min-height:auto; }} }}
    @media print {{ .topbar, .prog-track, .foot-note {{ display:none; }} .slide {{ display:block !important; page-break-after:always; min-height:auto; box-shadow:none; margin-bottom:16px; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 6B Keynote</a>
    <nav class="ctrls" aria-label="Deck controls">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a href="trend-6b-brief.html">Full Brief</a>
      <select id="jumpSel" aria-label="Jump to slide">
        {"".join(options_html)}
      </select>
      <button id="prevBtn" type="button" aria-label="Previous slide">&larr;</button>
      <button id="nextBtn" type="button" aria-label="Next slide">&rarr;</button>
      <button id="notesBtn" type="button">Notes</button>
      <button id="gridBtn" type="button">Grid</button>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <div class="prog-track"><div class="prog-fill" id="progFill"></div></div>
  <main class="stage" id="stage">
{chr(10).join(slides_html)}
  </main>
  <footer class="foot-note">
    <span>Draft awaiting human meaning review · Claims gated</span>
    <span>Keys: Left / Right arrows to move · N for speaker notes · G for grid</span>
  </footer>
  <script>
    (function () {{
      var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
      var sel = document.getElementById('jumpSel');
      var fill = document.getElementById('progFill');
      var stage = document.getElementById('stage');
      var notesBtn = document.getElementById('notesBtn');
      var gridBtn = document.getElementById('gridBtn');
      var cur = 0;

      function show(idx) {{
        cur = Math.max(0, Math.min(slides.length - 1, idx));
        slides.forEach(function (s, i) {{ s.classList.toggle('active', i === cur); }});
        sel.value = String(cur);
        fill.style.width = (((cur + 1) / slides.length) * 100).toFixed(1) + '%';
        if (window.history && window.history.replaceState) {{
          window.history.replaceState(null, '', '#slide-' + (cur + 1));
        }}
      }}

      var m = (window.location.hash || '').match(/slide-(\\d+)/);
      if (m) show(parseInt(m[1], 10) - 1); else show(0);

      document.getElementById('prevBtn').addEventListener('click', function () {{ show(cur - 1); }});
      document.getElementById('nextBtn').addEventListener('click', function () {{ show(cur + 1); }});
      sel.addEventListener('change', function () {{ show(parseInt(sel.value, 10)); }});
      notesBtn.addEventListener('click', function () {{
        document.body.classList.toggle('show-notes');
        notesBtn.classList.toggle('on', document.body.classList.contains('show-notes'));
      }});
      gridBtn.addEventListener('click', function () {{
        stage.classList.toggle('grid-mode');
        gridBtn.classList.toggle('on', stage.classList.contains('grid-mode'));
      }});
      slides.forEach(function (s, i) {{
        s.addEventListener('click', function () {{
          if (stage.classList.contains('grid-mode')) {{
            stage.classList.remove('grid-mode');
            gridBtn.classList.remove('on');
            show(i);
          }}
        }});
      }});
      document.addEventListener('keydown', function (e) {{
        if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT' || e.target.tagName === 'TEXTAREA')) return;
        if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {{ e.preventDefault(); show(cur + 1); }}
        else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); show(cur - 1); }}
        else if (e.key === 'Home') {{ e.preventDefault(); show(0); }}
        else if (e.key === 'End') {{ e.preventDefault(); show(slides.length - 1); }}
        else if (e.key.toLowerCase() === 'n') {{ notesBtn.click(); }}
        else if (e.key.toLowerCase() === 'g') {{ gridBtn.click(); }}
      }});
    }})();
  </script>
</body>
</html>
"""


def build_brief_html(data: dict[str, Any]) -> str:
    toc_links: list[str] = []
    sec_cards: list[str] = []

    for sec in data["sections"]:
        num = sec["num"]
        idx = sec["idx"]
        anchor = f"sec-{num}"
        toc_links.append(f'<a href="#{anchor}"><span>{num}</span> {esc(sec["title"])}</a>')

        paras_html = "".join(f'<p>{render_inline_md(p)}</p>' for p in sec["paragraphs"])
        buls_html = []
        for k in sec["bullet_order"]:
            if k == "Speaker note":
                continue
            cls = ' class="takeaway-row"' if k == "Takeaway" else ""
            buls_html.append(f'<li{cls}><strong>{esc(k)}:</strong> {render_inline_md(sec["bullets"][k])}</li>')
        svg_plate = build_svg_for_slide(idx)

        sec_cards.append(f"""    <article class="brief-sec" id="{anchor}">
      <div class="b-meta">
        <span class="s2s-eyebrow">Section {num} of 12</span>
        <a class="slide-jump" href="trend-6b-deck.html#slide-{idx}">Open Slide {num} &rarr;</a>
      </div>
      <h2>{esc(sec["title"])}</h2>
      <p class="b-subhead">{esc(sec["subhead"])}</p>
      <div class="why-q"><strong>Why-Question:</strong> {render_inline_md(sec["why_q"])}</div>
      <div class="b-figure">{svg_plate}</div>
      <div class="b-prose">{paras_html}</div>
      <ul class="b-facts">{"".join(buls_html)}</ul>
    </article>""")

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Trend 6B · Hardware Root-of-Trust and AI Security · Executive Brief</title>
  <link rel="stylesheet" href="../s2s/kit/s2s-tokens.css">
  <script defer src="../s2s/kit/s2s-jump.js"></script>
  <style>
{FONT_CSS}
    * {{ box-sizing:border-box; }}
    html, body {{ margin:0; padding:0; background:var(--s2s-page); color:var(--s2s-ink); font-family:var(--s2s-sans); overflow-x:hidden; }}
    .topbar {{ background:var(--s2s-espresso); color:#f4ede1; min-height:48px; padding:6px 16px; display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; }}
    .topbar .brand {{ font-family:var(--s2s-serif); font-size:1rem; color:#f4ede1; text-decoration:none; }}
    .ctrls {{ display:flex; align-items:center; gap:6px; flex-wrap:wrap; }}
    .ctrls a, .ctrls button {{ font-family:var(--s2s-mono); color:#f4ede1; background:transparent; border:1px solid #6b5b4f; border-radius:var(--s2s-radius); padding:4px 9px; font-size:0.74rem; text-decoration:none; cursor:pointer; }}
    .ctrls a:hover, .ctrls button:hover {{ border-color:#e3b98f; color:#e3b98f; }}
    .ctrls a.primary {{ background:var(--s2s-rust); border-color:var(--s2s-rust); color:#fbf8f2; }}
    .hero {{ max-width:960px; margin:24px auto 16px; padding:24px 28px; background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-top:4px solid var(--s2s-rust); border-radius:var(--s2s-radius); }}
    .hero h1 {{ margin:6px 0 8px; font-family:var(--s2s-serif); font-weight:400; font-size:clamp(1.6rem,3vw,2.25rem); line-height:1.15; }}
    .hero p {{ margin:0 0 12px; color:var(--s2s-muted); font-size:1rem; line-height:1.45; }}
    .gate-pill {{ display:inline-block; font-family:var(--s2s-mono); font-size:0.74rem; background:var(--s2s-sand); color:var(--s2s-rust); padding:4px 10px; border-radius:4px; border:1px dashed var(--s2s-rust); }}
    .layout {{ max-width:960px; margin:0 auto 48px; padding:0 16px; }}
    .toc {{ background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-radius:var(--s2s-radius); padding:16px 20px; margin-bottom:20px; }}
    .s2s-eyebrow {{ text-transform:none; }}
    .toc-title {{ font-family:var(--s2s-mono); font-size:0.78rem; color:var(--s2s-rust); letter-spacing:0.06em; margin:0 0 10px; }}
    .toc-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:6px 16px; }}
    .toc-grid a {{ color:var(--s2s-ink); text-decoration:none; font-size:0.86rem; padding:4px 0; border-bottom:1px solid var(--s2s-sand); display:block; }}
    .toc-grid a:hover {{ color:var(--s2s-rust); }}
    .toc-grid a span {{ font-family:var(--s2s-mono); color:var(--s2s-rust); margin-right:6px; font-size:0.78rem; }}
    .brief-sec {{ background:var(--s2s-paper); border:var(--s2s-line-w) solid var(--s2s-line); border-radius:var(--s2s-radius); padding:22px 26px; margin-bottom:20px; }}
    .b-meta {{ display:flex; justify-content:space-between; align-items:center; gap:8px; color:var(--s2s-muted); margin-bottom:6px; }}
    .slide-jump {{ font-family:var(--s2s-mono); font-size:0.74rem; color:var(--s2s-rust); text-decoration:none; }}
    .slide-jump:hover {{ text-decoration:underline; }}
    .brief-sec h2 {{ margin:0 0 6px; font-family:var(--s2s-serif); font-weight:400; font-size:1.45rem; line-height:1.2; }}
    .b-subhead {{ margin:0 0 12px; font-family:var(--s2s-serif); font-style:italic; color:var(--s2s-muted); font-size:0.98rem; }}
    .why-q {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-espresso); padding:8px 12px; border-radius:4px; font-size:0.9rem; margin-bottom:14px; }}
    .b-figure {{ max-width:680px; margin:14px auto; }}
    .s2s-plate {{ width:100%; height:auto; display:block; border-radius:8px; }}
    .b-prose p {{ font-size:0.96rem; line-height:1.6; margin:0 0 12px; }}
    .b-facts {{ margin:12px 0 0; padding:0; list-style:none; display:flex; flex-direction:column; gap:8px; }}
    .b-facts li {{ background:var(--s2s-page); border:1px solid var(--s2s-line); border-radius:4px; padding:8px 12px; font-size:0.88rem; line-height:1.45; }}
    .b-facts li.takeaway-row {{ background:var(--s2s-sand); border-left:3px solid var(--s2s-rust); }}
    @media (max-width:640px) {{ .hero, .brief-sec {{ padding:16px; }} }}
    @media print {{ .topbar {{ display:none; }} .brief-sec {{ break-inside:avoid; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="brand" href="../index.html">Sense-to-Silicon · Trend 6B Executive Brief</a>
    <nav class="ctrls" aria-label="Brief navigation">
      <a href="../index.html">Atlas Hub</a>
      <a href="index.html">Trends</a>
      <a href="../master-keynote.html">Master Keynote</a>
      <a class="primary" href="trend-6b-deck.html">Open 12-Slide Deck</a>
      <button onclick="window.print()" type="button">Print</button>
    </nav>
  </header>
  <section class="hero">
    <div class="s2s-eyebrow" style="color:var(--s2s-rust);">Research Dossier · Trend 6B</div>
    <h1>Hardware Root-of-Trust and AI Security</h1>
    <p>How encrypted graphics-chip enclaves, hardware-signed origin records, and verifiable execution proofs replace fragile privacy promises and pixel watermarks.</p>
    <span class="gate-pill">Draft awaiting human meaning review · Claims gated</span>
  </section>
  <main class="layout">
    <nav class="toc" aria-label="Sections">
      <div class="toc-title">Twelve Plain-English Sections</div>
      <div class="toc-grid">{"".join(toc_links)}</div>
    </nav>
{chr(10).join(sec_cards)}
  </main>
</body>
</html>
"""


def main() -> None:
    data = parse_dossier(SRC_MD)
    OUT_DECK.parent.mkdir(parents=True, exist_ok=True)
    OUT_DECK.write_text(build_deck_html(data), encoding="utf-8")
    OUT_BRIEF.write_text(build_brief_html(data), encoding="utf-8")
    print(f"Wrote {OUT_DECK} ({OUT_DECK.stat().st_size:,} bytes)")
    print(f"Wrote {OUT_BRIEF} ({OUT_BRIEF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
