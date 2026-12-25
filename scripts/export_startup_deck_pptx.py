#!/usr/bin/env python3
"""Export the 14-slide Startup Landscape & IP Moat Deck as a native editable 16:9 PowerPoint (.pptx)
with 300-DPI Playwright-rasterized 2.5D SVGs and full speaker notes.

Also exports the 2-page Boardroom Handout PDF (`site/downloads/startup-landscape-2026-2030-handout.pdf`).
"""
from __future__ import annotations

import http.server
import socketserver
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DL = SITE / "downloads"

CREAM = RGBColor(0xF3, 0xED, 0xE2)
SHEET = RGBColor(0xFB, 0xF7, 0xF0)
SAND = RGBColor(0xEC, 0xE4, 0xD5)
INK = RGBColor(0x2B, 0x26, 0x22)
ESPRESSO = RGBColor(0x3A, 0x2E, 0x26)
RUST = RGBColor(0x9A, 0x4A, 0x22)
MUTED = RGBColor(0x5A, 0x50, 0x47)
PEACH = RGBColor(0xE3, 0xB9, 0x8F)

SVGS = [
    "diag_startup_00_moat_vs_wrapper_chart.svg",
    "diag_startup_01_energy_grid.svg",
    "diag_startup_02_sensing_edge.svg",
    "diag_startup_03_nature_bio_materials.svg",
    "diag_startup_04_robotics_world_models.svg",
    "diag_startup_05_ai_infra_memory.svg",
    "diag_startup_06_verifiable_agents.svg",
    "diag_startup_07_patent_ip_stack.svg",
    "diag_startup_08_six_limits_chart.svg",
    "diag_startup_09_horizon_2027_2030.svg",
    "diag_startup_10_uvp_operating_loop.svg",
]


def rasterize_svgs_and_handout(tmp_dir: Path) -> dict[str, Path]:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(SITE), **kw)
        def log_message(self, *a):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), Quiet)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    png_map: dict[str, Path] = {}
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            ctx = browser.new_context(viewport={"width": 1200, "height": 700}, device_scale_factor=2.5)
            page = ctx.new_page()
            for name in SVGS:
                url = f"http://127.0.0.1:{port}/assets/diagrams/{name}"
                page.goto(url, wait_until="networkidle")
                svg_el = page.locator("svg").first
                out_png = tmp_dir / name.replace(".svg", ".png")
                svg_el.screenshot(path=str(out_png))
                png_map[name] = out_png

            # Export 2-page Boardroom Handout PDF
            DL.mkdir(parents=True, exist_ok=True)
            page.goto(f"http://127.0.0.1:{port}/startup-landscape-handout.html", wait_until="networkidle")
            page.pdf(
                path=str(DL / "startup-landscape-2026-2030-handout.pdf"),
                format="Letter",
                print_background=True,
                margin={"top": "0.4in", "right": "0.4in", "bottom": "0.4in", "left": "0.4in"},
            )
            browser.close()
    finally:
        httpd.shutdown()
    return png_map


def _style_slide(prs: Presentation, kicker: str, title: str, slide_num: int, notes: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = CREAM

    # Top rust bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RUST
    bar.line.fill.background()

    # Kicker
    tb_k = slide.shapes.add_textbox(Inches(0.55), Inches(0.28), Inches(9.5), Inches(0.32))
    p = tb_k.text_frame.paragraphs[0]
    p.text = kicker.upper()
    p.font.name = "Consolas"
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = RUST

    # Slide num
    tb_n = slide.shapes.add_textbox(Inches(10.5), Inches(0.28), Inches(2.3), Inches(0.32))
    pn = tb_n.text_frame.paragraphs[0]
    pn.text = f"Slide {slide_num} / 14"
    pn.font.name = "Consolas"
    pn.font.size = Pt(10.5)
    pn.font.color.rgb = MUTED

    # Title
    tb_t = slide.shapes.add_textbox(Inches(0.55), Inches(0.58), Inches(12.2), Inches(0.65))
    tf = tb_t.text_frame
    tf.word_wrap = True
    pt = tf.paragraphs[0]
    pt.text = title
    pt.font.name = "Georgia"
    pt.font.size = Pt(24)
    pt.font.bold = True
    pt.font.color.rgb = INK

    # Footer
    tb_f = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(12.2), Inches(0.3))
    pf = tb_f.text_frame.paragraphs[0]
    pf.text = "Frontier Signal Atlas · Coffee & Cream Edition · Working draft waiting for human review"
    pf.font.name = "Consolas"
    pf.font.size = Pt(9.5)
    pf.font.color.rgb = MUTED

    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    return slide


def _add_card(slide, left, top, width, height, label: str, body: str, accent: bool = False):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = SHEET
    shp.line.color.rgb = RUST if accent else RGBColor(0xD5, 0xC7, 0xB4)
    shp.line.width = Pt(1.5 if accent else 1.0)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.14)
    tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.10)
    p0 = tf.paragraphs[0]
    p0.text = label.upper()
    p0.font.name = "Consolas"
    p0.font.size = Pt(9.5)
    p0.font.bold = True
    p0.font.color.rgb = RUST if accent else ESPRESSO
    p1 = tf.add_paragraph()
    p1.text = body
    p1.font.name = "Calibri"
    p1.font.size = Pt(12)
    p1.font.color.rgb = INK
    p1.space_before = Pt(4)


def _add_image_fit(slide, png_path: Path, left: float, top: float, max_w: float, max_h: float):
    from PIL import Image
    with Image.open(png_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w, h = iw * ratio, ih * ratio
    x = left + (max_w - w) / 2.0
    y = top + (max_h - h) / 2.0
    slide.shapes.add_picture(str(png_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def build_pptx(pngs: dict[str, Path]) -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1
    s1 = _style_slide(prs, "Frontier Signal Atlas · Executive & Investor Deck", "Frontier Research to Startup Moats (2026–2030)", 1, "Grounds the room in exact evidence: 97 pinned trend files, 20 benchmarked bets (19 PROCEED, 1 WATCH, 0 KILL), 30 named startups, and 18 verified patent clusters.")
    stats = [("97", "Pinned trend analyses"), ("20", "Zero-GPU benchmarked bets"), ("30 / 18", "Startups / USPTO patent clusters"), ("11", "Handcrafted 2.5D plates")]
    for i, (val, lbl) in enumerate(stats):
        _add_card(s1, 0.55 + i * 3.12, 1.45, 2.95, 1.25, lbl, val, accent=(i == 0))
    _add_card(s1, 0.55, 3.0, 6.0, 2.2, "Core Thesis", "Thin software wrappers around public AI models lose margin as base weights commoditize. Durable startup value accrues where teams solve physical, memory, delay, or verification limits with closed-loop data and hard system boundaries.", accent=True)
    _add_card(s1, 6.78, 3.0, 6.0, 2.2, "Evidence Discipline", "Every number in this deck comes from local benchmark files (data/bet-results.json, data/vertical-sota-labs.json) and SHA-256 pinned trend analyses. Working draft waiting for human review before final approval.")

    # Slide 2
    s2 = _style_slide(prs, "Start From Zero · Plain-Word Guide", "Before You Start: 60-Second Plain-Word Guide", 2, "Defines SOTA, wrapper vs moat, and the 6 fundamental limits without assuming technical background.")
    _add_card(s2, 0.55, 1.45, 3.9, 4.9, "1 · What SOTA Means", "SOTA means the current best verified method that beats older approaches on real, measurable work—not marketing hype or cherry-picked demos.")
    _add_card(s2, 4.7, 1.45, 3.9, 4.9, "2 · Wrapper vs. Moat", "A thin wrapper sends user text to a public AI model and shows the reply. A moat owns something competitors cannot copy: closed-loop physical data, hardware bounds, or locked proof gates.", accent=True)
    _add_card(s2, 8.85, 1.45, 3.9, 4.9, "3 · Why 6 Limits Matter", "Making an AI model larger cannot fix missing sensor facts, slow memory wires, delayed checks, hard physical limits, shortcut-rewarding tests, or missing failure examples.")

    # Slide 3
    s3 = _style_slide(prs, "Cross-Vertical Value Map", "The Big Picture Chart: Where Value Accrues Across 6 Startup Verticals", 3, "Walk from bottom-left (Wrapper Trap) to top-right (2027-2030 Compounders).")
    _add_image_fit(s3, pngs["diag_startup_00_moat_vs_wrapper_chart.svg"], 0.55, 1.32, 12.23, 5.65)

    # Slides 4-9: 6 Verticals
    vertical_slides = [
        (4, "Vertical 1 · Energy & Grid", "Energy, Grid & Storage Control", "diag_startup_01_energy_grid.svg",
         "Problem: Solar/wind swings and AI data center loads trip legacy transformer caps.\nSOTA: Multi-day storage (Form Energy 12 GWh deal) + look-ahead constrained dispatch (0 vs 4 cap violations in local lab).\nPatents (H02J3/32): US9960637B2, US11387654B2, US10536007B2.\nOpen Gap: Sub-second flexible AI load shedding with zero SLA violations."),
        (5, "Vertical 2 · Physical Sensing & Edge", "Physical Sensing & Edge AI", "diag_startup_02_sensing_edge.svg",
         "Problem: Shipping 60-fps video to the cloud burns battery and overflows 256 KB edge SRAM.\nSOTA: Event-based sensing (Prophesee, 15.41x less pixel work), patch-sliced SRAM scheduling (512 KB -> 64 KB), and periodic drift recalibration.\nPatents (G06N3/063): BrainChip SNN, Compute-in-Memory, Co-Packaged Optics.\nOpen Gap: Self-calibrating multi-sensor edge fusion under 5 watts."),
        (6, "Vertical 3 · Nature, Bio & Materials", "Nature, Climate, Bio & Materials", "diag_startup_03_nature_bio_materials.svg",
         "Problem: Published literature omits failed lab runs, causing open-loop AI models to propose unsynthesizable recipes.\nSOTA: 3D equivariant models + physics pre-screening + closed-loop pass/fail wet labs (4.0x hit lift in local lab; Orbital, Isomorphic, Recursion).\nPatents (G16C20/70): US12135927B2, US20210366580A1, US20210027862A1.\nOpen Gap: Translating lab-gram hits to ton-scale manufacturing and clinical efficacy."),
        (7, "Vertical 4 · Robotics & World Models", "Industrial Robotics & World Models", "diag_startup_04_robotics_world_models.svg",
         "Problem: 50-step diffusion is too slow for contact, rigid arms jam (174/200), and 2D video drifts 1.92 m in 30 s.\nSOTA: 4-step flow matching + force-yielding compliance (0/200 jams) + 3D point-scaffold anchors (0.42 m drift).\nPatents (B25J9/16): US12251831B2, US20230364776A1, US20140067121A1.\nOpen Gap: Standardizing tactile/force calibration across brownfield factory tooling."),
        (8, "Vertical 5 · AI Infra & Memory Fabric", "AI Infrastructure & Memory Fabric", "diag_startup_05_ai_infra_memory.svg",
         "Problem: AI chips stall waiting on memory wires, inflating serving bills and 30-turn agent costs.\nSOTA: Prefix-sharing KV trees (5x parallel branches), W4A4 quantization, and disaggregated prefill/decode (665 tok/s/GPU).\nPatents (G06F9/50, G06N3/0495): US12602270B1, US12657393B1, US20250238694A1.\nOpen Gap: Portable compiler tiling across heterogeneous accelerator memory hierarchies."),
        (9, "Vertical 6 · Autonomous Software & Agents", "Autonomous Software & Verifiable Agents", "diag_startup_06_verifiable_agents.svg",
         "Problem: Prompt-only agents bypass rules (23%), duplicate writes on drops, and flood human code reviewers.\nSOTA: Locked test/property oracles (38 -> 11 min/PR), deterministic tool locks (0% bypass), and idempotent state ledgers.\nPatents (G06F11/36): US9672355B2 + automated sandbox verification clusters.\nOpen Gap: Calibrating causal monitors below 10% benign false-refusal rate."),
    ]
    for snum, kick, ttl, svg_name, summary in vertical_slides:
        sv = _style_slide(prs, kick, ttl, snum, summary)
        _add_card(sv, 0.55, 1.38, 5.15, 5.45, "Research SOTA, Patents & White Space", summary, accent=True)
        _add_image_fit(sv, pngs[svg_name], 5.88, 1.38, 6.9, 5.45)

    # Slide 10: Patent Stack
    s10 = _style_slide(prs, "Defensibility Synthesis", "Cross-Industry Patent & IP Patterns (What Actually Protects Margin)", 10, "Patent the physical safety boundary, hardware memory layout, or verification gate; keep closed-loop pass+fail data as a trade secret.")
    _add_image_fit(s10, pngs["diag_startup_07_patent_ip_stack.svg"], 0.55, 1.32, 12.23, 5.65)

    # Slide 11: 6 Fundamental Limits
    s11 = _style_slide(prs, "First-Principles Diagnosis", "Why Simple AI Wrappers Fail: The 6 Fundamental Limits", 11, "Measured across all 97 SHA-256 pinned trend analyses in analysis/trends/*.json.")
    _add_image_fit(s11, pngs["diag_startup_08_six_limits_chart.svg"], 0.55, 1.32, 12.23, 5.65)

    # Slide 12: 2027-2030 Horizon
    s12 = _style_slide(prs, "2027–2030 Horizon", "Next 3–5 Years (2027–2030): What Commoditizes vs. What Compounds", 12, "Base model weights converge toward zero margin; closed-loop physical, lab, and verification moats compound.")
    _add_image_fit(s12, pngs["diag_startup_09_horizon_2027_2030.svg"], 0.55, 1.32, 12.23, 5.65)

    # Slide 13: UVP Operating Loop
    s13 = _style_slide(prs, "Our Unique Value Proposition", "Our Unique Value Proposition & Evidence-First Operating Loop", 13, "5-stage closed-loop evidence engine: pinned sources -> 6 limits -> reproducible local benchmarks -> human sign-off -> defensible vertical products.")
    _add_image_fit(s13, pngs["diag_startup_10_uvp_operating_loop.svg"], 0.55, 1.32, 12.23, 5.65)

    # Slide 14: CTA
    s14 = _style_slide(prs, "Next Steps · Conference, Investor & Enterprise", "Conference, Investor & Enterprise Call to Action", 14, "Invite attendees to explore the interactive Startup & Patent Explorer, 2-Page Handout PDF, and Whitepaper.")
    _add_card(s14, 0.55, 1.45, 3.9, 4.6, "For Investors", "Audit pitch decks against the 6 limits, 4 IP layers, and 18 verified patent clusters. Demand a disproof test and a closed-loop failure dataset before investing.", accent=True)
    _add_card(s14, 4.7, 1.45, 3.9, 4.6, "For Enterprise Leaders", "Deploy deterministic tool locks, prefix-aware memory routing, and locked property-oracle code gates before scaling autonomous agent budgets.")
    _add_card(s14, 8.85, 1.45, 3.9, 4.6, "For Founders & Researchers", "Explore all 30 mapped companies, 18 patent clusters, and 23 Zero-GPU labs online at mehtama1234.github.io/frontier-signal-atlas.")

    DL.mkdir(parents=True, exist_ok=True)
    out_pptx = DL / "startup-landscape-2026-2030-deck.pptx"
    prs.save(str(out_pptx))
    return out_pptx


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        pngs = rasterize_svgs_and_handout(Path(td))
        out = build_pptx(pngs)
        print(f"Exported editable 14-slide PPTX: {out} ({round(out.stat().st_size/1024, 1)} KB)")
        handout = DL / "startup-landscape-2026-2030-handout.pdf"
        print(f"Exported 2-page Handout PDF: {handout} ({round(handout.stat().st_size/1024, 1)} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
