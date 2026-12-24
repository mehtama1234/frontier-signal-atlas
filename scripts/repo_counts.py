#!/usr/bin/env python3
"""Count what the repo actually holds, straight from its files, and write data/repo-counts.json.

Every value here is Measured: a count of files or records in this repo on the date in `counted_on`.
Decks, docs and the README read these values instead of typing numbers by hand.

    python3 scripts/repo_counts.py            # recount and write data/repo-counts.json
    python3 scripts/repo_counts.py --check    # fail if the stored counts differ from a fresh count
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "repo-counts.json"
# The frontend's build copies only platform/frontend, so it cannot import data/repo-counts.json.
# This small TypeScript copy of the counts it shows is written from the same values.
TS_OUT = ROOT / "platform" / "frontend" / "src" / "lib" / "repoCounts.ts"
TS_KEYS = {
    "topics": "topics",
    "trends": "trends",
    "courseRepos": "course_constellation_repos",
    "mmlBriefs": "course_constellation_packets",
    "labs": "course_constellation_labs",
    "landscapeSubtopics": "landscape_subtopics",
}
TEST_CASE_RE = re.compile(r"^\s*(?:it|test)(?:\.each\([^)]*\))?\(", re.M)
BACKEND_TEST_RE = re.compile(r"^\s*(?:async\s+)?def test_", re.M)
ROUTER_RE = re.compile(r"APIRouter\(")


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _trends() -> dict:
    taxonomy = _json("data/taxonomy.json")
    gated = [s["slug"] for t in taxonomy["themes"] for s in t["subthemes"]]
    files = sorted(p.stem for p in (ROOT / "analysis" / "trends").glob("*.json"))
    outside = [s for s in files if s not in set(gated)]
    sys.path.insert(0, str(ROOT / "scripts"))
    from trend_gate import validate_packet  # noqa: E402

    outside_status = {
        s: ("passes trend gate" if not validate_packet(ROOT / "analysis" / "trends" / f"{s}.json") else "fails trend gate")
        for s in outside
    }
    return {
        "topics": len(taxonomy["themes"]),
        "trends": len(gated),
        "trend_files": len(files),
        "trend_files_outside_taxonomy": outside_status,
        "rule": "A trend counts when data/taxonomy.json lists it and scripts/trend_gate.py validate-all checks it. "
        "Files in analysis/trends that the taxonomy does not list are draft notes, not counted trends.",
    }


def _courses() -> dict:
    graph = _json("data/course-graph.json")
    out = {
        "course_graph_courses": graph["repo_count"],
        "course_graph_packets": graph["total_packets"],
        "course_graph_source": "data/course-graph.json (local harvest of sibling course repos)",
    }
    const = ROOT / "platform" / "frontend" / "src" / "data" / "course-constellation.json"
    if const.exists():
        s = json.loads(const.read_text(encoding="utf-8"))["summary"]
        out.update(
            {
                "course_constellation_repos": s["total_repos"],
                "course_constellation_packets": s["total_packets"],
                "course_constellation_labs": s["total_labs"],
                "course_constellation_source": "platform/frontend/src/data/course-constellation.json (wider course catalog)",
            }
        )
    land = ROOT / "platform" / "frontend" / "src" / "data" / "frontier-landscape.json"
    if land.exists():
        s = json.loads(land.read_text(encoding="utf-8"))["summary"]
        out["landscape_subtopics"] = s["total_subtopics"]
        out["landscape_source"] = "platform/frontend/src/data/frontier-landscape.json (the counted trends plus the draft notes outside the taxonomy)"
    return out


def _code() -> dict:
    app = ROOT / "platform" / "frontend" / "src"
    backend = ROOT / "platform" / "backend"
    fe_tests = [p for p in app.rglob("*.test.ts*") if "node_modules" not in p.parts]
    routers = [
        p
        for p in backend.rglob("*.py")
        if "tests" not in p.parts and ROUTER_RE.search(p.read_text(encoding="utf-8", errors="ignore"))
    ]
    be_tests = list((backend / "tests").rglob("test_*.py")) if (backend / "tests").exists() else []
    return {
        "nextjs_routes": sum(1 for _ in (app / "app").rglob("page.tsx")),
        "fastapi_router_files": len(routers),
        "frontend_test_files": len(fe_tests),
        "frontend_test_cases": sum(len(TEST_CASE_RE.findall(p.read_text(encoding="utf-8"))) for p in fe_tests),
        "backend_test_functions": sum(len(BACKEND_TEST_RE.findall(p.read_text(encoding="utf-8"))) for p in be_tests),
        "test_count_note": "Counted in the test files (it(...) / test(...) calls, def test_ functions). The tests were not run to get these numbers.",
    }


def _site() -> dict:
    site = ROOT / "site"
    return {
        "site_pages": sum(1 for _ in site.rglob("*.html")),
        "deck_pdfs": len(list((site / "pdf" / "decks").glob("*.pdf"))),
        "whitepaper_pdfs": len(list((site / "pdf" / "whitepapers").glob("*.pdf"))),
        "deck_pptx": len(list((site / "pptx" / "decks").glob("*.pptx"))),
        "laptop_labs": len(_json("data/exports/lab-verification-results.json").get("labs", [])),
        "whitepapers": len(_json("data/whitepapers.json")["whitepapers"]),
        "bet_memos": len(list((ROOT / "analysis" / "bets").glob("*.json"))),
    }


def count(counted_on: str) -> dict:
    return {
        "label": "Measured",
        "counted_on": counted_on,
        "how": "python3 scripts/repo_counts.py",
        **_trends(),
        **_courses(),
        **_code(),
        **_site(),
    }


def strip_date(d: dict) -> dict:
    return {k: v for k, v in d.items() if k != "counted_on"}


def load() -> dict:
    return json.loads(OUT.read_text(encoding="utf-8"))


def render_ts(data: dict) -> str:
    rows = "\n".join(f"  {k}: {int(data[v])}," for k, v in TS_KEYS.items())
    return (
        "// Written by scripts/repo_counts.py from data/repo-counts.json. Do not edit by hand.\n"
        f"// Measured: counted from the repo's files on {data['counted_on']}.\n"
        "export const REPO_COUNTS = {\n"
        f"{rows}\n"
        "} as const;\n"
        f'export const REPO_COUNTS_DATE = "{data["counted_on"]}";\n'
    )


def write_ts(data: dict) -> bool:
    text = render_ts(data)
    if TS_OUT.exists() and TS_OUT.read_text(encoding="utf-8") == text:
        return False
    TS_OUT.write_text(text, encoding="utf-8")
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    args = ap.parse_args()
    if args.check:
        stored = load()
        fresh = count(stored["counted_on"])
        diff = {k: (stored.get(k), v) for k, v in fresh.items() if stored.get(k) != v}
        if diff:
            print("repo_counts: stored counts differ from a fresh count:", file=sys.stderr)
            for k, (a, b) in diff.items():
                print(f"  {k}: stored {a!r}, now {b!r}", file=sys.stderr)
            return 1
        if not TS_OUT.exists() or TS_OUT.read_text(encoding="utf-8") != render_ts(stored):
            print(f"repo_counts: {TS_OUT.relative_to(ROOT)} differs from data/repo-counts.json; run scripts/repo_counts.py", file=sys.stderr)
            return 1
        print(f"repo_counts: stored counts match (counted on {stored['counted_on']})")
        return 0
    if OUT.exists():
        old = load()
        if strip_date(old) == strip_date(count(old["counted_on"])):
            if write_ts(old):
                print(f"repo_counts: wrote {TS_OUT.relative_to(ROOT)}")
            print(f"repo_counts: unchanged since {old['counted_on']}")
            return 0
    data = count(args.date)
    OUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    write_ts(data)
    print(f"repo_counts: wrote {OUT.relative_to(ROOT)} ({data['trends']} trends, {data['site_pages']} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
