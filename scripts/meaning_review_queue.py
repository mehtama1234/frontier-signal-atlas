#!/usr/bin/env python3
"""Turnkey operator CLI for External Gate 3: Independent Human Meaning Review.

Strictly read-only: scans analysis/trends/*.json, validates provenance and draft
status on every queued trend, and emits a prioritized JSON or Markdown review
queue for an independent human reviewer.

CRITICAL HONESTY INVARIANT:
This tool NEVER auto-approves trends and NEVER flips `claims_allowed` to `true`.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TRENDS_DIR = ROOT / "analysis" / "trends"
DEFAULT_LEDGER_PATH = ROOT / "data" / "review-ledger.json"

GATE_NAME = "independent_human_meaning_review"
AUTO_APPROVAL_PERMITTED = False
EXPECTED_QUEUED_STATUS = "draft_awaiting_meaning_review"
SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")

MATURITY_PRIORITY = {
    "deploying": 1,
    "inflecting": 2,
    "bottlenecked": 3,
    "emerging": 4,
    "maturing": 5,
}

HUMAN_REVIEW_INSTRUCTIONS = [
    "Open the blinded review studio at /blind (or the item-specific /blind?trend=<slug> URL) to inspect the packet without automated approval bias.",
    "Verify that source_repo and source_path match the pinned 64-character source_sha256 and that Layer 1 plain language, the 5-rung Why-Ladder, and the disproof test hold.",
    "Record your independent human verdict in the review ledger using: python3 scripts/review_ledger.py record --id \"trend:<slug>\" --decision <accept|revise|reject> --grade <strong|partial|misconception> --note \"<rationale>\".",
    "Only an explicit human 'accept' review may promote claims_allowed from false to true; automated or agentic approval is strictly prohibited (auto_approval_permitted=false).",
]


def _is_valid_sha256(value: Any) -> bool:
    return isinstance(value, str) and bool(SHA256_RE.fullmatch(value))


def _blind_review_url(slug: str, base_url: str = "") -> str:
    prefix = base_url.rstrip("/")
    return f"{prefix}/blind?trend={slug}"


def _record_command(packet_id: str) -> str:
    return (
        f'python3 scripts/review_ledger.py record --id "{packet_id}" '
        '--decision <accept|revise|reject> '
        '--grade <strong|partial|misconception> '
        '--note "<human reviewer rationale>"'
    )


def _priority_key(item: dict[str, Any]) -> tuple[int, str, str]:
    maturity = str(item.get("maturity", "")).lower()
    rank = MATURITY_PRIORITY.get(maturity, 99)
    return (rank, str(item.get("theme_id", "")), str(item.get("slug", "")))


def _load_ledger_count(ledger_path: Path) -> int:
    if not ledger_path.is_file():
        return 0
    try:
        data = json.loads(ledger_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return 0
    entries = data.get("entries")
    return len(entries) if isinstance(entries, list) else 0


def build_meaning_review_queue(
    trends_dir: Path = DEFAULT_TRENDS_DIR,
    ledger_path: Path = DEFAULT_LEDGER_PATH,
    limit: int | None = None,
    base_url: str = "",
) -> dict[str, Any]:
    """Scan trend packets (read-only) and return the External Gate 3 queue report."""
    trend_files = sorted(trends_dir.glob("*.json")) if trends_dir.is_dir() else []

    queued_items: list[dict[str, Any]] = []
    integrity_errors: list[str] = []
    reviewed_count = 0
    queued_count = 0

    for path in trend_files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            integrity_errors.append(f"{path.name}: failed to parse JSON ({exc})")
            continue

        if not isinstance(data, dict):
            integrity_errors.append(f"{path.name}: top-level JSON must be an object")
            continue

        claims_allowed = data.get("claims_allowed")
        if claims_allowed is True:
            reviewed_count += 1
            continue
        if claims_allowed is not False:
            integrity_errors.append(
                f"{path.name}: claims_allowed must be boolean (got {claims_allowed!r})"
            )
            continue

        queued_count += 1
        slug = str(data.get("slug") or path.stem)
        packet_id = str(data.get("id") or f"trend:{slug}")
        review_status = data.get("review_status")
        source_sha256 = data.get("source_sha256")

        if not _is_valid_sha256(source_sha256):
            integrity_errors.append(
                f"{path.name}: invalid 64-char hex source_sha256 ({source_sha256!r})"
            )
        if review_status != EXPECTED_QUEUED_STATUS:
            integrity_errors.append(
                f"{path.name}: expected review_status={EXPECTED_QUEUED_STATUS!r}, got {review_status!r}"
            )

        why_ladder = data.get("why_ladder") if isinstance(data.get("why_ladder"), dict) else {}
        queued_items.append(
            {
                "id": packet_id,
                "slug": slug,
                "title": str(data.get("title", "")),
                "theme_id": str(data.get("theme_id", "")),
                "maturity": str(data.get("maturity", "")),
                "fundamental_limit": str(why_ladder.get("fundamental_limit", "")),
                "source_repo": str(data.get("source_repo", "")),
                "source_path": str(data.get("source_path", "")),
                "source_sha256": source_sha256,
                "inspection_scope": str(data.get("inspection_scope", "")),
                "review_status": review_status,
                "claims_allowed": False,
                "blind_review_url": _blind_review_url(slug, base_url=base_url),
                "record_command": _record_command(packet_id),
            }
        )

    queued_items.sort(key=_priority_key)
    for idx, item in enumerate(queued_items, start=1):
        item["priority_rank"] = idx

    if limit is not None:
        if limit < 0:
            raise ValueError("--limit must be non-negative")
        selected = queued_items[:limit]
    else:
        selected = queued_items

    total_count = len(trend_files)
    integrity_ok = len(integrity_errors) == 0

    if reviewed_count == 0 or not integrity_ok or total_count == 0:
        status = "HOLD"
    elif queued_count > 0:
        status = "IN_PROGRESS"
    else:
        status = "CLEAR"

    return {
        "gate": GATE_NAME,
        "status": status,
        "auto_approval_permitted": AUTO_APPROVAL_PERMITTED,
        "total_count": total_count,
        "reviewed_count": reviewed_count,
        "queued_count": queued_count,
        "claims_allowed_true": reviewed_count,
        "claims_allowed_false": queued_count,
        "ledger_entries_count": _load_ledger_count(ledger_path),
        "integrity_ok": integrity_ok,
        "integrity_errors": integrity_errors,
        "blind_review_route": f"{base_url.rstrip('/')}/blind",
        "human_review_instructions": list(HUMAN_REVIEW_INSTRUCTIONS),
        "limit": limit,
        "returned_count": len(selected),
        "queue": selected,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# External Gate 3: Independent Human Meaning Review Queue",
        "",
        f"- **gate**: `{report['gate']}`",
        f"- **status**: `{report['status']}`",
        f"- **auto_approval_permitted**: `{str(report['auto_approval_permitted']).lower()}`",
        f"- **total_count**: `{report['total_count']}`",
        f"- **reviewed_count** (`claims_allowed: true`): `{report['reviewed_count']}`",
        f"- **queued_count** (`claims_allowed: false`): `{report['queued_count']}`",
        f"- **ledger_entries_count**: `{report['ledger_entries_count']}`",
        f"- **integrity_ok**: `{str(report['integrity_ok']).lower()}`",
        f"- **blind_review_route**: `{report['blind_review_route']}`",
        "",
        "## Human Review Instructions",
        "",
    ]
    for idx, step in enumerate(report["human_review_instructions"], start=1):
        lines.append(f"{idx}. {step}")

    if report["integrity_errors"]:
        lines.extend(["", "## Integrity Errors", ""])
        for err in report["integrity_errors"]:
            lines.append(f"- {err}")

    lines.extend(
        [
            "",
            f"## Prioritized Review Queue (showing {report['returned_count']} of {report['queued_count']})",
            "",
            "| Rank | Maturity | Trend ID | Title | Blind Review URL | Source SHA-256 (prefix) |",
            "| ---: | --- | --- | --- | --- | --- |",
        ]
    )
    for item in report["queue"]:
        sha_prefix = str(item.get("source_sha256") or "")[:12]
        title = str(item.get("title", "")).replace("|", "\\|")
        lines.append(
            f"| {item['priority_rank']} | `{item['maturity']}` | `{item['id']}` | "
            f"{title} | `{item['blind_review_url']}` | `{sha_prefix}` |"
        )

    if report["queue"]:
        lines.extend(["", "### Example Human Ledger Command (Top Queued Item)", ""])
        lines.append("```bash")
        lines.append(report["queue"][0]["record_command"])
        lines.append("```")

    return "\n".join(lines) + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="External Gate 3 operator CLI: Independent Human Meaning Review queue."
    )
    parser.add_argument(
        "--format",
        choices=("json", "markdown"),
        default="json",
        help="Output format (default: json).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of prioritized queued trends to display.",
    )
    parser.add_argument(
        "--trends-dir",
        type=Path,
        default=DEFAULT_TRENDS_DIR,
        help="Directory containing trend JSON packets (default: analysis/trends).",
    )
    parser.add_argument(
        "--ledger",
        type=Path,
        default=DEFAULT_LEDGER_PATH,
        help="Path to human review ledger JSON (default: data/review-ledger.json).",
    )
    parser.add_argument(
        "--base-url",
        default="",
        help="Optional Studio base URL prefix for /blind links (e.g. http://localhost:3000).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.limit is not None and args.limit < 0:
        print("ERROR: --limit must be non-negative", file=sys.stderr)
        return 2

    report = build_meaning_review_queue(
        trends_dir=args.trends_dir,
        ledger_path=args.ledger,
        limit=args.limit,
        base_url=args.base_url,
    )

    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(render_markdown(report), end="")

    return 0 if report["integrity_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
