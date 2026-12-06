import pytest

from app.services import github_checks


REPOSITORY = "mehtama1234/frontier-signal-atlas"
PULL_URL = "https://github.com/mehtama1234/frontier-signal-atlas/pull/123"
BASE = "b" * 40
HEAD = "a" * 40
BRANCH = "proposals/review-ledger-123456789abc"


def _pull_request(**overrides):
    value = {
        "state": "open",
        "merged_at": None,
        "head": {"sha": HEAD, "ref": BRANCH, "repo": {"full_name": REPOSITORY}},
        "base": {"sha": BASE, "ref": "main", "repo": {"full_name": REPOSITORY}},
    }
    value.update(overrides)
    return value


def _fetch(monkeypatch, responses):
    calls = []

    def fake(url):
        calls.append(url)
        return responses[len(calls) - 1]

    monkeypatch.setattr(github_checks, "_github_get", fake)
    result = github_checks.fetch_verified_pull_request_checks(
        pull_request_url=PULL_URL,
        expected_repository=REPOSITORY,
        expected_base_sha=BASE,
        expected_head_sha=HEAD,
        expected_branch=BRANCH,
    )
    return result, calls


def test_github_origin_parsing_is_limited_to_github_repo_paths():
    assert github_checks.repository_from_origin("git@github.com:Mehtama1234/Frontier-Signal-Atlas.git") == REPOSITORY
    assert github_checks.repository_from_origin("https://github.com/mehtama1234/frontier-signal-atlas.git") == REPOSITORY
    with pytest.raises(ValueError, match="github.com"):
        github_checks.repository_from_origin("https://example.org/owner/repo.git")


def test_public_pull_request_checks_are_bound_to_exact_branch_and_revisions(monkeypatch):
    result, calls = _fetch(monkeypatch, [
        _pull_request(),
        {"total_count": 2, "check_runs": [
            {"id": 1, "name": "Atlas CI", "status": "completed", "conclusion": "success",
             "html_url": "https://github.com/checks/1", "app": {"slug": "github-actions"}},
            {"id": 2, "name": "Skipped suite", "status": "completed", "conclusion": "skipped",
             "html_url": "https://github.com/checks/2", "app": None},
        ]},
        [{"id": 3, "context": "legacy status", "state": "success", "target_url": "https://github.com/status/3"}],
    ])
    assert result["conclusion"] == "success"
    assert result["repository"] == REPOSITORY
    assert result["head_sha"] == HEAD and result["base_sha"] == BASE
    assert result["check_count"] == 3
    assert [item["conclusion"] for item in result["checks"]] == ["success", "skipped", "success"]
    assert len(calls) == 3
    assert all(call.startswith("https://api.github.com/repos/") for call in calls)


@pytest.mark.parametrize(
    ("run", "status", "expected"),
    [
        ({"status": "queued", "conclusion": None}, None, "pending"),
        ({"status": "completed", "conclusion": "failure"}, None, "failure"),
        ({"status": "completed", "conclusion": "success"}, {"state": "error"}, "failure"),
    ],
)
def test_github_check_aggregate_fails_closed_on_pending_or_failed_checks(monkeypatch, run, status, expected):
    responses = [
        _pull_request(),
        {"total_count": 1, "check_runs": [{"id": 9, "name": "workflow", **run}]},
        [] if status is None else [{"id": 10, "context": "legacy", "target_url": None, **status}],
    ]
    result, _calls = _fetch(monkeypatch, responses)
    assert result["conclusion"] == expected


@pytest.mark.parametrize("pull_request", [
    _pull_request(state="closed"),
    _pull_request(head={"sha": "c" * 40, "ref": BRANCH, "repo": {"full_name": REPOSITORY}}),
    _pull_request(base={"sha": "c" * 40, "ref": "main", "repo": {"full_name": REPOSITORY}}),
    _pull_request(head={"sha": HEAD, "ref": "unrelated", "repo": {"full_name": REPOSITORY}}),
    _pull_request(head={"sha": HEAD, "ref": BRANCH, "repo": {"full_name": "other/repo"}}),
])
def test_github_check_verification_rejects_mismatched_pr_identity(monkeypatch, pull_request):
    monkeypatch.setattr(github_checks, "_github_get", lambda _url: pull_request)
    with pytest.raises(ValueError, match="does not match"):
        github_checks.fetch_verified_pull_request_checks(
            pull_request_url=PULL_URL,
            expected_repository=REPOSITORY,
            expected_base_sha=BASE,
            expected_head_sha=HEAD,
            expected_branch=BRANCH,
        )


def test_github_check_verification_refuses_truncated_results(monkeypatch):
    monkeypatch.setattr(github_checks, "_github_get", lambda _url: _pull_request())
    with pytest.raises(github_checks.GitHubChecksUnavailable, match="incomplete"):
        github_checks.fetch_verified_pull_request_checks(
            pull_request_url=PULL_URL,
            expected_repository=REPOSITORY,
            expected_base_sha=BASE,
            expected_head_sha=HEAD,
            expected_branch=BRANCH,
        )
