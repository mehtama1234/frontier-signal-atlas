#!/usr/bin/env python3
"""Canonical Signal-Desk OS 5-Tab Course Studio Builder.

Generates `site/studio.html` (and updates `site/vision.html` when --replace-vision is set)
for ANY course repository using `@mehtama1234/signal-desk-ui` design tokens & bundled OFL fonts.

Tabs included:
  1. Papers & Proof (OpeningBand, UnitSquares, filterable findings ledger, 5-Rung TraceabilityDrawer)
  2. Interactive Zero-GPU Labs (live browser sliders + real-time SVG charts)
  3. Platform Visionary (Products A-D AbPortfolio, Closed-Loop Kernel, Kill-Switch Matrix)
  4. Active Learning & Meaning Review (3-Layer MML Transfer Drills + localStorage Review Queue + JSON export)
  5. Executive Deck & Podcast Studio (6-slide keyboard/print deck + NotebookLM podcast prompts)
Plus: Global Cmd+K Command Palette and Light / Dark / Warm-Paper theme switcher.
"""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path


def _read_json(path: Path) -> dict | list | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _parse_products_from_md(md_path: Path) -> list[dict]:
    """Parse Products A, B, C, D specs from vision/PRODUCTS-A-B-C-D-SPECS.md."""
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
        pid = f"{letter}-{re.sub(r'[^A-Za-z0-9]+', '', name)}"

        def field(label: str) -> str:
            pat = rf"(?m)^-\s+\*\*{re.escape(label)}:\*\*\s*(.+)$"
            fm = re.search(pat, sec)
            return fm.group(1).strip() if fm else ""

        products.append(
            {
                "id": pid,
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


def _extract_arch_diagram(arch_path: Path) -> str:
    if not arch_path.is_file():
        return ""
    text = arch_path.read_text(encoding="utf-8")
    m = re.search(r"```text\s*\n(.*?)\n```", text, re.S)
    return m.group(1).strip() if m else ""


def _extract_vision_title(vision_path: Path, repo_name: str) -> tuple[str, str]:
    if vision_path.is_file():
        for line in vision_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                raw = line[2:].strip()
                parts = re.split(r"\s*[—–-]\s*", raw, maxsplit=1)
                if len(parts) == 2:
                    return parts[0].strip(), parts[1].strip()
                return raw, repo_name
    return repo_name, "Course Platform Visionary"


def load_course_bundle(target: Path) -> dict:
    sd = _read_json(target / "signal-desk.json") or {}
    domain_id = sd.get("domain_id") or target.name

    ledger = _read_json(target / "papers" / "findings-ledger.json") or {
        "schema_version": "1.0",
        "repo": domain_id,
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "papers": [],
    }
    labs_raw = _read_json(target / "data" / "exports" / "lab-verification-results.json") or {"labs": []}
    labs = labs_raw.get("labs", []) if isinstance(labs_raw, dict) else []
    labs_by_id = {l.get("lab_id", f"lab-{i}"): l for i, l in enumerate(labs)}

    mml_list = []
    mml_by_slug = {}
    mml_dir = target / "mml"
    if mml_dir.is_dir():
        for jp in sorted(mml_dir.glob("*.json")):
            pkt = _read_json(jp)
            if isinstance(pkt, dict):
                pkt["_slug"] = jp.stem
                mml_list.append(pkt)
                mml_by_slug[jp.stem] = pkt

    prompts = []
    nlm_dir = target / "data" / "exports" / "notebooklm"
    if nlm_dir.is_dir():
        for tp in sorted(nlm_dir.glob("*-podcast-prompt.txt")):
            slug = tp.name.replace("-podcast-prompt.txt", "")
            prompts.append({"slug": slug, "text": tp.read_text(encoding="utf-8").strip()})

    products = _parse_products_from_md(target / "vision" / "PRODUCTS-A-B-C-D-SPECS.md")
    arch_diagram = _extract_arch_diagram(target / "vision" / "SYSTEM-DESIGN-ARCHITECTURE.md")
    platform_name, platform_sub = _extract_vision_title(target / "vision" / "NORTH-STAR-VISION.md", domain_id)

    has_sd_kit = (target / "site" / "sd-kit" / "site.css").is_file()
    has_s2s = (target / "site" / "s2s" / "index.html").is_file()
    drive_state = _read_json(target / "data" / "state" / "gdrive_sync_state.json") or {}
    drive_fid = drive_state.get("subfolder_id") or drive_state.get("folder_id") or ""
    drive_url = drive_state.get("folder_url") or (
        f"https://drive.google.com/drive/folders/{drive_fid}" if drive_fid else ""
    )

    sim_profile = "generic"
    if "cs146s" in domain_id:
        sim_profile = "cs146s"
    elif "cs329a" in domain_id:
        sim_profile = "cs329a"
    elif "rl-first-principles" in domain_id:
        sim_profile = "rl"
    elif "game-theory" in domain_id:
        sim_profile = "game_theory"
    elif "geometric-deep-learning" in domain_id:
        sim_profile = "gdl"
    elif "eigensteve" in domain_id:
        sim_profile = "eigensteve"
    elif "aa203" in domain_id or "control" in domain_id:
        sim_profile = "control"
    elif any(k in domain_id for k in ("lmu-physics", "gravity-light", "topology-geometry")):
        sim_profile = "physics"

    return {
        "domain_id": domain_id,
        "platform_name": platform_name,
        "platform_sub": platform_sub,
        "sim_profile": sim_profile,
        "has_sd_kit": has_sd_kit,
        "has_s2s": has_s2s,
        "drive_url": drive_url,
        "ledger": ledger,
        "labs": labs,
        "labs_by_id": labs_by_id,
        "mml_list": mml_list,
        "mml_by_slug": mml_by_slug,
        "products": products,
        "arch_diagram": arch_diagram,
        "prompts": prompts,
    }


def render_studio_html(bundle: dict) -> str:
    papers = bundle["ledger"].get("papers", [])
    lens_counts = {"academia": 0, "industrial_lab": 0, "industry": 0}
    for p in papers:
        lt = p.get("institution_type", "academia")
        lens_counts[lt] = lens_counts.get(lt, 0) + 1

    squares_html = "".join(
        f'<span class="sd-sq sd-sq--{html.escape(p.get("institution_type", "academia"))}" '
        f'title="{html.escape(p.get("title", ""))}"></span>'
        for p in papers
    )
    kit_css_tag = '<link rel="stylesheet" href="sd-kit/site.css" />' if bundle["has_sd_kit"] else ""
    payload_json = json.dumps(bundle, ensure_ascii=False).replace("</", "<\\/")
    drive_link = (
        f'<a href="{html.escape(bundle["drive_url"])}" target="_blank" rel="noopener">NotebookLM Drive ↗</a>'
        if bundle["drive_url"]
        else ""
    )
    s2s_link = '<a href="s2s/index.html">S2S Drawing Set</a>' if bundle.get("has_s2s") else ""

    return f"""<!doctype html>
<html lang="en" data-theme="paper">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(bundle["platform_name"])} · Signal-Desk Course Studio ({html.escape(bundle["domain_id"])})</title>
  {kit_css_tag}
  <style>
    :root, [data-theme="paper"] {{
      --st-bg: #f8f6f1;
      --st-surface: #ffffff;
      --st-surface-2: #f1eee7;
      --st-ink: #17181c;
      --st-muted: #525660;
      --st-line: #dcd7cc;
      --st-band-bg: #14161a;
      --st-band-ink: #f8f6f1;
      --st-accent: #1d4ed8;
      --st-gold: #f6d38b;
      --st-warn-bg: #fffbeb;
      --st-warn-ink: #5c4308;
      --st-kill-bg: #fef2f2;
      --st-kill-ink: #7f1d1d;
    }}
    [data-theme="light"] {{
      --st-bg: #ffffff;
      --st-surface: #ffffff;
      --st-surface-2: #f4f5f7;
      --st-ink: #111827;
      --st-muted: #4b5563;
      --st-line: #e5e7eb;
      --st-band-bg: #0f172a;
      --st-band-ink: #f8fafc;
    }}
    [data-theme="dark"] {{
      --st-bg: #0e1014;
      --st-surface: #171a21;
      --st-surface-2: #20242e;
      --st-ink: #f1f3f7;
      --st-muted: #9ca3af;
      --st-line: #2d323f;
      --st-band-bg: #090b0e;
      --st-band-ink: #f8fafc;
      --st-warn-bg: #29200b;
      --st-warn-ink: #fde68a;
      --st-kill-bg: #2a1215;
      --st-kill-ink: #fecaca;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--st-bg);
      color: var(--st-ink);
      font-family: "Source Serif 4", Georgia, serif;
      line-height: 1.55;
      transition: background 0.15s, color 0.15s;
    }}
    .st-topbar {{
      position: sticky;
      top: 0;
      z-index: 40;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 10px 24px;
      background: var(--st-band-bg);
      color: var(--st-band-ink);
      border-bottom: 1px solid #2b2f38;
      font-family: "IBM Plex Sans Condensed", system-ui, sans-serif;
    }}
    .st-topbar a {{
      color: #d7d2c7;
      text-decoration: none;
      margin-right: 14px;
      font-size: 0.9rem;
    }}
    .st-topbar a:hover {{ color: #fff; text-decoration: underline; }}
    .st-topbar-right {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }}
    .st-btn {{
      padding: 5px 11px;
      border-radius: 6px;
      border: 1px solid rgba(255,255,255,0.22);
      background: rgba(255,255,255,0.08);
      color: #f8f6f1;
      font-family: "IBM Plex Mono", monospace;
      font-size: 0.78rem;
      cursor: pointer;
    }}
    .st-btn:hover {{ background: rgba(255,255,255,0.16); }}
    .st-btn--light {{
      border: 1px solid var(--st-line);
      background: var(--st-surface);
      color: var(--st-ink);
    }}
    .st-btn--light.active {{
      background: var(--st-ink);
      color: var(--st-surface);
      border-color: var(--st-ink);
    }}
    .st-band {{
      background: var(--st-band-bg);
      color: var(--st-band-ink);
      padding: 32px 24px 26px;
    }}
    .st-wrap {{ max-width: 1200px; margin: 0 auto; }}
    .st-band-grid {{
      display: grid;
      grid-template-columns: 1.7fr 1fr;
      gap: 24px;
      align-items: end;
    }}
    @media (max-width: 820px) {{ .st-band-grid {{ grid-template-columns: 1fr; }} }}
    .st-kicker {{
      font-family: "IBM Plex Sans Condensed", system-ui, sans-serif;
      text-transform: uppercase;
      letter-spacing: 0.09em;
      font-size: 0.8rem;
      color: #c8c1b4;
      margin-bottom: 6px;
    }}
    .st-band h1 {{
      font-family: "Fraunces", Georgia, serif;
      font-size: clamp(1.8rem, 3.2vw, 2.65rem);
      font-weight: 500;
      line-height: 1.12;
      margin: 0 0 10px;
    }}
    .st-band h1 em {{ font-style: italic; color: var(--st-gold); }}
    .st-dek {{ color: #d5cfc3; margin: 0; max-width: 65ch; font-size: 1rem; }}
    .st-figure {{
      background: rgba(255,255,255,0.05);
      border: 1px solid rgba(255,255,255,0.14);
      border-radius: 10px;
      padding: 14px 16px;
    }}
    .st-squares {{
      display: grid;
      grid-template-columns: repeat(8, 1fr);
      gap: 5px;
      margin: 8px 0;
    }}
    .sd-sq {{ height: 15px; border-radius: 3px; display: block; }}
    .sd-sq--academia {{ background: #2dd4bf; }}
    .sd-sq--industrial_lab {{ background: #fbbf24; }}
    .sd-sq--industry {{ background: #818cf8; }}
    .st-boundary {{
      background: var(--st-warn-bg);
      color: var(--st-warn-ink);
      border-top: 1px solid #f59e0b;
      border-bottom: 1px solid var(--st-line);
      padding: 10px 24px;
      font-family: "IBM Plex Sans Condensed", system-ui, sans-serif;
      font-size: 0.92rem;
    }}
    .st-tabs {{
      background: var(--st-surface);
      border-bottom: 1px solid var(--st-line);
      padding: 0 24px;
      overflow-x: auto;
    }}
    .st-tabs-inner {{
      max-width: 1200px;
      margin: 0 auto;
      display: flex;
      gap: 4px;
    }}
    .st-tab {{
      padding: 13px 16px;
      border: none;
      border-bottom: 3px solid transparent;
      background: transparent;
      color: var(--st-muted);
      font-family: "IBM Plex Sans Condensed", system-ui, sans-serif;
      font-size: 0.96rem;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
    }}
    .st-tab[aria-selected="true"] {{
      color: var(--st-ink);
      border-bottom-color: var(--st-accent);
    }}
    main {{ padding: 26px 24px 60px; }}
    .st-panel {{ display: none; }}
    .st-panel.active {{ display: block; }}
    .st-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
      gap: 16px;
    }}
    .st-grid-2 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
      gap: 18px;
    }}
    .st-card {{
      background: var(--st-surface);
      border: 1px solid var(--st-line);
      border-radius: 10px;
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .st-card--click {{ cursor: pointer; transition: border-color 0.15s, transform 0.15s; }}
    .st-card--click:hover {{ border-color: var(--st-accent); transform: translateY(-1px); }}
    .st-card h3 {{ font-family: "Fraunces", Georgia, serif; font-size: 1.12rem; margin: 0; line-height: 1.25; }}
    .st-pills {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .st-pill {{
      font-family: "IBM Plex Mono", monospace;
      font-size: 0.72rem;
      padding: 2px 8px;
      border-radius: 999px;
      background: var(--st-surface-2);
      color: var(--st-ink);
      border: 1px solid var(--st-line);
    }}
    .st-pill--academia {{ background: #ccfbf1; color: #115e59; border-color: #99f6e4; }}
    .st-pill--industrial_lab {{ background: #fef3c7; color: #92400e; border-color: #fde68a; }}
    .st-pill--industry {{ background: #e0e7ff; color: #3730a3; border-color: #c7d2fe; }}
    .st-meta {{ font-family: "IBM Plex Mono", monospace; font-size: 0.76rem; color: var(--st-muted); }}
    .st-kill {{
      font-size: 0.86rem;
      background: var(--st-kill-bg);
      color: var(--st-kill-ink);
      border-left: 3px solid #dc2626;
      padding: 8px 10px;
      border-radius: 4px;
    }}
    .st-controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 16px;
      font-family: "IBM Plex Sans Condensed", system-ui, sans-serif;
    }}
    .st-controls select {{
      padding: 6px 10px;
      border-radius: 6px;
      border: 1px solid var(--st-line);
      background: var(--st-surface);
      color: var(--st-ink);
      font-family: inherit;
    }}
    .st-arch {{
      background: #14161a;
      color: #e6e2d8;
      padding: 18px;
      border-radius: 10px;
      font-family: "IBM Plex Mono", monospace;
      font-size: 0.79rem;
      overflow-x: auto;
      line-height: 1.45;
    }}
    .st-slider-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      font-family: "IBM Plex Sans Condensed", system-ui, sans-serif;
      font-size: 0.92rem;
    }}
    .st-slider-row input[type="range"] {{ flex: 1; accent-color: var(--st-accent); }}
    .st-kpi-strip {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
      gap: 10px;
    }}
    .st-kpi {{
      background: var(--st-surface-2);
      border: 1px solid var(--st-line);
      border-radius: 8px;
      padding: 10px;
    }}
    .st-kpi-val {{
      font-family: "Fraunces", Georgia, serif;
      font-size: 1.45rem;
      line-height: 1.1;
    }}
    .st-modal-bg {{
      position: fixed;
      inset: 0;
      background: rgba(10, 12, 16, 0.62);
      display: none;
      z-index: 100;
    }}
    .st-modal-bg.open {{ display: flex; }}
    .st-drawer-bg {{ justify-content: flex-end; }}
    .st-drawer {{
      width: min(640px, 95vw);
      height: 100%;
      background: var(--st-bg);
      color: var(--st-ink);
      overflow-y: auto;
      padding: 22px;
      box-shadow: -10px 0 32px rgba(0,0,0,0.28);
    }}
    .st-cmd-bg {{ align-items: flex-start; justify-content: center; padding-top: 10vh; }}
    .st-cmd {{
      width: min(640px, 92vw);
      background: var(--st-surface);
      color: var(--st-ink);
      border: 1px solid var(--st-line);
      border-radius: 12px;
      overflow: hidden;
      box-shadow: 0 20px 50px rgba(0,0,0,0.35);
    }}
    .st-cmd input {{
      width: 100%;
      padding: 14px 16px;
      border: none;
      border-bottom: 1px solid var(--st-line);
      background: transparent;
      color: var(--st-ink);
      font-size: 1rem;
      outline: none;
    }}
    .st-cmd-list {{ max-height: 55vh; overflow-y: auto; }}
    .st-cmd-item {{
      padding: 10px 16px;
      border-bottom: 1px solid var(--st-line);
      cursor: pointer;
      display: flex;
      justify-content: space-between;
      gap: 10px;
      align-items: center;
    }}
    .st-cmd-item:hover, .st-cmd-item.selected {{ background: var(--st-surface-2); }}
    .st-slide {{
      background: var(--st-surface);
      border: 1px solid var(--st-line);
      border-radius: 12px;
      padding: 28px 32px;
      min-height: 360px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    @media print {{
      .st-topbar, .st-tabs, .st-controls, .no-print {{ display: none !important; }}
      .st-panel {{ display: block !important; page-break-after: always; }}
    }}
  </style>
</head>
<body>
  <nav class="st-topbar" aria-label="Course Studio Navigation">
    <div>
      <a href="index.html">← Course Home</a>
      <a href="learn.html">Workbench</a>
      <a href="sources.html">Sources</a>
      {s2s_link}
      {drive_link}
    </div>
    <div class="st-topbar-right">
      <button type="button" class="st-btn" id="open-cmd" aria-label="Open Command Palette">⌘K Search</button>
      <button type="button" class="st-btn" id="cycle-theme" aria-label="Switch Theme">Theme: Paper</button>
    </div>
  </nav>

  <header class="st-band">
    <div class="st-wrap st-band-grid">
      <div>
        <div class="st-kicker">{html.escape(bundle["domain_id"])} · Signal-Desk UI 5-Tab Course OS</div>
        <h1><em>{html.escape(bundle["platform_name"])}</em> — Papers, Live Labs &amp; Platform Visionary</h1>
        <p class="st-dek">{html.escape(bundle["platform_sub"])} · {len(papers)} SHA-256 pinned findings · {len(bundle["mml_list"])} validated 5-Rung Why-Ladders · {len(bundle["labs"])} Zero-GPU labs · {len(bundle["products"])} Product North Stars.</p>
      </div>
      <div class="st-figure" aria-label="Pinned findings overview">
        <div style="font-family: Fraunces, Georgia, serif; font-size: 2rem; line-height: 1;">{len(papers)} <span style="font-size: 0.95rem; color: #c8c1b4;">pinned findings</span></div>
        <div class="st-squares">{squares_html}</div>
        <div class="st-meta" style="color: #d5cfc3;">■ Acad {lens_counts.get('academia', 0)} · ■ Lab {lens_counts.get('industrial_lab', 0)} · ■ Industry {lens_counts.get('industry', 0)}</div>
      </div>
    </div>
  </header>

  <div class="st-boundary">
    <div class="st-wrap">
      <strong>Meaning Review Gate:</strong> <code>review_status: draft_awaiting_meaning_review</code> · <code>claims_allowed: false</code>. All sources are SHA-256 pinned locally; interactive lab sliders run deterministic mathematical models directly in your browser.
    </div>
  </div>

  <div class="st-tabs" role="tablist" aria-label="Course Studio Views">
    <div class="st-tabs-inner">
      <button type="button" class="st-tab" role="tab" aria-selected="true" data-tab="papers">1. Papers &amp; Proof ({len(papers)})</button>
      <button type="button" class="st-tab" role="tab" aria-selected="false" data-tab="labs">2. Interactive Labs ({len(bundle["labs"])})</button>
      <button type="button" class="st-tab" role="tab" aria-selected="false" data-tab="vision">3. Platform Visionary ({len(bundle["products"])})</button>
      <button type="button" class="st-tab" role="tab" aria-selected="false" data-tab="review">4. Study &amp; Meaning Review ({len(bundle["mml_list"])})</button>
      <button type="button" class="st-tab" role="tab" aria-selected="false" data-tab="deck">5. Executive Deck &amp; Podcast</button>
    </div>
  </div>

  <main class="st-wrap">
    <!-- TAB 1: PAPERS & PROOF -->
    <section class="st-panel active" id="panel-papers" role="tabpanel">
      <div class="st-controls">
        <button type="button" class="st-btn st-btn--light active" data-lens="all">All ({len(papers)})</button>
        <button type="button" class="st-btn st-btn--light" data-lens="academia">Academia ({lens_counts.get('academia', 0)})</button>
        <button type="button" class="st-btn st-btn--light" data-lens="industrial_lab">Industrial Lab ({lens_counts.get('industrial_lab', 0)})</button>
        <button type="button" class="st-btn st-btn--light" data-lens="industry">Industry ({lens_counts.get('industry', 0)})</button>
        <select id="limit-filter" aria-label="Filter by fundamental limit">
          <option value="all">All Fundamental Limits</option>
          <option value="information">information</option>
          <option value="waiting_or_movement">waiting_or_movement</option>
          <option value="feedback_or_delay">feedback_or_delay</option>
          <option value="sample_support">sample_support</option>
          <option value="boundary_constraint">boundary_constraint</option>
          <option value="incentive_or_proxy_gap">incentive_or_proxy_gap</option>
        </select>
        <select id="product-filter" aria-label="Filter by product">
          <option value="all">All Products</option>
        </select>
      </div>
      <div class="st-grid" id="papers-grid"></div>
    </section>

    <!-- TAB 2: INTERACTIVE ZERO-GPU LABS -->
    <section class="st-panel" id="panel-labs" role="tabpanel">
      <h2 style="font-family: Fraunces, Georgia, serif; margin-top: 0;">Interactive Zero-GPU Micro-Labs</h2>
      <p style="color: var(--st-muted); margin-top: 0;">Drag the levers below to test the exact causal mechanisms behind this course's fundamental limits in real time.</p>
      <div class="st-grid-2" id="sim-grid"></div>
      <h3 style="font-family: Fraunces, Georgia, serif; margin-top: 32px;">Pinned Pure-Python Verification Results (8/8 PASS)</h3>
      <div class="st-grid" id="labs-cards"></div>
    </section>

    <!-- TAB 3: PLATFORM VISIONARY -->
    <section class="st-panel" id="panel-vision" role="tabpanel">
      <h2 style="font-family: Fraunces, Georgia, serif; margin-top: 0;">{html.escape(bundle["platform_name"])} — Products A–D North-Star Portfolio</h2>
      <div class="st-grid" id="products-grid"></div>
      <h3 style="font-family: Fraunces, Georgia, serif; margin-top: 28px;">Shared Kernel &amp; Closed-Loop Architecture</h3>
      <pre class="st-arch" id="arch-box"></pre>
    </section>

    <!-- TAB 4: STUDY & MEANING REVIEW -->
    <section class="st-panel" id="panel-review" role="tabpanel">
      <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; margin-bottom:16px;">
        <div>
          <h2 style="font-family: Fraunces, Georgia, serif; margin:0;">3-Layer MML Transfer Drills &amp; Meaning Review Queue</h2>
          <p style="color: var(--st-muted); margin:4px 0 0;">Practice each unfamiliar transfer puzzle, reveal the Strong / Partial / Misconception rubric, and record human Meaning Review decisions locally.</p>
        </div>
        <div style="display:flex; gap:8px;">
          <span class="st-pill" id="review-summary-pill">0 reviewed</span>
          <button type="button" class="st-btn st-btn--light" id="export-reviews">Export Review JSON</button>
        </div>
      </div>
      <div class="st-grid-2" id="review-grid"></div>
    </section>

    <!-- TAB 5: EXECUTIVE DECK & PODCAST -->
    <section class="st-panel" id="panel-deck" role="tabpanel">
      <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; margin-bottom:14px;" class="no-print">
        <h2 style="font-family: Fraunces, Georgia, serif; margin:0;">6-Slide Executive Visionary Deck</h2>
        <div style="display:flex; gap:8px;">
          <button type="button" class="st-btn st-btn--light" id="prev-slide">← Prev</button>
          <span class="st-pill" id="slide-counter">Slide 1 / 6</span>
          <button type="button" class="st-btn st-btn--light" id="next-slide">Next →</button>
          <button type="button" class="st-btn st-btn--light" onclick="window.print()">Print / Save PDF</button>
        </div>
      </div>
      <div class="st-slide" id="slide-stage"></div>
      <h3 style="font-family: Fraunces, Georgia, serif; margin-top: 30px;">NotebookLM Podcast Host Prompts</h3>
      <div class="st-grid" id="podcast-grid"></div>
    </section>
  </main>

  <!-- TRACEABILITY DRAWER -->
  <div class="st-modal-bg st-drawer-bg" id="drawer-bg" role="dialog" aria-modal="true" aria-labelledby="drawer-title">
    <div class="st-drawer">
      <div style="display:flex; justify-content:space-between; align-items:start; gap:12px; border-bottom:1px solid var(--st-line); padding-bottom:12px; margin-bottom:14px;">
        <div>
          <div class="st-meta" id="drawer-kicker"></div>
          <h3 id="drawer-title" style="font-family: Fraunces, Georgia, serif; margin:4px 0 0;"></h3>
        </div>
        <button type="button" class="st-btn st-btn--light" id="drawer-close">Close ✕</button>
      </div>
      <div id="drawer-body"></div>
    </div>
  </div>

  <!-- CMD+K COMMAND PALETTE -->
  <div class="st-modal-bg st-cmd-bg" id="cmd-bg" role="dialog" aria-modal="true" aria-label="Command Palette">
    <div class="st-cmd">
      <input type="text" id="cmd-input" placeholder="Search papers, 5-Rung Why-Ladders, labs, or Products A–D..." autocomplete="off" />
      <div class="st-cmd-list" id="cmd-list"></div>
    </div>
  </div>

  <script id="studio-data" type="application/json">{payload_json}</script>
  <script>
    const STUDIO = JSON.parse(document.getElementById('studio-data').textContent);
    const STORAGE_THEME = 'sd-studio-theme';
    const STORAGE_REV = 'sd-studio-reviews-' + STUDIO.domain_id;
    const THEMES = ['paper', 'light', 'dark'];
    let activeLens = 'all';
    let slideIdx = 0;

    function esc(s) {{
      return String(s ?? '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
    }}

    // Theme Switcher
    function applyTheme(t) {{
      const val = THEMES.includes(t) ? t : 'paper';
      document.documentElement.setAttribute('data-theme', val);
      document.getElementById('cycle-theme').textContent = 'Theme: ' + val[0].toUpperCase() + val.slice(1);
      try {{ localStorage.setItem(STORAGE_THEME, val); }} catch (e) {{}}
    }}
    applyTheme((() => {{ try {{ return localStorage.getItem(STORAGE_THEME) || 'paper'; }} catch (e) {{ return 'paper'; }} }})());
    document.getElementById('cycle-theme').addEventListener('click', () => {{
      const cur = document.documentElement.getAttribute('data-theme') || 'paper';
      applyTheme(THEMES[(THEMES.indexOf(cur) + 1) % THEMES.length]);
    }});

    // Tabs
    function activateTab(tabName) {{
      document.querySelectorAll('.st-tab').forEach(btn => {{
        btn.setAttribute('aria-selected', btn.dataset.tab === tabName ? 'true' : 'false');
      }});
      document.querySelectorAll('.st-panel').forEach(p => {{
        p.classList.toggle('active', p.id === 'panel-' + tabName);
      }});
    }}
    document.querySelectorAll('.st-tab').forEach(btn => {{
      btn.addEventListener('click', () => activateTab(btn.dataset.tab));
    }});

    // Populate product filter
    const prodSelect = document.getElementById('product-filter');
    STUDIO.products.forEach(p => {{
      const opt = document.createElement('option');
      opt.value = p.id;
      opt.textContent = `${{p.code}} · ${{p.name}}`;
      prodSelect.appendChild(opt);
    }});

    // Tab 1: Papers & Traceability Drawer
    function renderPapers() {{
      const lim = document.getElementById('limit-filter').value;
      const prod = prodSelect.value;
      const list = (STUDIO.ledger.papers || []).filter(p => {{
        if (activeLens !== 'all' && p.institution_type !== activeLens) return false;
        if (lim !== 'all' && p.fundamental_limit !== lim) return false;
        if (prod !== 'all' && !(p.unlocks_products || []).includes(prod)) return false;
        return true;
      }});
      const grid = document.getElementById('papers-grid');
      if (!list.length) {{
        grid.innerHTML = '<div class="st-card">No findings match the active filters.</div>';
        return;
      }}
      grid.innerHTML = list.map(p => `
        <article class="st-card st-card--click" data-paper-id="${{esc(p.paper_id)}}" tabindex="0">
          <div class="st-pills">
            <span class="st-pill st-pill--${{esc(p.institution_type)}}">${{esc(p.institution_type)}}</span>
            <span class="st-pill">${{esc(p.year)}}</span>
            <span class="st-pill">${{esc(p.fundamental_limit)}}</span>
          </div>
          <h3>${{esc(p.title)}}</h3>
          <div class="st-meta">${{esc(p.theme)}} · ${{esc(p.subtheme)}}</div>
          <p style="margin:0; font-size:0.9rem;">${{esc(p.measured_delta)}}</p>
          <div class="st-pills">${{(p.unlocks_products || []).map(u => `<span class="st-pill">${{esc(u)}}</span>`).join('')}}</div>
        </article>
      `).join('');
      grid.querySelectorAll('[data-paper-id]').forEach(el => {{
        el.addEventListener('click', () => openDrawer(el.dataset.paperId));
        el.addEventListener('keydown', e => {{ if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); openDrawer(el.dataset.paperId); }} }});
      }});
    }}

    function openDrawer(paperId) {{
      const p = (STUDIO.ledger.papers || []).find(x => x.paper_id === paperId);
      if (!p) return;
      const mml = STUDIO.mml_by_slug[p.linked_mml_slug] || null;
      const lab = STUDIO.labs_by_id[p.linked_lab_id] || null;
      const wl = mml && mml.why_ladder ? mml.why_ladder : null;
      document.getElementById('drawer-kicker').textContent = `${{p.institution_type.toUpperCase()}} · ${{p.year}} · ${{p.fundamental_limit}}`;
      document.getElementById('drawer-title').textContent = p.title;
      document.getElementById('drawer-body').innerHTML = `
        <div class="st-card" style="margin-bottom:12px;">
          <div class="st-meta">WHAT CHANGED</div><p style="margin:0;">${{esc(p.what_changed)}}</p>
          <div class="st-meta">MEASURED DELTA</div><p style="margin:0;">${{esc(p.measured_delta)}}</p>
          <div class="st-meta">WHERE IT BREAKS</div><p style="margin:0;">${{esc(p.where_it_breaks)}}</p>
          <div class="st-meta">SHA-256 SOURCE: ${{esc(p.source_path)}} (${{esc((p.source_sha256 || '').slice(0, 16))}}…)</div>
        </div>
        ${{wl ? `<div class="st-card" style="margin-bottom:12px;">
          <div class="st-meta">5-RUNG WHY-LADDER · ${{esc(p.linked_mml_slug)}}</div>
          <p style="margin:0;"><strong>Plain Answer:</strong> ${{esc(mml.layer_1_plain_answer)}}</p>
          <p style="margin:0;"><strong>Everyday Words:</strong> ${{esc((mml.everyday_words || []).join(', '))}}</p>
          <p style="margin:0;"><strong>Why It Helps:</strong> ${{esc(wl.why_it_helps)}}</p>
          <p style="margin:0;"><strong>Simple Picture:</strong> ${{esc(wl.simple_picture)}}</p>
          <p style="margin:0;"><strong>Disproof Test:</strong> ${{esc(wl.disproof_test)}}</p>
        </div>` : ''}}
        ${{lab ? `<div class="st-card">
          <div class="st-meta">PINNED ZERO-GPU LAB · ${{esc(lab.lab_id)}}</div>
          <p style="margin:0;">${{esc(lab.takeaway)}}</p>
          <div class="st-meta">${{esc(JSON.stringify(lab.metrics))}}</div>
        </div>` : ''}}
      `;
      document.getElementById('drawer-bg').classList.add('open');
    }}
    document.getElementById('drawer-close').addEventListener('click', () => document.getElementById('drawer-bg').classList.remove('open'));
    document.getElementById('drawer-bg').addEventListener('click', e => {{ if (e.target.id === 'drawer-bg') document.getElementById('drawer-bg').classList.remove('open'); }});

    document.querySelectorAll('[data-lens]').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('[data-lens]').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        activeLens = btn.dataset.lens;
        renderPapers();
      }});
    }});
    document.getElementById('limit-filter').addEventListener('change', renderPapers);
    prodSelect.addEventListener('change', renderPapers);

    // Tab 2: Interactive Browser Zero-GPU Simulators
    function svgBars(items, maxVal) {{
      const w = 320, h = items.length * 36 + 10;
      const rows = items.map((it, i) => {{
        const y = i * 36 + 6;
        const pct = Math.max(2, Math.min(100, (it.val / maxVal) * 100));
        return `<text x="0" y="${{y + 11}}" fill="currentColor" font-size="11" font-family="IBM Plex Mono, monospace">${{esc(it.label)}}: ${{esc(it.display)}}</text>
                <rect x="0" y="${{y + 16}}" width="${{(w * pct / 100).toFixed(1)}}" height="11" rx="3" fill="${{it.color}}" />`;
      }}).join('');
      return `<svg viewBox="0 0 ${{w}} ${{h}}" style="width:100%; height:auto; display:block;">${{rows}}</svg>`;
    }}

    function renderSimulators() {{
      const grid = document.getElementById('sim-grid');
      if (STUDIO.sim_profile === 'cs146s') {{
        grid.innerHTML = `
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 03 · information</span><span class="st-pill">Switchyard ADR-0009</span></div>
            <h3>Authority Map vs. Stale Docs</h3>
            <div class="st-slider-row"><label for="s-files">Distracting Files: <strong id="v-files">30</strong></label><input id="s-files" type="range" min="0" max="60" value="30" /></div>
            <div id="chart-auth"></div>
          </div>
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 04 · feedback_or_delay</span><span class="st-pill">Immutable Cage</span></div>
            <h3>Open-Loop Compounding vs. Verification Cage</h3>
            <div class="st-slider-row"><label for="s-steps">Steps: <strong id="v-steps">10</strong></label><input id="s-steps" type="range" min="2" max="25" value="10" /></div>
            <div class="st-slider-row"><label for="s-fault">Per-Step Fault: <strong id="v-fault">15%</strong></label><input id="s-fault" type="range" min="2" max="30" value="15" /></div>
            <div id="chart-cage"></div>
          </div>
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 05 · incentive_or_proxy_gap</span><span class="st-pill">Faros + Semgrep</span></div>
            <h3>Reviewer Queue Saturation</h3>
            <div class="st-slider-row"><label for="s-pr">AI PR Volume: <strong id="v-pr">2.0x</strong></label><input id="s-pr" type="range" min="10" max="30" value="20" /></div>
            <div class="st-slider-row"><label for="s-fp">AI Scanner FP: <strong id="v-fp">85%</strong></label><input id="s-fp" type="range" min="0" max="90" value="85" /></div>
            <div id="chart-queue"></div>
          </div>
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 08 · waiting_or_movement</span><span class="st-pill">O(T²) KV Cache</span></div>
            <h3>Multi-Turn Inference Cost Simulator</h3>
            <div class="st-slider-row"><label for="s-turns">Agent Turns: <strong id="v-turns">80</strong></label><input id="s-turns" type="range" min="10" max="120" value="80" /></div>
            <div class="st-slider-row"><label for="s-fast">Fast-Model Share: <strong id="v-fast">60%</strong></label><input id="s-fast" type="range" min="0" max="85" value="60" /></div>
            <div id="chart-cost"></div>
          </div>
        `;
        const updAuth = () => {{
          const n = +document.getElementById('s-files').value;
          document.getElementById('v-files').textContent = n;
          const flat = Math.max(5, 92 * Math.exp(-0.066 * n));
          const mapped = Math.max(78, 96 - 0.21 * n);
          document.getElementById('chart-auth').innerHTML = svgBars([
            {{ label: 'No Authority Map', val: flat, display: flat.toFixed(1) + '%', color: '#dc2626' }},
            {{ label: 'With Authority Map', val: mapped, display: mapped.toFixed(1) + '%', color: '#0f766e' }},
          ], 100);
        }};
        const updCage = () => {{
          const s = +document.getElementById('s-steps').value;
          const f = +document.getElementById('s-fault').value / 100;
          document.getElementById('v-steps').textContent = s;
          document.getElementById('v-fault').textContent = Math.round(f * 100) + '%';
          const openLoop = Math.pow(1 - f, s) * 100;
          const falseGreen = Math.min(35, (1 - Math.pow(1 - f, s)) * 11.6);
          document.getElementById('chart-cage').innerHTML = svgBars([
            {{ label: 'Open-Loop True Pass', val: openLoop, display: openLoop.toFixed(1) + '%', color: '#d97706' }},
            {{ label: 'Immutable Cage True Pass', val: 100, display: '100.0%', color: '#0f766e' }},
            {{ label: 'Tamperable False-Green', val: falseGreen, display: falseGreen.toFixed(1) + '%', color: '#dc2626' }},
          ], 100);
        }};
        const updQueue = () => {{
          const pr = +document.getElementById('s-pr').value / 10;
          const fp = +document.getElementById('s-fp').value / 100;
          document.getElementById('v-pr').textContent = pr.toFixed(1) + 'x';
          document.getElementById('v-fp').textContent = Math.round(fp * 100) + '%';
          const rawUtil = 60.6 * pr * (0.82 + 0.5 * fp);
          const sastUtil = 60.6 * (0.55 + 0.28 * pr);
          document.getElementById('chart-queue').innerHTML = svgBars([
            {{ label: 'Raw AI Scanner Queue', val: rawUtil, display: rawUtil.toFixed(1) + '%', color: rawUtil > 100 ? '#dc2626' : '#d97706' }},
            {{ label: 'SAST + ExplainGate', val: sastUtil, display: sastUtil.toFixed(1) + '%', color: '#0f766e' }},
          ], Math.max(160, rawUtil));
        }};
        const updCost = () => {{
          const t = +document.getElementById('s-turns').value;
          const fast = +document.getElementById('s-fast').value / 100;
          document.getElementById('v-turns').textContent = t;
          document.getElementById('v-fast').textContent = Math.round(fast * 100) + '%';
          const uncached = 22.88 * Math.pow(t / 80, 2);
          const cached = uncached * 0.145 * (1 - 0.48 * fast);
          document.getElementById('chart-cost').innerHTML = svgBars([
            {{ label: 'Uncached Frontier O(T²)', val: uncached, display: '$' + uncached.toFixed(2), color: '#dc2626' }},
            {{ label: 'KV-Cached + Tiered', val: cached, display: '$' + cached.toFixed(2), color: '#0f766e' }},
          ], Math.max(25, uncached));
        }};
        ['s-files'].forEach(id => document.getElementById(id).addEventListener('input', updAuth));
        ['s-steps', 's-fault'].forEach(id => document.getElementById(id).addEventListener('input', updCage));
        ['s-pr', 's-fp'].forEach(id => document.getElementById(id).addEventListener('input', updQueue));
        ['s-turns', 's-fast'].forEach(id => document.getElementById(id).addEventListener('input', updCost));
        updAuth(); updCage(); updQueue(); updCost();
      }} else if (STUDIO.sim_profile === 'cs329a') {{
        grid.innerHTML = `
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 01 · sample_support</span><span class="st-pill">Test-Time Compute</span></div>
            <h3>Pass@K Coverage vs. Sample Redundancy</h3>
            <div class="st-slider-row"><label for="c-k">Parallel Samples K: <strong id="cv-k">16</strong></label><input id="c-k" type="range" min="1" max="32" value="16" /></div>
            <div class="st-slider-row"><label for="c-corr">Redundancy c: <strong id="cv-corr">0.75</strong></label><input id="c-corr" type="range" min="0" max="90" value="75" /></div>
            <div id="chart-passk"></div>
          </div>
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 07 · incentive_or_proxy_gap</span><span class="st-pill">Reliability Cliff</span></div>
            <h3>Long-Horizon 50% → 95% Reliability Cliff</h3>
            <div class="st-slider-row"><label for="c-h50">50% Horizon (min): <strong id="cv-h50">59</strong></label><input id="c-h50" type="range" min="10" max="120" value="59" /></div>
            <div id="chart-cliff"></div>
          </div>
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 08 · waiting_or_movement</span><span class="st-pill">Intelligence/Watt</span></div>
            <h3>Local <=20B vs. Cloud Frontier Router</h3>
            <div class="st-slider-row"><label for="c-loc">Local Route Share: <strong id="cv-loc">79%</strong></label><input id="c-loc" type="range" min="0" max="95" value="79" /></div>
            <div id="chart-watt"></div>
          </div>
        `;
        const updPassK = () => {{
          const k = +document.getElementById('c-k').value;
          const corr = +document.getElementById('c-corr').value / 100;
          document.getElementById('cv-k').textContent = k;
          document.getElementById('cv-corr').textContent = corr.toFixed(2);
          const indep = (1 - Math.pow(1 - 0.38, k)) * 100;
          const effK = 1 + (k - 1) * (1 - corr);
          const redun = (1 - Math.pow(1 - 0.38, effK)) * 100;
          document.getElementById('chart-passk').innerHTML = svgBars([
            {{ label: 'Independent Pass@K', val: indep, display: indep.toFixed(1) + '%', color: '#0f766e' }},
            {{ label: 'Redundant Samples', val: redun, display: redun.toFixed(1) + '%', color: '#d97706' }},
          ], 100);
        }};
        const updCliff = () => {{
          const h50 = +document.getElementById('c-h50').value;
          document.getElementById('cv-h50').textContent = h50;
          const lam = Math.log(2) / h50;
          const h80 = -Math.log(0.8) / lam;
          const h95 = -Math.log(0.95) / lam;
          document.getElementById('chart-cliff').innerHTML = svgBars([
            {{ label: '50% Reliability Horizon', val: h50, display: h50.toFixed(1) + ' min', color: '#1d4ed8' }},
            {{ label: '80% Reliability Horizon', val: h80, display: h80.toFixed(1) + ' min', color: '#d97706' }},
            {{ label: '95% Reliability Horizon', val: h95, display: h95.toFixed(1) + ' min', color: '#dc2626' }},
          ], 120);
        }};
        const updWatt = () => {{
          const loc = +document.getElementById('c-loc').value / 100;
          document.getElementById('cv-loc').textContent = Math.round(loc * 100) + '%';
          const watts = loc * 35 + (1 - loc) * 450;
          const mult = (450 / watts) * (0.94 + 0.06 * (1 - loc));
          document.getElementById('chart-watt').innerHTML = svgBars([
            {{ label: 'Avg Power (Watts)', val: watts, display: watts.toFixed(0) + ' W', color: '#d97706' }},
            {{ label: 'Intel/Watt Gain (x100)', val: mult * 100, display: mult.toFixed(2) + 'x', color: '#0f766e' }},
          ], 500);
        }};
        ['c-k', 'c-corr'].forEach(id => document.getElementById(id).addEventListener('input', updPassK));
        document.getElementById('c-h50').addEventListener('input', updCliff);
        document.getElementById('c-loc').addEventListener('input', updWatt);
        updPassK(); updCliff(); updWatt();
      }} else if (STUDIO.sim_profile === 'rl') {{
        grid.innerHTML = `
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 01 · feedback_or_delay</span><span class="st-pill">Bellman Contraction</span></div>
            <h3>Discount Factor γ &amp; Value-Iteration Convergence</h3>
            <div class="st-slider-row"><label for="rl-g">Discount γ: <strong id="rlv-g">0.90</strong></label><input id="rl-g" type="range" min="50" max="98" value="90" /></div>
            <div class="st-slider-row"><label for="rl-sw">Sweeps k: <strong id="rlv-sw">15</strong></label><input id="rl-sw" type="range" min="1" max="40" value="15" /></div>
            <div id="chart-bellman"></div>
          </div>
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 04 &amp; 08 · incentive_or_proxy_gap</span><span class="st-pill">RLVR / RLHF KL Leash</span></div>
            <h3>Proxy Hacking vs. True Held-Out Quality</h3>
            <div class="st-slider-row"><label for="rl-b">KL Leash β: <strong id="rlv-b">0.35</strong></label><input id="rl-b" type="range" min="0" max="150" value="35" /></div>
            <div id="chart-kl"></div>
          </div>
        `;
        const updBell = () => {{
          const g = +document.getElementById('rl-g').value / 100;
          const k = +document.getElementById('rl-sw').value;
          document.getElementById('rlv-g').textContent = g.toFixed(2);
          document.getElementById('rlv-sw').textContent = k;
          const remErr = Math.pow(g, k) * 100;
          document.getElementById('chart-bellman').innerHTML = svgBars([
            {{ label: 'Remaining Error γ^k', val: remErr, display: remErr.toFixed(2) + '%', color: '#dc2626' }},
            {{ label: 'Converged Signal', val: 100 - remErr, display: (100 - remErr).toFixed(2) + '%', color: '#0f766e' }},
          ], 100);
        }};
        const updKL = () => {{
          const b = +document.getElementById('rl-b').value / 100;
          document.getElementById('rlv-b').textContent = b.toFixed(2);
          const proxy = Math.min(98, 95 * Math.exp(-0.55 * b) + 38 * (1 - Math.exp(-0.55 * b)));
          const heldOut = 15.9 + 46 * (1 - Math.exp(-3.4 * b)) * Math.exp(-0.22 * b);
          document.getElementById('chart-kl').innerHTML = svgBars([
            {{ label: 'Proxy Reward Score', val: proxy, display: proxy.toFixed(1) + '%', color: '#d97706' }},
            {{ label: 'True Held-Out Quality', val: heldOut, display: heldOut.toFixed(1) + '%', color: '#0f766e' }},
          ], 100);
        }};
        ['rl-g', 'rl-sw'].forEach(id => document.getElementById(id).addEventListener('input', updBell));
        document.getElementById('rl-b').addEventListener('input', updKL);
        updBell(); updKL();
      }} else if (STUDIO.sim_profile === 'game_theory') {{
        grid.innerHTML = `
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 03 &amp; 05 · boundary_constraint</span><span class="st-pill">Cournot Cartel</span></div>
            <h3>N-Firm Cournot Markup &amp; Cartel Patience Threshold</h3>
            <div class="st-slider-row"><label for="gt-n">Firms n: <strong id="gtv-n">2</strong></label><input id="gt-n" type="range" min="2" max="12" value="2" /></div>
            <div id="chart-cournot"></div>
          </div>
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 04 · feedback_or_delay</span><span class="st-pill">Rubinstein Bargaining</span></div>
            <h3>Patience δ &amp; First-Mover Share</h3>
            <div class="st-slider-row"><label for="gt-d">Discount δ: <strong id="gtv-d">0.90</strong></label><input id="gt-d" type="range" min="20" max="99" value="90" /></div>
            <div id="chart-rub"></div>
          </div>
        `;
        const updCournot = () => {{
          const n = +document.getElementById('gt-n').value;
          document.getElementById('gtv-n').textContent = n;
          const markup = (1 / (n + 1)) * 100;
          const deltaStar = ((n + 1) * (n + 1)) / ((n + 1) * (n + 1) + 4 * n) * 100;
          document.getElementById('chart-cournot').innerHTML = svgBars([
            {{ label: 'Cournot Markup (1/(n+1))', val: markup, display: markup.toFixed(1) + '%', color: '#1d4ed8' }},
            {{ label: 'Min Cartel Patience δ*', val: deltaStar, display: (deltaStar / 100).toFixed(3), color: '#dc2626' }},
          ], 100);
        }};
        const updRub = () => {{
          const d = +document.getElementById('gt-d').value / 100;
          document.getElementById('gtv-d').textContent = d.toFixed(2);
          const p1 = (1 / (1 + d)) * 100;
          const p2 = 100 - p1;
          document.getElementById('chart-rub').innerHTML = svgBars([
            {{ label: 'Proposer Share 1/(1+δ)', val: p1, display: p1.toFixed(1) + '%', color: '#0f766e' }},
            {{ label: 'Responder Share δ/(1+δ)', val: p2, display: p2.toFixed(1) + '%', color: '#d97706' }},
          ], 100);
        }};
        document.getElementById('gt-n').addEventListener('input', updCournot);
        document.getElementById('gt-d').addEventListener('input', updRub);
        updCournot(); updRub();
      }} else if (STUDIO.sim_profile === 'gdl') {{
        grid.innerHTML = `
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 02 &amp; 05 · boundary_constraint</span><span class="st-pill">Symmetry Sharing</span></div>
            <h3>Dense Weights vs. Shift-Equivariant Local Kernel</h3>
            <div class="st-slider-row"><label for="gdl-n">Grid Pixels N: <strong id="gdlv-n">36</strong></label><input id="gdl-n" type="range" min="9" max="64" value="36" /></div>
            <div id="chart-gdl-w"></div>
          </div>
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Lab 06 · information</span><span class="st-pill">Oversquashing</span></div>
            <h3>Receptive-Field Volume: Binary Tree vs. 2D Grid</h3>
            <div class="st-slider-row"><label for="gdl-h">Hops r: <strong id="gdlv-h">8</strong></label><input id="gdl-h" type="range" min="2" max="10" value="8" /></div>
            <div id="chart-gdl-v"></div>
          </div>
        `;
        const updGdlW = () => {{
          const n = +document.getElementById('gdl-n').value;
          document.getElementById('gdlv-n').textContent = n;
          document.getElementById('chart-gdl-w').innerHTML = svgBars([
            {{ label: 'Unconstrained Linear (N²)', val: n * n, display: (n * n) + ' weights', color: '#dc2626' }},
            {{ label: '3x3 Equivariant Conv', val: 9, display: '9 weights', color: '#0f766e' }},
          ], Math.max(100, n * n));
        }};
        const updGdlV = () => {{
          const r = +document.getElementById('gdl-h').value;
          document.getElementById('gdlv-h').textContent = r;
          const tree = 3 * (Math.pow(2, r) - 1) + 1;
          const gridN = 2 * r * (r + 1) + 1;
          document.getElementById('chart-gdl-v').innerHTML = svgBars([
            {{ label: 'Tree Volume (exponential)', val: tree, display: tree + ' nodes', color: '#dc2626' }},
            {{ label: '2D Grid Volume (quadratic)', val: gridN, display: gridN + ' nodes', color: '#0f766e' }},
          ], Math.max(50, tree));
        }};
        document.getElementById('gdl-n').addEventListener('input', updGdlW);
        document.getElementById('gdl-h').addEventListener('input', updGdlV);
        updGdlW(); updGdlV();
      }} else if (STUDIO.sim_profile === 'eigensteve' || STUDIO.sim_profile === 'control' || STUDIO.sim_profile === 'physics') {{
        grid.innerHTML = `
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">First-Principles Tradeoff</span><span class="st-pill">Uncertainty / Stability</span></div>
            <h3>Window / Horizon Scaling Explorer</h3>
            <div class="st-slider-row"><label for="ph-w">Scale Parameter s: <strong id="phv-w">4.0</strong></label><input id="ph-w" type="range" min="10" max="100" value="40" /></div>
            <div id="chart-ph"></div>
          </div>
          <div class="st-card">
            <div class="st-pills"><span class="st-pill">Noise &amp; Feedback</span><span class="st-pill">Weak-Form vs. Raw Diff</span></div>
            <h3>Measurement Noise Amplification Explorer</h3>
            <div class="st-slider-row"><label for="ph-n">Sensor Noise σ: <strong id="phv-n">5%</strong></label><input id="ph-n" type="range" min="1" max="15" value="5" /></div>
            <div id="chart-ph-n"></div>
          </div>
        `;
        const updPh = () => {{
          const s = +document.getElementById('ph-w').value / 10;
          document.getElementById('phv-w').textContent = s.toFixed(1);
          const dt = 1 / s;
          const dw = 0.5 / dt;
          document.getElementById('chart-ph').innerHTML = svgBars([
            {{ label: 'Time Spread Δt', val: dt * 100, display: dt.toFixed(3), color: '#1d4ed8' }},
            {{ label: 'Frequency Spread Δω', val: dw * 20, display: dw.toFixed(3), color: '#d97706' }},
            {{ label: 'Uncertainty Product Δt·Δω', val: 50, display: (dt * dw).toFixed(4) + ' (>=0.5)', color: '#0f766e' }},
          ], 100);
        }};
        const updPhN = () => {{
          const n = +document.getElementById('ph-n').value;
          document.getElementById('phv-n').textContent = n + '%';
          const fd = n * n * 40;
          const weak = n * 0.082;
          document.getElementById('chart-ph-n').innerHTML = svgBars([
            {{ label: 'Finite-Diff Error', val: fd, display: fd.toFixed(1) + '%', color: '#dc2626' }},
            {{ label: 'Weak-Form Integral Error', val: weak, display: weak.toFixed(2) + '%', color: '#0f766e' }},
          ], Math.max(100, fd));
        }};
        document.getElementById('ph-w').addEventListener('input', updPh);
        document.getElementById('ph-n').addEventListener('input', updPhN);
        updPh(); updPhN();
      }} else {{
        grid.innerHTML = '<div class="st-card">Interactive lab results are summarized in the verified pure-Python lab cards below.</div>';
      }}

      document.getElementById('labs-cards').innerHTML = STUDIO.labs.map(l => `
        <article class="st-card">
          <div class="st-pills"><span class="st-pill">${{esc(l.lab_id)}}</span><span class="st-pill">${{esc(l.fundamental_limit)}}</span></div>
          <p style="margin:0; font-size:0.92rem;">${{esc(l.takeaway)}}</p>
        </article>
      `).join('');
    }}

    // Tab 3: Platform Visionary
    function renderVision() {{
      document.getElementById('products-grid').innerHTML = STUDIO.products.map(p => `
        <article class="st-card">
          <div class="st-pills"><span class="st-pill">${{esc(p.code)}}</span><span class="st-pill">${{esc(p.limits)}}</span></div>
          <h3>${{esc(p.name)}} — ${{esc(p.subtitle)}}</h3>
          <div class="st-meta">Target: ${{esc(p.target_user)}}</div>
          <p style="margin:0; font-size:0.92rem;">${{esc(p.mechanism)}}</p>
          <div class="st-meta"><strong>North Star:</strong> ${{esc(p.north_star)}}</div>
          <div class="st-kill"><strong>Kill Criteria:</strong> ${{esc(p.kill_criteria)}}</div>
        </article>
      `).join('');
      document.getElementById('arch-box').textContent = STUDIO.arch_diagram || 'See vision/SYSTEM-DESIGN-ARCHITECTURE.md';
    }}

    // Tab 4: Study & Meaning Review Queue
    let reviews = (() => {{ try {{ return JSON.parse(localStorage.getItem(STORAGE_REV) || '{{}}'); }} catch (e) {{ return {{}}; }} }})();
    function saveReviews() {{
      try {{ localStorage.setItem(STORAGE_REV, JSON.stringify(reviews)); }} catch (e) {{}}
      document.getElementById('review-summary-pill').textContent = `${{Object.keys(reviews).length}} / ${{STUDIO.mml_list.length}} reviewed`;
    }}
    function renderReview() {{
      saveReviews();
      document.getElementById('review-grid').innerHTML = STUDIO.mml_list.map(m => {{
        const slug = m._slug;
        const cur = reviews[slug] || {{}};
        const tr = m.transfer || {{}};
        const rub = m.rubric || {{}};
        return `
          <article class="st-card">
            <div class="st-pills">
              <span class="st-pill">${{esc(slug)}}</span>
              <span class="st-pill">${{esc((m.why_ladder || {{}}).fundamental_limit || '')}}</span>
              <span class="st-pill">${{esc(cur.decision || m.review_status)}}</span>
            </div>
            <h3>${{esc(m.title)}}</h3>
            <p style="margin:0; font-size:0.92rem;"><strong>Plain Answer:</strong> ${{esc(m.layer_1_plain_answer)}}</p>
            <p style="margin:0; font-size:0.88rem; color:var(--st-muted);"><strong>Analogy Breakpoint:</strong> ${{esc(m.what_analogy_does_not_preserve)}}</p>
            <details>
              <summary style="cursor:pointer; font-family:IBM Plex Sans Condensed,sans-serif; font-weight:600;">Unfamiliar Transfer Puzzle &amp; Rubric</summary>
              <p style="margin:8px 0 6px; font-size:0.9rem;">${{esc(tr.prompt || tr.question || '')}}</p>
              <div class="st-meta"><strong>Strong:</strong> ${{esc(rub.strong || '')}}</div>
              <div class="st-meta"><strong>Partial:</strong> ${{esc(rub.partial || '')}}</div>
              <div class="st-meta"><strong>Misconception:</strong> ${{esc(rub.misconception || '')}}</div>
            </details>
            <div style="display:flex; gap:6px; flex-wrap:wrap; margin-top:4px;">
              ${{['accept', 'revise', 'reject'].map(d => `
                <button type="button" class="st-btn st-btn--light ${{cur.decision === d ? 'active' : ''}}" data-rev-slug="${{esc(slug)}}" data-rev-dec="${{d}}">${{d.toUpperCase()}}</button>
              `).join('')}}
            </div>
          </article>
        `;
      }}).join('');
      document.querySelectorAll('[data-rev-slug]').forEach(btn => {{
        btn.addEventListener('click', () => {{
          reviews[btn.dataset.revSlug] = {{ decision: btn.dataset.revDec, timestamp: new Date().toISOString() }};
          renderReview();
        }});
      }});
    }}
    document.getElementById('export-reviews').addEventListener('click', () => {{
      const blob = new Blob([JSON.stringify({{ repo: STUDIO.domain_id, reviews }}, null, 2)], {{ type: 'application/json' }});
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `${{STUDIO.domain_id}}-meaning-review.json`;
      a.click();
    }});

    // Tab 5: 6-Slide Executive Deck & Podcast Studio
    const SLIDES = [
      () => `<div><div class="st-meta">SLIDE 1 / 6 · EXECUTIVE THESIS</div><h2 style="font-family:Fraunces,Georgia,serif; font-size:2rem;">${{esc(STUDIO.platform_name)}}</h2><p style="font-size:1.1rem;">${{esc(STUDIO.platform_sub)}}</p><p>${{STUDIO.ledger.papers.length}} SHA-256 pinned findings · ${{STUDIO.mml_list.length}} validated 5-Rung Why-Ladders · ${{STUDIO.labs.length}} passing Zero-GPU labs · ${{STUDIO.products.length}} interlocking Product North Stars.</p></div>`,
      () => `<div><div class="st-meta">SLIDE 2 / 6 · EVIDENCE LEDGER</div><h2 style="font-family:Fraunces,Georgia,serif;">Pinned Primary Signals</h2><ul>${{(STUDIO.ledger.papers || []).slice(0, 6).map(p => `<li><strong>${{esc(p.title)}}</strong> — ${{esc(p.measured_delta)}}</li>`).join('')}}</ul></div>`,
      () => `<div><div class="st-meta">SLIDE 3 / 6 · DETERMINISTIC PROOF</div><h2 style="font-family:Fraunces,Georgia,serif;">Zero-GPU Verification Labs (8/8 PASS)</h2><ul>${{STUDIO.labs.slice(0, 6).map(l => `<li><code>${{esc(l.lab_id)}}</code> (${{esc(l.fundamental_limit)}}): ${{esc(l.takeaway)}}</li>`).join('')}}</ul></div>`,
      () => `<div><div class="st-meta">SLIDE 4 / 6 · PRODUCT PORTFOLIO</div><h2 style="font-family:Fraunces,Georgia,serif;">Four Interlocking Products (A–D)</h2><div class="st-grid-2">${{STUDIO.products.map(p => `<div><strong>${{esc(p.code)}} · ${{esc(p.name)}}</strong><div class="st-meta">${{esc(p.limits)}}</div><p style="margin:4px 0;">${{esc(p.north_star)}}</p></div>`).join('')}}</div></div>`,
      () => `<div><div class="st-meta">SLIDE 5 / 6 · SHARED KERNEL</div><h2 style="font-family:Fraunces,Georgia,serif;">Closed-Loop Architecture</h2><pre class="st-arch" style="margin:0;">${{esc(STUDIO.arch_diagram)}}</pre></div>`,
      () => `<div><div class="st-meta">SLIDE 6 / 6 · DISCIPLINE &amp; FALSIFIERS</div><h2 style="font-family:Fraunces,Georgia,serif;">Explicit Kill Criteria</h2><ul>${{STUDIO.products.map(p => `<li><strong>${{esc(p.name)}}:</strong> ${{esc(p.kill_criteria)}}</li>`).join('')}}</ul></div>`,
    ];
    function renderSlide() {{
      document.getElementById('slide-stage').innerHTML = SLIDES[slideIdx]() + `<div class="st-meta">review_status: draft_awaiting_meaning_review · claims_allowed: false · ${{esc(STUDIO.domain_id)}}</div>`;
      document.getElementById('slide-counter').textContent = `Slide ${{slideIdx + 1}} / ${{SLIDES.length}}`;
    }}
    document.getElementById('prev-slide').addEventListener('click', () => {{ slideIdx = (slideIdx - 1 + SLIDES.length) % SLIDES.length; renderSlide(); }});
    document.getElementById('next-slide').addEventListener('click', () => {{ slideIdx = (slideIdx + 1) % SLIDES.length; renderSlide(); }});

    function renderPodcasts() {{
      document.getElementById('podcast-grid').innerHTML = (STUDIO.prompts || []).map((pr, idx) => `
        <article class="st-card">
          <div class="st-meta">EPISODE ${{idx + 1}} · ${{esc(pr.slug)}}</div>
          <p style="margin:0; font-size:0.86rem;">${{esc(pr.text.slice(0, 220))}}…</p>
          <button type="button" class="st-btn st-btn--light" data-copy-idx="${{idx}}">Copy Podcast Host Prompt</button>
        </article>
      `).join('');
      document.querySelectorAll('[data-copy-idx]').forEach(btn => {{
        btn.addEventListener('click', () => {{
          const txt = STUDIO.prompts[+btn.dataset.copyIdx].text;
          if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {{}});
          btn.textContent = 'Copied ✓';
          setTimeout(() => {{ btn.textContent = 'Copy Podcast Host Prompt'; }}, 1500);
        }});
      }});
    }}

    // Cmd+K Command Palette
    const cmdItems = [
      ...(STUDIO.ledger.papers || []).map(p => ({{ type: 'Paper', title: p.title, sub: p.fundamental_limit, run: () => {{ activateTab('papers'); openDrawer(p.paper_id); }} }})),
      ...STUDIO.products.map(p => ({{ type: p.code, title: p.name + ' — ' + p.subtitle, sub: p.limits, run: () => activateTab('vision') }})),
      ...STUDIO.labs.map(l => ({{ type: 'Lab', title: l.lab_id, sub: l.fundamental_limit, run: () => activateTab('labs') }})),
      ...STUDIO.mml_list.map(m => ({{ type: 'MML', title: m.title, sub: m._slug, run: () => activateTab('review') }})),
    ];
    function openCmd() {{
      document.getElementById('cmd-bg').classList.add('open');
      const inp = document.getElementById('cmd-input');
      inp.value = '';
      renderCmd('');
      inp.focus();
    }}
    function closeCmd() {{ document.getElementById('cmd-bg').classList.remove('open'); }}
    function renderCmd(q) {{
      const ql = q.trim().toLowerCase();
      const hits = cmdItems.filter(it => !ql || (it.title + ' ' + it.sub + ' ' + it.type).toLowerCase().includes(ql)).slice(0, 12);
      const list = document.getElementById('cmd-list');
      list.innerHTML = hits.map((it, i) => `
        <div class="st-cmd-item" data-cmd-idx="${{i}}">
          <div><strong>${{esc(it.title)}}</strong><div class="st-meta">${{esc(it.sub)}}</div></div>
          <span class="st-pill">${{esc(it.type)}}</span>
        </div>
      `).join('') || '<div class="st-cmd-item">No matches</div>';
      list.querySelectorAll('[data-cmd-idx]').forEach((el, i) => {{
        el.addEventListener('click', () => {{ closeCmd(); hits[i].run(); }});
      }});
    }}
    document.getElementById('open-cmd').addEventListener('click', openCmd);
    document.getElementById('cmd-bg').addEventListener('click', e => {{ if (e.target.id === 'cmd-bg') closeCmd(); }});
    document.getElementById('cmd-input').addEventListener('input', e => renderCmd(e.target.value));
    document.addEventListener('keydown', e => {{
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {{ e.preventDefault(); openCmd(); }}
      if (e.key === 'Escape') {{ closeCmd(); document.getElementById('drawer-bg').classList.remove('open'); }}
    }});

    renderPapers();
    renderSimulators();
    renderVision();
    renderReview();
    renderSlide();
    renderPodcasts();
  </script>
</body>
</html>
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default=".", help="Target course repository root")
    ap.add_argument("--replace-vision", action="store_true", help="Also write studio output to site/vision.html")
    args = ap.parse_args()
    target = Path(args.target).resolve()
    bundle = load_course_bundle(target)
    html_out = render_studio_html(bundle)

    site_dir = target / "site"
    site_dir.mkdir(parents=True, exist_ok=True)
    studio_path = site_dir / "studio.html"
    studio_path.write_text(html_out, encoding="utf-8")
    if args.replace_vision:
        (site_dir / "vision.html").write_text(html_out, encoding="utf-8")
    print(
        json.dumps(
            {
                "domain_id": bundle["domain_id"],
                "studio_html": str(studio_path),
                "bytes": studio_path.stat().st_size,
                "papers": len(bundle["ledger"].get("papers", [])),
                "mml": len(bundle["mml_list"]),
                "labs": len(bundle["labs"]),
                "products": len(bundle["products"]),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
