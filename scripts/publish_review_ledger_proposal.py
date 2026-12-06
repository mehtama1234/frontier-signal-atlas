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
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_PATHS = {
    "review_ledger": "data/review-ledger.json",
    "watchlist_observation_candidates": "data/watchlist-observation-candidates.json",
}


def canonical(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256(value: dict) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def verify_proposal(proposal: dict) -> None:
    artifact_type = proposal.get("artifact_type", "review_ledger")
    if artifact_type not in ARTIFACT_PATHS:
        raise ValueError("unsupported proposal artifact_type")
    source_key = "source_review_ids" if artifact_type == "review_ledger" else "source_observation_ids"
    record_ids_key = "review_ids" if artifact_type == "review_ledger" else "observation_ids"
    required = {
        "id", "request_key", "snapshot_sha256", "payload_sha256", "record_sha256",
        "base_revision", source_key, "status", "created_at", "payload",
    }
    if artifact_type == "watchlist_observation_candidates":
        required |= {"artifact_type", "observation_ids"}
    optional = {"tenant_id", "created_by"}
    if not required.issubset(proposal) or set(proposal) - required - optional:
        raise ValueError("proposal fields do not match the publication outbox contract")
    if proposal.get("tenant_id") is not None and not isinstance(proposal["tenant_id"], str):
        raise ValueError("proposal tenant_id must be a string")
    if proposal.get("created_by") is not None and not isinstance(proposal["created_by"], str):
        raise ValueError("proposal created_by must be a string")
    payload = proposal["payload"]
    if not isinstance(payload, dict) or set(payload) != {"version", "policy", "entries"}:
        raise ValueError("proposal payload does not match its versioned artifact shape")
    if not isinstance(payload.get("entries"), list):
        raise ValueError("proposal payload must contain an entries list")
    if proposal["status"] != "queued_for_local_pr":
        raise ValueError("proposal is not queued for local PR publication")
    source_ids = proposal[source_key]
    if not isinstance(source_ids, list) or not source_ids:
        raise ValueError("proposal has no source record IDs")
    if len(source_ids) != len(payload["entries"]) or len(set(source_ids)) != len(source_ids):
        raise ValueError("source record IDs must uniquely correspond to every entry")
    if artifact_type == "watchlist_observation_candidates":
        if proposal["observation_ids"] != source_ids:
            raise ValueError("watchlist source IDs do not match outbox snapshot IDs")
        if payload["version"] not in {"1.0", "1.1", "1.2"} or not isinstance(payload["policy"], dict):
            raise ValueError("watchlist candidate payload has an unsupported version or policy")
        expected_entry_keys = {
            "observation_id", "signal_id", "proposed_status", "observed_value", "unit",
            "source_url", "evidence_sha256", "evaluator", "recorded_at", "review_status", "evidence_class",
            "meaning_review_link", "agentos_run_link",
        }
        if payload["version"] == "1.2":
            expected_entry_keys |= {"hardware_evidence_link"}
        entry_ids = []
        for entry in payload["entries"]:
            if not isinstance(entry, dict) or set(entry) != expected_entry_keys:
                raise ValueError("watchlist candidate entry has unexpected or missing fields")
            if entry["review_status"] != "candidate_for_human_review":
                raise ValueError("watchlist entries must remain candidates for human review")
            allowed_classes = {"operator_supplied", "synthetic"}
            if payload["version"] == "1.2":
                allowed_classes |= {"unknown", "hardware_measurement"}
            if entry["evidence_class"] not in allowed_classes:
                raise ValueError("watchlist candidate has an unsupported evidence class")
            entry_ids.append(entry["observation_id"])
            if entry["proposed_status"] not in {"watching", "confirmed", "falsified", "inconclusive"}:
                raise ValueError("watchlist candidate has an invalid proposed status")
            if (
                not isinstance(entry["observed_value"], (int, float))
                or isinstance(entry["observed_value"], bool)
                or not math.isfinite(entry["observed_value"])
            ):
                raise ValueError("watchlist observed_value must be a finite number")
            if not isinstance(entry["unit"], str) or not entry["unit"].strip():
                raise ValueError("watchlist candidate must identify its measurement unit")
            hardware_link = entry.get("hardware_evidence_link")
            has_url = isinstance(entry["source_url"], str) and entry["source_url"].startswith("https://")
            if not has_url and hardware_link is None:
                raise ValueError("watchlist candidate must cite an HTTPS source or a hardware evidence link")
            if has_url:
                source_host = (urlsplit(entry["source_url"]).hostname or "").lower().rstrip(".")
                if (source_host == "test" or source_host.endswith(".test")) and entry["evidence_class"] != "synthetic":
                    raise ValueError("reserved .test sources must retain synthetic evidence class")
            if payload["version"] == "1.2":
                if hardware_link is not None:
                    link_keys = {
                        "bundle_id", "bundle_sha256", "archive_sha256", "verification_report_sha256",
                        "verification_status", "review_id", "reviewer_id", "decision",
                        "evidence_class", "host_attestation",
                    }
                    if not isinstance(hardware_link, dict) or set(hardware_link) != link_keys:
                        raise ValueError("hardware evidence link has unexpected or missing fields")
                    if not all(isinstance(hardware_link[key], str) and hardware_link[key] for key in ("bundle_id", "review_id", "reviewer_id")):
                        raise ValueError("hardware evidence link must identify its bundle, review, and mapped reviewer")
                    for key in ("bundle_sha256", "archive_sha256", "verification_report_sha256"):
                        digest = hardware_link[key]
                        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                            raise ValueError(f"hardware evidence {key} must be a lowercase SHA-256 digest")
                    if hardware_link["verification_status"] != "integrity_valid" or hardware_link["decision"] != "accept":
                        raise ValueError("hardware evidence link must carry a verified bundle and accepted review")
                    if hardware_link["evidence_class"] != entry["evidence_class"]:
                        raise ValueError("hardware evidence link class must match candidate evidence class")
                    if hardware_link["host_attestation"] not in {"unknown", "virtual", "physical"}:
                        raise ValueError("hardware evidence link has an invalid host attestation")
                    if entry["evidence_class"] == "hardware_measurement" and hardware_link["host_attestation"] != "physical":
                        raise ValueError("hardware_measurement candidate requires physical host attestation")
                elif entry["evidence_class"] == "hardware_measurement":
                    raise ValueError("hardware_measurement candidate requires a hardware evidence provenance link")
                elif not has_url:
                    raise ValueError("hardware evidence link is required when no HTTPS source URL is supplied")
            elif entry["evidence_class"] not in {"operator_supplied", "synthetic"}:
                raise ValueError("legacy watchlist payloads cannot carry hardware or unknown evidence classes")
            digest = entry["evidence_sha256"]
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise ValueError("watchlist evidence_sha256 must be a lowercase SHA-256 digest")
            if "evidence" in entry or "notes" in entry:
                raise ValueError("raw evidence text and operator notes cannot be published")
            run_link = entry["agentos_run_link"]
            if run_link is not None:
                link_keys = {
                    "agent_run_id", "agent_replay_run_id", "execution_plan_sha256",
                    "decision_receipt_sha256", "replay_input_sha256", "replay_comparison_sha256",
                }
                if not isinstance(run_link, dict) or set(run_link) != link_keys:
                    raise ValueError("AgentOS run provenance link has unexpected or missing fields")
                if not isinstance(run_link["agent_run_id"], str) or not run_link["agent_run_id"]:
                    raise ValueError("AgentOS run provenance must identify its source run")
                for key in ("execution_plan_sha256", "decision_receipt_sha256"):
                    digest = run_link[key]
                    if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                        raise ValueError(f"AgentOS {key} must be a lowercase SHA-256 digest")
                replay_id = run_link["agent_replay_run_id"]
                replay_digests = (run_link["replay_input_sha256"], run_link["replay_comparison_sha256"])
                if replay_id is None and any(digest is not None for digest in replay_digests):
                    raise ValueError("AgentOS replay hashes require a replay run ID")
                if replay_id is not None:
                    if not isinstance(replay_id, str) or any(
                        not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest)
                        for digest in replay_digests
                    ):
                        raise ValueError("AgentOS replay provenance requires valid replay IDs and SHA-256 digests")
            review_link = entry["meaning_review_link"]
            if review_link is not None:
                if run_link is None:
                    raise ValueError("Meaning Review provenance must accompany a linked AgentOS run")
                v1_review_keys = {
                    "review_id", "source_sha256", "decision", "review_status", "claims_allowed", "reviewed_at",
                }
                v11_review_keys = v1_review_keys | {"reviewer_id"}
                expected_review_keys = v11_review_keys if payload["version"] in {"1.1", "1.2"} else v1_review_keys
                if not isinstance(review_link, dict) or set(review_link) != expected_review_keys:
                    raise ValueError("Meaning Review provenance link has unexpected or missing fields")
                if review_link["decision"] != "accept" or review_link["claims_allowed"] is not True:
                    raise ValueError("Meaning Review provenance must record an accepted claim decision")
                if review_link["review_status"] != "accepted_after_meaning_review":
                    raise ValueError("Meaning Review provenance has not cleared the human review gate")
                if not isinstance(review_link["review_id"], str) or not review_link["review_id"]:
                    raise ValueError("Meaning Review provenance must identify its accepted review")
                if payload["version"] in {"1.1", "1.2"} and (
                    not isinstance(review_link["reviewer_id"], str) or not review_link["reviewer_id"]
                ):
                    raise ValueError("Meaning Review provenance must identify its mapped reviewer ID")
                digest = review_link["source_sha256"]
                if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                    raise ValueError("Meaning Review source_sha256 must be a lowercase SHA-256 digest")
        if len(entry_ids) != len(source_ids) or set(entry_ids) != set(source_ids):
            raise ValueError("watchlist entries do not match the selected observation IDs")
    if sha256(payload) != proposal["payload_sha256"]:
        raise ValueError("proposal payload SHA-256 mismatch")
    snapshot = {
        "base_revision": proposal["base_revision"],
        record_ids_key: source_ids,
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
        record_ids_key: source_ids,
        "payload": payload,
        "status": proposal["status"],
        "created_at": proposal["created_at"],
    }
    if proposal.get("tenant_id") is not None:
        record["tenant_id"] = proposal["tenant_id"]
    if proposal.get("created_by") is not None:
        record["created_by"] = proposal["created_by"]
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


def _validate_changed_paths(paths: list[str], target_path: str) -> None:
    unexpected = [path for path in paths if path != target_path and not path.startswith("site/")]
    if unexpected:
        raise ValueError("proposal generated changes outside ledger and site outputs: " + ", ".join(unexpected))


def _pr_body(proposal: dict) -> str:
    artifact_type = proposal.get("artifact_type", "review_ledger")
    ids = proposal.get("source_review_ids", proposal.get("source_observation_ids", []))
    source_ids = "\n".join(f"- `{source_id}`" for source_id in ids)
    label = "watchlist observation candidate" if artifact_type == "watchlist_observation_candidates" else "Meaning Review ledger"
    return (
        f"Validated {label} proposal. This change was generated from a frozen outbox snapshot.\n\n"
        f"- Proposal: `{proposal['id']}`\n"
        f"- Snapshot SHA-256: `{proposal['snapshot_sha256']}`\n"
        f"- Payload SHA-256: `{proposal['payload_sha256']}`\n"
        f"- Target base: `{proposal['base_revision']}`\n"
        "- Source record IDs:\n" + source_ids + "\n\n"
        "CI must validate the artifact and regenerated site. Merge remains a human action; watchlist candidates do not promote canonical status."
    )


def publish(
    proposal: dict, repo: Path, *, publish_changes: bool, base_branch: str, draft_pr: bool = False
) -> dict:
    artifact_type = proposal.get("artifact_type", "review_ledger")
    target_path = ARTIFACT_PATHS[artifact_type]
    slug = "watchlist-candidates" if artifact_type == "watchlist_observation_candidates" else "review-ledger"
    branch = f"proposals/{slug}-{proposal['snapshot_sha256'][:12]}"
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
        target = worktree / target_path
        target.write_text(json.dumps(proposal["payload"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        commands = [
            [sys.executable, "scripts/review_ledger.py", "validate"],
            [sys.executable, "scripts/trend_gate.py", "validate-all"],
            [sys.executable, "scripts/signal_cli.py", "validate"],
            [sys.executable, "scripts/bet_gate.py", "validate-all"],
            [sys.executable, "scripts/build_site.py"],
            [sys.executable, "scripts/validate_site.py"],
        ]
        for command in commands:
            run(command, worktree)
        paths = _changed_paths(worktree)
        _validate_changed_paths(paths, target_path)
        if target_path not in paths:
            raise ValueError("proposal produces no artifact change")

        run(["git", "add", "--", target_path, "site"], worktree)
        staged = run(["git", "diff", "--cached", "--name-only"], worktree, capture=True).stdout.splitlines()
        _validate_changed_paths(staged, target_path)
        run([
            "git", "-c", "user.name=AtlasOS Proposal Publisher",
            "-c", "user.email=atlas-proposals@users.noreply.github.com",
            "commit", "-m", f"Publish {slug} proposal {proposal['id']}",
        ], worktree)
        commit = run(["git", "rev-parse", "HEAD"], worktree, capture=True).stdout.strip()
        artifact_sha256 = {
            path: hashlib.sha256((worktree / path).read_bytes()).hexdigest()
            for path in paths
            if (worktree / path).is_file()
        }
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
                create_pr_command = [
                    "gh", "pr", "create", "--base", base_branch, "--head", branch,
                    "--title", f"Publish {slug} proposal {proposal['id']}",
                    "--body", _pr_body(proposal),
                ]
                if draft_pr:
                    create_pr_command.append("--draft")
                pr_url = run(create_pr_command, worktree, capture=True).stdout.strip()
            if draft_pr:
                is_draft = run(
                    ["gh", "pr", "view", pr_url, "--json", "isDraft", "--jq", ".isDraft"],
                    repo, capture=True,
                ).stdout.strip().lower() == "true"
                if not is_draft:
                    run(["gh", "pr", "ready", pr_url, "--undo"], repo)
        result = {
            "proposal_id": proposal["id"],
            "base_revision": proposal["base_revision"],
            "snapshot_sha256": proposal["snapshot_sha256"],
            "branch": branch,
            "commit": commit,
            "changed_paths": paths,
            "pull_request_url": pr_url,
            "published": publish_changes,
        }
        result["delivery_event"] = {
            "report_key": f"local-publisher-{commit}",
            "snapshot_sha256": proposal["snapshot_sha256"],
            "base_revision": proposal["base_revision"],
            "status": "published" if publish_changes else "validated",
            "branch": branch,
            "commit": commit,
            "changed_paths": paths,
            "artifact_sha256": artifact_sha256,
            "pull_request_url": pr_url,
            "ci_status": "not_observed",
            "ci_observed_at": None,
        }
        return result
    finally:
        if added:
            subprocess.run(["git", "worktree", "remove", "--force", str(worktree)], cwd=repo, check=False)
        temp.cleanup()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "proposal",
        type=Path,
        help="JSON response from an Atlas review-ledger or watchlist-observation proposal endpoint",
    )
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--base-branch", default="main")
    parser.add_argument("--publish", action="store_true", help="push the proposal branch and create or reuse a pull request")
    parser.add_argument("--draft", action="store_true", help="create the pull request as draft (requires --publish)")
    parser.add_argument(
        "--report-url",
        help="optional Atlas publication event endpoint URL; accepts only HTTPS or loopback HTTP",
    )
    args = parser.parse_args()
    try:
        proposal = json.loads(args.proposal.read_text(encoding="utf-8"))
        verify_proposal(proposal)
        report_url = None
        if args.report_url:
            parsed = urlsplit(args.report_url)
            loopback = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
            if parsed.scheme != "https" and not (parsed.scheme == "http" and loopback):
                raise ValueError("--report-url must use HTTPS or loopback HTTP")
            if parsed.username or parsed.password or parsed.query or parsed.fragment:
                raise ValueError("--report-url cannot contain credentials, a query, or a fragment")
            artifact_type = proposal.get("artifact_type", "review_ledger")
            endpoint = f"/api/v1/atlas/publication/{artifact_type}/{proposal['id']}/events"
            report_url = args.report_url.rstrip("/")
            if not report_url.endswith(endpoint):
                raise ValueError(f"--report-url must end with {endpoint}")
        if args.draft and not args.publish:
            raise ValueError("--draft requires --publish")
        result = publish(
            proposal, args.repo_root.resolve(), publish_changes=args.publish,
            base_branch=args.base_branch, draft_pr=args.draft,
        )
        if report_url:
            request = Request(
                report_url,
                data=json.dumps(result["delivery_event"]).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urlopen(request, timeout=5) as response:
                    receipt_body = response.read(64 * 1024 + 1)
                    if len(receipt_body) > 64 * 1024:
                        raise ValueError("publication event receipt exceeded the 64 KiB limit")
                    receipt = json.loads(receipt_body.decode("utf-8"))
            except URLError as exc:
                raise ValueError(f"could not persist publisher report: {exc}") from exc
            result["persisted_delivery_event"] = receipt
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, json.JSONDecodeError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
