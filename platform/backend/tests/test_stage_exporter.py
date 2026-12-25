"""Unit tests for scripts/stage_visuals.py and scripts/export_stage_distribution.py.

Verifies all 12 handcrafted SVG visual plates & icons, structured JSON schema
with top-level visualPlates + per-slide visualPlateId, zero-CDN standalone HTML
decks & whitepapers with embedded SVGs, and valid 16:9 OOXML .pptx integrity.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXPORTER_PATH = ROOT / "scripts" / "export_stage_distribution.py"
VISUALS_PATH = ROOT / "scripts" / "stage_visuals.py"

EXPECTED_PLATE_IDS = (
    "whitespace_matrix",
    "patent_heatmap",
    "unit_economics_waterfall",
    "horizon_roadmap",
    "six_limits_radar",
    "architecture_two_plane",
    "iso_energy_800vdc",
    "iso_sensing_fusion",
    "iso_bio_wetlab",
    "iso_software_factory",
    "iso_world_robotics",
    "iso_silicon_roofline",
)


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_stage_visuals_all_12_plates_and_icons() -> None:
    sv = _load_module("stage_visuals", VISUALS_PATH)
    assert tuple(sv.PLATE_IDS) == EXPECTED_PLATE_IDS

    seen_svgs: set[str] = set()
    for pid in EXPECTED_PLATE_IDS:
        svg = sv.get_plate_svg(pid)
        assert svg and svg.startswith("<svg") and svg.endswith("</svg>")
        root = ET.fromstring(svg)
        assert root.attrib.get("viewBox") == "0 0 640 420", f"{pid} bad viewBox"
        seen_svgs.add(svg)

        icon = sv.get_vertical_icon_svg(pid)
        assert icon and icon.startswith("<svg") and icon.endswith("</svg>")
        iroot = ET.fromstring(icon)
        assert iroot.attrib.get("viewBox") == "0 0 28 28", f"{pid} bad icon viewBox"

    assert len(seen_svgs) == 12, "All 12 visual plates must be distinct"

    # Explicit *Visual Plate: <id>* tag always wins over heuristics
    assert (
        sv.infer_plate_id(
            "Generic Title",
            "Unrelated text",
            "topic-01-test",
            "*Visual Plate: iso_energy_800vdc*",
        )
        == "iso_energy_800vdc"
    )
    # Heuristic matching checks
    assert sv.infer_plate_id("Patent Density & CPC Map", "H05K 7/20 thicket", "04-investor", "") == "patent_heatmap"
    assert sv.infer_plate_id("Unit Economics Waterfall", "$22.88 to $2.36 savings", "topic-12", "") == "unit_economics_waterfall"
    assert sv.infer_plate_id("3-5 Year Frontier Horizon", "2026 to 2031 roadmap", "01-big", "") == "horizon_roadmap"
    assert sv.infer_plate_id("HBM Memory Wall", "SRAM tiles vs HBM roofline", "03-silicon", "") == "iso_silicon_roofline"


def test_export_stage_distribution_schema_html_and_pptx(tmp_path: Path) -> None:
    exporter = _load_module("export_stage_distribution", EXPORTER_PATH)
    data_out = tmp_path / "stage-editions.json"
    out_public = tmp_path / "public_stage"
    out_site = tmp_path / "site_stage"

    payload = exporter.export_stage_distribution(
        docs_dir=ROOT / "docs" / "stage",
        frontend_data_out=data_out,
        out_dirs=[out_public, out_site],
        with_pdfs=False,
    )

    assert data_out.exists()
    loaded = json.loads(data_out.read_text(encoding="utf-8"))
    assert loaded["counts"]["total"] >= 43
    assert loaded["counts"]["keynotes"] >= 22
    assert loaded["counts"]["whitepapers"] >= 21
    assert loaded["counts"]["visualPlates"] == 12
    assert len(loaded["editions"]) == loaded["counts"]["total"]

    # Verify top-level visualPlates dictionary in stage-editions.json
    visual_plates = loaded.get("visualPlates", {})
    assert set(visual_plates.keys()) == set(EXPECTED_PLATE_IDS)
    for pid, svg in visual_plates.items():
        assert svg.startswith("<svg")
        ET.fromstring(svg)

    manifest_public = json.loads((out_public / "manifest.json").read_text(encoding="utf-8"))
    manifest_site = json.loads((out_site / "manifest.json").read_text(encoding="utf-8"))
    assert manifest_public == manifest_site
    assert len(manifest_public["items"]) == loaded["counts"]["total"]

    required_keys = {
        "slug",
        "kind",
        "title",
        "subtitle",
        "topicNumber",
        "visualPlateId",
        "reviewStatus",
        "claimsAllowed",
        "sections",
        "slides",
        "evidencePins",
        "sourceFile",
        "wordCount",
    }

    for ed in loaded["editions"]:
        assert required_keys.issubset(ed.keys())
        assert ed["kind"] in ("keynote", "whitepaper")
        assert ed["visualPlateId"] in visual_plates
        assert ed["claimsAllowed"] is False
        assert ed["reviewStatus"] == "draft_awaiting_meaning_review"
        assert ed["wordCount"] > 100

        if ed["kind"] == "keynote":
            assert len(ed["slides"]) >= 4
            for sl in ed["slides"]:
                assert {
                    "index",
                    "title",
                    "bullets",
                    "visualCue",
                    "visualPlateId",
                    "visualCaption",
                    "speakerNotes",
                }.issubset(sl.keys())
                assert sl["visualPlateId"] in visual_plates

            # Check standalone 16:9 HTML deck
            deck_html_path = out_public / "decks" / f"{ed['slug']}.html"
            assert deck_html_path.exists()
            deck_html = deck_html_path.read_text(encoding="utf-8")
            assert 'property="og:title"' in deck_html
            assert "@media print" in deck_html
            assert "13.333in 7.5in" in deck_html
            assert "claims_allowed: false" in deck_html
            assert "<svg" in deck_html
            assert 'class="plate-viewport"' in deck_html
            assert 'class="stage-grid"' in deck_html
            for forbidden_cdn in ("https://cdn.", "unpkg.com", "jsdelivr.net", "fonts.googleapis.com"):
                assert forbidden_cdn not in deck_html

            # Check editable OOXML .pptx integrity + 2-column visual summary card
            pptx_path = out_public / "pptx" / f"{ed['slug']}.pptx"
            assert pptx_path.exists()
            assert zipfile.is_zipfile(pptx_path)
            with zipfile.ZipFile(pptx_path, "r") as zf:
                names = set(zf.namelist())
                assert "[Content_Types].xml" in names
                assert "ppt/presentation.xml" in names
                assert "ppt/slides/slide1.xml" in names
                assert "ppt/slides/slide2.xml" in names
                assert "ppt/notesSlides/notesSlide1.xml" in names
                pres_xml = zf.read("ppt/presentation.xml").decode("utf-8")
                assert 'cx="12192000"' in pres_xml
                assert 'cy="6858000"' in pres_xml
                slide2_xml = zf.read("ppt/slides/slide2.xml").decode("utf-8")
                assert "VisualCardBg" in slide2_xml
                assert "VISUAL PLATE" in slide2_xml
                for name in names:
                    if name.endswith(".xml") or name.endswith(".rels"):
                        ET.fromstring(zf.read(name))
        else:
            assert len(ed["sections"]) >= 3
            for sec in ed["sections"]:
                assert {"id", "heading", "body", "subsections", "hasHorizon", "hasCommercial"}.issubset(sec.keys())

            # Check standalone HTML whitepaper with embedded SVG plates
            wp_html_path = out_public / "whitepapers" / f"{ed['slug']}.html"
            assert wp_html_path.exists()
            wp_html = wp_html_path.read_text(encoding="utf-8")
            assert 'property="og:title"' in wp_html
            assert "@media print" in wp_html
            assert "claims_allowed: false" in wp_html
            assert "<svg" in wp_html
            assert 'class="wp-plate-figure"' in wp_html
            for forbidden_cdn in ("https://cdn.", "unpkg.com", "jsdelivr.net", "fonts.googleapis.com"):
                assert forbidden_cdn not in wp_html

    # Verify determinism: second run yields identical sourceDigest and pptx bytes
    sample_pptx = out_public / "pptx" / "01-big-picture-frontier-ai-keynote.pptx"
    first_bytes = sample_pptx.read_bytes()
    payload2 = exporter.export_stage_distribution(
        docs_dir=ROOT / "docs" / "stage",
        frontend_data_out=data_out,
        out_dirs=[out_public, out_site],
        with_pdfs=False,
    )
    assert payload2["sourceDigest"] == payload["sourceDigest"]
    assert sample_pptx.read_bytes() == first_bytes
