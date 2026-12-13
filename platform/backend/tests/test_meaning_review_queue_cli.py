import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT_PATH = REPO_ROOT / "scripts" / "meaning_review_queue.py"
SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def _run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


def test_meaning_review_queue_cli_json_against_real_trends():
    proc = _run_cli("--limit", "5", "--format", "json")
    assert proc.returncode == 0, proc.stderr

    payload = json.loads(proc.stdout)
    assert payload["gate"] == "independent_human_meaning_review"
    assert payload["status"] == "HOLD"
    assert payload["auto_approval_permitted"] is False
    assert payload["reviewed_count"] == 0
    assert payload["claims_allowed_true"] == 0
    assert payload["queued_count"] >= 90
    assert payload["claims_allowed_false"] == payload["queued_count"]
    assert payload["total_count"] == payload["queued_count"] + payload["reviewed_count"]
    assert payload["integrity_ok"] is True
    assert payload["integrity_errors"] == []
    assert payload["blind_review_route"] == "/blind"
    assert payload["limit"] == 5
    assert payload["returned_count"] == 5

    queue = payload["queue"]
    assert isinstance(queue, list) and len(queue) == 5
    for idx, item in enumerate(queue, start=1):
        assert item["priority_rank"] == idx
        assert item["claims_allowed"] is False
        assert item["review_status"] == "draft_awaiting_meaning_review"
        assert SHA256_RE.fullmatch(item["source_sha256"])
        assert item["blind_review_url"] == f"/blind?trend={item['slug']}"
        assert "scripts/review_ledger.py record" in item["record_command"]

    instructions_text = " ".join(payload["human_review_instructions"])
    assert "/blind" in instructions_text
    assert "scripts/review_ledger.py record" in instructions_text


def test_meaning_review_queue_cli_markdown_against_real_trends():
    proc = _run_cli("--limit", "3", "--format", "markdown")
    assert proc.returncode == 0, proc.stderr
    assert "independent_human_meaning_review" in proc.stdout
    assert "`HOLD`" in proc.stdout
    assert "auto_approval_permitted" in proc.stdout
    assert "/blind?trend=" in proc.stdout
    assert "scripts/review_ledger.py record" in proc.stdout


def test_meaning_review_queue_detects_provenance_and_status_errors_and_is_readonly(tmp_path):
    trends_dir = tmp_path / "trends"
    trends_dir.mkdir()

    bad_packet = {
        "id": "trend:broken-sample",
        "slug": "broken-sample",
        "theme_id": "test_theme",
        "title": "Broken Sample",
        "maturity": "deploying",
        "source_repo": "test-repo",
        "source_path": "analysis/sample.json",
        "source_sha256": "not-a-64-char-hex-hash",
        "inspection_scope": "complete_source_read",
        "review_status": "unexpected_status",
        "claims_allowed": False,
        "why_ladder": {"fundamental_limit": "information"},
    }
    packet_file = trends_dir / "broken-sample.json"
    original_text = json.dumps(bad_packet, indent=2)
    packet_file.write_text(original_text, encoding="utf-8")

    proc = _run_cli("--trends-dir", str(trends_dir), "--format", "json")
    assert proc.returncode == 1

    payload = json.loads(proc.stdout)
    assert payload["gate"] == "independent_human_meaning_review"
    assert payload["status"] == "HOLD"
    assert payload["auto_approval_permitted"] is False
    assert payload["reviewed_count"] == 0
    assert payload["queued_count"] == 1
    assert payload["integrity_ok"] is False
    assert len(payload["integrity_errors"]) == 2

    # Strictly read-only: CLI must never mutate trend packets or flip claims_allowed.
    assert packet_file.read_text(encoding="utf-8") == original_text
