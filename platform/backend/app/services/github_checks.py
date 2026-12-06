"""Bounded, public GitHub API verification for Atlas proposal PR checks."""
from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


MAX_RESPONSE_BYTES = 1_000_000
REQUEST_TIMEOUT_SECONDS = 3
MAX_CHECK_RUNS = 100
_REPOSITORY_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_PULL_REQUEST_PATH_RE = re.compile(r"^/([^/]+)/([^/]+)/pull/([1-9][0-9]*)/?$")


class GitHubChecksUnavailable(RuntimeError):
    """GitHub could not provide a complete check snapshot within our limits."""


def repository_from_origin(origin: str) -> str:
    if origin.startswith("git@github.com:"):
        path = origin.split(":", 1)[1]
    else:
        parsed = urlsplit(origin)
        if parsed.hostname != "github.com":
            raise ValueError("Atlas origin is not hosted on github.com")
        path = parsed.path.lstrip("/")
    path = path.removesuffix(".git").strip("/")
    if not _REPOSITORY_RE.fullmatch(path):
        raise ValueError("Atlas origin does not identify one GitHub repository")
    return path.lower()


def _github_get(url: str):
    class RejectRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, message, headers, newurl):
            raise HTTPError(req.full_url, code, "GitHub API redirect refused", headers, fp)

    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "Signal-Desk-Atlas-Publication-Checks",
    })
    try:
        with build_opener(RejectRedirect).open(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                raise GitHubChecksUnavailable("GitHub API response exceeded the size limit")
            return json.loads(raw)
    except GitHubChecksUnavailable:
        raise
    except (OSError, TimeoutError, json.JSONDecodeError) as exc:
        raise GitHubChecksUnavailable("GitHub API did not return a usable response") from exc


def _check_run_conclusion(run: dict) -> str:
    if run.get("status") != "completed":
        return "pending"
    conclusion = run.get("conclusion")
    if conclusion == "success":
        return "success"
    if conclusion == "skipped":
        return "skipped"
    return "failure"


def _status_conclusion(status: dict) -> str:
    state = status.get("state")
    if state == "success":
        return "success"
    if state == "pending":
        return "pending"
    return "failure"


def fetch_verified_pull_request_checks(
    *,
    pull_request_url: str,
    expected_repository: str,
    expected_base_sha: str,
    expected_head_sha: str,
    expected_branch: str,
) -> dict:
    """Verify PR identity and obtain complete public check-run/status snapshots."""
    parsed = urlsplit(pull_request_url)
    path_match = _PULL_REQUEST_PATH_RE.fullmatch(parsed.path)
    if parsed.scheme != "https" or parsed.hostname != "github.com" or path_match is None:
        raise ValueError("Publication record does not contain a supported GitHub pull request URL")
    owner, repo, number = path_match.groups()
    repository = f"{owner}/{repo}".lower()
    if repository != expected_repository.lower():
        raise ValueError("Pull request belongs to a repository other than Atlas origin")

    api_base = f"https://api.github.com/repos/{owner}/{repo}"
    pr = _github_get(f"{api_base}/pulls/{number}")
    if not isinstance(pr, dict):
        raise GitHubChecksUnavailable("GitHub pull request response was not an object")
    head = pr.get("head") or {}
    base = pr.get("base") or {}
    head_repo = head.get("repo") or {}
    base_repo = base.get("repo") or {}
    if (
        pr.get("state") != "open"
        or pr.get("merged_at") is not None
        or (base_repo.get("full_name") or "").lower() != repository
        or (head_repo.get("full_name") or "").lower() != repository
        or head.get("ref") != expected_branch
        or head.get("sha") != expected_head_sha
        or base.get("sha") != expected_base_sha
    ):
        raise ValueError("GitHub PR state, repository, branch, base, or head does not match the frozen proposal")

    checks_response = _github_get(
        f"{api_base}/commits/{expected_head_sha}/check-runs?per_page={MAX_CHECK_RUNS}"
    )
    if not isinstance(checks_response, dict) or not isinstance(checks_response.get("check_runs"), list):
        raise GitHubChecksUnavailable("GitHub check-run response was incomplete")
    check_runs = checks_response["check_runs"]
    total_count = checks_response.get("total_count")
    if not isinstance(total_count, int) or total_count != len(check_runs) or total_count > MAX_CHECK_RUNS:
        raise GitHubChecksUnavailable("GitHub check-run snapshot is incomplete or exceeds the check limit")

    statuses = _github_get(f"{api_base}/commits/{expected_head_sha}/statuses?per_page={MAX_CHECK_RUNS}")
    if not isinstance(statuses, list) or len(statuses) >= MAX_CHECK_RUNS:
        raise GitHubChecksUnavailable("GitHub commit-status snapshot is incomplete or exceeds the check limit")

    observed = []
    for run in check_runs:
        observed.append({
            "kind": "check_run",
            "name": str(run.get("name") or "unnamed check")[:160],
            "conclusion": _check_run_conclusion(run),
            "status": run.get("status"),
            "reported_conclusion": run.get("conclusion"),
            "url": run.get("html_url"),
            "check_run_id": run.get("id"),
            "app_slug": ((run.get("app") or {}).get("slug")),
        })
    for status in statuses:
        observed.append({
            "kind": "commit_status",
            "name": str(status.get("context") or "unnamed status")[:160],
            "conclusion": _status_conclusion(status),
            "reported_state": status.get("state"),
            "url": status.get("target_url"),
            "status_id": status.get("id"),
        })

    conclusions = [item["conclusion"] for item in observed]
    if not conclusions or "pending" in conclusions:
        overall = "pending"
    elif "failure" in conclusions:
        overall = "failure"
    else:
        overall = "success"

    return {
        "source": "https://api.github.com",
        "pull_request_url": pull_request_url,
        "repository": repository,
        "pull_request_number": int(number),
        "pull_request_state": pr["state"],
        "base_ref": base.get("ref"),
        "base_sha": base.get("sha"),
        "head_ref": head.get("ref"),
        "head_sha": head.get("sha"),
        "conclusion": overall,
        "check_count": len(observed),
        "checks": observed,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
