"""Every link with a #fragment in a built course guide (site/guide) must land on an element with that id.

The guide pages are written by engine/build_guide_platform.py into course repositories. The station links on the
drawing once pointed at how.html#product-A..D even when how.html held fewer tool cards (or none), so they went nowhere.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "engine"))

from build_guide_platform import build_guide_platform  # noqa: E402

HREF_RE = re.compile(r'href="([^"]*#[^"]*)"')
ID_RE = re.compile(r'\sid="([^"]+)"')


def _course(tmp: Path, name: str, products: int, domain_id: str | None = None) -> Path:
    repo = tmp / name
    (repo / "vision").mkdir(parents=True)
    if domain_id:
        (repo / "signal-desk.json").write_text(json.dumps({"domain_id": domain_id}), encoding="utf-8")
    (repo / "vision" / "NORTH-STAR-VISION.md").write_text(f"# {name}\n\nA test course.\n", encoding="utf-8")
    if products:
        spec = "# Products\n\n" + "".join(
            f"## Product {chr(65 + i)} · `Tool {i + 1}` — part {i + 1}\n\n"
            f"- **Target User:** readers\n- **First-Principles Mechanism:** step {i + 1}\n- **North-Star Metric:** checks passed\n\n"
            for i in range(products)
        )
        (repo / "vision" / "PRODUCTS-A-B-C-D-SPECS.md").write_text(spec, encoding="utf-8")
    return repo


def _broken_links(guide: Path) -> list[str]:
    pages = {p.name: p.read_text(encoding="utf-8") for p in guide.glob("*.html")}
    ids = {name: set(ID_RE.findall(text)) for name, text in pages.items()}
    broken = []
    for name, text in pages.items():
        for href in HREF_RE.findall(text):
            if href.startswith(("http://", "https://")):
                continue
            page, _, frag = href.partition("#")
            target = page or name
            if not frag or target not in pages:
                continue
            if frag not in ids[target]:
                broken.append(f"{name}: {href}")
    return broken


@pytest.mark.parametrize(
    "products,domain_id",
    [
        (0, None),  # no product spec: four placeholder stations, no tool cards
        (2, None),  # fewer products than stations
        (4, None),  # a full set
        (0, "stanford-cs146s-modern-software-dev-concepts-research"),  # a course with its own editorial text
    ],
)
def test_every_guide_fragment_link_resolves(tmp_path: Path, products: int, domain_id: str | None) -> None:
    repo = _course(tmp_path, f"course-{products}", products, domain_id)
    build_guide_platform(repo)
    guide = repo / "site" / "guide"
    assert (guide / "how.html").is_file()
    assert _broken_links(guide) == []


def test_station_links_carry_no_inline_style(tmp_path: Path) -> None:
    repo = _course(tmp_path, "course-styles", 2)
    build_guide_platform(repo)
    index = (repo / "site" / "guide" / "index.html").read_text(encoding="utf-8")
    stations = re.findall(r'<a class="ds-st"[^>]*>', index)
    assert stations, "the drawing should link its stations"
    assert not [a for a in stations if "style=" in a]
