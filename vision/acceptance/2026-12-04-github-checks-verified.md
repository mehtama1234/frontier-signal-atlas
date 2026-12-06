# GitHub check snapshot verification — 2026-12-04

## Outcome

Atlas can append a `github_checks_verified` event for an already recorded publication proposal. The server reads public GitHub API data and checks that the pull request is open, unmerged, in the expected Atlas repository, on the deterministic proposal branch, and still has the exact frozen base and head commits. It then stores the bounded check-run and commit-status snapshot as `github_api_verified`, separate from curator-submitted `operator_reported` events.

The snapshot is time-scoped evidence of what GitHub's public API returned. A success result does not approve a claim, merge a pull request, authorize production writes, establish external human identity, or guarantee that checks remain successful later. API limits, network errors, oversized or incomplete results fail closed. The current adapter supports public GitHub.com repositories only.

## Verification

- Focused tests: `pytest -q platform/backend/tests/test_github_checks.py platform/backend/tests/test_review_ledger_sync.py platform/backend/tests/test_review_ledger_publisher.py` — 20 passed.
- Full backend and extraction suite: `REPOS_ROOT=/workspace /tmp/atlas-verified-env/bin/pytest -q platform/backend/tests platform/experiments/extraction-factorial-v3` — 113 passed.
- Public API smoke on draft PR [#6](https://github.com/mehtama1234/frontier-signal-atlas/pull/6): verified repository `mehtama1234/frontier-signal-atlas`, branch `codex/agentos-fail-fast-plan-verifiers`, base `153af71fc6bb07a569edf34db6e83cd0530948db`, head `7943d0b086c5da13c4c12d070161c58a356983ae`; five checks observed; aggregate `success`; observed `2026-12-04T06:48:17.930665+00:00`.
- Implementation commit: `7a6b9b3` (`Verify Atlas proposal checks with GitHub API`). In a detached worktree at that commit, installed `platform/backend` into a new `/tmp/atlas-fresh-verify-env` and ran `REPOS_ROOT=/workspace /tmp/atlas-fresh-verify-env/bin/pytest -q platform/backend/tests platform/experiments/extraction-factorial-v3` — 113 passed, one upstream Starlette/httpx deprecation warning (14.54 seconds).
- Hosted GitHub Actions for commit `7a6b9b386ab09b47a572332f32a14201b87718b5`: Validate run `47284341184` passed; CI & Pages run `47284341185` passed; Signal-Desk Studio run `47284341223` passed, including backend/frozen experiment, frontend build, and Playwright E2E.

## Scope and limits

The PR used for the public API smoke is an existing draft integration PR, not a generated review-ledger proposal. The call exercised read-only public endpoints directly; no `github_checks_verified` event was appended to an outbox proposal. Publication remains human-reviewed, and the Atlas proposal path does not merge or promote claims.
