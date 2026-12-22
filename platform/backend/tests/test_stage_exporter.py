"""Unit tests for scripts/export_stage_distribution.py.

Verifies structured JSON schema, zero-CDN standalone HTML decks & whitepapers,
and valid 16:9 OOXML .pptx archive/XML integrity.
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


def _load_exporter():
    spec = importlib.util.spec_from_file_location("export_stage_distribution", EXPORTER_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["export_stage_distribution"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_export_stage_distribution_schema_html_and_pptx(tmp_path: Path) -> None:
    exporter = _load_exporter()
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
    assert len(loaded["editions"]) == loaded["counts"]["total"]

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
        assert ed["claimsAllowed"] is False
        assert ed["reviewStatus"] == "draft_awaiting_meaning_review"
        assert ed["wordCount"] > 100

        if ed["kind"] == "keynote":
            assert len(ed["slides"]) >= 4
            for sl in ed["slides"]:
                assert {"index", "title", "bullets", "visualCue", "speakerNotes"}.issubset(sl.keys())

            # Check standalone 16:9 HTML deck
            deck_html_path = out_public / "decks" / f"{ed['slug']}.html"
            assert deck_html_path.exists()
            deck_html = deck_html_path.read_text(encoding="utf-8")
            assert 'property="og:title"' in deck_html
            assert "@media print" in deck_html
            assert "13.333in 7.5in" in deck_html
            assert "claims_allowed: false" in deck_html
            for forbidden_cdn in ("https://cdn.", "unpkg.com", "jsdelivr.net", "fonts.googleapis.com"):
                assert forbidden_cdn not in deck_html

            # Check editable OOXML .pptx integrity
            pptx_path = out_public / "pptx" / f"{ed['slug']}.pptx"
            assert pptx_path.exists()
            assert zipfile.is_zipfile(pptx_path)
            with zipfile.ZipFile(pptx_path, "r") as zf:
                names = set(zf.namelist())
                assert "[Content_Types].xml" in names
                assert "ppt/presentation.xml" in names
                assert "ppt/slides/slide1.xml" in names
                assert "ppt/notesSlides/notesSlide1.xml" in names
                pres_xml = zf.read("ppt/presentation.xml").decode("utf-8")
                assert 'cx="12192000"' in pres_xml
                assert 'cy="6858000"' in pres_xml
                for name in names:
                    if name.endswith(".xml") or name.endswith(".rels"):
                        ET.fromstring(zf.read(name))
        else:
            assert len(ed["sections"]) >= 3
            for sec in ed["sections"]:
                assert {"id", "heading", "body", "subsections", "hasHorizon", "hasCommercial"}.issubset(sec.keys())

            # Check standalone HTML whitepaper
            wp_html_path = out_public / "whitepapers" / f"{ed['slug']}.html"
            assert wp_html_path.exists()
            wp_html = wp_html_path.read_text(encoding="utf-8")
            assert 'property="og:title"' in wp_html
            assert "@media print" in wp_html
            assert "claims_allowed: false" in wp_html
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
