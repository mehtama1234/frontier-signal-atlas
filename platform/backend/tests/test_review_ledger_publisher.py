import hashlib
import json
import os
import stat
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
PUBLISHER = ROOT / "scripts/publish_review_ledger_proposal.py"


def _proposal(base_revision=None):
    base = base_revision or subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()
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


def test_proposal_publisher_pushes_validated_branch_and_reuses_pull_request(tmp_path, monkeypatch):
    bare_remote = tmp_path / "origin.git"
    checkout = tmp_path / "checkout"
    subprocess.run(["git", "init", "--bare", str(bare_remote)], check=True, capture_output=True, text=True)
    source_tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=ROOT, check=True,
                                 capture_output=True, text=True).stdout.strip()
    synthetic_base = subprocess.run(
        ["git", "-c", "user.name=Publisher Test", "-c", "user.email=publisher-test@example.invalid",
         "commit-tree", source_tree, "-m", "Publisher integration test base"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    ).stdout.strip()
    subprocess.run(["git", f"--git-dir={bare_remote}", "fetch", str(ROOT), f"{synthetic_base}:refs/heads/main"],
                   check=True, capture_output=True, text=True)
    subprocess.run(["git", f"--git-dir={bare_remote}", "symbolic-ref", "HEAD", "refs/heads/main"],
                   check=True, capture_output=True, text=True)
    subprocess.run(["git", "clone", str(bare_remote), str(checkout)], check=True, capture_output=True, text=True)
    base_branch = subprocess.run(["git", "branch", "--show-current"], cwd=checkout, check=True,
                                 capture_output=True, text=True).stdout.strip()
    base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=checkout, check=True, capture_output=True, text=True).stdout.strip()
    proposal = _proposal(base)

    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    gh_log = tmp_path / "gh-calls.jsonl"
    pr_url_file = tmp_path / "pr-url.txt"
    fake_gh = fake_bin / "gh"
    fake_gh.write_text(
        "#!/usr/bin/env python3\n"
        "import json, os, pathlib, sys\n"
        "args = sys.argv[1:]\n"
        "with open(os.environ['GH_FAKE_LOG'], 'a', encoding='utf-8') as f: f.write(json.dumps(args) + '\\n')\n"
        "url_path = pathlib.Path(os.environ['GH_FAKE_PR_URL'])\n"
        "if args[:2] == ['pr', 'list']:\n"
        "    print(url_path.read_text() if url_path.exists() else '')\n"
        "elif args[:2] == ['pr', 'create']:\n"
        "    url_path.write_text('https://github.com/example/frontier-signal-atlas/pull/123')\n"
        "    print(url_path.read_text())\n"
        "else:\n"
        "    raise SystemExit('unexpected gh command: ' + ' '.join(args))\n",
        encoding="utf-8",
    )
    fake_gh.chmod(fake_gh.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("PATH", str(fake_bin) + os.pathsep + os.environ["PATH"])
    monkeypatch.setenv("GH_FAKE_LOG", str(gh_log))
    monkeypatch.setenv("GH_FAKE_PR_URL", str(pr_url_file))

    original_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=checkout, check=True, capture_output=True, text=True).stdout.strip()
    proposal_json = tmp_path / "proposal.json"
    proposal_json.write_text(json.dumps(proposal), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(PUBLISHER), str(proposal_json), "--repo-root", str(checkout),
         "--base-branch", base_branch, "--publish"],
        cwd=checkout, capture_output=True, text=True, env=os.environ.copy(),
    )
    assert result.returncode == 0, result.stdout + result.stderr
    summary_start = result.stdout.rfind("{\n  \"proposal_id\"")
    published = json.loads(result.stdout[summary_start:])
    assert published["published"] is True
    assert published["pull_request_url"] == "https://github.com/example/frontier-signal-atlas/pull/123"
    assert published["base_revision"] == base
    assert published["commit"] != base
    assert "data/review-ledger.json" in published["changed_paths"]
    assert all(path == "data/review-ledger.json" or path.startswith("site/") for path in published["changed_paths"])
    assert subprocess.run(["git", "rev-parse", "HEAD"], cwd=checkout, check=True, capture_output=True, text=True).stdout.strip() == original_head
    branch = published["branch"]
    remote_branch = subprocess.run(["git", "ls-remote", "origin", f"refs/heads/{branch}"], cwd=checkout,
                                   check=True, capture_output=True, text=True).stdout.strip()
    assert remote_branch.split()[0] == published["commit"]

    repeated = subprocess.run(
        [sys.executable, str(PUBLISHER), str(proposal_json), "--repo-root", str(checkout),
         "--base-branch", base_branch, "--publish"],
        cwd=checkout, capture_output=True, text=True, env=os.environ.copy(),
    )
    assert repeated.returncode == 0, repeated.stdout + repeated.stderr
    repeated_summary = json.loads(repeated.stdout[repeated.stdout.rfind("{\n  \"proposal_id\""):])
    assert repeated_summary["commit"] == published["commit"]
    assert repeated_summary["pull_request_url"] == published["pull_request_url"]
    gh_calls = [json.loads(line) for line in gh_log.read_text(encoding="utf-8").splitlines()]
    assert sum(args[:2] == ["pr", "create"] for args in gh_calls) == 1
    create = next(args for args in gh_calls if args[:2] == ["pr", "create"])
    body = create[create.index("--body") + 1]
    assert proposal["snapshot_sha256"] in body
    assert proposal["source_review_ids"][0] in body


def test_publisher_can_report_pr_outcome_to_atlas_without_exposing_token(tmp_path, monkeypatch):
    import importlib.util

    spec = importlib.util.spec_from_file_location("publisher_report_test", PUBLISHER)
    publisher = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(publisher)
    proposal = _proposal()
    result = {
        "published": True,
        "base_revision": proposal["base_revision"],
        "branch": "proposals/review-ledger-" + proposal["snapshot_sha256"][:12],
        "commit": "f" * 40,
        "changed_paths": ["data/review-ledger.json", "site/index.html"],
        "validation_checks": [{"name": "validate-ledger", "conclusion": "success"}],
        "pull_request_url": "https://github.com/mehtama1234/frontier-signal-atlas/pull/123",
    }
    captured = {}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self):
            return json.dumps({"event_type": "publication_reported", "event_sha256": "a" * 64}).encode()

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["authorization"] = request.get_header("Authorization")
        captured["timeout"] = timeout
        captured["payload"] = json.loads(request.data)
        return Response()

    monkeypatch.setattr(publisher, "_open_atlas_api_request", fake_urlopen)
    response = publisher.record_publication_outcome(
        proposal, result, atlas_api="https://atlas.example.test", authorization="Bearer secret-token",
    )
    assert response["event_sha256"] == "a" * 64
    assert captured["url"].endswith("/api/v1/atlas/reviews/proposals/" + proposal["id"] + "/events")
    assert captured["authorization"] == "Bearer secret-token"
    assert captured["timeout"] == 10
    assert captured["payload"]["event_type"] == "publication_reported"
    assert captured["payload"]["published"] is True
    assert captured["payload"]["commit"] == "f" * 40
    assert "secret-token" not in json.dumps(captured["payload"])
    with pytest.raises(ValueError, match="HTTPS"):
        publisher.record_publication_outcome(
            proposal, result, atlas_api="http://atlas.example", authorization="Bearer secret-token",
        )
    with pytest.raises(ValueError, match="bearer"):
        publisher.record_publication_outcome(
            proposal, result, atlas_api="https://atlas.example", authorization="secret-token",
        )
