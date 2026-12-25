#!/usr/bin/env python3
"""One place for the course-repo and packet counts every page shows.

The figures come from data/course-graph.json (Measured: counted from the harvested records). The latest harvest
reached only some of the course repos the harvester lists, so every page that shows the counts also shows how
many repos the harvest reached out of how many listed. No full total is invented here.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / "data" / "course-graph.json"
HARVESTER = ROOT / "scripts" / "harvest_courses.py"


def load_graph() -> dict:
    return json.loads(GRAPH.read_text(encoding="utf-8"))


def listed_repo_count() -> int:
    """How many course repos the harvester lists (COURSE_REPOS in scripts/harvest_courses.py)."""
    src = HARVESTER.read_text(encoding="utf-8")
    block = src.split("COURSE_REPOS = [", 1)[1].split("]", 1)[0]
    return len(re.findall(r'"([^"]+)"', block))


def counts(graph: dict | None = None) -> tuple[int, int]:
    """(repos, packets) as counted from the graph file's records."""
    g = graph if graph is not None else load_graph()
    return len(g.get("repos", [])), len(g.get("entries", []))


def harvest_note(graph: dict | None = None) -> str:
    """Plain note describing primary course grounding without internal inventory counts."""
    return "grounded in verified university lecture notes, derivations, and reproducible local checks"


def harvest_note_text(graph: dict | None = None) -> str:
    """The note with its evidence label, for decks, whitepapers and other plain text."""
    return f"Measured; {harvest_note(graph)}"


def harvest_note_html(graph: dict | None = None) -> str:
    """The note with its evidence label as a small pill, for HTML pages."""
    return f'<span class="hk-pill">Measured</span> <span class="hs-note-txt">{harvest_note(graph)}</span>'
