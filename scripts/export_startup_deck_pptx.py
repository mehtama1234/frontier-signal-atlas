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
    "diag_plain_04_wrapper_vs_real_loop.svg",
    "diag_plain_06_investor_checklist.svg",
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
    s1 = _style_slide(prs, "2026–2030 Field Outlook", "Where AI Value Moves Next", 1, "Open with the business shift: 2023–2025 rewarded chat wrappers; 2026–2030 rewards teams that own a physical loop, chip-matched memory runtime, or locked verification gate.")
    _add_card(s1, 0.55, 1.45, 3.9, 2.7, "1 · What Commoditizes", "Raw text and code generation get cheaper every year. Products that only wrap a public model face a price war.")
    _add_card(s1, 4.7, 1.45, 3.9, 2.7, "2 · What Stops Progress", "Real deployments hit six hard walls: missing facts, slow memory wires, late checks, safety caps, shortcuts, and missing failure data.")
    _add_card(s1, 8.85, 1.45, 3.9, 2.7, "3 · What Compounds", "Lasting businesses pair AI with hard physical or software checks and log every real pass and failure so rivals cannot catch up.", accent=True)
    _add_card(s1, 0.55, 4.45, 12.2, 1.7, "Six Industries Covered in This Briefing", "Power Grids & Storage  ·  Smart Edge Sensors  ·  Materials & Lab Discovery  ·  Physical Robots  ·  Fast AI Memory Chips  ·  Checked Software Agents")

    # Slide 2
    s2 = _style_slide(prs, "The Core Shift", "Why Checked Real-World Systems Outlast Chat Wrappers", 2, "Explains thin wrapper vs checked real-world loop directly without analogies or jargon.")
    _add_image_fit(s2, pngs["diag_plain_04_wrapper_vs_real_loop.svg"], 0.55, 1.32, 12.23, 4.15)
    _add_card(s2, 0.55, 5.55, 3.9, 1.35, "1 · Best Method Today", "Strongest verified engineering setup running in real tests—not hype.")
    _add_card(s2, 4.7, 5.55, 3.9, 1.35, "2 · Six Hard Walls", "Missing facts, slow wires, late checks, safety caps, shortcuts, missing failures.")
    _add_card(s2, 8.85, 5.55, 3.9, 1.35, "3 · Disproof Test", "Every claim states the exact observable test that would prove it wrong.", accent=True)

    # Slide 3
    s3 = _style_slide(prs, "Cross-Industry Value Map", "Where Value Moves Across Six Real-World Industries", 3, "Walk from bottom-left (Wrapper Trap) to top-right (2027-2030 Compounders).")
    _add_image_fit(s3, pngs["diag_startup_00_moat_vs_wrapper_chart.svg"], 0.55, 1.32, 12.23, 5.65)

    # Slides 4-9: 6 Verticals with standalone insight-first titles
    vertical_slides = [
        (4, "Power Grids & Storage", "Power Grids Overload Without Look-Ahead Storage Caps", "diag_startup_01_energy_grid.svg",
         "Problem: Solar/wind swings and data center loads trip legacy transformer caps.\nBest Method: Multi-day iron-air storage (Form Energy 12 GWh deal) + look-ahead constrained dispatch (0 vs 4 cap violations in local test).\nPatents: US9960637B2, US11387654B2, US10536007B2.\nOpen Problem: Sub-second flexible data-center load shedding without service drops."),
        (5, "Smart Edge Sensors", "Smart Edge Sensors Cut Energy 15x by Processing Only What Moves", "diag_startup_02_sensing_edge.svg",
         "Problem: Shipping 60-fps video to the cloud burns battery and overflows tiny on-chip memory.\nBest Method: Event-driven sensing (Prophesee, 15.4x less pixel work), sliced memory tiles (512 KB -> 64 KB), and periodic drift recalibration.\nPatents: BrainChip event-driven chips, Compute-in-Memory, Co-Packaged Optics.\nOpen Problem: Self-calibrating multi-sensor edge fusion under 5 watts."),
        (6, "Materials & Lab Discovery", "Lab Discovery Stalls Until Models Learn From Failed Experiments", "diag_startup_03_nature_bio_materials.svg",
         "Problem: Published papers omit failed lab runs, so open-loop models propose recipes that fail in real furnaces.\nBest Method: 3D physics checks + closed-loop pass/fail wet labs (4.0x hit lift in local test; Orbital, Isomorphic, Recursion).\nPatents: US12135927B2, US20210366580A1, US20210027862A1.\nOpen Problem: Scaling lab-gram hits to ton-scale manufacturing and clinical results."),
        (7, "Physical Robots", "Factory Robots Jam Until Grips Yield and Maps Stay Three-Dimensional", "diag_startup_04_robotics_world_models.svg",
         "Problem: Slow planning policies stall at contact, rigid arms jam (174/200), and flat 2D video drifts 1.92 m in 30 seconds.\nBest Method: 4-step fast motion flow + force-yielding grips (0/200 jams) + 3D spatial anchors (0.42 m drift).\nPatents: US12251831B2, US20230364776A1, US20140067121A1.\nOpen Problem: Standardizing touch and force calibration across older factory tooling."),
        (8, "Fast AI Memory Chips", "AI Chips Spend Most of Their Time Waiting on Memory Wires", "diag_startup_05_ai_infra_memory.svg",
         "Problem: Modern chips stall waiting on memory wires, inflating live serving bills and multi-step agent costs.\nBest Method: Shared conversation memory trees (5x parallel branches), compact 4-bit weights, and split reading/writing.\nPatents: US12602270B1, US12657393B1, US20250238694A1.\nOpen Problem: Portable compilers that tune memory layout across different chip makers."),
        (9, "Checked Software Agents", "Automated Coding Breaks Without Locked Tests and Hard Permission Gates", "diag_startup_06_verifiable_agents.svg",
         "Problem: Text-only rules get bypassed 23% of the time, retries duplicate writes, and engineers drown in unchecked code updates.\nBest Method: Locked test checks (38 -> 11 min review), hard permission locks (0% bypass), and duplicate-proof state ledgers.\nPatents: US9672355B2 + isolated sandbox test-execution clusters.\nOpen Problem: Cutting false refusals below 10% in automated safety monitors."),
    ]
    for snum, kick, ttl, svg_name, summary in vertical_slides:
        sv = _style_slide(prs, kick, ttl, snum, summary)
        _add_card(sv, 0.55, 1.38, 5.15, 5.45, "Real Bottleneck, Patents & Open Problem", summary, accent=True)
        _add_image_fit(sv, pngs[svg_name], 5.88, 1.38, 6.9, 5.45)

    # Slide 10: Patent Stack
    s10 = _style_slide(prs, "What Protects Profit", "Real Patents Protect Physical Limits and Proof Gates — Never Chat Prompts", 10, "Patent the physical safety boundary, chip memory layout, or verification gate; keep closed-loop pass+fail data as a trade secret.")
    _add_image_fit(s10, pngs["diag_startup_07_patent_ip_stack.svg"], 0.55, 1.32, 12.23, 5.65)

    # Slide 11: 6 Fundamental Limits
    s11 = _style_slide(prs, "Root Cause Diagnosis", "Six Hard Limits That Bigger AI Models Cannot Fix Alone", 11, "Measured across all tracked field trends.")
    _add_image_fit(s11, pngs["diag_startup_08_six_limits_chart.svg"], 0.55, 1.32, 12.23, 5.65)

    # Slide 12: 2027-2030 Horizon
    s12 = _style_slide(prs, "2027–2030 Horizon", "2027–2030: Chat Wrappers Race to Zero While Closed Loops Compound", 12, "Base model weights converge toward zero margin; closed-loop physical, lab, and verification moats compound.")
    _add_image_fit(s12, pngs["diag_startup_09_horizon_2027_2030.svg"], 0.55, 1.32, 12.23, 5.65)

    # Slide 13: Operating Loop
    s13 = _style_slide(prs, "How We Work", "Testing Every Claim Locally Before Building Protects Capital", 13, "5-stage closed-loop evidence engine: pinned sources -> 6 limits -> reproducible local checks -> human sign-off -> defensible vertical products.")
    _add_image_fit(s13, pngs["diag_startup_10_uvp_operating_loop.svg"], 0.55, 1.32, 12.23, 5.65)

    # Slide 14: CTA
    s14 = _style_slide(prs, "Next Steps · Practical Checklist", "Four Questions Before You Build, Buy, or Invest", 14, "Four-step diligence checklist for investors, boards, and founders.")
    _add_image_fit(s14, pngs["diag_plain_06_investor_checklist.svg"], 0.55, 1.34, 12.23, 2.55)
    _add_card(s14, 0.55, 4.05, 3.9, 2.7, "For Investors & Boards", "Audit every pitch against the 6 hard walls, 4 defense layers, and 19 verified patent filings. Demand a disproof test before investing.", accent=True)
    _add_card(s14, 4.7, 4.05, 3.9, 2.7, "For Company Leaders", "Require locked tests, hard safety limits, and local benchmarks before scaling automated software or hardware.")
    _add_card(s14, 8.85, 4.05, 3.9, 2.7, "For Founders & Researchers", "Explore all 30 real companies, 19 verified patent filings, and 23 local tests online at mehtama1234.github.io/frontier-signal-atlas.")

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
