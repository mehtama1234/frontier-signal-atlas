"""Unit tests for scripts/stage_visuals.py and scripts/export_stage_distribution.py.

Verifies all 18 handcrafted Coffee/Cream/Espresso + Occasional Rust SVG visual
plates & distinct editorial icons, zero off-palette colors, structured JSON schema
with top-level visualPlates + per-slide visualPlateId + whitepaper sectionPlates,
zero-CDN standalone HTML decks & whitepapers with multiple embedded SVGs, and
valid 16:9 OOXML .pptx integrity.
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
    "graph_test_time_voting",
    "graph_overtraining_budget",
    "graph_delay_rerun_trap",
    "diagram_verifier_proxy_gap",
    "diagram_data_collapse_loop",
    "diagram_build_vs_buy_moat",
)

FORBIDDEN_HEX_CODES = (
    "#0B1020",
    "#111827",
    "#1E293B",
    "#0EA5E9",
    "#38BDF8",
    "#10B981",
    "#34D399",
    "#F59E0B",
    "#FCD34D",
    "#F43F5E",
    "#FB7185",
    "#0F172A",
    # Pre-house-kit legacy palette codes (must be replaced by exact house-kit/tokens.css values)
    "#3A2E26",
    "#241C17",
    "#EFE6D7",
    "#E6DAC6",
    "#C7B69E",
    "#7A6352",
    "#5E5045",
    "#D9BA94",
    "#F6E6DE",
)

ISO_PLATE_IDS = (
    "iso_energy_800vdc",
    "iso_sensing_fusion",
    "iso_bio_wetlab",
    "iso_software_factory",
    "iso_world_robotics",
    "iso_silicon_roofline",
)


def _assert_no_forbidden_colors(text: str, context: str) -> None:
    upper = text.upper()
    for code in FORBIDDEN_HEX_CODES:
        assert code not in upper, f"Forbidden off-palette color {code} found in {context}"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_stage_visuals_all_18_plates_and_icons() -> None:
    sv = _load_module("stage_visuals", VISUALS_PATH)
    assert tuple(sv.PLATE_IDS) == EXPECTED_PLATE_IDS
    assert len(sv.PLATE_IDS) == 18

    seen_svgs: set[str] = set()
    seen_icons: set[str] = set()
    for pid in EXPECTED_PLATE_IDS:
        svg = sv.get_plate_svg(pid)
        assert svg and svg.startswith("<svg") and svg.endswith("</svg>")
        root = ET.fromstring(svg)
        assert root.attrib.get("viewBox") == "0 0 640 420", f"{pid} bad viewBox"
        _assert_no_forbidden_colors(svg, f"plate:{pid}")
        assert "Source Serif 4" in svg, f"{pid} missing Source Serif 4 display font"
        assert "Inter" in svg, f"{pid} missing Inter label font"
        assert "JetBrains Mono" in svg, f"{pid} missing JetBrains Mono code font"
        if pid in ISO_PLATE_IDS:
            low = svg.lower()
            assert "#fbf8f2" in low, f"{pid} missing house-kit --face-top"
            assert "#ebe3d6" in low, f"{pid} missing house-kit --face-left"
            assert "#ddd3c4" in low, f"{pid} missing house-kit --face-right"
            assert "#211a16" in low, f"{pid} missing house-kit --ink outline"
            assert "#9b4019" in low, f"{pid} missing house-kit --rust focus"
            assert "#f6e9dc" in low, f"{pid} missing house-kit --rust-wash"
        seen_svgs.add(svg)

        icon = sv.get_vertical_icon_svg(pid)
        assert icon and icon.startswith("<svg") and icon.endswith("</svg>")
        iroot = ET.fromstring(icon)
        assert iroot.attrib.get("viewBox") == "0 0 28 28", f"{pid} bad icon viewBox"
        _assert_no_forbidden_colors(icon, f"icon:{pid}")
        seen_icons.add(icon)

    assert len(seen_svgs) == 18, "All 18 visual plates must be distinct"
    assert len(seen_icons) == 18, "All 18 editorial icons must be distinct"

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
    # Heuristic matching checks (existing + 6 new plain-math graphs/diagrams)
    assert sv.infer_plate_id("Patent Density & CPC Map", "H05K 7/20 thicket", "04-investor", "") == "patent_heatmap"
    assert sv.infer_plate_id("Unit Economics Waterfall", "$22.88 to $2.36 savings", "topic-12", "") == "unit_economics_waterfall"
    assert sv.infer_plate_id("3-5 Year Frontier Horizon", "2026 to 2031 roadmap", "01-big", "") == "horizon_roadmap"
    assert sv.infer_plate_id("HBM Memory Wall", "SRAM tiles vs HBM roofline", "03-silicon", "") == "iso_silicon_roofline"
    assert sv.infer_plate_id("Test-Time Voting Curve", "1 try 43% to 8 tries 57%", "topic-01", "") == "graph_test_time_voting"
    assert sv.infer_plate_id("Overtraining Cost Crossover", "70B short vs 7B trained 10x longer", "topic-02", "") == "graph_overtraining_budget"
    assert sv.infer_plate_id("14-Hour Slow Feedback Trap", "7 two-hour slots early switch", "topic-06", "") == "graph_delay_rerun_trap"
    assert sv.infer_plate_id("Verifier Proxy Gap", "5-paragraph wrong answer vs 1-paragraph right", "topic-05", "") == "diagram_verifier_proxy_gap"
    assert sv.infer_plate_id("Data Collapse Self-Copy Loop", "10-round rare cases vanishing", "topic-15", "") == "diagram_data_collapse_loop"
    assert sv.infer_plate_id("Build vs. Buy Value Stack", "Thin chat wrapper vs commodity", "04-investor", "") == "diagram_build_vs_buy_moat"

    # Whitepaper complementary plates helper returns 3-4 distinct valid plate IDs
    wp_plates = sv.get_whitepaper_plates(
        "whitepaper-01-test-time-search",
        "Test-time voting lifts 43% to 57%. Cost savings and commercial moat.",
    )
    assert 3 <= len(wp_plates) <= 4
    assert len(set(wp_plates)) == len(wp_plates)
    assert all(p in EXPECTED_PLATE_IDS for p in wp_plates)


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
    assert loaded["counts"]["visualPlates"] == 18
    assert len(loaded["editions"]) == loaded["counts"]["total"]

    # Verify self-hosted Source Serif 4 fonts were copied to both output directories
    for out_dir in (out_public, out_site):
        for fname in (
            "source-serif-4-latin-wght-normal.woff2",
            "source-serif-4-latin-wght-italic.woff2",
        ):
            font_path = out_dir / "fonts" / fname
            assert font_path.exists(), f"Missing self-hosted font {font_path}"
            assert font_path.stat().st_size > 10_000, f"Font file too small: {font_path}"

    # Verify top-level visualPlates dictionary in stage-editions.json
    visual_plates = loaded.get("visualPlates", {})
    assert set(visual_plates.keys()) == set(EXPECTED_PLATE_IDS)
    for pid, svg in visual_plates.items():
        assert svg.startswith("<svg")
        ET.fromstring(svg)
        _assert_no_forbidden_colors(svg, f"stage-editions.visualPlates[{pid}]")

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
        "sectionPlates",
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

            # Check standalone 16:9 HTML deck + self-hosted Source Serif 4 + house-kit tokens
            deck_html_path = out_public / "decks" / f"{ed['slug']}.html"
            assert deck_html_path.exists()
            deck_html = deck_html_path.read_text(encoding="utf-8")
            assert 'property="og:title"' in deck_html
            assert "@font-face" in deck_html
            assert "../fonts/source-serif-4-latin-wght-normal.woff2" in deck_html
            assert "../fonts/source-serif-4-latin-wght-italic.woff2" in deck_html
            assert "--paper: #f4ede1;" in deck_html
            assert "--card: #fbf8f2;" in deck_html
            assert "--espresso: #2a1f19;" in deck_html
            assert "--ink: #211a16;" in deck_html
            assert "--rust: #9b4019;" in deck_html
            assert "@media print" in deck_html
            assert "13.333in 7.5in" in deck_html
            assert "claims_allowed: false" in deck_html
            assert "<svg" in deck_html
            assert 'class="plate-viewport"' in deck_html
            assert 'class="stage-grid"' in deck_html
            _assert_no_forbidden_colors(deck_html, f"deck:{ed['slug']}")
            for forbidden_cdn in ("https://cdn.", "unpkg.com", "jsdelivr.net", "fonts.googleapis.com"):
                assert forbidden_cdn not in deck_html

            # Check editable OOXML .pptx integrity + exact house-kit theme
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
                slide1_xml = zf.read("ppt/slides/slide1.xml").decode("utf-8")
                assert 'val="2A1F19"' in slide1_xml
                assert 'val="9B4019"' in slide1_xml
                slide2_xml = zf.read("ppt/slides/slide2.xml").decode("utf-8")
                assert "VisualCardBg" in slide2_xml
                assert "VISUAL PLATE" in slide2_xml
                assert 'val="FBF8F2"' in slide2_xml
                assert 'val="ECE3D3"' in slide2_xml
                assert 'val="211A16"' in slide2_xml
                assert 'val="9B4019"' in slide2_xml
                assert 'val="F6E9DC"' in slide2_xml
                theme_xml = zf.read("ppt/theme/theme1.xml").decode("utf-8")
                assert 'val="2A1F19"' in theme_xml
                assert 'val="211A16"' in theme_xml
                for name in names:
                    if name.endswith(".xml") or name.endswith(".rels"):
                        ET.fromstring(zf.read(name))
        else:
            assert len(ed["sections"]) >= 3
            assert 3 <= len(ed["sectionPlates"]) <= 4
            assert all(pid in visual_plates for pid in ed["sectionPlates"])
            for sec in ed["sections"]:
                assert {"id", "heading", "body", "subsections", "hasHorizon", "hasCommercial"}.issubset(sec.keys())

            # Check standalone HTML whitepaper + self-hosted Source Serif 4 + house-kit tokens
            wp_html_path = out_public / "whitepapers" / f"{ed['slug']}.html"
            assert wp_html_path.exists()
            wp_html = wp_html_path.read_text(encoding="utf-8")
            assert 'property="og:title"' in wp_html
            assert "@font-face" in wp_html
            assert "../fonts/source-serif-4-latin-wght-normal.woff2" in wp_html
            assert "../fonts/source-serif-4-latin-wght-italic.woff2" in wp_html
            assert "--paper: #f4ede1;" in wp_html
            assert "--card: #fbf8f2;" in wp_html
            assert "--espresso: #2a1f19;" in wp_html
            assert "--ink: #211a16;" in wp_html
            assert "--rust: #9b4019;" in wp_html
            assert "@media print" in wp_html
            assert "claims_allowed: false" in wp_html
            assert "<svg" in wp_html
            assert wp_html.count('class="wp-plate-figure"') >= 3
            _assert_no_forbidden_colors(wp_html, f"whitepaper:{ed['slug']}")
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
