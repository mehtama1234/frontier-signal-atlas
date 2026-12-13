#!/usr/bin/env python3
"""Canonical Sense-to-Silicon (S2S) 6-Page Platform Drawing-Set Builder.

Generates `site/s2s/` (Sheet 00 Model, Sheet 01 How it works, Sheet 02 Evidence Register,
Sheet 03 Review Queue, Sheet 04 Executive Deck, Sheet 05 Test & Falsifiers, plus 404.html)
for ANY Signal-Desk OS course platform repository.

Design grammar mirrors `frontier-signal-atlas/design/s2s/` (warm archival paper `#f4ede1` /
`#fbf8f2`, espresso `#3a2e26`, rust `#9b4019` focus, peach `#e3b98f`, Fraunces + Inter Tight +
JetBrains Mono self-hosted OFL fonts, zero external CDN requests, 2.5D isometric architectural
scale model SVG).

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
import shutil
from collections import Counter
from pathlib import Path

LIMITS = [
    ("information", "Information"),
    ("waiting_or_movement", "Waiting or movement"),
    ("feedback_or_delay", "Feedback or delay"),
    ("sample_support", "Sample support"),
    ("boundary_constraint", "Boundary constraint"),
    ("incentive_or_proxy_gap", "Incentive or proxy gap"),
]

NAV = [
    ("index.html", "Model"),
    ("how.html", "How it works"),
    ("evidence.html", "Evidence"),
    ("app.html", "Review queue"),
    ("deck.html", "Deck"),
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
    fill_l = "url(#s2s-hatch)" if ghost else "#ece4d5"
    fill_r = "url(#s2s-hatch)" if ghost else "#dccfba"
    fill_t = "url(#s2s-hatch)" if ghost else "#fbf8f2"
    parts = [
        f'<path d="{left}" fill="{fill_l}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{dash}/>',
        f'<path d="{right}" fill="{fill_r}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{dash}/>',
        f'<path d="{top}" fill="{fill_t}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{dash}/>',
    ]
    if focus:
        parts.append(f'<path d="{top}{left}{right}" fill="rgba(155,64,25,.12)"/>')
    return "".join(parts)


def build_isometric_model_svg(data: dict) -> str:
    """2.5D Isometric Scale Model SVG (exact Sense-to-Silicon drawing grammar)."""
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
        '<svg class="s2s-floor" viewBox="0 0 880 510" role="img" aria-labelledby="s2s-model-title">',
        f'<title id="s2s-model-title">{_esc(data["platform_name"])} 2.5D architectural scale model: five stacked evidence layers supporting four product towers, with the Meaning Review Gate highlighted in rust.</title>',
        '<defs><pattern id="s2s-hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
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
        chunks.append(f'<a class="s2s-st" href="{layer["href"]}" data-station="{layer["key"]}">')
        chunks.append(f'<g class="s2s-drop" style="animation-delay:{i * 65}ms">')
        chunks.append(_iso_box(0, 0, z, A, B, H, focus=focus, ghost=ghost))
        chunks.append(
            f'<g class="s2s-leaders">'
            f'<polyline points="{ex:.1f},{ey:.1f} {(ex + 22):.1f},{ey:.1f} {(tx - 8):.1f},{ey:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="1.25"{" stroke-dasharray=\"3 3\"" if ghost else ""}/>'
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="2.8" fill="{col}"/>'
            f'</g>'
        )
        chunks.append(
            f'<g class="s2s-lbl">'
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
        chunks.append(f'<a class="s2s-st" href="how.html#product-{_esc(prod["letter"])}" style="text-decoration:none">')
        chunks.append(f'<g class="s2s-drop" style="animation-delay:{(len(layers) + idx) * 45}ms">')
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
        f'STATUS: DRAFT · CLAIMS_ALLOWED: FALSE · REV A</text>'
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


S2S_PLATFORM_CSS = """/* Sense-to-Silicon Platform Drawing Set Stylesheet (zero external CDN) */
@font-face{font-family:'Fraunces';font-style:normal;font-weight:400;font-display:swap;src:url(../fonts/fraunces-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Fraunces';font-style:italic;font-weight:400;font-display:swap;src:url(../fonts/fraunces-latin-400-italic.woff2) format('woff2')}
@font-face{font-family:'Inter Tight';font-style:normal;font-weight:400;font-display:swap;src:url(../fonts/inter-tight-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Inter Tight';font-style:normal;font-weight:500 600;font-display:swap;src:url(../fonts/inter-tight-latin-500-normal.woff2) format('woff2')}
@font-face{font-family:'JetBrains Mono';font-style:normal;font-weight:400;font-display:swap;src:url(../fonts/jetbrains-mono-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'JetBrains Mono';font-style:normal;font-weight:500 600;font-display:swap;src:url(../fonts/jetbrains-mono-latin-500-normal.woff2) format('woff2')}

*,*::before,*::after{box-sizing:border-box;min-width:0}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--s2s-page);color:var(--s2s-ink);font:400 16px/1.55 var(--s2s-sans);overflow-x:hidden}
a{color:var(--s2s-ink);text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}
a:hover{color:var(--s2s-rust)}
.dk a{color:#fbf8f2}.dk a:hover{color:#e3b98f}
:focus-visible{outline:2px solid var(--s2s-ink);outline-offset:2px}
.dk :focus-visible{outline-color:#fbf8f2}
.skip{position:absolute;left:8px;top:-60px;background:var(--s2s-paper);color:var(--s2s-ink);padding:10px 14px;border:1.5px solid var(--s2s-ink);border-radius:6px;z-index:50}
.skip:focus{top:8px}
.wrap{max-width:1280px;margin:0 auto;padding:0 16px}
@media(min-width:720px){.wrap{padding:0 32px}}
.mono{font-family:var(--s2s-mono)}
.eyebrow{font:500 12px/1.4 var(--s2s-mono);letter-spacing:.08em;text-transform:uppercase;color:var(--s2s-muted);margin:0}
.dk .eyebrow{color:#e3b98f}
h1,h2,h3{font-family:var(--s2s-serif);font-weight:400;margin:0;letter-spacing:-.005em}
h1{font-size:clamp(30px,3.6vw,48px);line-height:1.08}
h2{font-size:clamp(24px,2.6vw,34px);line-height:1.14}
h3{font-size:clamp(18px,1.8vw,22px);line-height:1.25}
h1 em,h2 em,h3 em{font-style:italic;color:var(--s2s-rust)}
.dk h1 em,.dk h2 em{color:#e3b98f}
.lead{font-size:17px;line-height:1.55;max-width:68ch;color:var(--s2s-muted);margin:10px 0 0}
.dk .lead{color:#ece4d5}
.dk{background:#3a2e26;color:#fbf8f2}
.sec{padding:40px 0}
@media(max-width:719px){.sec{padding:28px 0}}

/* Header */
.hd{background:#3a2e26;color:#fbf8f2;border-bottom:1px solid #54493f;position:sticky;top:0;z-index:30}
.hd .wrap{display:flex;align-items:center;gap:8px 18px;min-height:60px;flex-wrap:wrap}
.brand{font:500 13px/1 var(--s2s-mono);letter-spacing:.08em;text-decoration:none;display:inline-flex;align-items:center;gap:8px;min-height:44px;margin-right:auto;white-space:nowrap}
.brand-badge{background:#9b4019;color:#fbf8f2;padding:3px 7px;border-radius:4px;font-size:11px}
.nav{display:flex;gap:4px 16px;align-items:center;flex-wrap:wrap;margin:0;padding:0;list-style:none}
.nav a{display:inline-flex;align-items:center;min-height:40px;font-size:14px;white-space:nowrap}
.nav a[aria-current=page]{color:#e3b98f;text-decoration-thickness:2px}
.theme-btn{font:500 12px/1 var(--s2s-mono);min-height:36px;padding:0 10px;border:1px solid #e3b98f;border-radius:6px;background:transparent;color:#fbf8f2;cursor:pointer}
.theme-btn:hover{background:#54493f}
.menu-btn{display:none;min-height:40px;padding:0 12px;border:1px solid #e3b98f;border-radius:6px;background:transparent;color:#fbf8f2;font:500 14px var(--s2s-sans);cursor:pointer}
@media(max-width:860px){
  .menu-btn{display:inline-flex;align-items:center}
  .nav{display:none;width:100%;flex-direction:column;align-items:stretch;padding:6px 0 12px}
  .nav.open{display:flex}
}

/* Sheet + Cards */
.sheet{background:var(--s2s-paper);color:var(--s2s-ink);border:1px solid var(--s2s-line);border-radius:6px;padding:22px;box-shadow:6px 6px 0 rgba(58,46,38,.08)}
.sheet--drawing{background:#fbf8f2;color:#211a16;border-color:#dccfba}
.sheet--drawing .cap,.sheet--drawing .eyebrow{color:#54493f}
.sheet--drawing .figfoot{border-top-color:#dccfba}
.sheet--drawing .cta.ghost{color:#211a16;border-color:#211a16}
.sheet--drawing .cta.ghost:hover{background:#ece4d5}
@media(max-width:719px){.sheet{padding:14px}}
.hero-top{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:18px 36px;align-items:end;margin-bottom:18px}
@media(max-width:960px){.hero-top{grid-template-columns:1fr}}
.hero-legend{margin:0;padding:0;list-style:none;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 20px;font:400 13px/1.4 var(--s2s-mono)}
@media(max-width:560px){.hero-legend{grid-template-columns:1fr}}
.hero-legend li{display:flex;justify-content:space-between;gap:10px;border-bottom:1px solid var(--s2s-line);padding:5px 0}
.hero-legend .focus{color:var(--s2s-rust);font-weight:500}
.s2s-floor{width:100%;height:auto;display:block}
.s2s-floor a.s2s-st{cursor:pointer;text-decoration:none}
.s2s-floor a.s2s-st text{text-decoration:none}
.s2s-floor a.s2s-st:hover path{filter:brightness(.96)}
.figfoot{display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;justify-content:space-between;border-top:1px solid var(--s2s-line);padding-top:14px;margin-top:14px}
.cap{font:400 12px/1.5 var(--s2s-mono);color:var(--s2s-muted);margin:0;max-width:85ch}

/* Grids */
.grid{display:grid;gap:18px}
.g2{grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr))}
.g3{grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr))}
.g4{grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr))}
.card{background:var(--s2s-paper);border:1px solid var(--s2s-line);border-radius:6px;padding:18px;display:flex;flex-direction:column;gap:8px}
.card.focus{border-color:var(--s2s-rust);border-width:1.5px}
.card p{margin:0;color:var(--s2s-muted);font-size:15px}
.kpi-val{font:400 32px/1.1 var(--s2s-serif);color:var(--s2s-ink)}
.kpi-val.rust{color:var(--s2s-rust)}
.badge{display:inline-flex;align-items:center;font:500 11.5px/1.2 var(--s2s-mono);padding:3px 8px;border-radius:4px;border:1px solid var(--s2s-line);background:var(--s2s-sand);color:var(--s2s-ink)}
.badge.rust{border-color:var(--s2s-rust);color:var(--s2s-rust);background:rgba(155,64,25,.08)}
.ghost-tag{display:inline-flex;align-items:center;font:500 12px/1.3 var(--s2s-mono);color:var(--s2s-muted);border:1.5px dashed #8f7d69;border-radius:6px;padding:3px 8px;background:var(--s2s-page)}

/* Buttons & Controls */
.btn-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.cta{display:inline-flex;align-items:center;justify-content:center;min-height:40px;padding:0 15px;border-radius:6px;font:500 14px var(--s2s-sans);text-decoration:none;border:1.5px solid var(--s2s-ink);background:var(--s2s-ink);color:var(--s2s-paper);cursor:pointer}
.cta:hover{opacity:.88;color:var(--s2s-paper)}
.cta.ghost{background:transparent;color:var(--s2s-ink)}
.cta.ghost:hover{background:var(--s2s-sand);color:var(--s2s-ink)}
.cta.rust{background:var(--s2s-rust);border-color:var(--s2s-rust);color:#fbf8f2}
.chip{min-height:36px;padding:0 12px;border:1.5px solid var(--s2s-line);border-radius:6px;background:var(--s2s-paper);color:var(--s2s-ink);font:500 13px var(--s2s-mono);cursor:pointer}
.chip[aria-pressed=true]{background:var(--s2s-ink);color:var(--s2s-paper);border-color:var(--s2s-ink)}
input[type=search],input[type=text],select,textarea{font:400 15px var(--s2s-sans);color:var(--s2s-ink);background:var(--s2s-paper);border:1.5px solid var(--s2s-line);border-radius:6px;min-height:40px;padding:7px 11px;width:100%}

/* Tables */
.tbl-wrap{overflow-x:auto;border:1.5px solid var(--s2s-line);border-radius:6px;background:var(--s2s-paper)}
table{border-collapse:collapse;width:100%;font-size:14px}
th{font:500 11.5px var(--s2s-mono);letter-spacing:.06em;text-transform:uppercase;color:var(--s2s-muted);text-align:left;padding:11px 12px;border-bottom:1.5px solid var(--s2s-line);white-space:nowrap}
td{padding:11px 12px;border-bottom:1px solid var(--s2s-line);vertical-align:top}
tr:last-child td{border-bottom:0}
pre.arch{background:var(--s2s-sand);border:1px solid var(--s2s-line);border-radius:6px;padding:16px;font:12.5px/1.5 var(--s2s-mono);overflow-x:auto;margin:0;color:var(--s2s-ink)}

/* Deck */
.deck-stage{background:var(--s2s-paper);border:1.5px solid var(--s2s-line);border-radius:8px;padding:clamp(22px,4vw,48px);min-height:420px;display:flex;flex-direction:column;justify-content:space-between;gap:20px;box-shadow:6px 6px 0 rgba(58,46,38,.08)}
.deck-slide{display:none;flex-direction:column;gap:16px}
.deck-slide.active{display:flex}
.deck-bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-top:16px}
.slide-dots{display:flex;gap:6px;flex-wrap:wrap}
.slide-dot{min-width:38px;min-height:38px;border:1.5px solid var(--s2s-line);border-radius:6px;background:var(--s2s-paper);color:var(--s2s-ink);font:500 12px var(--s2s-mono);cursor:pointer}
.slide-dot[aria-current=true]{background:var(--s2s-rust);border-color:var(--s2s-rust);color:#fbf8f2}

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

S2S_PLATFORM_JS = """/* Sense-to-Silicon Platform Drawing Set — interactive controls */
(function(){
  const root = document.documentElement;
  const savedTheme = localStorage.getItem("s2s_platform_theme");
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
      localStorage.setItem("s2s_platform_theme", next);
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
<title>{_esc(title)} · {_esc(data["platform_name"])} S2S</title>
<meta name="description" content="{_esc(desc)}">
<meta name="theme-color" content="#3a2e26">
<link rel="preload" href="fonts/fraunces-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/inter-tight-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/jetbrains-mono-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="kit/s2s-tokens.css">
<link rel="stylesheet" href="kit/s2s-platform.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="hd dk">
  <div class="wrap">
    <a class="brand" href="index.html">
      <span class="brand-badge">S2S</span>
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
      <p class="eyebrow">{_esc(data["platform_name"])} · Sense-to-Silicon Drawing Set</p>
      <p style="margin:8px 0 0;max-width:56ch">Every paper hash, Zero-GPU lab metric, product specification, and review-gate count is generated directly from <code>{_esc(data["repo"])}</code>. Drafts remain <code>claims_allowed: false</code> until human Meaning Review.</p>
    </div>
    <nav aria-label="Footer"><ul>{footer_nav}</ul></nav>
  </div>
</footer>
<script src="kit/s2s-platform.js" defer></script>
{extra_script}
</body>
</html>
"""


def render_index(data: dict) -> str:
    svg = build_isometric_model_svg(data)
    prods_cards = []
    for p in data["products"]:
        prods_cards.append(
            f'<article class="card">'
            f'<p class="eyebrow">{_esc(p["code"])} · {_esc(p["limits"] or "First-principles limit")}</p>'
            f'<h3>{_esc(p["name"])}</h3>'
            f'<p>{_esc(p["mechanism"] or p["subtitle"] or "Specification on file in vision/PRODUCTS-A-B-C-D-SPECS.md.")}</p>'
            f'<p class="mono" style="font-size:12.5px;color:var(--s2s-rust);margin-top:auto"><strong>North Star:</strong> {_esc(p["north_star"] or "—")}</p>'
            f'</article>'
        )
    if not prods_cards:
        prods_cards.append('<article class="card"><span class="ghost-tag">— · vision/PRODUCTS-A-B-C-D-SPECS.md not wired</span></article>')

    mission = data.get("mission_handoff") or {}
    b64_token = mission.get("handoff_b64", "")
    target_prod = (mission.get("handoff") or {}).get("target_product", "citedesk")
    figfoot_buttons = f"""
        <div class="btn-row">
          <a class="cta rust" href="app.html">Open Review Queue ({len(data["mml"])})</a>
          <a class="cta ghost" href="evidence.html">Inspect Evidence ({len(data["papers"])})</a>
          <a class="cta ghost" href="deck.html">Executive Deck</a>
          <button class="cta ghost" id="copy-handoff" type="button" data-b64="{_esc(b64_token)}" title="Copy SHA-256 signed MissionSpecHandoff token for Agent OS ({_esc(target_prod)})">Copy MissionSpec (?handoff_b64=)</button>
          <a class="cta ghost" href="mission-handoff.json">MissionSpec JSON</a>
        </div>"""

    main = f"""
<section class="sec" aria-labelledby="h1-model">
  <div class="wrap">
    <div class="hero-top">
      <div>
        <p class="eyebrow">Sheet 00 · Architectural Scale Model · {_esc(data["repo"])}</p>
        <h1 id="h1-model">{_esc(data["platform_name"])}: <em>four products on one review-gated kernel</em></h1>
        <p class="lead">{_esc(data["thesis"])}</p>
      </div>
      <ul class="hero-legend" aria-label="Scale model live readings">
        <li><span>L0 · Pinned papers</span><strong class="s2s-num">{len(data["papers"])} ({data["sha_pinned"]} SHA)</strong></li>
        <li><span>L1 · Active limits</span><strong class="s2s-num">{data["active_limits"]} / 6</strong></li>
        <li><span>L2 · Zero-GPU labs</span><strong class="s2s-num">{len(data["labs"])} PASS</strong></li>
        <li><span>L3 · Product specs</span><strong class="s2s-num">{len(data["products"])} A–D</strong></li>
        <li class="focus"><span>L4 · Review gate</span><strong class="s2s-num">{data["claims_false"]} of {len(data["mml"])} held</strong></li>
        <li><span>Claims allowed</span><strong class="s2s-num">{"true" if data["ledger_claims"] else "false"}</strong></li>
      </ul>
    </div>

    <div class="sheet sheet--drawing">
      {svg}
      <div class="figfoot">
        <p class="cap">Click any layer or product tower in the scale model to inspect its underlying evidence, causal mechanics, or Meaning Review queue. The Meaning Review Gate is highlighted in rust: no draft ships as an approved claim without human sign-off.</p>
        {figfoot_buttons}
      </div>
    </div>
  </div>
</section>

<section class="sec" style="padding-top:12px" aria-labelledby="h2-products">
  <div class="wrap">
    <p class="eyebrow">Roofline Towers · Products A–D</p>
    <h2 id="h2-products" style="margin:6px 0 18px">Four interlocking products built on <em>one shared kernel</em></h2>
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
      btn.textContent = "Copied ?handoff_b64= ✓";
      setTimeout(() => { btn.textContent = prev; }, 1800);
    } catch {
      window.location.href = "mission-handoff.json";
    }
  });
})();
</script>"""
    return _chrome(data, "index.html", "Sheet 00 · Model", f"2.5D Sense-to-Silicon scale model for {data['platform_name']}.", main, extra_script=copy_script)


def render_how(data: dict) -> str:
    limits_svg = build_limits_chart_svg(data)
    prod_rows = []
    for p in data["products"]:
        prod_rows.append(
            f'<article class="card" id="product-{_esc(p["letter"])}">'
            f'<div style="display:flex;justify-content:space-between;gap:8px;align-items:center">'
            f'<span class="badge rust">{_esc(p["code"])}</span>'
            f'<span class="mono" style="font-size:12px;color:var(--s2s-muted)">{_esc(p["limits"])}</span>'
            f'</div>'
            f'<h3>{_esc(p["name"])}{(" — " + _esc(p["subtitle"])) if p["subtitle"] else ""}</h3>'
            f'<p><strong>Target User:</strong> {_esc(p["target_user"] or "—")}</p>'
            f'<p><strong>Mechanism:</strong> {_esc(p["mechanism"] or "—")}</p>'
            f'<p><strong>2-Week Falsifiable MVP:</strong> {_esc(p["mvp"] or "—")}</p>'
            f'<p><strong>North-Star Metric:</strong> {_esc(p["north_star"] or "—")}</p>'
            f'<p style="color:var(--s2s-rust)"><strong>Kill Criteria:</strong> {_esc(p["kill_criteria"] or "—")}</p>'
            f'</article>'
        )
    arch_block = (
        f'<pre class="arch">{_esc(data["arch_diagram"])}</pre>'
        if data["arch_diagram"]
        else '<span class="ghost-tag">— · vision/SYSTEM-DESIGN-ARCHITECTURE.md diagram not wired</span>'
    )

    main = f"""
<section class="sec" aria-labelledby="h1-how">
  <div class="wrap">
    <p class="eyebrow">Sheet 01 · Causal Architecture</p>
    <h1 id="h1-how">How {_esc(data["platform_name"])} turns <em>raw sources into gated products</em></h1>
    <p class="lead">Every product capability traces down five rungs to a fundamental physical, data, time, or incentive limit—verified in pure Python before reaching the human Meaning Review gate.</p>

    <div class="grid g3" style="margin-top:24px">
      <article class="card">
        <span class="badge">Stage 01</span>
        <h3>Pin Primary Sources</h3>
        <p>{len(data["papers"])} papers &amp; primary artifacts pinned with SHA-256 hashes in <code>papers/findings-ledger.json</code>. Zero unverified citations.</p>
      </article>
      <article class="card">
        <span class="badge">Stage 02</span>
        <h3>Climb the 5-Rung Why-Ladder</h3>
        <p>{len(data["mml"])} MML packets explain each mechanism in 4–6 everyday words before attaching formal terms, bottoming out in 6 fundamental limits.</p>
      </article>
      <article class="card">
        <span class="badge rust">Stage 03</span>
        <h3>Verify &amp; Gate</h3>
        <p>{len(data["labs"])} deterministic Zero-GPU labs test the causal deltas. All drafts stay <code>claims_allowed: false</code> until human Meaning Review.</p>
      </article>
    </div>
  </div>
</section>

<section class="sec" id="limits" style="padding-top:8px" aria-labelledby="h2-limits">
  <div class="wrap">
    <div class="sheet sheet--drawing">
      <p class="eyebrow">Fundamental Limits Register</p>
      <h2 id="h2-limits" style="margin:6px 0 12px">Where the <em>hard bottlenecks</em> actually sit</h2>
      {limits_svg}
      <div class="figfoot">
        <p class="cap">Counts aggregate pinned papers, Zero-GPU verification labs, and validated MML packets in {_esc(data["repo"])}. Hatched bars mark limits with zero signals currently logged.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="kernel" style="padding-top:8px" aria-labelledby="h2-kernel">
  <div class="wrap">
    <p class="eyebrow">Shared Kernel Blueprint · vision/SYSTEM-DESIGN-ARCHITECTURE.md</p>
    <h2 id="h2-kernel" style="margin:6px 0 16px">Closed-loop <em>shared system architecture</em></h2>
    <div class="sheet">{arch_block}</div>
  </div>
</section>

<section class="sec" style="padding-top:8px" aria-labelledby="h2-specs">
  <div class="wrap">
    <p class="eyebrow">Product Specifications · vision/PRODUCTS-A-B-C-D-SPECS.md</p>
    <h2 id="h2-specs" style="margin:6px 0 16px">Products A–D: <em>mechanisms, MVPs, and kill switches</em></h2>
    <div class="grid g2">
      {"".join(prod_rows) if prod_rows else '<span class="ghost-tag">— · Products A–D specs not wired</span>'}
    </div>
  </div>
</section>
"""
    return _chrome(data, "how.html", "Sheet 01 · How it works", f"Causal architecture and shared kernel of {data['platform_name']}.", main)


def render_evidence(data: dict) -> str:
    paper_rows = []
    for p in data["papers"]:
        sha = (p.get("source_sha256") or "")[:12]
        prods = ", ".join(p.get("unlocks_products") or []) or "—"
        paper_rows.append(
            f'<tr data-lens="{_esc(p.get("institution_type", ""))}" data-limit="{_esc(p.get("fundamental_limit", ""))}">'
            f'<td class="mono" style="font-size:12px">{_esc(p.get("paper_id", "—"))}</td>'
            f'<td><strong>{_esc(p.get("title", "—"))}</strong><br><span style="color:var(--s2s-muted);font-size:13px">{_esc(p.get("measured_delta") or p.get("what_changed") or "")}</span></td>'
            f'<td><span class="badge">{_esc(p.get("institution_type", "—"))}</span></td>'
            f'<td><span class="badge rust">{_esc(p.get("fundamental_limit", "—"))}</span></td>'
            f'<td class="mono" style="font-size:12px">{_esc(p.get("source_path", "—"))}<br><span style="color:var(--s2s-muted)">sha256:{_esc(sha) if sha else "not wired"}</span></td>'
            f'<td class="mono" style="font-size:12px">{_esc(prods)}</td>'
            f'</tr>'
        )

    lab_rows = []
    for l in data["labs"]:
        metrics = l.get("metrics") or {}
        metric_str = " · ".join(f"{k}={v}" for k, v in list(metrics.items())[:4])
        lab_rows.append(
            f'<tr>'
            f'<td class="mono" style="font-size:12px">{_esc(l.get("lab_id", "—"))}</td>'
            f'<td><strong>{_esc(l.get("topic", "—"))}</strong></td>'
            f'<td><span class="badge rust">{_esc(l.get("fundamental_limit", "—"))}</span></td>'
            f'<td class="mono" style="font-size:12px">{_esc(metric_str or "—")}</td>'
            f'<td style="font-size:13.5px;color:var(--s2s-muted)">{_esc(l.get("takeaway", "—"))}</td>'
            f'</tr>'
        )

    main = f"""
<section class="sec" aria-labelledby="h1-ev">
  <div class="wrap">
    <p class="eyebrow">Sheet 02 · Evidence &amp; Provenance Register</p>
    <h1 id="h1-ev">Every claim, <em>pinned to a file and SHA-256 hash</em></h1>
    <p class="lead">Auditable ledger generated directly from <code>papers/findings-ledger.json</code> and <code>data/exports/lab-verification-results.json</code>. No synthetic benchmarks or unverified numbers.</p>

    <div class="grid g4" style="margin:22px 0">
      <div class="card"><p class="eyebrow">Pinned Papers</p><div class="kpi-val s2s-num">{len(data["papers"])}</div><p>In findings-ledger.json</p></div>
      <div class="card"><p class="eyebrow">SHA-256 Verified</p><div class="kpi-val s2s-num">{data["sha_pinned"]}</div><p>Local file hashes pinned</p></div>
      <div class="card"><p class="eyebrow">Zero-GPU Labs</p><div class="kpi-val s2s-num">{len(data["labs"])}</div><p>Deterministic Python PASS</p></div>
      <div class="card focus"><p class="eyebrow">Review Gate</p><div class="kpi-val rust s2s-num">{data["claims_false"]} / {len(data["mml"])}</div><p>Held at claims_allowed: false</p></div>
    </div>

    <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:18px 0 12px">
      <input type="search" id="ev-search" placeholder="Filter papers by title, hash, or mechanism..." style="max-width:360px" aria-label="Filter papers">
      <div class="btn-row" role="group" aria-label="Filter by lens">
        <button class="chip" type="button" data-lens-filter="all" aria-pressed="true">All lenses</button>
        <button class="chip" type="button" data-lens-filter="academia" aria-pressed="false">Academia</button>
        <button class="chip" type="button" data-lens-filter="industrial_lab" aria-pressed="false">Industrial lab</button>
        <button class="chip" type="button" data-lens-filter="industry" aria-pressed="false">Industry</button>
      </div>
    </div>

    <div class="tbl-wrap">
      <table id="papers-tbl">
        <thead><tr><th>Paper ID</th><th>Finding &amp; Measured Delta</th><th>Lens</th><th>Limit</th><th>Pinned Source &amp; Hash</th><th>Unlocks</th></tr></thead>
        <tbody>{"".join(paper_rows) if paper_rows else '<tr><td colspan="6"><span class="ghost-tag">— · papers/findings-ledger.json not wired</span></td></tr>'}</tbody>
      </table>
    </div>
  </div>
</section>

<section class="sec" id="labs" style="padding-top:8px" aria-labelledby="h2-labs">
  <div class="wrap">
    <p class="eyebrow">Deterministic Verification · data/exports/lab-verification-results.json</p>
    <h2 id="h2-labs" style="margin:6px 0 16px">Zero-GPU Python labs <em>reproducible in milliseconds</em></h2>
    <div class="tbl-wrap">
      <table>
        <thead><tr><th>Lab ID</th><th>Topic</th><th>Fundamental Limit</th><th>Verified Metrics</th><th>Takeaway</th></tr></thead>
        <tbody>{"".join(lab_rows) if lab_rows else '<tr><td colspan="5"><span class="ghost-tag">— · lab-verification-results.json not wired</span></td></tr>'}</tbody>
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
    return _chrome(data, "evidence.html", "Sheet 02 · Evidence", f"Evidence and SHA-256 provenance register for {data['platform_name']}.", main, extra_script=script)


def render_app(data: dict) -> str:
    packets_payload = []
    for m in data["mml"]:
        wl = m.get("why_ladder") or {}
        l1 = m.get("layer_1") or {}
        l2 = m.get("layer_2") or {}
        prov = m.get("provenance") or {}
        packets_payload.append(
            {
                "id": m.get("id") or m.get("_slug"),
                "slug": m.get("_slug"),
                "title": m.get("title") or m.get("_slug"),
                "file": m.get("_file"),
                "review_status": m.get("review_status", "draft_awaiting_meaning_review"),
                "claims_allowed": bool(m.get("claims_allowed", False)),
                "limit": wl.get("fundamental_limit", "—"),
                "what_changed": wl.get("what_changed", ""),
                "why_it_helps": wl.get("why_it_helps", ""),
                "why_that_matters": wl.get("why_that_matters", ""),
                "simple_picture": wl.get("simple_picture", ""),
                "disproof_test": wl.get("disproof_test", ""),
                "plain_answer": l1.get("layer_1_plain_answer") or m.get("layer_1_plain_answer") or "",
                "analogy_limit": l2.get("what_analogy_does_not_preserve") or m.get("what_analogy_does_not_preserve") or "",
                "sha256": (prov.get("sha256") or m.get("sha256") or "")[:12],
                "source": prov.get("source") or m.get("source") or "",
            }
        )
    safe_json = json.dumps(packets_payload).replace("</", "<\\/")
    repo_key = json.dumps(f"s2s_review_queue::{data['repo']}")

    main = f"""
<section class="sec" aria-labelledby="h1-app">
  <div class="wrap">
    <p class="eyebrow">Sheet 03 · Human Meaning Review Gate</p>
    <h1 id="h1-app">Review queue: <em>every draft held at claims_allowed: false</em></h1>
    <p class="lead">Inspect each 5-Rung Why-Ladder packet before approving it. Decisions save in your browser's local storage and export as a JSON review ledger for CLI commit via <code>why_ladder.py review</code>.</p>

    <div class="sheet" style="margin:20px 0;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between">
      <div class="btn-row" id="rq-filters">
        <button class="chip" type="button" data-f="all" aria-pressed="true">All ({len(packets_payload)})</button>
        <button class="chip" type="button" data-f="pending" aria-pressed="false">Pending</button>
        <button class="chip" type="button" data-f="accept" aria-pressed="false">Accepted</button>
        <button class="chip" type="button" data-f="revise" aria-pressed="false">Revise</button>
        <button class="chip" type="button" data-f="reject" aria-pressed="false">Rejected</button>
      </div>
      <div class="btn-row">
        <button class="cta rust" id="rq-export" type="button">Export Review Ledger JSON</button>
        <button class="cta ghost" id="rq-reset" type="button">Reset Local Decisions</button>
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
      list.innerHTML = '<div class="card"><span class="ghost-tag">— · No mml/*.json packets wired</span></div>';
      return;
    }}
    const items = PACKETS.filter(p => {{
      const d = (decisions[p.slug] || {{}}).decision || "pending";
      return filter === "all" || d === filter;
    }});
    if (!items.length) {{
      list.innerHTML = '<div class="card"><p>No packets match this filter.</p></div>';
      return;
    }}
    list.innerHTML = items.map(p => {{
      const cur = decisions[p.slug] || {{ decision: "pending", note: "" }};
      return `<article class="card ${{cur.decision === 'accept' ? '' : 'focus'}}">
        <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap">
          <span class="badge rust">${{esc(p.limit)}}</span>
          <span class="badge">${{esc(cur.decision.toUpperCase())}} · claims_allowed: false</span>
        </div>
        <h3>${{esc(p.title)}}</h3>
        <p class="mono" style="font-size:12px">${{esc(p.file)}} · sha256:${{esc(p.sha256 || "n/a")}}</p>
        <p><strong>What changed:</strong> ${{esc(p.what_changed || "—")}}</p>
        <p><strong>Why it helps:</strong> ${{esc(p.why_it_helps || "—")}}</p>
        <p><strong>Simple picture:</strong> ${{esc(p.simple_picture || "—")}}</p>
        <p style="color:var(--s2s-rust)"><strong>Disproof test:</strong> ${{esc(p.disproof_test || "—")}}</p>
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
    return _chrome(data, "app.html", "Sheet 03 · Review Queue", f"Interactive Meaning Review queue for {data['platform_name']}.", main, extra_script=script)


def render_deck(data: dict) -> str:
    prod_bullets = "".join(
        f'<li><strong>{_esc(p["code"])} · {_esc(p["name"])}:</strong> {_esc(p["north_star"] or p["mechanism"] or "—")}</li>'
        for p in data["products"]
    ) or "<li>No product specifications wired yet.</li>"

    lab_bullets = "".join(
        f'<li><strong>{_esc(l.get("lab_id", "—"))} ({_esc(l.get("fundamental_limit", "—"))}):</strong> {_esc(l.get("takeaway", "—"))}</li>'
        for l in data["labs"][:4]
    ) or "<li>No Zero-GPU labs wired yet.</li>"

    kill_bullets = "".join(
        f'<li><strong>{_esc(p["name"])}:</strong> {_esc(p["kill_criteria"] or "—")}</li>'
        for p in data["products"]
    ) or "<li>No kill criteria wired yet.</li>"

    slides = [
        ("01 / 06 · North Star", f"{data['platform_name']}: {data['platform_sub']}", f"<p class='lead'>{_esc(data['thesis'])}</p><p class='mono' style='margin-top:16px;font-size:13px;color:var(--s2s-rust)'>Repository: {_esc(data['repo'])} · Status: draft_awaiting_meaning_review · claims_allowed: false</p>"),
        ("02 / 06 · Scale Model", "Five evidence layers supporting four product towers", build_isometric_model_svg(data)),
        ("03 / 06 · Bottlenecks", "Where the six fundamental limits concentrate", build_limits_chart_svg(data)),
        ("04 / 06 · Product Portfolio", "Four interlocking products (A–D) on one kernel", f"<ul style='line-height:1.8;font-size:17px;max-width:70ch'>{prod_bullets}</ul>"),
        ("05 / 06 · Zero-GPU Proof", f"{len(data['labs'])} deterministic Python verification labs", f"<ul style='line-height:1.8;font-size:16px;max-width:72ch'>{lab_bullets}</ul>"),
        ("06 / 06 · Kill Switches & Gate", "What falsifies each product before shipping", f"<ul style='line-height:1.8;font-size:16px;max-width:72ch'>{kill_bullets}</ul>"),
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
        <p class="eyebrow">Sheet 04 · Printable Executive Deck</p>
        <h1 id="h1-deck">{_esc(data["platform_name"])} <em>six-slide briefing</em></h1>
      </div>
      <button class="cta ghost no-print" type="button" onclick="window.print()">Print / Save PDF</button>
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
    return _chrome(data, "deck.html", "Sheet 04 · Deck", f"Six-slide executive briefing deck for {data['platform_name']}.", main, extra_script=script)


def render_test(data: dict) -> str:
    tasks = [
        ("T1", "Scale Model Audit", "Open Sheet 00 (Model) and verify that the 4 roofline towers match vision/PRODUCTS-A-B-C-D-SPECS.md and the Meaning Review Gate is highlighted in rust."),
        ("T2", "SHA-256 Provenance Check", f"Open Sheet 02 (Evidence) and confirm all {data['sha_pinned']} pinned sources cite real local file paths and 12-char SHA-256 prefixes."),
        ("T3", "Deterministic Zero-GPU Lab Proof", f"Confirm all {len(data['labs'])} labs in Sheet 02 report exact metrics from data/exports/lab-verification-results.json."),
        ("T4", "Meaning Review Gate Export", "Open Sheet 03 (Review Queue), grade one packet (Accept / Revise / Reject), and export the JSON review ledger."),
        ("T5", "Kill-Criteria Falsification", "Review every Product A–D Kill Criterion below and confirm each names an observable failure threshold that halts rollout."),
    ]
    task_cards = "".join(
        f'<label class="card" style="cursor:pointer;flex-direction:row;align-items:flex-start;gap:12px">'
        f'<input type="checkbox" data-task="{tid}" style="width:20px;height:20px;margin-top:3px;flex-shrink:0">'
        f'<div><p class="eyebrow">{tid} · Verification Task</p><h3>{_esc(name)}</h3><p>{_esc(desc)}</p></div>'
        f'</label>'
        for tid, name, desc in tasks
    )

    kill_rows = "".join(
        f'<tr>'
        f'<td><strong>{_esc(p["code"])} · {_esc(p["name"])}</strong></td>'
        f'<td class="mono" style="font-size:12.5px">{_esc(p["north_star"] or "—")}</td>'
        f'<td style="color:var(--s2s-rust)">{_esc(p["kill_criteria"] or "—")}</td>'
        f'</tr>'
        for p in data["products"]
    ) or '<tr><td colspan="3"><span class="ghost-tag">— · Kill criteria not wired</span></td></tr>'

    main = f"""
<section class="sec" aria-labelledby="h1-test">
  <div class="wrap">
    <p class="eyebrow">Sheet 05 · Prototype Verification &amp; Kill Switches</p>
    <h1 id="h1-test">Test the drawing set and <em>try to falsify every product</em></h1>
    <p class="lead">Five hands-on verification tasks for reviewers, paired with the explicit kill criteria that stop each product if its first-principles thesis fails.</p>

    <div class="grid g2" style="margin:22px 0" id="test-tasks">
      {task_cards}
    </div>

    <p class="eyebrow" style="margin-top:32px">Product Kill-Criteria Register</p>
    <h2 style="margin:6px 0 14px">Observable thresholds that <em>halt rollout</em></h2>
    <div class="tbl-wrap">
      <table>
        <thead><tr><th>Product</th><th>North-Star Metric</th><th>Kill Criteria (Falsifier)</th></tr></thead>
        <tbody>{kill_rows}</tbody>
      </table>
    </div>
  </div>
</section>
"""
    store_key = json.dumps(f"s2s_test_tasks::{data['repo']}")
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
    return _chrome(data, "test.html", "Sheet 05 · Test", f"Verification checklist and kill criteria for {data['platform_name']}.", main, extra_script=script)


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
        "mission_id": f"mission-{slug}-s2s",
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


def build_s2s_platform(target: Path, assets_dir: Path) -> dict:
    data = load_repo_data(target)
    mission = build_signed_mission_handoff(target, data)
    data["mission_handoff"] = mission
    out_dir = target / "site" / "s2s"
    fonts_out = out_dir / "fonts"
    kit_out = out_dir / "kit"
    fonts_out.mkdir(parents=True, exist_ok=True)
    kit_out.mkdir(parents=True, exist_ok=True)

    # Copy self-hosted OFL fonts + s2s-tokens.css
    src_fonts = assets_dir / "fonts"
    if src_fonts.is_dir():
        for f in src_fonts.iterdir():
            if f.is_file():
                shutil.copy2(f, fonts_out / f.name)

    tokens_src = assets_dir / "kit" / "s2s-tokens.css"
    if tokens_src.is_file():
        shutil.copy2(tokens_src, kit_out / "s2s-tokens.css")

    (kit_out / "s2s-platform.css").write_text(S2S_PLATFORM_CSS, encoding="utf-8")
    (kit_out / "s2s-platform.js").write_text(S2S_PLATFORM_JS, encoding="utf-8")
    (out_dir / "mission-handoff.json").write_text(json.dumps(mission, indent=2) + "\n", encoding="utf-8")

    pages = {
        "index.html": render_index(data),
        "how.html": render_how(data),
        "evidence.html": render_evidence(data),
        "app.html": render_app(data),
        "deck.html": render_deck(data),
        "test.html": render_test(data),
        "404.html": render_404(data),
    }
    for fname, content in pages.items():
        (out_dir / fname).write_text(content, encoding="utf-8")

    return {
        "repo": data["repo"],
        "platform_name": data["platform_name"],
        "out_dir": str(out_dir),
        "pages": len(pages),
        "papers": len(data["papers"]),
        "labs": len(data["labs"]),
        "mml": len(data["mml"]),
        "products": len(data["products"]),
        "mission_id": mission["handoff"]["mission_id"],
        "target_product": mission["handoff"]["target_product"],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build Sense-to-Silicon 6-page drawing set for a Signal-Desk course platform repo.")
    ap.add_argument("--target", required=True, help="Target repository directory")
    ap.add_argument(
        "--s2s-assets",
        default=str(Path(__file__).resolve().parents[1] / "design" / "s2s"),
        help="Path to canonical design/s2s directory containing fonts/ and kit/s2s-tokens.css",
    )
    args = ap.parse_args()
    res = build_s2s_platform(Path(args.target).resolve(), Path(args.s2s_assets).resolve())
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
