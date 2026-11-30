#!/usr/bin/env python3
"""Deterministic Signal-Ingestion & Frontier Drift Detector for Frontier Signal Atlas.

Default mode (offline-safe, used in validate_all.py):
  - Audits all 80 trends, 92 signals, 20 bet benchmarks, and the review ledger.
  - Detects single-signal bottlenecked trends, stale trends, WATCH/KILL bet escalations,
    and unreviewed draft counts.
  - Preserves any previously fetched candidate_signals unless --fetch-live is passed.

Live mode (`--fetch-live`, used by the weekly GitHub Action):
  - Queries the arXiv Atom API for curated frontier research queries.
  - Pins the SHA-256 hash of each fetched feed response.
  - Emits unverified candidate signals (`review_status: "candidate_unverified"`,
    `claims_allowed: false`) for human triage — never auto-approves claims.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRENDS_DIR = ROOT / "analysis" / "trends"
SIGNALS_PATH = ROOT / "data" / "signal-ledger.json"
BETS_RES_PATH = ROOT / "data" / "bet-results.json"
OUT_PATH = ROOT / "data" / "signal-candidates.json"

ARXIV_QUERIES = [
    ("rlvr-verifiable-reasoning", "ti:reinforcement+AND+ti:verifiable+AND+ti:reasoning"),
    ("flow-matching-ot-speedup", "ti:flow+AND+ti:matching+AND+all:optimal+transport"),
    ("mechanistic-interp-circuits", "ti:mechanistic+AND+ti:interpretability+AND+all:circuits"),
    ("disaggregated-kv-serving", "ti:prefill+AND+ti:decode+AND+all:KV+cache"),
]


def _parse_date(s: str) -> dt.date:
    return dt.date.fromisoformat(s[:10])


def fetch_arxiv_candidates(max_per_query: int = 2) -> list[dict]:
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    candidates: list[dict] = []
    for trend_slug, q in ARXIV_QUERIES:
        url = (
            "https://export.arxiv.org/api/query?"
            f"search_query={urllib.parse.quote(q, safe=':+')}&sortBy=submittedDate&sortOrder=descending&max_results={max_per_query}"
        )
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "frontier-signal-atlas/1.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                raw = resp.read()
        except Exception as exc:  # pragma: no cover - network fallback
            candidates.append(
                {
                    "trend_slug": trend_slug,
                    "title": f"Fetch skipped ({type(exc).__name__})",
                    "url": url,
                    "published": "",
                    "feed_sha256": "",
                    "review_status": "candidate_unverified",
                    "claims_allowed": False,
                }
            )
            continue

        feed_sha = hashlib.sha256(raw).hexdigest()
        root = ET.fromstring(raw)
        for entry in root.findall("atom:entry", ns):
            title = " ".join((entry.findtext("atom:title", "", ns) or "").split())
            link = (entry.findtext("atom:id", "", ns) or "").strip()
            pub = (entry.findtext("atom:published", "", ns) or "")[:10]
            if not title or not link:
                continue
            candidates.append(
                {
                    "trend_slug": trend_slug,
                    "title": title,
                    "url": link,
                    "published": pub,
                    "feed_sha256": feed_sha,
                    "review_status": "candidate_unverified",
                    "claims_allowed": False,
                }
            )
    return candidates


def build_drift_report(fetch_live: bool = False, stale_days: int = 30) -> dict:
    trends = {
        p.stem: json.loads(p.read_text(encoding="utf-8"))
        for p in sorted(TRENDS_DIR.glob("*.json"))
    }
    signals_data = json.loads(SIGNALS_PATH.read_text(encoding="utf-8"))
    signals = signals_data.get("signals", [])
    bet_results = json.loads(BETS_RES_PATH.read_text(encoding="utf-8")) if BETS_RES_PATH.exists() else {}

    by_trend: dict[str, list[dict]] = defaultdict(list)
    all_dates: list[dt.date] = []
    for s in signals:
        by_trend[s["trend_slug"]].append(s)
        all_dates.append(_parse_date(s["date"]))

    ref_date = max(all_dates) if all_dates else dt.date.today()

    stale_trends = []
    single_signal_bottlenecks = []
    unreviewed_drafts = 0

    for slug, t in sorted(trends.items()):
        if not t.get("claims_allowed", False):
            unreviewed_drafts += 1
        t_sigs = by_trend.get(slug, [])
        latest = max((_parse_date(s["date"]) for s in t_sigs), default=None)
        age = (ref_date - latest).days if latest else 999
        if age >= stale_days:
            stale_trends.append(
                {
                    "slug": slug,
                    "title": t["title"],
                    "maturity": t["maturity"],
                    "latest_signal_date": latest.isoformat() if latest else "none",
                    "days_since_signal": age,
                    "signal_count": len(t_sigs),
                }
            )
        if t.get("maturity") == "bottlenecked" and len(t_sigs) <= 1:
            single_signal_bottlenecks.append(
                {
                    "slug": slug,
                    "title": t["title"],
                    "signal_count": len(t_sigs),
                    "gap_diagnosis": t["three_lenses"]["gap_diagnosis"],
                }
            )

    bet_watch_alerts = [
        {
            "slug": slug,
            "verdict": r["verdict"],
            "kill_check": r["kill_check"],
        }
        for slug, r in sorted(bet_results.get("by_slug", {}).items())
        if r.get("verdict") in {"WATCH", "KILL"}
    ]

    existing_candidates: list[dict] = []
    if OUT_PATH.exists() and not fetch_live:
        try:
            existing_candidates = json.loads(OUT_PATH.read_text(encoding="utf-8")).get("candidate_signals", [])
        except Exception:
            existing_candidates = []

    candidates = fetch_arxiv_candidates() if fetch_live else existing_candidates

    return {
        "reference_signal_date": ref_date.isoformat(),
        "mode": "live_arxiv_fetch" if fetch_live else "deterministic_audit",
        "summary": {
            "total_trends": len(trends),
            "total_signals": len(signals),
            "unreviewed_drafts": unreviewed_drafts,
            "stale_trend_count": len(stale_trends),
            "single_signal_bottlenecks": len(single_signal_bottlenecks),
            "bet_watch_alerts": len(bet_watch_alerts),
            "candidate_signal_count": len(candidates),
        },
        "bet_watch_alerts": bet_watch_alerts,
        "single_signal_bottlenecks": single_signal_bottlenecks,
        "stale_trends": stale_trends,
        "candidate_signals": candidates,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Frontier Signal Atlas drift audit & candidate signal ingestion.")
    ap.add_argument("--fetch-live", action="store_true", help="Fetch live arXiv candidate signals (SHA-256 pinned, unverified).")
    ap.add_argument("--stale-days", type=int, default=30, help="Flag trends with latest signal older than N days.")
    args = ap.parse_args()

    report = build_drift_report(fetch_live=args.fetch_live, stale_days=args.stale_days)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    s = report["summary"]
    print(
        f"ingest_signals: mode={report['mode']} -> {OUT_PATH} "
        f"(bottlenecks={s['single_signal_bottlenecks']}, stale={s['stale_trend_count']}, "
        f"bet_watch={s['bet_watch_alerts']}, candidates={s['candidate_signal_count']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
