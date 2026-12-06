import hashlib
import importlib.util
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
PUBLISHER = ROOT / "scripts/publish_review_ledger_proposal.py"


def _proposal():
    base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()
    payload = {
        "version": "1.0",
        "policy": {
            "revisit_days": {"strong": 45, "partial": 14, "misconception": 3},
            "promotion_rule": "Only an explicit human 'accept' entry sets claims_allowed=true on a packet.",
        },
        "entries": [{
            "packet_id": "trend:publisher-fixture",
            "decision": "accept",
            "self_grade": "strong",
            "reviewer_note": "Synthetic publisher test proposal.",
            "timestamp_utc": "2026-12-03T00:00:00Z",
            "next_revisit_utc": "2027-01-17T00:00:00Z",
        }],
    }

    def digest(value):
        canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hashlib.sha256(canonical.encode()).hexdigest()

    review_ids = ["rev-publisher-fixture"]
    snapshot_hash = digest({"base_revision": base, "review_ids": review_ids, "payload": payload})
    proposal = {
        "id": "pub-publisher-fixture",
        "request_key": "fixture-key",
        "snapshot_sha256": snapshot_hash,
        "payload_sha256": digest(payload),
        "base_revision": base,
        "source_review_ids": review_ids,
        "status": "queued_for_local_pr",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
    }
    record = {
        "id": proposal["id"],
        "request_key": proposal["request_key"],
        "snapshot_sha256": proposal["snapshot_sha256"],
        "payload_sha256": proposal["payload_sha256"],
        "base_revision": proposal["base_revision"],
        "review_ids": proposal["source_review_ids"],
        "payload": proposal["payload"],
        "status": proposal["status"],
        "created_at": proposal["created_at"],
    }
    proposal["record_sha256"] = digest(record)
    return proposal


def test_proposal_publisher_dry_run_uses_isolated_worktree_and_no_remote_write(tmp_path):
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(_proposal()), encoding="utf-8")
    ledger_path = ROOT / "data/review-ledger.json"
    ledger_before = ledger_path.read_bytes()
    worktrees_before = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=ROOT, check=True, capture_output=True, text=True).stdout

    result = subprocess.run(
        [sys.executable, str(PUBLISHER), str(proposal_path), "--repo-root", str(ROOT)],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    summary_start = result.stdout.rfind("{\n  \"proposal_id\"")
    summary = json.loads(result.stdout[summary_start:])
    assert summary["published"] is False
    assert summary["pull_request_url"] is None
    assert "data/review-ledger.json" in summary["changed_paths"]
    assert all(path == "data/review-ledger.json" or path.startswith("site/") for path in summary["changed_paths"])
    delivery = summary["delivery_event"]
    assert delivery["status"] == "validated" and delivery["ci_status"] == "not_observed"
    assert delivery["snapshot_sha256"] == _proposal()["snapshot_sha256"]
    assert set(delivery["artifact_sha256"]) == set(summary["changed_paths"])
    assert all(len(digest) == 64 for digest in delivery["artifact_sha256"].values())
    assert ledger_path.read_bytes() == ledger_before
    worktrees_after = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    assert worktrees_after == worktrees_before


def test_proposal_publisher_rejects_tampered_snapshot_before_worktree(tmp_path):
    proposal = _proposal()
    proposal["payload"]["entries"][0]["reviewer_note"] = "tampered"
    proposal_path = tmp_path / "tampered.json"
    proposal_path.write_text(json.dumps(proposal), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(PUBLISHER), str(proposal_path), "--repo-root", str(ROOT)],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 1
    assert "payload SHA-256 mismatch" in result.stderr


def test_proposal_publisher_rejects_unsafe_report_url_before_publish(tmp_path, monkeypatch, capsys):
    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(json.dumps(_proposal()), encoding="utf-8")
    spec = importlib.util.spec_from_file_location("publisher_cli", PUBLISHER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)

    def unexpected_publish(*_args, **_kwargs):
        raise AssertionError("publisher ran before report URL validation")

    monkeypatch.setattr(module, "publish", unexpected_publish)
    monkeypatch.setattr(sys, "argv", [
        str(PUBLISHER), str(proposal_path), "--publish",
        "--report-url",
        "http://example.com/api/v1/atlas/publication/review_ledger/pub-publisher-fixture/events",
    ])
    assert module.main() == 1
    assert "must use HTTPS or loopback HTTP" in capsys.readouterr().err
