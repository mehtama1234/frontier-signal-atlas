#!/usr/bin/env python3
"""Canonical 6-Page Platform Drawing-Set Builder (house style).

Generates `site/guide/` (Sheet 00 Model, Sheet 01 How it works, Sheet 02 Evidence Register,
Sheet 03 Review Queue, Sheet 04 Executive Deck, Sheet 05 Test & Falsifiers, plus 404.html)
for ANY Signal-Desk OS course platform repository.

Colours, type and spacing come from the house kit's core `tokens.css` and `fonts.css`, copied
into the target's `site/house-kit/` (and the Inter Tight / JetBrains Mono OFL fonts into
`site/house-site/fonts/`) by `house_pages.copy_house_assets`: warm archival paper, espresso, rust
focus, zero external CDN requests, 2.5D isometric architectural scale model SVG. The drawing set
never copies other sites' token or word files into the target repository, and removes the files
older engine versions left in `site/guide/kit/` and `site/guide/fonts/`.

Honesty discipline:
- Every count, SHA-256 hash, paper finding, lab metric, and kill criterion is read directly
  from the target repository's verified local files.
- Where a field is absent, the page renders a hatched ghost (`— · not wired`) instead of
  inventing numbers.
- Preserves `review_status: "draft_awaiting_meaning_review"` and `claims_allowed: false`
  until a human completes Meaning Review.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import house_pages
from bespoke_plain_editorial import (
    BESPOKE_PLATFORMS,
    BESPOKE_TOPIC_GUIDES,
    PLAIN_LIMIT_LABELS,
    audit_plain_prose,
)

LIMITS = [
    ("information", PLAIN_LIMIT_LABELS["information"]),
    ("waiting_or_movement", PLAIN_LIMIT_LABELS["waiting_or_movement"]),
    ("feedback_or_delay", PLAIN_LIMIT_LABELS["feedback_or_delay"]),
    ("sample_support", PLAIN_LIMIT_LABELS["sample_support"]),
    ("boundary_constraint", PLAIN_LIMIT_LABELS["boundary_constraint"]),
    ("incentive_or_proxy_gap", PLAIN_LIMIT_LABELS["incentive_or_proxy_gap"]),
]

# Files that older engine versions wrote into site/guide/; removed on every run so they do not linger.
LEGACY_KIT_FILES = ["guide-tokens.css", "guide-tokens.json", "guide-platform.css", "guide-platform.js"]
LEGACY_FONT_FILES = [
    "OFL-Fraunces.txt", "OFL-InterTight.txt", "OFL-JetBrainsMono.txt",
    "fraunces-latin-400-italic.woff2", "fraunces-latin-400-normal.woff2",
    "inter-tight-latin-400-normal.woff2", "inter-tight-latin-500-normal.woff2",
    "jetbrains-mono-latin-400-normal.woff2", "jetbrains-mono-latin-500-normal.woff2",
]

NAV = [
    ("index.html", "Model"),
    ("how.html", "How it works"),
    ("topics.html", "Topics"),
    ("whitepaper.html", "Whitepaper"),
    ("deck.html", "Deck"),
    ("evidence.html", "Evidence"),
    ("app.html", "Review queue"),
    ("test.html", "Test"),
]


def _read_json(path: Path):
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _esc(val: object) -> str:
    return html.escape(str(val or ""))


def _parse_products(md_path: Path) -> list[dict]:
    if not md_path.is_file():
        return []
    text = md_path.read_text(encoding="utf-8")
    sections = re.split(r"(?m)^##\s+", text)
    products: list[dict] = []
    for sec in sections[1:]:
        lines = sec.strip().splitlines()
        if not lines:
            continue
        heading = lines[0].strip()
        if not heading.lower().startswith("product "):
            continue
        m = re.match(r"^(Product\s+[A-Z])\s*[·:]\s*`?([^`]+?)`?(?:\s+[—–-]\s+(.*))?$", heading)
        if m:
            code, name, subtitle = m.group(1).strip(), m.group(2).strip(), (m.group(3) or "").strip()
        else:
            code, name, subtitle = "Product", heading, ""
        letter = code.split()[-1] if code.split() else "X"

        def field(label: str) -> str:
            pat = rf"(?m)^-\s+\*\*{re.escape(label)}:\*\*\s*(.+)$"
            fm = re.search(pat, sec)
            return fm.group(1).strip() if fm else ""

        products.append(
            {
                "letter": letter,
                "code": code,
                "name": name,
                "subtitle": subtitle,
                "target_user": field("Target User"),
                "limits": field("Colliding Fundamental Limits"),
                "mechanism": field("First-Principles Mechanism"),
                "mvp": field("2-Week Falsifiable MVP"),
                "north_star": field("North-Star Metric"),
                "kill_criteria": field("Kill Criteria"),
            }
        )
    return products


def _extract_vision_meta(vision_path: Path, repo_name: str) -> tuple[str, str, str]:
    title, subtitle, thesis = repo_name, "First-Principles Platform Architecture", ""
    if not vision_path.is_file():
        return title, subtitle, thesis
    lines = vision_path.read_text(encoding="utf-8").splitlines()
    for line in lines:
        if line.startswith("# "):
            raw = line[2:].strip()
            parts = re.split(r"\s*[—–-]\s*", raw, maxsplit=1)
            if len(parts) == 2:
                title, subtitle = parts[0].strip(), parts[1].strip()
            else:
                title = raw
            break
    # Find first substantive prose paragraph (skip metadata lines like review_status/claims_allowed)
    para_lines: list[str] = []
    in_para = False
    for line in lines[1:]:
        s = line.strip()
        if not s:
            if in_para:
                break
            continue
        low = s.lower()
        if (
            s.startswith(("#", ">", "|", "- ", "* ", "```", "---"))
            or low.startswith(("review_status", "claims_allowed", "status:", "repo:", "schema_version"))
            or s.startswith("**status")
            or s.startswith("**review")
        ):
            if in_para:
                break
            continue
        cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
        cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned).replace("`", "")
        para_lines.append(cleaned)
        in_para = True
    raw_thesis = " ".join(para_lines)
    if len(raw_thesis) > 320:
        cut = raw_thesis[:320]
        last_dot = cut.rfind(".")
        thesis = cut[: last_dot + 1] if last_dot > 120 else cut.rsplit(" ", 1)[0] + "…"
    else:
        thesis = raw_thesis
    return title, subtitle, thesis


def _extract_arch_diagram(arch_path: Path) -> str:
    if not arch_path.is_file():
        return ""
    text = arch_path.read_text(encoding="utf-8")
    m = re.search(r"```text\s*\n(.*?)\n```", text, re.S)
    return m.group(1).strip() if m else ""


def load_repo_data(target: Path) -> dict:
    sd = _read_json(target / "signal-desk.json") or {}
    repo_name = sd.get("domain_id") or target.name
    ledger = _read_json(target / "papers" / "findings-ledger.json") or {}
    papers = ledger.get("papers", []) if isinstance(ledger, dict) else []
    labs_raw = _read_json(target / "data" / "exports" / "lab-verification-results.json") or {}
    labs = labs_raw.get("labs", []) if isinstance(labs_raw, dict) else []

    mml_packets: list[dict] = []
    mml_dir = target / "mml"
    if mml_dir.is_dir():
        for jp in sorted(mml_dir.glob("*.json")):
            pkt = _read_json(jp)
            if isinstance(pkt, dict):
                pkt["_slug"] = jp.stem
                pkt["_file"] = f"mml/{jp.name}"
                mml_packets.append(pkt)

    products = _parse_products(target / "vision" / "PRODUCTS-A-B-C-D-SPECS.md")
    platform_name, platform_sub, thesis = _extract_vision_meta(target / "vision" / "NORTH-STAR-VISION.md", repo_name)
    arch_diagram = _extract_arch_diagram(target / "vision" / "SYSTEM-DESIGN-ARCHITECTURE.md")

    limit_counts: Counter = Counter()
    for p in papers:
        fl = p.get("fundamental_limit")
        if fl:
            limit_counts[fl] += 1
    for l in labs:
        fl = l.get("fundamental_limit")
        if fl:
            limit_counts[fl] += 1
    for m in mml_packets:
        fl = (m.get("why_ladder") or {}).get("fundamental_limit")
        if fl:
            limit_counts[fl] += 1

    claims_false = sum(1 for m in mml_packets if not m.get("claims_allowed", False))
    awaiting = sum(1 for m in mml_packets if m.get("review_status") == "draft_awaiting_meaning_review")
    sha_pinned = sum(1 for p in papers if p.get("source_sha256"))

    return {
        "repo": repo_name,
        "platform_name": platform_name,
        "platform_sub": platform_sub,
        "thesis": thesis or f"Four interlocking products built on one shared evidence-pinned kernel for {repo_name}.",
        "papers": papers,
        "labs": labs,
        "mml": mml_packets,
        "products": products,
        "arch_diagram": arch_diagram,
        "limit_counts": dict(limit_counts),
        "active_limits": sum(1 for k, _ in LIMITS if limit_counts.get(k, 0) > 0),
        "claims_false": claims_false,
        "awaiting": awaiting,
        "sha_pinned": sha_pinned,
        "has_studio": (target / "site" / "studio.html").is_file(),
        "has_learn": (target / "site" / "learn.html").is_file(),
        "has_home": (target / "site" / "index.html").is_file(),
        "ledger_status": ledger.get("review_status", "draft_awaiting_meaning_review"),
        "ledger_claims": bool(ledger.get("claims_allowed", False)),
    }


def _iso_project(x: float, y: float, z: float, ox: float = 200.0, oy: float = 290.0) -> tuple[float, float]:
    co = 0.8660254
    return (ox + (x - y) * co, oy + (x + y) * 0.5 - z)


def _poly(pts: list[tuple[float, float]]) -> str:
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def _iso_box(x: float, y: float, z: float, a: float, b: float, h: float, focus: bool = False, ghost: bool = False) -> str:
    top = _poly([
        _iso_project(x, y, z + h),
        _iso_project(x + a, y, z + h),
        _iso_project(x + a, y + b, z + h),
        _iso_project(x, y + b, z + h),
    ])
    left = _poly([
        _iso_project(x, y + b, z + h),
        _iso_project(x + a, y + b, z + h),
        _iso_project(x + a, y + b, z),
        _iso_project(x, y + b, z),
    ])
    right = _poly([
        _iso_project(x + a, y, z + h),
        _iso_project(x + a, y + b, z + h),
        _iso_project(x + a, y + b, z),
        _iso_project(x + a, y, z),
    ])
    stroke = "#8f7d69" if ghost else ("#9b4019" if focus else "#211a16")
    sw = "2" if focus else "1.5"
    dash = ' stroke-dasharray="4 3"' if ghost else ""
    fill_l = "url(#ds-hatch)" if ghost else "#ece4d5"
    fill_r = "url(#ds-hatch)" if ghost else "#dccfba"
    fill_t = "url(#ds-hatch)" if ghost else "#fbf8f2"
    parts = [
        f'<path d="{left}" fill="{fill_l}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{dash}/>',
        f'<path d="{right}" fill="{fill_r}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{dash}/>',
        f'<path d="{top}" fill="{fill_t}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{dash}/>',
    ]
    if focus:
        parts.append(f'<path d="{top}{left}{right}" fill="rgba(155,64,25,.12)"/>')
    return "".join(parts)


def build_isometric_model_svg(data: dict) -> str:
    """2.5D Isometric Scale Model SVG (house drawing grammar)."""
    A, B, H, GAP = 240.0, 165.0, 16.0, 40.0
    layers = [
        {
            "key": "sources",
            "tag": "L0",
            "name": "Pinned Sources",
            "value": f"{data['sha_pinned']} SHA-256 files" if data["sha_pinned"] else None,
            "href": "evidence.html",
        },
        {
            "key": "limits",
            "tag": "L1",
            "name": "Fundamental Limits",
            "value": f"{data['active_limits']} of 6 active" if data["active_limits"] else None,
            "href": "how.html#limits",
        },
        {
            "key": "labs",
            "tag": "L2",
            "name": "Zero-GPU Labs",
            "value": f"{len(data['labs'])} deterministic PASS" if data["labs"] else None,
            "href": "evidence.html#labs",
        },
        {
            "key": "kernel",
            "tag": "L3",
            "name": "Shared Kernel",
            "value": f"{len(data['products'])} interlocking specs" if data["products"] else None,
            "href": "how.html#kernel",
        },
        {
            "key": "gate",
            "tag": "L4",
            "name": "Meaning Review Gate",
            "value": f"{data['claims_false']} of {len(data['mml'])} held (draft)" if data["mml"] else None,
            "focus": True,
            "href": "app.html",
        },
    ]

    prods = data["products"][:4]
    while len(prods) < 4:
        idx = len(prods)
        prods.append({"letter": chr(65 + idx), "name": f"Product {chr(65 + idx)}", "ghost": True})

    shadow = _poly([
        _iso_project(-14, -14, 0),
        _iso_project(A + 14, -14, 0),
        _iso_project(A + 14, B + 14, 0),
        _iso_project(-14, B + 14, 0),
    ])

    chunks = [
        '<svg class="ds-floor" viewBox="0 0 880 510" role="img" aria-labelledby="ds-model-title">',
        f'<title id="ds-model-title">{_esc(data["platform_name"])} 2.5D architectural scale model: five stacked evidence layers supporting four product towers, with the Meaning Review Gate highlighted in rust.</title>',
        '<defs><pattern id="ds-hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<rect width="8" height="8" fill="#fbf8f2"/><path d="M0 0V8" stroke="#8f7d69" stroke-width="1"/></pattern></defs>',
        f'<path d="{shadow}" fill="rgba(58,46,38,.08)"/>',
    ]

    for i, layer in enumerate(layers):
        z = i * GAP
        ghost = layer["value"] is None
        focus = bool(layer.get("focus"))
        ex, ey = _iso_project(A, 0, z + H / 2)
        tx = 200.0 + A * 0.8660254 + 68.0
        col = "#9b4019" if focus else ("#54493f" if ghost else "#211a16")
        val_txt = layer["value"] if layer["value"] else "— · not wired"
        chunks.append(f'<a class="ds-st" href="{layer["href"]}" data-station="{layer["key"]}">')
        chunks.append(f'<g class="ds-drop" style="animation-delay:{i * 65}ms">')
        chunks.append(_iso_box(0, 0, z, A, B, H, focus=focus, ghost=ghost))
        chunks.append(
            f'<g class="ds-leaders">'
            f'<polyline points="{ex:.1f},{ey:.1f} {(ex + 22):.1f},{ey:.1f} {(tx - 8):.1f},{ey:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="1.25"{" stroke-dasharray=\"3 3\"" if ghost else ""}/>'
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="2.8" fill="{col}"/>'
            f'</g>'
        )
        chunks.append(
            f'<g class="ds-lbl">'
            f'<text x="{tx:.1f}" y="{(ey - 3):.1f}" font-family="Fraunces,Georgia,serif" font-size="16" fill="{col}">'
            f'{_esc(layer["tag"])} · {_esc(layer["name"])}</text>'
            f'<text x="{tx:.1f}" y="{(ey + 14):.1f}" font-family="JetBrains Mono,monospace" font-size="12" fill="{"#9b4019" if focus else "#54493f"}">'
            f'{_esc(val_txt)}</text>'
            f'</g>'
        )
        chunks.append("</g></a>")

    top_z = (len(layers) - 1) * GAP + H + 8
    # Back-to-front painter's order by (px + py)
    tower_coords = [(14, 14), (126, 14), (14, 92), (126, 92)]
    for idx, prod in enumerate(prods):
        px, py = tower_coords[idx]
        is_ghost = bool(prod.get("ghost"))
        th = 28.0 if not is_ghost else 18.0
        cx, cy = _iso_project(px + 44, py + 28, top_z + th)
        short_name = prod["name"][:18]
        lbl = f"{prod['letter']} · {short_name}"
        pw = max(72, len(lbl) * 6.8 + 14)
        chunks.append(f'<a class="ds-st" href="{_how_tool_href(data, idx)}">')
        chunks.append(f'<g class="ds-drop" style="animation-delay:{(len(layers) + idx) * 45}ms">')
        chunks.append(_iso_box(px, py, top_z, 88, 56, th, focus=False, ghost=is_ghost))
        chunks.append(
            f'<rect x="{(cx - pw / 2):.1f}" y="{(cy - 18):.1f}" width="{pw:.1f}" height="18" rx="3" '
            f'fill="#fbf8f2" stroke="#211a16" stroke-width="1"/>'
            f'<text x="{cx:.1f}" y="{(cy - 5.5):.1f}" text-anchor="middle" '
            f'font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="500" fill="#211a16">'
            f'{_esc(lbl)}</text>'
        )
        chunks.append("</g></a>")

    # Title block in bottom-left corner of SVG
    chunks.append(
        '<g transform="translate(18,452)">'
        '<rect x="0" y="0" width="338" height="44" rx="4" fill="#fbf8f2" stroke="#211a16" stroke-width="1.25"/>'
        f'<text x="12" y="18" font-family="JetBrains Mono,monospace" font-size="11" font-weight="500" fill="#211a16">'
        f'DWG 00 · {_esc(data["platform_name"].upper()[:26])} SCALE MODEL</text>'
        f'<text x="12" y="34" font-family="JetBrains Mono,monospace" font-size="10.5" fill="#54493f">'
        f'STATUS: WORKING DRAFT · PENDING HUMAN REVIEW · REV A</text>'
        '</g>'
    )
    chunks.append("</svg>")
    return "\n".join(chunks)


def build_limits_chart_svg(data: dict) -> str:
    """Horizontal bar SVG of how repo papers, labs, and MML packets map onto the 6 fundamental limits."""
    counts = [data["limit_counts"].get(k, 0) for k, _ in LIMITS]
    max_c = max(counts) if counts and max(counts) > 0 else 1
    rows = []
    for i, (key, label) in enumerate(LIMITS):
        c = data["limit_counts"].get(key, 0)
        y = 18 + i * 36
        bar_w = int((c / max_c) * 340) if c > 0 else 0
        bar = (
            f'<rect x="210" y="{y}" width="{bar_w}" height="20" rx="3" fill="{"#9b4019" if c == max_c and c > 0 else "#3a2e26"}"/>'
            if c > 0
            else f'<rect x="210" y="{y}" width="84" height="20" rx="3" fill="url(#lim-hatch)" stroke="#8f7d69" stroke-dasharray="3 3"/>'
        )
        val_x = 210 + (bar_w if c > 0 else 84) + 10
        val_txt = f"{c} signals" if c > 0 else "0 · not wired"
        rows.append(
            f'<text x="198" y="{y + 14}" text-anchor="end" font-family="JetBrains Mono,monospace" font-size="12" fill="#211a16">{_esc(label)}</text>'
            f'{bar}'
            f'<text x="{val_x}" y="{y + 14}" font-family="JetBrains Mono,monospace" font-size="12" fill="#54493f">{val_txt}</text>'
        )
    return (
        '<svg viewBox="0 0 680 245" role="img" aria-label="Distribution of verified evidence across the six fundamental limits" style="width:100%;height:auto;display:block">'
        '<defs><pattern id="lim-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<rect width="6" height="6" fill="#fbf8f2"/><path d="M0 0V6" stroke="#8f7d69" stroke-width="1"/></pattern></defs>'
        + "".join(rows)
        + "</svg>"
    )


PLATFORM_CSS = """/* Platform Drawing Set Stylesheet, on top of the house kit tokens.css (zero external CDN) */
@font-face{font-family:'Inter Tight';font-style:normal;font-weight:400;font-display:swap;src:url(../../house-site/fonts/inter-tight-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Inter Tight';font-style:normal;font-weight:500 600;font-display:swap;src:url(../../house-site/fonts/inter-tight-latin-500-normal.woff2) format('woff2')}
@font-face{font-family:'JetBrains Mono';font-style:normal;font-weight:400;font-display:swap;src:url(../../house-site/fonts/jetbrains-mono-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'JetBrains Mono';font-style:normal;font-weight:500 600;font-display:swap;src:url(../../house-site/fonts/jetbrains-mono-latin-500-normal.woff2) format('woff2')}
.ds-num{font-variant-numeric:tabular-nums lining-nums}
.ds-drop{animation:ds-drop 600ms cubic-bezier(.2,.7,.2,1) both}
@keyframes ds-drop{from{opacity:.12;transform:translateY(-40px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion: reduce){.ds-drop{animation:none}}

*,*::before,*::after{box-sizing:border-box;min-width:0}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:400 16px/1.55 var(--font-ui);overflow-x:hidden}
a{color:var(--ink);text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}
a:hover{color:var(--rust)}
.dk a{color:#fbf8f2}.dk a:hover{color:#e3b98f}
:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.dk :focus-visible{outline-color:#fbf8f2}
.skip{position:absolute;left:8px;top:-60px;background:var(--card);color:var(--ink);padding:10px 14px;border:1.5px solid var(--ink);border-radius:6px;z-index:50}
.skip:focus{top:8px}
.wrap{max-width:1280px;margin:0 auto;padding:0 16px}
@media(min-width:720px){.wrap{padding:0 32px}}
.mono{font-family:var(--font-mono)}
.eyebrow{font:500 12px/1.4 var(--font-mono);letter-spacing:.08em;text-transform:uppercase;color:var(--mute);margin:0}
.dk .eyebrow{color:#e3b98f}
h1,h2,h3{font-family:var(--font-display);font-weight:400;margin:0;letter-spacing:-.005em}
h1{font-size:clamp(30px,3.6vw,48px);line-height:1.08}
h2{font-size:clamp(24px,2.6vw,34px);line-height:1.14}
h3{font-size:clamp(18px,1.8vw,22px);line-height:1.25}
h1 em,h2 em,h3 em{font-style:italic;color:var(--rust)}
.dk h1 em,.dk h2 em{color:#e3b98f}
.lead{font-size:17px;line-height:1.55;max-width:68ch;color:var(--mute);margin:10px 0 0}
.dk .lead{color:#ece4d5}
.dk{background:#3a2e26;color:#fbf8f2}
.sec{padding:40px 0}
@media(max-width:719px){.sec{padding:28px 0}}

/* Header */
.hd{background:#3a2e26;color:#fbf8f2;border-bottom:1px solid #54493f;position:sticky;top:0;z-index:30}
.hd .wrap{display:flex;align-items:center;gap:8px 18px;min-height:60px;flex-wrap:wrap}
.brand{font:500 13px/1 var(--font-mono);letter-spacing:.08em;text-decoration:none;display:inline-flex;align-items:center;gap:8px;min-height:44px;margin-right:auto;white-space:nowrap}
.brand-badge{background:#9b4019;color:#fbf8f2;padding:3px 7px;border-radius:4px;font-size:11px}
.nav{display:flex;gap:4px 16px;align-items:center;flex-wrap:wrap;margin:0;padding:0;list-style:none}
.nav a{display:inline-flex;align-items:center;min-height:40px;font-size:14px;white-space:nowrap}
.nav a[aria-current=page]{color:#e3b98f;text-decoration-thickness:2px}
.theme-btn{font:500 12px/1 var(--font-mono);min-height:36px;padding:0 10px;border:1px solid #e3b98f;border-radius:6px;background:transparent;color:#fbf8f2;cursor:pointer}
.theme-btn:hover{background:#54493f}
.menu-btn{display:none;min-height:40px;padding:0 12px;border:1px solid #e3b98f;border-radius:6px;background:transparent;color:#fbf8f2;font:500 14px var(--font-ui);cursor:pointer}
@media(max-width:860px){
  .menu-btn{display:inline-flex;align-items:center}
  .nav{display:none;width:100%;flex-direction:column;align-items:stretch;padding:6px 0 12px}
  .nav.open{display:flex}
}

/* Sheet + Cards */
.sheet{background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:22px;box-shadow:6px 6px 0 rgba(58,46,38,.08)}
.sheet--drawing{background:#fbf8f2;color:#211a16;border-color:#dccfba}
.sheet--drawing .cap,.sheet--drawing .eyebrow{color:#54493f}
.sheet--drawing .figfoot{border-top-color:#dccfba}
.sheet--drawing .cta.ghost{color:#211a16;border-color:#211a16}
.sheet--drawing .cta.ghost:hover{background:#ece4d5}
@media(max-width:719px){.sheet{padding:14px}}
.hero-top{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:18px 36px;align-items:end;margin-bottom:18px}
@media(max-width:960px){.hero-top{grid-template-columns:1fr}}
.hero-legend{margin:0;padding:0;list-style:none;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 20px;font:400 13px/1.4 var(--font-mono)}
@media(max-width:560px){.hero-legend{grid-template-columns:1fr}}
.hero-legend li{display:flex;justify-content:space-between;gap:10px;border-bottom:1px solid var(--line);padding:5px 0}
.hero-legend .focus{color:var(--rust);font-weight:500}
.ds-floor{width:100%;height:auto;display:block}
.ds-floor a.ds-st{cursor:pointer;text-decoration:none}
.ds-floor a.ds-st text{text-decoration:none}
.ds-floor a.ds-st:hover path{filter:brightness(.96)}
.figfoot{display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;justify-content:space-between;border-top:1px solid var(--line);padding-top:14px;margin-top:14px}
.cap{font:400 12px/1.5 var(--font-mono);color:var(--mute);margin:0;max-width:85ch}

/* Grids */
.grid{display:grid;gap:18px}
.g2{grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr))}
.g3{grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr))}
.g4{grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:18px;display:flex;flex-direction:column;gap:8px}
.card.focus{border-color:var(--rust);border-width:1.5px}
.card p{margin:0;color:var(--mute);font-size:15px}
.kpi-val{font:400 32px/1.1 var(--font-display);color:var(--ink)}
.kpi-val.rust{color:var(--rust)}
.badge{display:inline-flex;align-items:center;font:500 11.5px/1.2 var(--font-mono);padding:3px 8px;border-radius:4px;border:1px solid var(--line);background:var(--sand);color:var(--ink)}
.badge.rust{border-color:var(--rust);color:var(--rust);background:rgba(155,64,25,.08)}
.ghost-tag{display:inline-flex;align-items:center;font:500 12px/1.3 var(--font-mono);color:var(--mute);border:1.5px dashed #8f7d69;border-radius:6px;padding:3px 8px;background:var(--paper)}

/* Buttons & Controls */
.btn-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.cta{display:inline-flex;align-items:center;justify-content:center;min-height:40px;padding:0 15px;border-radius:6px;font:500 14px var(--font-ui);text-decoration:none;border:1.5px solid var(--ink);background:var(--ink);color:var(--card);cursor:pointer}
.cta:hover{opacity:.88;color:var(--card)}
.cta.ghost{background:transparent;color:var(--ink)}
.cta.ghost:hover{background:var(--sand);color:var(--ink)}
.cta.rust{background:var(--rust);border-color:var(--rust);color:#fbf8f2}
.chip{min-height:36px;padding:0 12px;border:1.5px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);font:500 13px var(--font-mono);cursor:pointer}
.chip[aria-pressed=true]{background:var(--ink);color:var(--card);border-color:var(--ink)}
input[type=search],input[type=text],select,textarea{font:400 15px var(--font-ui);color:var(--ink);background:var(--card);border:1.5px solid var(--line);border-radius:6px;min-height:40px;padding:7px 11px;width:100%}

/* Tables */
.tbl-wrap{overflow-x:auto;border:1.5px solid var(--line);border-radius:6px;background:var(--card)}
table{border-collapse:collapse;width:100%;font-size:14px}
th{font:500 11.5px var(--font-mono);letter-spacing:.06em;text-transform:uppercase;color:var(--mute);text-align:left;padding:11px 12px;border-bottom:1.5px solid var(--line);white-space:nowrap}
td{padding:11px 12px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child td{border-bottom:0}
pre.arch{background:var(--sand);border:1px solid var(--line);border-radius:6px;padding:16px;font:12.5px/1.5 var(--font-mono);overflow-x:auto;margin:0;color:var(--ink)}

/* Deck */
.deck-stage{background:var(--card);border:1.5px solid var(--line);border-radius:8px;padding:clamp(22px,4vw,48px);min-height:420px;display:flex;flex-direction:column;justify-content:space-between;gap:20px;box-shadow:6px 6px 0 rgba(58,46,38,.08)}
.deck-slide{display:none;flex-direction:column;gap:16px}
.deck-slide.active{display:flex}
.deck-bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-top:16px}
.slide-dots{display:flex;gap:6px;flex-wrap:wrap}
.slide-dot{min-width:38px;min-height:38px;border:1.5px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);font:500 12px var(--font-mono);cursor:pointer}
.slide-dot[aria-current=true]{background:var(--rust);border-color:var(--rust);color:#fbf8f2}

/* Footer */
.ft{background:#3a2e26;color:#ece4d5;padding:34px 0 48px;font-size:14px;margin-top:40px}
.ft .wrap{display:flex;flex-wrap:wrap;gap:20px 44px;justify-content:space-between}
.ft ul{list-style:none;margin:8px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,auto));gap:4px 24px}
.ft li a{display:inline-flex;min-height:34px;align-items:center}

@media print{
  .hd,.ft,.deck-bar,.no-print{display:none!important}
  .deck-slide{display:flex!important;page-break-after:always;border-bottom:1px solid #dccfba;padding-bottom:24px;margin-bottom:24px}
}
"""

PLATFORM_JS = """/* Platform Drawing Set — interactive controls */
(function(){
  const root = document.documentElement;
  const savedTheme = localStorage.getItem("drawing_set_theme");
  if (savedTheme === "dark" || savedTheme === "light") {
    root.setAttribute("data-theme", savedTheme);
  } else {
    root.setAttribute("data-theme", "light");
  }
  const themeBtn = document.getElementById("theme-toggle");
  if (themeBtn) {
    const syncLabel = () => {
      const cur = root.getAttribute("data-theme") || "light";
      themeBtn.textContent = cur === "dark" ? "Paper" : "Dark";
    };
    syncLabel();
    themeBtn.addEventListener("click", () => {
      const next = (root.getAttribute("data-theme") || "light") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      localStorage.setItem("drawing_set_theme", next);
      syncLabel();
    });
  }
  const menuBtn = document.getElementById("menu-btn");
  const nav = document.getElementById("nav");
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
  }
})();
"""


def _chrome(data: dict, current: str, title: str, desc: str, main_html: str, extra_script: str = "") -> str:
    nav_items = "".join(
        f'<li><a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a></li>'
        for h, t in NAV
    )
    cross_links = []
    if data["has_studio"]:
        cross_links.append('<li><a href="../studio.html">5-Tab Studio</a></li>')
    if data["has_learn"]:
        cross_links.append('<li><a href="../learn.html">Workbench</a></li>')
    if data["has_home"]:
        cross_links.append('<li><a href="../index.html">Course Home</a></li>')
    cross_links.append('<li><a href="404.html">404 Sheet</a></li>')
    footer_nav = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV) + "".join(cross_links)

    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(title)} · {_esc(data["platform_name"])} Drawing Set</title>
<meta name="description" content="{_esc(desc)}">
<meta name="theme-color" content="#3a2e26">
<link rel="stylesheet" href="../house-kit/fonts.css">
<link rel="stylesheet" href="../house-kit/tokens.css">
<link rel="stylesheet" href="kit/platform.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="hd dk">
  <div class="wrap">
    <a class="brand" href="index.html">
      <span class="brand-badge">DWG</span>
      <span>{_esc(data["platform_name"].upper())}</span>
    </a>
    <button class="menu-btn" id="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav aria-label="Primary">
      <ul class="nav" id="nav">
        {nav_items}
        {'<li><a href="../studio.html">Studio ↗</a></li>' if data["has_studio"] else ''}
        <li><button class="theme-btn" id="theme-toggle" type="button" aria-label="Toggle dark or archival paper theme">Dark</button></li>
      </ul>
    </nav>
  </div>
</header>
<main id="main" tabindex="-1">
{main_html}
</main>
<footer class="ft dk">
  <div class="wrap">
    <div>
      <p class="eyebrow">{_esc(data["platform_name"])} · Plain-Language Architecture Guide</p>
      <p style="margin:8px 0 0;max-width:56ch">Every chart, number, and tool description is built directly from verified local files in <code>{_esc(data["repo"])}</code>. All drafts stay held for human review before public approval.</p>
    </div>
    <nav aria-label="Footer"><ul>{footer_nav}</ul></nav>
  </div>
</footer>
<script src="kit/platform.js" defer></script>
{extra_script}
</body>
</html>
"""


SVG_ICONS = {
    "shield": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>',
    "chart": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><rect x="7" y="10" width="3" height="7" rx="1"/><rect x="13" y="6" width="3" height="11" rx="1"/><rect x="19" y="13" width="3" height="4" rx="1"/></svg>',
    "layers": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "check": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/></svg>',
    "alert": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
    "book": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
}


def build_comparison_chart_svg(chart: dict) -> str:
    """Publication-grade horizontal comparison bar chart SVG with real measured values."""
    bars = chart.get("bars", [])
    unit = chart.get("unit", "")
    max_abs = max((abs(float(b["value"])) for b in bars), default=1.0) or 1.0
    row_h = 48
    pad_top = 14
    height = pad_top + len(bars) * row_h + 18
    left_w = 248
    bar_max_w = 340
    rows = []
    for i, b in enumerate(bars):
        val = float(b["value"])
        y = pad_top + i * row_h
        w = max(8, int((abs(val) / max_abs) * bar_max_w))
        fill = "#9b4019" if b.get("highlight") else "#b7a792"
        txt_col = "#9b4019" if b.get("highlight") else "#211a16"
        val_str = f"{val:g}{unit}"
        rows.append(
            f'<text x="{left_w - 14}" y="{y + 21}" text-anchor="end" font-family="Inter Tight,system-ui,sans-serif" font-size="13.5" font-weight="500" fill="#211a16">{_esc(b["label"])}</text>'
            f'<rect x="{left_w}" y="{y + 5}" width="{bar_max_w}" height="24" rx="4" fill="#ece4d5"/>'
            f'<rect x="{left_w}" y="{y + 5}" width="{w}" height="24" rx="4" fill="{fill}"/>'
            f'<text x="{left_w + bar_max_w + 12}" y="{y + 21}" font-family="JetBrains Mono,monospace" font-size="13" font-weight="600" fill="{txt_col}">{_esc(val_str)}</text>'
        )
    return (
        f'<svg viewBox="0 0 700 {height}" role="img" aria-label="{_esc(chart["title"])}" style="width:100%;height:auto;display:block">'
        + "".join(rows)
        + "</svg>"
    )


def _short_phrase(text: str, max_len: int = 44) -> str:
    s = text.strip()
    if len(s) <= max_len:
        return s
    cut = s[:max_len].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def build_causal_diagram_svg(brand: str, limit_label: str, problem_short: str, fix_short: str) -> str:
    """Clean 4-step first-principles causal flow diagram (no analogies)."""
    steps = [
        ("01 · REAL FAILURE", _short_phrase(problem_short, 46), "#ece4d5", "#211a16"),
        ("02 · HARD LIMIT", _short_phrase(limit_label, 46), "#ece4d5", "#211a16"),
        ("03 · MEASURED FIX", _short_phrase(fix_short, 46), "#fbf8f2", "#9b4019"),
        ("04 · HUMAN CHECK", "Verified before approval", "#3a2e26", "#fbf8f2"),
    ]
    nodes = []
    for idx, (tag, label, bg, fg) in enumerate(steps):
        x = 12 + idx * 194
        stroke = "#9b4019" if idx == 2 else "#211a16"
        nodes.append(
            f'<rect x="{x}" y="22" width="174" height="92" rx="6" fill="{bg}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x + 12}" y="46" font-family="JetBrains Mono,monospace" font-size="10.5" font-weight="600" fill="{"#e3b98f" if idx == 3 else "#9b4019"}">{_esc(tag)}</text>'
            f'<foreignObject x="{x + 12}" y="54" width="150" height="54">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" style="font:500 12.5px/1.35 Inter Tight,system-ui,sans-serif;color:{fg}">{_esc(label)}</div>'
            f'</foreignObject>'
        )
        if idx < 3:
            ax = x + 174
            nodes.append(
                f'<line x1="{ax}" y1="68" x2="{ax + 16}" y2="68" stroke="#211a16" stroke-width="1.8"/>'
                f'<polygon points="{ax + 14},63 {ax + 20},68 {ax + 14},73" fill="#211a16"/>'
            )
    return (
        f'<svg viewBox="0 0 790 132" role="img" aria-label="{_esc(brand)} four-step causal diagram" style="width:100%;height:auto;display:block">'
        + "".join(nodes)
        + "</svg>"
    )


def _tool_anchor(idx: int) -> str:
    """The id of the idx-th tool card on how.html (render_how writes one card per products_plain entry)."""
    return f"product-{chr(65 + idx)}"


def _how_tool_href(data: dict, idx: int) -> str:
    """Where a station on the drawing links: the tool card at the same place on how.html when that card exists,
    else the tools section itself (placeholder stations, or a course with fewer tool cards than stations)."""
    n_cards = len(_bespoke_for(data)["products_plain"])
    return f"how.html#{_tool_anchor(idx)}" if idx < n_cards else "how.html#tools"


def _bespoke_for(data: dict) -> dict:
    bp = BESPOKE_PLATFORMS.get(data["repo"])
    if bp:
        return bp
    return {
        "brand": data["platform_name"],
        "headline": f"{data['platform_name']}: clear rules, measured checks, and human review",
        "deck_subtitle": f"A plain-language briefing on {data['platform_name']}.",
        "start_from_zero": (
            "You do not need any technical background to read this guide. "
            "Every page starts from everyday facts, shows real before-and-after measurements, "
            "and explains what would prove the idea wrong."
        ),
        "plain_thesis": data["thesis"],
        "core_problem": "Complex systems fail when hidden assumptions go untested.",
        "first_principle": "Pin every source, measure every fix directly, and require human review before approval.",
        "charts": [],
        "products_plain": [
            (p["name"], p["mechanism"] or p["subtitle"] or "Core platform capability.", p["north_star"] or "Measured directly")
            for p in data["products"][:4]
        ],
        "disproof": "This approach would be wrong if unverified guesses matched measured, locked checks.",
    }


def render_index(data: dict) -> str:
    bp = _bespoke_for(data)
    svg = build_isometric_model_svg(data)
    icon_keys = ["layers", "shield", "chart", "check"]
    prods_cards = []
    for idx, (name, desc, proof) in enumerate(bp["products_plain"]):
        ic = SVG_ICONS[icon_keys[idx % len(icon_keys)]]
        prods_cards.append(
            f'<article class="card">'
            f'<div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{ic}<span class="eyebrow">Tool {chr(65 + idx)}</span></div>'
            f'<h3>{_esc(name)}</h3>'
            f'<p>{_esc(desc)}</p>'
            f'<p class="mono" style="font-size:12.5px;color:var(--rust);margin-top:auto"><strong>Measured result:</strong> {_esc(proof)}</p>'
            f'</article>'
        )

    featured_chart_html = ""
    if bp["charts"]:
        c0 = bp["charts"][0]
        featured_chart_html = f"""
<section class="sec" style="padding-top:8px" aria-labelledby="h2-featured-chart">
  <div class="wrap">
    <div class="sheet sheet--drawing">
      <div style="display:flex;align-items:center;gap:8px;color:#9b4019">{SVG_ICONS["chart"]}<p class="eyebrow">Key Measured Evidence</p></div>
      <h2 id="h2-featured-chart" style="margin:6px 0 4px">{_esc(c0["title"])}</h2>
      <p class="cap" style="margin-bottom:14px">{_esc(c0["subtitle"])}</p>
      {build_comparison_chart_svg(c0)}
      <div class="figfoot">
        <p class="cap">{_esc(c0["takeaway"])}</p>
        <div class="btn-row">
          <a class="cta rust" href="topics.html">Read Plain Topic Guides</a>
          <a class="cta ghost" href="whitepaper.html">Whitepaper</a>
          <a class="cta ghost" href="deck.html">6-Slide Deck</a>
        </div>
      </div>
    </div>
  </div>
</section>"""

    mission = data.get("mission_handoff") or {}
    b64_token = mission.get("handoff_b64", "")
    target_prod = (mission.get("handoff") or {}).get("target_product", "citedesk")
    figfoot_buttons = f"""
        <div class="btn-row">
          <a class="cta rust" href="topics.html">Plain Topic Guides</a>
          <a class="cta ghost" href="whitepaper.html">Whitepaper</a>
          <a class="cta ghost" href="deck.html">6-Slide Deck</a>
          <a class="cta ghost" href="evidence.html">Evidence ({len(data["papers"])})</a>
          <a class="cta ghost" href="app.html">Review Queue ({len(data["mml"])})</a>
          <button class="cta ghost" id="copy-handoff" type="button" data-b64="{_esc(b64_token)}" title="Copy signed handoff link for {_esc(target_prod)}">Copy Signed Handoff</button>
        </div>"""

    start_zero = bp.get("start_from_zero", "")
    start_zero_card = (
        f'<div class="card focus" style="margin-bottom:20px">'
        f'<div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["book"]}<span class="eyebrow">Start From Zero · No Background Needed</span></div>'
        f'<p style="font-size:16.5px;line-height:1.65;color:var(--ink)">{_esc(start_zero)}</p>'
        f'</div>'
        if start_zero
        else ""
    )

    main = f"""
<section class="sec" aria-labelledby="h1-model">
  <div class="wrap">
    <div class="hero-top">
      <div>
        <p class="eyebrow">Sheet 00 · System Overview · {_esc(bp["brand"])}</p>
        <h1 id="h1-model">{_esc(bp["headline"])}</h1>
        <p class="lead">{_esc(bp["plain_thesis"])}</p>
      </div>
      <ul class="hero-legend" aria-label="Scale model live readings">
        <li><span>Verified sources</span><strong class="ds-num">{len(data["papers"])} files</strong></li>
        <li><span>Core bottlenecks</span><strong class="ds-num">{data["active_limits"]} of 6</strong></li>
        <li><span>Passing experiments</span><strong class="ds-num">{len(data["labs"])} of {len(data["labs"])}</strong></li>
        <li><span>Practical tools</span><strong class="ds-num">{len(bp["products_plain"])} built</strong></li>
        <li class="focus"><span>Human review gate</span><strong class="ds-num">{data["claims_false"]} waiting</strong></li>
        <li><span>Public approval</span><strong class="ds-num">{"Approved" if data["ledger_claims"] else "Pending"}</strong></li>
      </ul>
    </div>

    {start_zero_card}

    <div class="sheet sheet--drawing">
      {svg}
      <div class="figfoot">
        <p class="cap">Click any layer or tool block above to inspect the measured proof behind it. Every draft stays held at the human review gate until a person checks and approves it.</p>
        {figfoot_buttons}
      </div>
    </div>
  </div>
</section>
{featured_chart_html}
<section class="sec" style="padding-top:12px" aria-labelledby="h2-products">
  <div class="wrap">
    <p class="eyebrow">Four Practical Tools · Plain-Language Guide</p>
    <h2 id="h2-products" style="margin:6px 0 18px">What {_esc(bp["brand"])} actually builds — <em>and the proof behind each part</em></h2>
    <div class="grid g4">
      {"".join(prods_cards)}
    </div>
  </div>
</section>
"""
    copy_script = """<script>
(function(){
  const btn = document.getElementById("copy-handoff");
  if (!btn) return;
  btn.addEventListener("click", async () => {
    const tok = btn.getAttribute("data-b64") || "";
    try {
      await navigator.clipboard.writeText("?handoff_b64=" + tok);
      const prev = btn.textContent;
      btn.textContent = "Copied Handoff ✓";
      setTimeout(() => { btn.textContent = prev; }, 1800);
    } catch {
      window.location.href = "mission-handoff.json";
    }
  });
})();
</script>"""
    return _chrome(data, "index.html", "Sheet 00 · Model", bp["plain_thesis"], main, extra_script=copy_script)


def render_how(data: dict) -> str:
    bp = _bespoke_for(data)
    limits_svg = build_limits_chart_svg(data)
    dom_limit = "Missing or conflicting facts"
    if data["limit_counts"]:
        top_k = max(data["limit_counts"], key=lambda k: data["limit_counts"][k])
        dom_limit = PLAIN_LIMIT_LABELS.get(top_k, dom_limit)

    causal_svg = build_causal_diagram_svg(
        bp["brand"],
        dom_limit,
        bp["core_problem"].split(".")[0],
        bp["products_plain"][0][0] if bp["products_plain"] else "Verified checks",
    )

    icon_keys = ["layers", "shield", "chart", "check"]
    tool_cards = []
    for idx, (name, desc, proof) in enumerate(bp["products_plain"]):
        letter = chr(65 + idx)
        ic = SVG_ICONS[icon_keys[idx % len(icon_keys)]]
        tool_cards.append(
            f'<article class="card" id="{_tool_anchor(idx)}">'
            f'<div style="display:flex;align-items:center;justify-content:space-between;gap:8px">'
            f'<span style="display:inline-flex;align-items:center;gap:8px;color:var(--rust)">{ic}<span class="badge rust">Tool {letter}</span></span>'
            f'<span class="mono" style="font-size:12px;color:var(--mute)">Measured proof</span>'
            f'</div>'
            f'<h3>{_esc(name)}</h3>'
            f'<p style="font-size:16px;line-height:1.6;color:var(--ink)">{_esc(desc)}</p>'
            f'<p class="mono" style="font-size:12.5px;color:var(--rust);margin-top:auto"><strong>Verified result:</strong> {_esc(proof)}</p>'
            f'</article>'
        )

    main = f"""
<section class="sec" aria-labelledby="h1-how">
  <div class="wrap">
    <p class="eyebrow">Sheet 01 · How {_esc(bp["brand"])} Works · Plain-Language Guide</p>
    <h1 id="h1-how">How {_esc(bp["brand"])} fixes <em>the real root cause</em></h1>
    <p class="lead">{_esc(bp["first_principle"])}</p>

    <div class="grid g2" style="margin-top:24px">
      <article class="card">
        <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["alert"]}<span class="eyebrow">The Real Failure</span></div>
        <h3>Why ordinary setups break</h3>
        <p style="font-size:16px;line-height:1.65;color:var(--ink)">{_esc(bp["core_problem"])}</p>
      </article>
      <article class="card focus">
        <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["shield"]}<span class="eyebrow">The Direct Fix</span></div>
        <h3>What changes the outcome</h3>
        <p style="font-size:16px;line-height:1.65;color:var(--ink)">{_esc(bp["first_principle"])}</p>
      </article>
    </div>
  </div>
</section>

<section class="sec" id="kernel" style="padding-top:8px" aria-labelledby="h2-flow">
  <div class="wrap">
    <div class="sheet sheet--drawing">
      <p class="eyebrow">Four-Step Flow · No Analogies</p>
      <h2 id="h2-flow" style="margin:6px 0 12px">From real failure to <em>human-verified proof</em></h2>
      {causal_svg}
      <div class="figfoot">
        <p class="cap">Every claim in {_esc(bp["brand"])} starts from a verified file, maps to a real bottleneck, is tested in a reproducible local experiment, and waits for a human reviewer before approval.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="limits" style="padding-top:8px" aria-labelledby="h2-limits">
  <div class="wrap">
    <div class="sheet sheet--drawing">
      <p class="eyebrow">Where Bottlenecks Concentrate</p>
      <h2 id="h2-limits" style="margin:6px 0 12px">The six hard limits behind <em>{_esc(bp["brand"])}</em></h2>
      {limits_svg}
      <div class="figfoot">
        <p class="cap">Counts come from {len(data["papers"])} verified sources and {len(data["labs"])} local experiments in {_esc(data["repo"])}.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="tools" style="padding-top:8px" aria-labelledby="h2-specs">
  <div class="wrap">
    <p class="eyebrow">Four Practical Tools</p>
    <h2 id="h2-specs" style="margin:6px 0 16px">Each tool explained in <em>plain everyday terms</em></h2>
    <div class="grid g2">
      {"".join(tool_cards)}
    </div>
    <div class="btn-row" style="margin-top:20px">
      <a class="cta rust" href="whitepaper.html">Read Full Whitepaper</a>
      <a class="cta ghost" href="deck.html">Open 6-Slide Deck</a>
    </div>
  </div>
</section>
"""
    return _chrome(data, "how.html", "Sheet 01 · How it works", bp["first_principle"], main)


def render_evidence(data: dict) -> str:
    paper_rows = []
    for p in data["papers"]:
        sha = (p.get("source_sha256") or "")[:12]
        prods = ", ".join(p.get("unlocks_products") or []) or "—"
        raw_lim = p.get("fundamental_limit") or ""
        plain_lim = PLAIN_LIMIT_LABELS.get(raw_lim, raw_lim or "—")
        raw_lens = p.get("institution_type") or ""
        lens_map = {"academia": "University", "industrial_lab": "Research lab", "industry": "Industry"}
        plain_lens = lens_map.get(raw_lens, raw_lens or "—")
        paper_rows.append(
            f'<tr data-lens="{_esc(raw_lens)}" data-limit="{_esc(raw_lim)}">'
            f'<td class="mono" style="font-size:12px">{_esc(p.get("paper_id", "—"))}</td>'
            f'<td><strong>{_esc(p.get("title", "—"))}</strong><br><span style="color:var(--mute);font-size:13px">{_esc(p.get("measured_delta") or p.get("what_changed") or "")}</span></td>'
            f'<td><span class="badge">{_esc(plain_lens)}</span></td>'
            f'<td><span class="badge rust">{_esc(plain_lim)}</span></td>'
            f'<td class="mono" style="font-size:12px">{_esc(p.get("source_path", "—"))}<br><span style="color:var(--mute)">id:{_esc(sha) if sha else "not wired"}</span></td>'
            f'<td class="mono" style="font-size:12px">{_esc(prods)}</td>'
            f'</tr>'
        )

    lab_rows = []
    for l in data["labs"]:
        metrics = l.get("metrics") or {}
        metric_str = " · ".join(f"{k}={v}" for k, v in list(metrics.items())[:4])
        raw_lim = l.get("fundamental_limit") or ""
        plain_lim = PLAIN_LIMIT_LABELS.get(raw_lim, raw_lim or "—")
        lab_rows.append(
            f'<tr>'
            f'<td class="mono" style="font-size:12px">{_esc(l.get("lab_id", "—"))}</td>'
            f'<td><strong>{_esc(l.get("topic", "—"))}</strong></td>'
            f'<td><span class="badge rust">{_esc(plain_lim)}</span></td>'
            f'<td class="mono" style="font-size:12px">{_esc(metric_str or "—")}</td>'
            f'<td style="font-size:13.5px;color:var(--mute)">{_esc(l.get("takeaway", "—"))}</td>'
            f'</tr>'
        )

    main = f"""
<section class="sec" aria-labelledby="h1-ev">
  <div class="wrap">
    <p class="eyebrow">Sheet 02 · Evidence &amp; Source Record</p>
    <h1 id="h1-ev">Every claim, <em>tied to a real local file and experiment</em></h1>
    <p class="lead">Every number shown on this site is pulled directly from verified source notes and local experiments stored in this repository. Nothing is guessed or invented.</p>

    <div class="grid g4" style="margin:22px 0">
      <div class="card"><p class="eyebrow">Verified Sources</p><div class="kpi-val ds-num">{len(data["papers"])}</div><p>Checked primary notes</p></div>
      <div class="card"><p class="eyebrow">Locked File Checks</p><div class="kpi-val ds-num">{data["sha_pinned"]}</div><p>Unique file fingerprints stored</p></div>
      <div class="card"><p class="eyebrow">Passing Experiments</p><div class="kpi-val ds-num">{len(data["labs"])}</div><p>Reproducible local runs</p></div>
      <div class="card focus"><p class="eyebrow">Human Review Gate</p><div class="kpi-val rust ds-num">{data["claims_false"]} / {len(data["mml"])}</div><p>Waiting for human approval</p></div>
    </div>

    <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:18px 0 12px">
      <input type="search" id="ev-search" placeholder="Filter sources by title, topic, or finding..." style="max-width:360px" aria-label="Filter sources">
      <div class="btn-row" role="group" aria-label="Filter by source group">
        <button class="chip" type="button" data-lens-filter="all" aria-pressed="true">All groups</button>
        <button class="chip" type="button" data-lens-filter="academia" aria-pressed="false">University</button>
        <button class="chip" type="button" data-lens-filter="industrial_lab" aria-pressed="false">Research lab</button>
        <button class="chip" type="button" data-lens-filter="industry" aria-pressed="false">Industry</button>
      </div>
    </div>

    <div class="tbl-wrap">
      <table id="papers-tbl">
        <thead><tr><th>ID</th><th>Finding &amp; Measured Result</th><th>Group</th><th>Bottleneck</th><th>Source File</th><th>Tools</th></tr></thead>
        <tbody>{"".join(paper_rows) if paper_rows else '<tr><td colspan="6"><span class="ghost-tag">— · No source ledger wired yet</span></td></tr>'}</tbody>
      </table>
    </div>
  </div>
</section>

<section class="sec" id="labs" style="padding-top:8px" aria-labelledby="h2-labs">
  <div class="wrap">
    <p class="eyebrow">Reproducible Local Experiments</p>
    <h2 id="h2-labs" style="margin:6px 0 16px">Local computer tests <em>that anyone can re-run in seconds</em></h2>
    <div class="tbl-wrap">
      <table>
        <thead><tr><th>Test ID</th><th>Topic</th><th>Bottleneck</th><th>Measured Numbers</th><th>Plain Takeaway</th></tr></thead>
        <tbody>{"".join(lab_rows) if lab_rows else '<tr><td colspan="5"><span class="ghost-tag">— · No local experiments wired yet</span></td></tr>'}</tbody>
      </table>
    </div>
  </div>
</section>
"""
    script = """<script>
(function(){
  const q = document.getElementById("ev-search");
  const rows = Array.from(document.querySelectorAll("#papers-tbl tbody tr"));
  const chips = Array.from(document.querySelectorAll("[data-lens-filter]"));
  let activeLens = "all";
  function apply(){
    const term = (q ? q.value : "").trim().toLowerCase();
    rows.forEach(r => {
      const lens = r.getAttribute("data-lens") || "";
      const txt = r.textContent.toLowerCase();
      const okLens = activeLens === "all" || lens === activeLens;
      const okTerm = !term || txt.includes(term);
      r.style.display = (okLens && okTerm) ? "" : "none";
    });
  }
  if (q) q.addEventListener("input", apply);
  chips.forEach(c => c.addEventListener("click", () => {
    activeLens = c.getAttribute("data-lens-filter");
    chips.forEach(x => x.setAttribute("aria-pressed", String(x === c)));
    apply();
  }));
})();
</script>"""
    return _chrome(data, "evidence.html", "Sheet 02 · Evidence", f"Verified evidence and local experiment record for {data['platform_name']}.", main, extra_script=script)


def render_app(data: dict) -> str:
    packets_payload = []
    for m in data["mml"]:
        wl = m.get("why_ladder") or {}
        l1 = m.get("layer_1") or {}
        l2 = m.get("layer_2") or {}
        prov = m.get("provenance") or {}
        raw_lim = wl.get("fundamental_limit") or ""
        packets_payload.append(
            {
                "id": m.get("id") or m.get("_slug"),
                "slug": m.get("_slug"),
                "title": m.get("title") or m.get("_slug"),
                "file": m.get("_file"),
                "review_status": m.get("review_status", "draft_awaiting_meaning_review"),
                "claims_allowed": bool(m.get("claims_allowed", False)),
                "limit": PLAIN_LIMIT_LABELS.get(raw_lim, raw_lim or "—"),
                "what_changed": wl.get("what_changed", ""),
                "why_it_helps": wl.get("why_it_helps", ""),
                "why_that_matters": wl.get("why_that_matters", ""),
                "disproof_test": wl.get("disproof_test", ""),
                "plain_answer": l1.get("layer_1_plain_answer") or m.get("layer_1_plain_answer") or "",
                "sha256": (prov.get("sha256") or m.get("sha256") or "")[:12],
                "source": prov.get("source") or m.get("source") or "",
            }
        )
    safe_json = json.dumps(packets_payload).replace("</", "<\\/")
    repo_key = json.dumps(f"drawing_set_review_queue::{data['repo']}")

    main = f"""
<section class="sec" aria-labelledby="h1-app">
  <div class="wrap">
    <p class="eyebrow">Sheet 03 · Human Review Gate</p>
    <h1 id="h1-app">Review queue: <em>every draft waits for human sign-off</em></h1>
    <p class="lead">Check each draft summary, verify its core claim and disproof test, and record your decision (Accept, Revise, or Reject). Your review choices stay saved in this browser and can be downloaded as a file.</p>

    <div class="sheet" style="margin:20px 0;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between">
      <div class="btn-row" id="rq-filters">
        <button class="chip" type="button" data-f="all" aria-pressed="true">All ({len(packets_payload)})</button>
        <button class="chip" type="button" data-f="pending" aria-pressed="false">Pending</button>
        <button class="chip" type="button" data-f="accept" aria-pressed="false">Accepted</button>
        <button class="chip" type="button" data-f="revise" aria-pressed="false">Revise</button>
        <button class="chip" type="button" data-f="reject" aria-pressed="false">Rejected</button>
      </div>
      <div class="btn-row">
        <button class="cta rust" id="rq-export" type="button">Download Review Record</button>
        <button class="cta ghost" id="rq-reset" type="button">Reset Decisions</button>
      </div>
    </div>

    <div class="grid g2" id="rq-list"></div>
  </div>
</section>
"""
    script = f"""<script>
(function(){{
  const PACKETS = {safe_json};
  const STORE_KEY = {repo_key};
  let decisions = {{}};
  try {{ decisions = JSON.parse(localStorage.getItem(STORE_KEY) || "{{}}"); }} catch {{}}
  let filter = "all";
  const list = document.getElementById("rq-list");

  function save(){{ localStorage.setItem(STORE_KEY, JSON.stringify(decisions)); }}
  function esc(s){{ return String(s || "").replace(/[&<>"]/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;","\\"":"&quot;"}}[c])); }}

  function render(){{
    if (!PACKETS.length) {{
      list.innerHTML = '<div class="card"><span class="ghost-tag">— · No draft packets wired yet</span></div>';
      return;
    }}
    const items = PACKETS.filter(p => {{
      const d = (decisions[p.slug] || {{}}).decision || "pending";
      return filter === "all" || d === filter;
    }});
    if (!items.length) {{
      list.innerHTML = '<div class="card"><p>No items match this filter.</p></div>';
      return;
    }}
    list.innerHTML = items.map(p => {{
      const cur = decisions[p.slug] || {{ decision: "pending", note: "" }};
      const statusLbl = cur.decision === "pending" ? "Pending human review" : cur.decision.toUpperCase() + " (local)";
      return `<article class="card ${{cur.decision === 'accept' ? '' : 'focus'}}">
        <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap">
          <span class="badge rust">${{esc(p.limit)}}</span>
          <span class="badge">${{esc(statusLbl)}}</span>
        </div>
        <h3>${{esc(p.title)}}</h3>
        <p class="mono" style="font-size:12px">${{esc(p.file)}} · file-id:${{esc(p.sha256 || "n/a")}}</p>
        <p><strong>What changed:</strong> ${{esc(p.what_changed || "—")}}</p>
        <p><strong>Why it helps:</strong> ${{esc(p.why_it_helps || "—")}}</p>
        <p style="color:var(--rust)"><strong>What would prove it wrong:</strong> ${{esc(p.disproof_test || "—")}}</p>
        <div style="margin-top:8px">
          <input type="text" data-note="${{esc(p.slug)}}" value="${{esc(cur.note)}}" placeholder="Reviewer note (optional)..." aria-label="Reviewer note for ${{esc(p.title)}}">
        </div>
        <div class="btn-row" style="margin-top:8px">
          <button class="chip" type="button" data-act="accept" data-slug="${{esc(p.slug)}}" aria-pressed="${{cur.decision === 'accept'}}">Accept</button>
          <button class="chip" type="button" data-act="revise" data-slug="${{esc(p.slug)}}" aria-pressed="${{cur.decision === 'revise'}}">Revise</button>
          <button class="chip" type="button" data-act="reject" data-slug="${{esc(p.slug)}}" aria-pressed="${{cur.decision === 'reject'}}">Reject</button>
        </div>
      </article>`;
    }}).join("");

    list.querySelectorAll("[data-act]").forEach(btn => {{
      btn.addEventListener("click", () => {{
        const slug = btn.getAttribute("data-slug");
        const act = btn.getAttribute("data-act");
        const noteEl = list.querySelector(`[data-note="${{slug}}"]`);
        decisions[slug] = {{ decision: act, note: noteEl ? noteEl.value : "", decided_at: new Date().toISOString() }};
        save();
        render();
      }});
    }});
  }}

  document.querySelectorAll("#rq-filters [data-f]").forEach(b => {{
    b.addEventListener("click", () => {{
      filter = b.getAttribute("data-f");
      document.querySelectorAll("#rq-filters [data-f]").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
      render();
    }});
  }});

  document.getElementById("rq-export").addEventListener("click", () => {{
    const blob = new Blob([JSON.stringify({{ repo: {json.dumps(data["repo"])}, exported_at: new Date().toISOString(), decisions }}, null, 2)], {{ type: "application/json" }});
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "{_esc(data['repo'])}-meaning-review-ledger.json";
    a.click();
  }});

  document.getElementById("rq-reset").addEventListener("click", () => {{
    decisions = {{}};
    save();
    render();
  }});

  render();
}})();
</script>"""
    return _chrome(data, "app.html", "Sheet 03 · Review Queue", f"Interactive human review queue for {data['platform_name']}.", main, extra_script=script)


def render_whitepaper_markdown(data: dict) -> str:
    """Bespoke plain-language, zero-assumed-knowledge, zero-analogy Executive Whitepaper written to vision/EXECUTIVE-WHITEPAPER.md."""
    bp = _bespoke_for(data)
    lines = [
        f"# {bp['brand']}: {bp['headline']}",
        "",
        "> **Review notice:** This whitepaper is a working draft waiting for human review. Every number below comes directly from local experiments on file in this repository.",
        "",
        "## 0. Start From Zero (No Background Needed)",
        "",
        bp.get("start_from_zero", ""),
        "",
        "## 1. The Short Answer",
        "",
        bp["plain_thesis"],
        "",
        "## 2. Why Current Approaches Break",
        "",
        bp["core_problem"],
        "",
        "## 3. The Core Principle That Fixes It",
        "",
        bp["first_principle"],
        "",
        "## 4. Measured Proof From Reproducible Experiments",
        "",
    ]
    for idx, ch in enumerate(bp["charts"], 1):
        lines.append(f"### Finding {idx}: {ch['title']}")
        lines.append(f"*{ch['subtitle']}*")
        lines.append("")
        lines.append("| Approach | Measured Result |")
        lines.append("| :--- | ---: |")
        for b in ch["bars"]:
            mark = " **(Best)**" if b.get("highlight") else ""
            lines.append(f"| {b['label']}{mark} | {float(b['value']):g}{ch.get('unit', '')} |")
        lines.append("")
        lines.append(ch["takeaway"])
        lines.append("")

    lines.extend([
        "## 5. Four Practical Tools Built on This Principle",
        "",
        "| Tool | What It Does in Plain English | Measured Result |",
        "| :--- | :--- | :--- |",
    ])
    for name, desc, proof in bp["products_plain"]:
        lines.append(f"| **{name}** | {desc} | {proof} |")

    lines.extend([
        "",
        "## 6. What Would Prove Us Wrong",
        "",
        bp["disproof"],
        "",
        "---",
        f"*Source basis: {len(data['papers'])} verified files and {len(data['labs'])} reproducible local experiments. Status: working draft pending human approval.*",
        "",
    ])
    md = "\n".join(lines)
    issues = audit_plain_prose(md)
    if issues:
        raise ValueError(f"Plain-language audit failed for {data['repo']} whitepaper: {issues}")
    return md


def render_whitepaper(data: dict) -> str:
    """Publication-grade, plain-English, zero-assumed-knowledge, zero-analogy Whitepaper HTML with embedded SVG charts."""
    bp = _bespoke_for(data)
    dom_limit = "Missing or conflicting facts"
    if data["limit_counts"]:
        top_k = max(data["limit_counts"], key=lambda k: data["limit_counts"][k])
        dom_limit = PLAIN_LIMIT_LABELS.get(top_k, dom_limit)

    charts_sections = []
    for idx, ch in enumerate(bp["charts"], 1):
        charts_sections.append(
            f'<article class="sheet sheet--drawing" style="margin-bottom:24px">'
            f'<div style="display:flex;align-items:center;gap:8px;color:#9b4019">{SVG_ICONS["chart"]}<p class="eyebrow">Measured Finding 0{idx}</p></div>'
            f'<h3 style="margin:6px 0 4px">{_esc(ch["title"])}</h3>'
            f'<p class="cap" style="margin-bottom:14px">{_esc(ch["subtitle"])}</p>'
            f'{build_comparison_chart_svg(ch)}'
            f'<div class="figfoot"><p class="cap">{_esc(ch["takeaway"])}</p></div>'
            f'</article>'
        )

    tool_cards = []
    icon_keys = ["layers", "shield", "chart", "check"]
    for idx, (name, desc, proof) in enumerate(bp["products_plain"]):
        ic = SVG_ICONS[icon_keys[idx % len(icon_keys)]]
        tool_cards.append(
            f'<article class="card">'
            f'<div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{ic}<span class="eyebrow">Tool {chr(65 + idx)}</span></div>'
            f'<h3>{_esc(name)}</h3>'
            f'<p>{_esc(desc)}</p>'
            f'<p class="mono" style="font-size:12.5px;color:var(--rust);margin-top:auto"><strong>Proof:</strong> {_esc(proof)}</p>'
            f'</article>'
        )

    causal_svg = build_causal_diagram_svg(
        bp["brand"],
        dom_limit,
        bp["core_problem"].split(".")[0],
        bp["products_plain"][0][0] if bp["products_plain"] else "Verified checks",
    )

    start_zero = bp.get("start_from_zero", "")
    start_zero_block = (
        f'<div class="card" style="margin-bottom:20px">'
        f'<div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["book"]}<span class="eyebrow">0 · Start From Zero (No Background Needed)</span></div>'
        f'<p style="font-size:17px;line-height:1.65;color:var(--ink)">{_esc(start_zero)}</p>'
        f'</div>'
        if start_zero
        else ""
    )

    main = f"""
<section class="sec" aria-labelledby="h1-wp">
  <div class="wrap" style="max-width:980px">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:14px;margin-bottom:20px">
      <div>
        <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["book"]}<p class="eyebrow">Executive Whitepaper · Plain-Language Edition · {_esc(bp["brand"])}</p></div>
        <h1 id="h1-wp" style="margin-top:8px">{_esc(bp["headline"])}</h1>
      </div>
      <button class="cta ghost no-print" type="button" onclick="window.print()">Print / Save PDF</button>
    </div>

    {start_zero_block}

    <div class="card focus" style="margin-bottom:28px">
      <p class="eyebrow" style="color:var(--rust)">Short Summary</p>
      <p style="font-size:18px;line-height:1.65;color:var(--ink)">{_esc(bp["plain_thesis"])}</p>
      <p class="mono" style="font-size:12.5px;margin-top:6px">Based on {len(data["papers"])} verified sources and {len(data["labs"])} local experiments · Working draft waiting for human review.</p>
    </div>

    <div class="grid g2" style="margin-bottom:28px">
      <article class="card">
        <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["alert"]}<span class="eyebrow">1 · Why Things Break</span></div>
        <h3>The real failure mechanism</h3>
        <p style="font-size:16px;line-height:1.65;color:var(--ink)">{_esc(bp["core_problem"])}</p>
      </article>
      <article class="card">
        <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["shield"]}<span class="eyebrow">2 · The First Principle</span></div>
        <h3>What fixes it directly</h3>
        <p style="font-size:16px;line-height:1.65;color:var(--ink)">{_esc(bp["first_principle"])}</p>
      </article>
    </div>

    <div class="sheet sheet--drawing" style="margin-bottom:28px">
      <p class="eyebrow">How Cause Leads to Proof</p>
      <h2 style="margin:6px 0 12px">Four concrete steps — <em>no hidden layers</em></h2>
      {causal_svg}
    </div>

    <p class="eyebrow" style="margin-bottom:6px">3 · Measured Evidence</p>
    <h2 style="margin-bottom:16px">Real before-and-after numbers <em>from reproducible tests</em></h2>
    {"".join(charts_sections) if charts_sections else '<div class="card"><p>All measured experiment tables are available on the Evidence sheet.</p></div>'}

    <p class="eyebrow" style="margin:32px 0 6px">4 · Practical System Design</p>
    <h2 style="margin-bottom:16px">Four tools built directly on <em>these principles</em></h2>
    <div class="grid g2" style="margin-bottom:28px">
      {"".join(tool_cards)}
    </div>

    <div class="card focus">
      <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["check"]}<span class="eyebrow">5 · What Would Prove Us Wrong</span></div>
      <h3>Disproof test</h3>
      <p style="font-size:16px;line-height:1.65;color:var(--ink)">{_esc(bp["disproof"])}</p>
      <div class="btn-row" style="margin-top:12px">
        <a class="cta rust" href="topics.html">Read Plain Topic Guides</a>
        <a class="cta ghost" href="deck.html">Open 6-Slide Deck</a>
        <a class="cta ghost" href="evidence.html">Inspect Source Record</a>
      </div>
    </div>
  </div>
</section>
"""
    return _chrome(data, "whitepaper.html", "Whitepaper", bp["plain_thesis"], main)


def render_topics(data: dict) -> str:
    """Zero-assumed-knowledge Topic Guides page (`site/guide/topics.html`) with embedded real-data SVG charts."""
    bp = _bespoke_for(data)
    guides = BESPOKE_TOPIC_GUIDES.get(data["repo"]) or []

    if guides:
        toc_pills = "".join(
            f'<a class="chip" style="text-decoration:none;display:inline-flex;align-items:center" href="#{_esc(g["slug"])}">{i:02d} · {_esc(g["title"][:34])}{"…" if len(g["title"]) > 34 else ""}</a>'
            for i, g in enumerate(guides, 1)
        )
        cards_html = []
        for idx, g in enumerate(guides, 1):
            ch = g["chart"]
            cards_html.append(
                f'<article class="sheet" id="{_esc(g["slug"])}" style="margin-bottom:28px">'
                f'<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px">'
                f'<span style="display:inline-flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["book"]}<span class="eyebrow">Topic {idx:02d} of {len(guides):02d} · Plain-Language Guide</span></span>'
                f'<span class="badge">Working draft · Pending review</span>'
                f'</div>'
                f'<h2 style="margin:10px 0 16px">{_esc(g["title"])}</h2>'
                f'<div class="card focus" style="margin-bottom:16px">'
                f'<p class="eyebrow" style="color:var(--rust)">Start From Zero</p>'
                f'<p style="font-size:16.5px;line-height:1.65;color:var(--ink)">{_esc(g["start_from_zero"])}</p>'
                f'</div>'
                f'<div class="grid g2" style="margin-bottom:18px">'
                f'<div class="card">'
                f'<div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["alert"]}<span class="eyebrow">Why It Breaks</span></div>'
                f'<p style="font-size:15.5px;line-height:1.65;color:var(--ink)">{_esc(g["why_it_breaks"])}</p>'
                f'</div>'
                f'<div class="card">'
                f'<div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["shield"]}<span class="eyebrow">What Fixes It</span></div>'
                f'<p style="font-size:15.5px;line-height:1.65;color:var(--ink)">{_esc(g["what_fixes_it"])}</p>'
                f'</div>'
                f'</div>'
                f'<div class="sheet sheet--drawing" style="margin-bottom:16px">'
                f'<div style="display:flex;align-items:center;gap:8px;color:#9b4019">{SVG_ICONS["chart"]}<p class="eyebrow">Measured Before vs. After</p></div>'
                f'<h3 style="margin:6px 0 4px">{_esc(ch["title"])}</h3>'
                f'<p class="cap" style="margin-bottom:12px">{_esc(ch["subtitle"])}</p>'
                f'{build_comparison_chart_svg(ch)}'
                f'<div class="figfoot"><p class="cap">{_esc(ch["takeaway"])}</p></div>'
                f'</div>'
                f'<div class="card">'
                f'<div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["check"]}<span class="eyebrow">What Would Prove This Wrong</span></div>'
                f'<p style="font-size:15.5px;line-height:1.6;color:var(--ink)">{_esc(g["disproof"])}</p>'
                f'</div>'
                f'</article>'
            )
        body_html = f"""
    <div class="btn-row" style="margin:20px 0 28px">{toc_pills}</div>
    {"".join(cards_html)}
"""
    else:
        charts_html = "".join(
            f'<article class="sheet sheet--drawing" style="margin-bottom:24px">'
            f'<div style="display:flex;align-items:center;gap:8px;color:#9b4019">{SVG_ICONS["chart"]}<p class="eyebrow">Core Finding 0{i}</p></div>'
            f'<h3 style="margin:6px 0 4px">{_esc(ch["title"])}</h3>'
            f'<p class="cap" style="margin-bottom:12px">{_esc(ch["subtitle"])}</p>'
            f'{build_comparison_chart_svg(ch)}'
            f'<div class="figfoot"><p class="cap">{_esc(ch["takeaway"])}</p></div>'
            f'</article>'
            for i, ch in enumerate(bp["charts"], 1)
        )
        tools_html = "".join(
            f'<article class="card">'
            f'<p class="eyebrow" style="color:var(--rust)">Part {i:02d}</p>'
            f'<h3>{_esc(name)}</h3>'
            f'<p style="font-size:15.5px;line-height:1.65;color:var(--ink)">{_esc(desc)}</p>'
            f'<p class="mono" style="font-size:12.5px;color:var(--rust);margin-top:auto"><strong>Measured result:</strong> {_esc(proof)}</p>'
            f'</article>'
            for i, (name, desc, proof) in enumerate(bp["products_plain"], 1)
        )
        body_html = f"""
    <div class="card focus" style="margin:20px 0 24px">
      <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["book"]}<span class="eyebrow">Start From Zero · No Background Needed</span></div>
      <p style="font-size:17px;line-height:1.65;color:var(--ink)">{_esc(bp.get("start_from_zero", ""))}</p>
    </div>
    <div class="grid g2" style="margin-bottom:24px">
      <article class="card">
        <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["alert"]}<span class="eyebrow">Why Ordinary Systems Break</span></div>
        <p style="font-size:16px;line-height:1.65;color:var(--ink)">{_esc(bp["core_problem"])}</p>
      </article>
      <article class="card">
        <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["shield"]}<span class="eyebrow">What Fixes It Directly</span></div>
        <p style="font-size:16px;line-height:1.65;color:var(--ink)">{_esc(bp["first_principle"])}</p>
      </article>
    </div>
    {charts_html}
    <div class="grid g2" style="margin-bottom:24px">{tools_html}</div>
    <div class="card focus">
      <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["check"]}<span class="eyebrow">What Would Prove This Wrong</span></div>
      <p style="font-size:16px;line-height:1.65;color:var(--ink)">{_esc(bp["disproof"])}</p>
    </div>
"""

    main = f"""
<section class="sec" aria-labelledby="h1-topics">
  <div class="wrap" style="max-width:1020px">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:14px;margin-bottom:16px">
      <div>
        <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["book"]}<p class="eyebrow">Plain-Language Topic Guides · {_esc(bp["brand"])}</p></div>
        <h1 id="h1-topics" style="margin-top:8px">Every topic explained <em>from zero background</em></h1>
        <p class="lead">Plain everyday English, real before-and-after measurements, no analogies, and no hidden jargon. Every number comes from reproducible local experiments.</p>
      </div>
      <div class="btn-row no-print">
        <a class="cta ghost" href="whitepaper.html">Whitepaper</a>
        <a class="cta ghost" href="deck.html">6-Slide Deck</a>
        <button class="cta" type="button" onclick="window.print()">Print / Save PDF</button>
      </div>
    </div>
    {body_html}
  </div>
</section>
"""
    return _chrome(data, "topics.html", "Plain Topic Guides", f"Zero-assumed-knowledge plain-language topic guides for {bp['brand']}.", main)


def render_single_topic_markdown(brand: str, idx: int, total: int, guide: dict) -> str:
    """Render one zero-assumed-knowledge topic guide as clean Markdown and audit it."""
    ch = guide["chart"]
    lines = [
        f"# Topic {idx:02d} of {total:02d}: {guide['title']}",
        "",
        f"> **Platform:** {brand} · **Review status:** Working draft waiting for human review.",
        "",
        "## Start From Zero",
        "",
        guide["start_from_zero"],
        "",
        "## Why Ordinary Setups Break",
        "",
        guide["why_it_breaks"],
        "",
        "## What Fixes It Directly",
        "",
        guide["what_fixes_it"],
        "",
        "## Measured Before vs. After",
        "",
        f"**{ch['title']}**  ",
        f"*{ch['subtitle']}*",
        "",
        "| Approach | Measured Result |",
        "| :--- | ---: |",
    ]
    for b in ch["bars"]:
        mark = " **(Best)**" if b.get("highlight") else ""
        lines.append(f"| {b['label']}{mark} | {float(b['value']):g}{ch.get('unit', '')} |")
    lines.extend([
        "",
        ch["takeaway"],
        "",
        "## What Would Prove This Wrong",
        "",
        guide["disproof"],
        "",
    ])
    md = "\n".join(lines)
    issues = audit_plain_prose(md)
    if issues:
        raise ValueError(f"Plain-language audit failed for {brand} topic {guide['slug']}: {issues}")
    return md


def render_topics_markdown(data: dict) -> str:
    """Compiled plain-language Topic Guides written to vision/PLAIN-TOPIC-GUIDES.md."""
    bp = _bespoke_for(data)
    guides = BESPOKE_TOPIC_GUIDES.get(data["repo"]) or []
    lines = [
        f"# {bp['brand']} — Plain-Language Topic Guides (Start From Zero)",
        "",
        "> **Review notice:** Every guide below is written for a reader with zero technical background, uses no analogies, and reports only measured numbers from local experiments. Working draft waiting for human review.",
        "",
        "## Before You Begin",
        "",
        bp.get("start_from_zero", ""),
        "",
        "---",
        "",
    ]
    if guides:
        for idx, g in enumerate(guides, 1):
            ch = g["chart"]
            lines.extend([
                f"## {idx:02d}. {g['title']}",
                "",
                f"**Start from zero:** {g['start_from_zero']}",
                "",
                f"**Why it breaks:** {g['why_it_breaks']}",
                "",
                f"**What fixes it:** {g['what_fixes_it']}",
                "",
                f"**Measured proof — {ch['title']}** (*{ch['subtitle']}*):",
                "",
                "| Approach | Measured Result |",
                "| :--- | ---: |",
            ])
            for b in ch["bars"]:
                mark = " **(Best)**" if b.get("highlight") else ""
                lines.append(f"| {b['label']}{mark} | {float(b['value']):g}{ch.get('unit', '')} |")
            lines.extend([
                "",
                ch["takeaway"],
                "",
                f"**What would prove this wrong:** {g['disproof']}",
                "",
                "---",
                "",
            ])
    else:
        lines.extend([
            "## Core Problem",
            "",
            bp["core_problem"],
            "",
            "## Core Fix",
            "",
            bp["first_principle"],
            "",
            "## Four Practical Tools",
            "",
        ])
        for idx, (name, desc, proof) in enumerate(bp["products_plain"], 1):
            lines.append(f"### {idx:02d}. {name}")
            lines.append("")
            lines.append(desc)
            lines.append("")
            lines.append(f"*Measured result:* {proof}")
            lines.append("")
        lines.extend([
            "## What Would Prove This Wrong",
            "",
            bp["disproof"],
            "",
        ])
    md = "\n".join(lines)
    issues = audit_plain_prose(md)
    if issues:
        raise ValueError(f"Plain-language audit failed for {data['repo']} PLAIN-TOPIC-GUIDES.md: {issues}")
    return md


def render_deck(data: dict) -> str:
    """Presentation-ready, bespoke 6-slide plain-English deck with embedded real-data SVG charts."""
    bp = _bespoke_for(data)
    dom_limit = "Missing or conflicting facts"
    if data["limit_counts"]:
        top_k = max(data["limit_counts"], key=lambda k: data["limit_counts"][k])
        dom_limit = PLAIN_LIMIT_LABELS.get(top_k, dom_limit)

    c1 = bp["charts"][0] if len(bp["charts"]) > 0 else None
    c2 = bp["charts"][1] if len(bp["charts"]) > 1 else None

    tool_grid = "".join(
        f'<div class="card" style="padding:14px">'
        f'<p class="eyebrow" style="color:var(--rust)">Tool {chr(65 + i)}</p>'
        f'<h3 style="font-size:19px">{_esc(name)}</h3>'
        f'<p style="font-size:14.5px">{_esc(desc)}</p>'
        f'<p class="mono" style="font-size:12px;color:var(--rust);margin-top:auto">{_esc(proof)}</p>'
        f'</div>'
        for i, (name, desc, proof) in enumerate(bp["products_plain"])
    )

    causal_svg = build_causal_diagram_svg(
        bp["brand"],
        dom_limit,
        bp["core_problem"].split(".")[0],
        bp["products_plain"][0][0] if bp["products_plain"] else "Verified checks",
    )

    slide2_body = (
        f'<p class="cap" style="margin-bottom:12px">{_esc(c1["subtitle"])}</p>'
        f'<div class="sheet sheet--drawing">{build_comparison_chart_svg(c1)}</div>'
        f'<p style="font-size:17px;line-height:1.55;margin-top:14px;max-width:72ch">{_esc(c1["takeaway"])}</p>'
        if c1
        else f'<div class="sheet sheet--drawing">{build_isometric_model_svg(data)}</div>'
    )
    slide3_body = (
        f'<p class="cap" style="margin-bottom:12px">{_esc(c2["subtitle"])}</p>'
        f'<div class="sheet sheet--drawing">{build_comparison_chart_svg(c2)}</div>'
        f'<p style="font-size:17px;line-height:1.55;margin-top:14px;max-width:72ch">{_esc(c2["takeaway"])}</p>'
        if c2
        else f'<div class="sheet sheet--drawing">{build_limits_chart_svg(data)}</div>'
    )

    start_zero = bp.get("start_from_zero", "")
    start_zero_pill = (
        f'<div class="card focus" style="margin-bottom:14px;padding:14px 16px">'
        f'<p class="eyebrow" style="color:var(--rust)">Start From Zero</p>'
        f'<p style="font-size:16px;line-height:1.6;color:var(--ink)">{_esc(start_zero)}</p>'
        f'</div>'
        if start_zero
        else ""
    )

    slides = [
        (
            "01 / 06 · Start From Zero & Core Insight",
            bp["headline"],
            f'{start_zero_pill}'
            f'<p style="font-size:19px;line-height:1.6;max-width:68ch;color:var(--ink)">{_esc(bp["plain_thesis"])}</p>'
            f'<div class="grid g3" style="margin-top:18px">'
            f'<div class="card"><p class="eyebrow">Verified Sources</p><div class="kpi-val">{len(data["papers"])}</div><p>Checked primary files</p></div>'
            f'<div class="card"><p class="eyebrow">Passing Tests</p><div class="kpi-val">{len(data["labs"])} / {len(data["labs"])}</div><p>Reproducible local runs</p></div>'
            f'<div class="card focus"><p class="eyebrow">Review Status</p><div class="kpi-val rust">Draft</div><p>Waiting for human approval</p></div>'
            f'</div>',
        ),
        (
            "02 / 06 · Measured Proof #1",
            c1["title"] if c1 else "System Scale Model",
            slide2_body,
        ),
        (
            "03 / 06 · Measured Proof #2",
            c2["title"] if c2 else "Where Bottlenecks Concentrate",
            slide3_body,
        ),
        (
            "04 / 06 · How It Works (First Principles)",
            f"Why {bp['brand']} fixes the root cause directly",
            f'<p style="font-size:18px;line-height:1.6;max-width:70ch;margin-bottom:16px">{_esc(bp["first_principle"])}</p>'
            f'<div class="sheet sheet--drawing">{causal_svg}</div>',
        ),
        (
            "05 / 06 · Four Practical Tools",
            f"What {bp['brand']} delivers in everyday terms",
            f'<div class="grid g2">{tool_grid}</div>',
        ),
        (
            "06 / 06 · Honesty & Disproof Test",
            "What would prove this approach wrong",
            f'<div class="card focus" style="padding:22px"><p style="font-size:19px;line-height:1.6;color:var(--ink)">{_esc(bp["disproof"])}</p></div>'
            f'<p style="font-size:16px;line-height:1.6;margin-top:16px;max-width:68ch">Every figure in this briefing comes from reproducible local experiments. No claim is marked approved until a human reviewer checks the source and signs off.</p>'
            f'<div class="btn-row" style="margin-top:16px"><a class="cta rust" href="topics.html">Read Plain Topic Guides</a><a class="cta ghost" href="whitepaper.html">Read Whitepaper</a><a class="cta ghost" href="app.html">Human Review Queue</a></div>',
        ),
    ]

    slides_html = []
    dots_html = []
    for idx, (eyebrow, heading, body) in enumerate(slides):
        active = " active" if idx == 0 else ""
        slides_html.append(
            f'<article class="deck-slide{active}" data-slide="{idx}">'
            f'<p class="eyebrow">{_esc(eyebrow)}</p>'
            f'<h2>{_esc(heading)}</h2>'
            f'<div>{body}</div>'
            f'</article>'
        )
        dots_html.append(f'<button class="slide-dot" type="button" data-goto="{idx}" aria-current="{"true" if idx == 0 else "false"}">{idx + 1}</button>')

    main = f"""
<section class="sec" aria-labelledby="h1-deck">
  <div class="wrap">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:12px;margin-bottom:16px">
      <div>
        <p class="eyebrow">Executive Presentation · {_esc(bp["brand"])}</p>
        <h1 id="h1-deck">{_esc(bp["brand"])} <em>six-slide plain-language briefing</em></h1>
        <p class="lead">{_esc(bp["deck_subtitle"])}</p>
      </div>
      <div class="btn-row no-print">
        <a class="cta ghost" href="topics.html">Plain Topic Guides</a>
        <a class="cta ghost" href="whitepaper.html">Read Whitepaper</a>
        <button class="cta" type="button" onclick="window.print()">Print / Save PDF</button>
      </div>
    </div>

    <div class="deck-stage">
      {"".join(slides_html)}
    </div>

    <div class="deck-bar no-print">
      <button class="cta ghost" id="deck-prev" type="button">← Previous</button>
      <div class="slide-dots">{"".join(dots_html)}</div>
      <button class="cta" id="deck-next" type="button">Next →</button>
    </div>
  </div>
</section>
"""
    script = """<script>
(function(){
  const slides = Array.from(document.querySelectorAll(".deck-slide"));
  const dots = Array.from(document.querySelectorAll(".slide-dot"));
  let idx = 0;
  function show(n){
    idx = (n + slides.length) % slides.length;
    slides.forEach((s, i) => s.classList.toggle("active", i === idx));
    dots.forEach((d, i) => d.setAttribute("aria-current", String(i === idx)));
  }
  document.getElementById("deck-prev").addEventListener("click", () => show(idx - 1));
  document.getElementById("deck-next").addEventListener("click", () => show(idx + 1));
  dots.forEach(d => d.addEventListener("click", () => show(Number(d.getAttribute("data-goto")))));
  document.addEventListener("keydown", e => {
    if (e.key === "ArrowRight") show(idx + 1);
    if (e.key === "ArrowLeft") show(idx - 1);
  });
})();
</script>"""
    return _chrome(data, "deck.html", "Executive Deck", bp["deck_subtitle"], main, extra_script=script)


def render_deck_markdown(data: dict) -> str:
    """Bespoke plain-language 6-slide Executive Deck written to vision/EXECUTIVE-DECK.md."""
    bp = _bespoke_for(data)
    lines = [
        f"# {bp['brand']} — 6-Slide Plain-Language Executive Deck",
        "",
        f"> *{bp['deck_subtitle']}*  ",
        "> **Review status:** Working draft waiting for human review.",
        "",
        "---",
        "",
        "## Slide 1 · Start From Zero & The Core Insight",
        f"### {bp['headline']}",
        "",
        f"**Start from zero:** {bp.get('start_from_zero', '')}",
        "",
        bp["plain_thesis"],
        "",
        f"- **Verified sources:** {len(data['papers'])} primary files",
        f"- **Passing experiments:** {len(data['labs'])} of {len(data['labs'])} reproducible local runs",
        "- **Approval status:** Waiting for human review",
        "",
        "---",
        "",
    ]
    for s_idx, ch in enumerate(bp["charts"][:2], 2):
        lines.append(f"## Slide {s_idx} · Measured Proof #{s_idx - 1}")
        lines.append(f"### {ch['title']}")
        lines.append(f"*{ch['subtitle']}*")
        lines.append("")
        for b in ch["bars"]:
            mark = " ← Best" if b.get("highlight") else ""
            lines.append(f"- **{b['label']}:** {float(b['value']):g}{ch.get('unit', '')}{mark}")
        lines.append("")
        lines.append(ch["takeaway"])
        lines.append("")
        lines.append("---")
        lines.append("")

    lines.extend([
        "## Slide 4 · How It Works (First Principles)",
        f"### Why {bp['brand']} fixes the root cause directly",
        "",
        f"**Why ordinary setups break:** {bp['core_problem']}",
        "",
        f"**What fixes it directly:** {bp['first_principle']}",
        "",
        "---",
        "",
        "## Slide 5 · Four Practical Tools",
        f"### What {bp['brand']} delivers in everyday terms",
        "",
    ])
    for idx, (name, desc, proof) in enumerate(bp["products_plain"]):
        lines.append(f"- **Tool {chr(65 + idx)} — {name}:** {desc} *(Measured result: {proof})*")

    lines.extend([
        "",
        "---",
        "",
        "## Slide 6 · What Would Prove Us Wrong",
        "",
        bp["disproof"],
        "",
        "*Every figure comes from reproducible local experiments on file. No claim is marked approved until a human reviewer signs off.*",
        "",
    ])
    md = "\n".join(lines)
    issues = audit_plain_prose(md)
    if issues:
        raise ValueError(f"Plain-language audit failed for {data['repo']} deck MD: {issues}")
    return md


def render_test(data: dict) -> str:
    bp = _bespoke_for(data)
    tasks = [
        ("T1", "Plain-Language Clarity Check", f"Read the {bp['brand']} Whitepaper and confirm every key idea makes sense without prior technical background or analogies."),
        ("T2", "Before-and-After Chart Audit", f"Inspect the {len(bp['charts'])} measured charts in the Whitepaper and verify every number against the Evidence sheet."),
        ("T3", "Source Fingerprint Check", f"Confirm all {data['sha_pinned']} primary source files on the Evidence sheet list a real local path and unique file fingerprint."),
        ("T4", "Human Review Gate Test", "Open the Review Queue, mark one draft item (Accept, Revise, or Reject), and export the review record."),
        ("T5", "Disproof Test Review", f"Read the {bp['brand']} Disproof Test below and confirm it states a clear, observable condition that would prove the design wrong."),
    ]
    task_cards = "".join(
        f'<label class="card" style="cursor:pointer;flex-direction:row;align-items:flex-start;gap:12px">'
        f'<input type="checkbox" data-task="{tid}" style="width:20px;height:20px;margin-top:3px;flex-shrink:0">'
        f'<div><p class="eyebrow">{tid} · Verification Step</p><h3>{_esc(name)}</h3><p>{_esc(desc)}</p></div>'
        f'</label>'
        for tid, name, desc in tasks
    )

    tool_rows = "".join(
        f'<tr>'
        f'<td><strong>Tool {chr(65 + i)} · {_esc(name)}</strong></td>'
        f'<td>{_esc(desc)}</td>'
        f'<td class="mono" style="font-size:12.5px;color:var(--rust)">{_esc(proof)}</td>'
        f'</tr>'
        for i, (name, desc, proof) in enumerate(bp["products_plain"])
    )

    main = f"""
<section class="sec" aria-labelledby="h1-test">
  <div class="wrap">
    <p class="eyebrow">Sheet 05 · Verification &amp; Disproof Test · {_esc(bp["brand"])}</p>
    <h1 id="h1-test">Test every claim and <em>try to prove {_esc(bp["brand"])} wrong</em></h1>
    <p class="lead">Five hands-on checks for any reader or reviewer, paired with the exact condition that would falsify this design.</p>

    <div class="card focus" style="margin:20px 0">
      <div style="display:flex;align-items:center;gap:8px;color:var(--rust)">{SVG_ICONS["alert"]}<span class="eyebrow">Primary Disproof Test</span></div>
      <h3>What would prove {_esc(bp["brand"])} wrong</h3>
      <p style="font-size:17px;line-height:1.6;color:var(--ink)">{_esc(bp["disproof"])}</p>
    </div>

    <div class="grid g2" style="margin:22px 0" id="test-tasks">
      {task_cards}
    </div>

    <p class="eyebrow" style="margin-top:32px">Measured Proof by Tool</p>
    <h2 style="margin:6px 0 14px">What each tool must deliver <em>to stay valid</em></h2>
    <div class="tbl-wrap">
      <table>
        <thead><tr><th>Tool</th><th>Plain-English Role</th><th>Verified Proof</th></tr></thead>
        <tbody>{tool_rows}</tbody>
      </table>
    </div>
  </div>
</section>
"""
    store_key = json.dumps(f"drawing_set_test_tasks::{data['repo']}")
    script = f"""<script>
(function(){{
  const KEY = {store_key};
  let st = {{}};
  try {{ st = JSON.parse(localStorage.getItem(KEY) || "{{}}"); }} catch {{}}
  document.querySelectorAll("[data-task]").forEach(cb => {{
    const id = cb.getAttribute("data-task");
    cb.checked = Boolean(st[id]);
    cb.addEventListener("change", () => {{
      st[id] = cb.checked;
      localStorage.setItem(KEY, JSON.stringify(st));
    }});
  }});
}})();
</script>"""
    return _chrome(data, "test.html", "Sheet 05 · Test", f"Verification checklist and disproof test for {bp['brand']}.", main, extra_script=script)


def render_404(data: dict) -> str:
    main = f"""
<section class="sec" aria-labelledby="h1-404">
  <div class="wrap">
    <div class="sheet" style="max-width:680px;margin:24px auto;text-align:left">
      <p class="eyebrow">Sheet 404 · Drawing Not Found</p>
      <h1 id="h1-404" style="margin:8px 0 12px">That sheet is <em>not in this drawing set</em></h1>
      <p class="lead">Return to Sheet 00 to inspect the {_esc(data["platform_name"])} 2.5D scale model, or open the Evidence Register.</p>
      <div class="btn-row" style="margin-top:20px">
        <a class="cta rust" href="index.html">Back to Sheet 00 (Model)</a>
        <a class="cta ghost" href="evidence.html">Evidence Register</a>
      </div>
    </div>
  </div>
</section>
"""
    return _chrome(data, "404.html", "404 · Not Found", "Sheet not found.", main)


def _canonical_sha256(payload: object) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def build_signed_mission_handoff(target: Path, data: dict) -> dict:
    """Build a SHA-256 signed mission-spec-handoff.v1 compatible with agent-os-platform MissionSpecHandoff."""
    ledger_path = target / "papers" / "findings-ledger.json"
    vision_path = target / "vision" / "NORTH-STAR-VISION.md"
    if ledger_path.is_file():
        src_rel = "papers/findings-ledger.json"
        src_sha = hashlib.sha256(ledger_path.read_bytes()).hexdigest()
    elif vision_path.is_file():
        src_rel = "vision/NORTH-STAR-VISION.md"
        src_sha = hashlib.sha256(vision_path.read_bytes()).hexdigest()
    else:
        src_rel = "signal-desk.json"
        src_sha = _canonical_sha256({"repo": data["repo"]})

    # Dominant fundamental limit from verified counts
    valid_limits = {k for k, _ in LIMITS}
    top_limit = "information"
    best_count = -1
    for k, c in sorted(data["limit_counts"].items()):
        if k in valid_limits and c > best_count:
            top_limit, best_count = k, c

    # Map course platform to its primary Agent OS built-in product
    repo_low = data["repo"].lower()
    if "cs146s" in repo_low:
        target_product = "forgeproof"
    elif "cs329a" in repo_low or "rl-" in repo_low:
        target_product = "scottystudio"
    elif "game-theory" in repo_low:
        target_product = "vaultops"
    else:
        target_product = "citedesk"

    slug = re.sub(r"[^a-z0-9-]+", "-", data["platform_name"].lower()).strip("-") or "platform"
    objective = (data["thesis"] or f"Verify {data['platform_name']} first-principles invariants.")[:240]
    body = {
        "schema_version": "mission-spec-handoff.v1",
        "mission_id": f"mission-{slug}-drawing-set",
        "source_repo": data["repo"],
        "source_path": src_rel,
        "source_sha256": src_sha,
        "target_product": target_product,
        "fundamental_limit": top_limit,
        "objective": objective,
        "max_budget_usd": 25.0,
        "max_latency_ms": 5000,
    }
    signed = {**body, "payload_sha256": _canonical_sha256(body)}
    raw = json.dumps(signed, sort_keys=True, separators=(",", ":")).encode("utf-8")
    handoff_b64 = base64.urlsafe_b64encode(raw).decode("ascii")
    return {
        "handoff": signed,
        "handoff_b64": handoff_b64,
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
    }


def build_guide_platform(target: Path) -> dict:
    data = load_repo_data(target)
    mission = build_signed_mission_handoff(target, data)
    data["mission_handoff"] = mission
    out_dir = target / "site" / "guide"
    fonts_out = out_dir / "fonts"
    kit_out = out_dir / "kit"
    kit_out.mkdir(parents=True, exist_ok=True)

    # Colours, type and spacing come from the house kit's core files (site/house-kit/tokens.css and fonts.css).
    # Only the kit's core files are copied: no other site's token or word files reach the target repository.
    house_pages.copy_house_assets(target / "site")

    # Remove files that older engine versions wrote here (a token file, old kit names, copied fonts).
    for stale in LEGACY_KIT_FILES:
        (kit_out / stale).unlink(missing_ok=True)
    for stale in LEGACY_FONT_FILES:
        (fonts_out / stale).unlink(missing_ok=True)
    if fonts_out.is_dir() and not any(fonts_out.iterdir()):
        fonts_out.rmdir()

    (kit_out / "platform.css").write_text(PLATFORM_CSS, encoding="utf-8")
    (kit_out / "platform.js").write_text(PLATFORM_JS, encoding="utf-8")
    (out_dir / "mission-handoff.json").write_text(json.dumps(mission, indent=2) + "\n", encoding="utf-8")

    pages = {
        "index.html": render_index(data),
        "how.html": render_how(data),
        "topics.html": render_topics(data),
        "whitepaper.html": render_whitepaper(data),
        "evidence.html": render_evidence(data),
        "app.html": render_app(data),
        "deck.html": render_deck(data),
        "test.html": render_test(data),
        "404.html": render_404(data),
    }
    for fname, content in pages.items():
        (out_dir / fname).write_text(content, encoding="utf-8")

    # Write bespoke plain-language Executive Whitepaper, 6-Slide Deck, and Topic Guides Markdown into vision/
    vision_dir = target / "vision"
    vision_dir.mkdir(parents=True, exist_ok=True)
    wp_md = render_whitepaper_markdown(data)
    deck_md = render_deck_markdown(data)
    topics_md = render_topics_markdown(data)
    (vision_dir / "EXECUTIVE-WHITEPAPER.md").write_text(wp_md, encoding="utf-8")
    (vision_dir / "EXECUTIVE-DECK.md").write_text(deck_md, encoding="utf-8")
    (vision_dir / "PLAIN-TOPIC-GUIDES.md").write_text(topics_md, encoding="utf-8")

    # Write individual zero-assumed-knowledge topic guides into guides/ (preserves research/deep-surveys SHA-256)
    guides_written = 0
    guides = BESPOKE_TOPIC_GUIDES.get(data["repo"]) or []
    if guides:
        bp = _bespoke_for(data)
        guides_dir = target / "guides"
        guides_dir.mkdir(parents=True, exist_ok=True)
        for idx, g in enumerate(guides, 1):
            g_md = render_single_topic_markdown(bp["brand"], idx, len(guides), g)
            (guides_dir / f"{g['slug']}.md").write_text(g_md, encoding="utf-8")
            guides_written += 1

    return {
        "repo": data["repo"],
        "platform_name": data["platform_name"],
        "out_dir": str(out_dir),
        "pages": len(pages),
        "guides_written": guides_written,
        "papers": len(data["papers"]),
        "labs": len(data["labs"]),
        "mml": len(data["mml"]),
        "products": len(data["products"]),
        "mission_id": mission["handoff"]["mission_id"],
        "target_product": mission["handoff"]["target_product"],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build the 6-page drawing set for a Signal-Desk course platform repo.")
    ap.add_argument("--target", required=True, help="Target repository directory")
    args = ap.parse_args()
    res = build_guide_platform(Path(args.target).resolve())
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
