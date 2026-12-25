#!/usr/bin/env python3
"""Export all 7 Conference & Investor Strategy Decks to editable 16:9 Coffee & Cream PowerPoint (.pptx) files.

Outputs:
  - site/pptx/decks/deck-00-..deck-06-*.pptx  (7 editable 16:9 widescreen decks with speaker notes)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "site" / "pptx" / "decks"

CREAM = RGBColor(0xF4, 0xED, 0xE1)
PAPER = RGBColor(0xFB, 0xF8, 0xF2)
SAND = RGBColor(0xEC, 0xE3, 0xD3)
BORDER = RGBColor(0xDC, 0xCF, 0xBA)
ESPRESSO = RGBColor(0x21, 0x1A, 0x16)
MUTED = RGBColor(0x54, 0x49, 0x3F)
ACCENT = RGBColor(0x9B, 0x40, 0x19)


def _set_bg(slide: Any, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def export_deck_pptx(deck: dict[str, Any], out_path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    total = len(deck["slides"])
    for s in deck["slides"]:
        slide = prs.slides.add_slide(blank)
        _set_bg(slide, CREAM)

        # Top subtle accent bar
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
        bar.fill.solid()
        bar.fill.fore_color.rgb = ACCENT if s["number"] == 1 else ESPRESSO  # house rule: one rust mark, no green
        bar.line.fill.background()

        # Kicker pill
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(0.38), Inches(5.6), Inches(0.36))
        pill.fill.solid()
        pill.fill.fore_color.rgb = SAND
        pill.line.color.rgb = BORDER
        tf_p = pill.text_frame
        tf_p.word_wrap = False
        tf_p.margin_left = Inches(0.14)
        tf_p.margin_top = Inches(0.04)
        p_run = tf_p.paragraphs[0].add_run()
        p_run.text = f"{deck['code']}  ·  {s['kicker'].upper()}"
        p_run.font.size = Pt(10)
        p_run.font.bold = True
        p_run.font.color.rgb = ACCENT
        p_run.font.name = "Calibri"

        # Slide counter top right
        cnt_box = slide.shapes.add_textbox(Inches(10.8), Inches(0.40), Inches(1.9), Inches(0.34))
        cnt_p = cnt_box.text_frame.paragraphs[0]
        cnt_p.alignment = PP_ALIGN.RIGHT
        cnt_r = cnt_p.add_run()
        cnt_r.text = f"Slide {s['number']} / {total}"
        cnt_r.font.size = Pt(11)
        cnt_r.font.bold = True
        cnt_r.font.color.rgb = MUTED
        cnt_r.font.name = "Calibri"

        # Main title
        title_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.92), Inches(12.0), Inches(1.05))
        tf_t = title_box.text_frame
        tf_t.word_wrap = True
        t_run = tf_t.paragraphs[0].add_run()
        t_run.text = s["title"]
        t_run.font.size = Pt(30 if s["number"] == 1 else 26)
        t_run.font.bold = True
        t_run.font.color.rgb = ESPRESSO
        t_run.font.name = "Georgia"

        # Subtitle
        sub_box = slide.shapes.add_textbox(Inches(0.65), Inches(2.00), Inches(12.0), Inches(0.65))
        tf_s = sub_box.text_frame
        tf_s.word_wrap = True
        s_run = tf_s.paragraphs[0].add_run()
        s_run.text = s["subtitle"]
        s_run.font.size = Pt(15)
        s_run.font.color.rgb = MUTED
        s_run.font.name = "Calibri"

        # Content panel (Coffee & Cream card)
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(2.78), Inches(12.0), Inches(3.85))
        card.fill.solid()
        card.fill.fore_color.rgb = PAPER
        card.line.color.rgb = BORDER

        tf_b = card.text_frame
        tf_b.word_wrap = True
        tf_b.margin_left = Inches(0.35)
        tf_b.margin_right = Inches(0.35)
        tf_b.margin_top = Inches(0.28)
        tf_b.margin_bottom = Inches(0.20)

        for idx, bullet in enumerate(s.get("bullets", [])):
            p = tf_b.paragraphs[0] if idx == 0 else tf_b.add_paragraph()
            p.space_after = Pt(14)
            r_dot = p.add_run()
            r_dot.text = "▸  "
            r_dot.font.size = Pt(16)
            r_dot.font.bold = True
            r_dot.font.color.rgb = ACCENT
            r_dot.font.name = "Calibri"

            r_txt = p.add_run()
            r_txt.text = bullet
            r_txt.font.size = Pt(16)
            r_txt.font.color.rgb = ESPRESSO
            r_txt.font.name = "Calibri"

        # Footer rule & provenance notice
        foot = slide.shapes.add_textbox(Inches(0.65), Inches(6.88), Inches(12.0), Inches(0.36))
        fp = foot.text_frame.paragraphs[0]
        fr = fp.add_run()
        fr.text = (
            f"Frontier Signal Atlas · First-Principles Plain-Language Series · "
            f"review_status: {deck['review_status']} · claims_allowed: false"
        )
        fr.font.size = Pt(9.5)
        fr.font.color.rgb = MUTED
        fr.font.name = "Calibri"

        # Attach speaker notes
        notes = slide.notes_slide.notes_text_frame
        notes.text = s.get("speaker_notes", "")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))


def main() -> int:
    data = json.loads((DATA_DIR / "decks.json").read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for deck in data["decks"]:
        out = OUT_DIR / f"{deck['slug']}.pptx"
        export_deck_pptx(deck, out)
        kb = out.stat().st_size // 1024
        print(f"PPTX deck (16:9): site/pptx/decks/{out.name} ({kb} KB)")
    print(f"export_pptx: generated {len(data['decks'])} editable 16:9 PowerPoint decks -> {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
