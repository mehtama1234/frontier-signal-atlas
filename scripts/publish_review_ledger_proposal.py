#!/usr/bin/env python3
"""Validate a frozen ledger proposal and optionally publish it as a reviewed PR.

Default mode is a local dry run in a disposable detached worktree. The main
worktree is never edited. Use --publish to push the deterministic proposal
branch and open a pull request; this command never merges a PR.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote, urlsplit
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parents[1]
ALLOWED_PATHS = {"data/review-ledger.json"}


def canonical(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256(value: dict) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def verify_proposal(proposal: dict) -> None:
    required = {
        "id", "request_key", "snapshot_sha256", "payload_sha256", "record_sha256",
        "base_revision", "source_review_ids", "status", "created_at", "payload",
    }
    if set(proposal) != required:
        raise ValueError("proposal fields do not match the publication outbox contract")
    payload = proposal["payload"]
    if not isinstance(payload, dict) or set(payload) != {"version", "policy", "entries"}:
        raise ValueError("proposal payload does not match the review-ledger export shape")
    if not isinstance(payload.get("entries"), list):
        raise ValueError("proposal payload must contain a review-ledger entries list")
    if proposal["status"] != "queued_for_local_pr":
        raise ValueError("proposal is not queued for local PR publication")
    if not isinstance(proposal["source_review_ids"], list) or not proposal["source_review_ids"]:
        raise ValueError("proposal has no source review IDs")
    if len(proposal["source_review_ids"]) != len(payload["entries"]) or len(set(proposal["source_review_ids"])) != len(proposal["source_review_ids"]):
        raise ValueError("source review IDs must uniquely correspond to every ledger entry")
    if sha256(payload) != proposal["payload_sha256"]:
        raise ValueError("proposal payload SHA-256 mismatch")
    snapshot = {
        "base_revision": proposal["base_revision"],
        "review_ids": proposal["source_review_ids"],
        "payload": payload,
    }
    if sha256(snapshot) != proposal["snapshot_sha256"]:
        raise ValueError("proposal snapshot SHA-256 mismatch")
    record = {
        "id": proposal["id"],
        "request_key": proposal["request_key"],
        "snapshot_sha256": proposal["snapshot_sha256"],
        "payload_sha256": proposal["payload_sha256"],
        "base_revision": proposal["base_revision"],
        "review_ids": proposal["source_review_ids"],
        "payload": payload,
        "status": proposal["status"],
        "created_at": proposal["created_at"],
    }
    if sha256(record) != proposal["record_sha256"]:
        raise ValueError("proposal record SHA-256 mismatch")
    revision = proposal["base_revision"]
    if len(revision) not in {40, 64} or any(char not in "0123456789abcdef" for char in revision):
        raise ValueError("proposal base_revision is not a full Git object ID")


def run(command: list[str], cwd: Path, *, capture: bool = False, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(command, cwd=cwd, text=True, capture_output=capture, check=check)


def _changed_paths(worktree: Path) -> list[str]:
    result = run(["git", "status", "--porcelain", "-z", "--untracked-files=all"], worktree, capture=True)
    paths = []
    for entry in result.stdout.split("\0"):
        if not entry:
            continue
        path = entry[3:]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        paths.append(path)
    return sorted(set(paths))


def _validate_changed_paths(paths: list[str]) -> None:
    unexpected = [path for path in paths if path not in ALLOWED_PATHS and not path.startswith("site/")]
    if unexpected:
        raise ValueError("proposal generated changes outside ledger and site outputs: " + ", ".join(unexpected))


def _pr_body(proposal: dict) -> str:
    review_ids = "\n".join(f"- `{review_id}`" for review_id in proposal["source_review_ids"])
    return (
        "Validated Meaning Review ledger proposal. This change was generated from a frozen outbox snapshot.\n\n"
        f"- Proposal: `{proposal['id']}`\n"
        f"- Snapshot SHA-256: `{proposal['snapshot_sha256']}`\n"
        f"- Payload SHA-256: `{proposal['payload_sha256']}`\n"
        f"- Target base: `{proposal['base_revision']}`\n"
        "- Source review IDs:\n" + review_ids + "\n\n"
        "CI must validate the ledger and regenerated site. Merge remains a human action."
    )


def _open_atlas_api_request(request: Request, *, timeout: int):
    class RejectRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, message, headers, newurl):
            raise HTTPError(req.full_url, code, "redirect refused for authenticated Atlas report", headers, fp)

    return build_opener(RejectRedirect).open(request, timeout=timeout)


def _validate_atlas_report_target(atlas_api: str, authorization: str) -> None:
    parsed = urlsplit(atlas_api)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
        raise ValueError("Atlas API URL must be an absolute HTTP(S) URL without embedded credentials")
    local_hosts = {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https" and parsed.hostname not in local_hosts:
        raise ValueError("Atlas publication authorization requires HTTPS outside localhost")
    if not authorization.strip().lower().startswith("bearer "):
        raise ValueError("a signed Atlas bearer authorization token is required")


def record_publication_outcome(
    proposal: dict, result: dict, *, atlas_api: str, authorization: str,
) -> dict:
    """Append a signed-actor, explicitly operator-reported publication event."""
    if not result["published"] or not result["pull_request_url"]:
        raise ValueError("an outbox publication report requires a created pull request")
    _validate_atlas_report_target(atlas_api, authorization)
    event_url = (
        atlas_api.rstrip("/") + "/api/v1/atlas/reviews/proposals/"
        + quote(proposal["id"], safe="") + "/events"
    )
    identity = hashlib.sha256(result["pull_request_url"].encode("utf-8")).hexdigest()[:16]
    payload = {
        "event_type": "publication_reported",
        "idempotency_key": f"publication:{proposal['id']}:{result['commit']}:{identity}",
        "base_revision": result["base_revision"],
        "branch": result["branch"],
        "commit": result["commit"],
        "changed_paths": result["changed_paths"],
        "validation_checks": result["validation_checks"],
        "pull_request_url": result["pull_request_url"],
        "published": True,
    }
    request = Request(
        event_url,
        data=json.dumps(payload, separators=(",", ":")).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": authorization},
        method="POST",
    )
    try:
        with _open_atlas_api_request(request, timeout=10) as response:
            body = json.loads(response.read())
    except OSError as exc:
        raise ValueError(f"pull request was created, but Atlas did not record its publication event: {exc}") from exc
    if not isinstance(body, dict) or body.get("event_type") != "publication_reported" or not body.get("event_sha256"):
        raise ValueError("Atlas response did not confirm a durable publication event")
    return body


def publish(proposal: dict, repo: Path, *, publish_changes: bool, base_branch: str) -> dict:
    branch = f"proposals/review-ledger-{proposal['snapshot_sha256'][:12]}"
    def check_fresh_base() -> None:
        remote = run(["git", "ls-remote", "origin", f"refs/heads/{base_branch}"], repo, capture=True).stdout.strip()
        remote_revision = remote.split()[0] if remote else ""
        if remote_revision != proposal["base_revision"]:
            raise ValueError("proposal base is stale relative to origin; create a fresh outbox snapshot")

    if publish_changes:
        if shutil.which("gh") is None:
            raise ValueError("gh CLI is required for --publish")
        check_fresh_base()

    temp = tempfile.TemporaryDirectory(prefix="atlas-ledger-proposal-")
    worktree = Path(temp.name) / "checkout"
    added = False
    try:
        run(["git", "worktree", "add", "--detach", str(worktree), proposal["base_revision"]], repo)
        added = True
        target = worktree / "data/review-ledger.json"
        target.write_text(json.dumps(proposal["payload"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        commands = [
            [sys.executable, "scripts/review_ledger.py", "validate"],
            [sys.executable, "scripts/trend_gate.py", "validate-all"],
            [sys.executable, "scripts/signal_cli.py", "validate"],
            [sys.executable, "scripts/bet_gate.py", "validate-all"],
            [sys.executable, "scripts/build_site.py"],
            [sys.executable, "scripts/validate_site.py"],
        ]
        validation_checks = []
        for command in commands:
            run(command, worktree)
            validation_checks.append({"name": " ".join(command[1:]), "conclusion": "success"})
        paths = _changed_paths(worktree)
        _validate_changed_paths(paths)
        if "data/review-ledger.json" not in paths:
            raise ValueError("proposal produces no ledger change")

        run(["git", "add", "--", "data/review-ledger.json", "site"], worktree)
        staged = run(["git", "diff", "--cached", "--name-only"], worktree, capture=True).stdout.splitlines()
        _validate_changed_paths(staged)
        run([
            "git", "-c", "user.name=AtlasOS Proposal Publisher",
            "-c", "user.email=atlas-proposals@users.noreply.github.com",
            "commit", "-m", f"Publish reviewed ledger proposal {proposal['id']}",
        ], worktree)
        commit = run(["git", "rev-parse", "HEAD"], worktree, capture=True).stdout.strip()
        published_commit = commit
        pr_url = None
        if publish_changes:
            check_fresh_base()
            remote_branch = run(["git", "ls-remote", "--heads", "origin", branch], repo, capture=True).stdout.strip()
            if remote_branch:
                run(["git", "fetch", "origin", f"refs/heads/{branch}:refs/remotes/origin/{branch}"], repo)
                remote_tree = run(["git", "rev-parse", f"refs/remotes/origin/{branch}^{{tree}}"], repo, capture=True).stdout.strip()
                local_tree = run(["git", "rev-parse", "HEAD^{tree}"], worktree, capture=True).stdout.strip()
                if remote_tree != local_tree:
                    raise ValueError("proposal branch already exists with different content; refusing to overwrite it")
                published_commit = run(
                    ["git", "rev-parse", f"refs/remotes/origin/{branch}"],
                    repo,
                    capture=True,
                ).stdout.strip()
            else:
                run(["git", "push", "origin", f"HEAD:refs/heads/{branch}"], worktree)

            check_fresh_base()
            existing = run([
                "gh", "pr", "list", "--head", branch, "--base", base_branch,
                "--state", "open", "--json", "url", "--jq", ".[0].url // empty",
            ], repo, capture=True).stdout.strip()
            if existing:
                pr_url = existing
            else:
                pr_url = run([
                    "gh", "pr", "create", "--base", base_branch, "--head", branch,
                    "--title", f"Publish reviewed ledger proposal {proposal['id']}",
                    "--body", _pr_body(proposal),
                ], worktree, capture=True).stdout.strip()
        return {
            "proposal_id": proposal["id"],
            "base_revision": proposal["base_revision"],
            "snapshot_sha256": proposal["snapshot_sha256"],
            "branch": branch,
            "commit": published_commit,
            "changed_paths": paths,
            "validation_checks": validation_checks,
            "pull_request_url": pr_url,
            "published": publish_changes,
        }
    finally:
        if added:
            subprocess.run(["git", "worktree", "remove", "--force", str(worktree)], cwd=repo, check=False)
        temp.cleanup()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proposal", type=Path, help="JSON response from GET /api/v1/atlas/reviews/proposals/{id}")
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--base-branch", default="main")
    parser.add_argument("--publish", action="store_true", help="push the proposal branch and create or reuse a pull request")
    parser.add_argument("--record-outcome", action="store_true", help="append the opened PR to the Atlas outbox after --publish")
    parser.add_argument("--atlas-api", help="Atlas API origin, required with --record-outcome")
    args = parser.parse_args()
    try:
        if args.record_outcome and (not args.publish or not args.atlas_api):
            raise ValueError("--record-outcome requires both --publish and --atlas-api")
        authorization = os.environ.get("ATLAS_PUBLICATION_AUTHORIZATION", "")
        if args.record_outcome:
            _validate_atlas_report_target(args.atlas_api, authorization)
        proposal = json.loads(args.proposal.read_text(encoding="utf-8"))
        verify_proposal(proposal)
        result = publish(proposal, args.repo_root.resolve(), publish_changes=args.publish, base_branch=args.base_branch)
        if args.record_outcome:
            try:
                result["outbox_event"] = record_publication_outcome(
                    proposal, result, atlas_api=args.atlas_api, authorization=authorization,
                )
            except (OSError, ValueError) as exc:
                result["outbox_event_error"] = str(exc)
                print(json.dumps(result, indent=2), file=sys.stderr)
                return 1
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, json.JSONDecodeError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
