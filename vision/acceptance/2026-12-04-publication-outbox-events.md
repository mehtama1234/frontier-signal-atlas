# Atlas publication outbox events — 2026-12-04

## Outcome

The frozen Meaning Review proposal remains immutable. A separate append-only event stream now records publication lifecycle reports against it:

- `publication_reported` stores the deterministic branch, base revision, proposal commit, changed paths, required local validator results, and optional PR URL.
- `checks_observed` stores a later check summary tied to the PR URL and exact head SHA of a previously reported publication.
- Every event stores the authenticated Atlas curator subject and tenant, an idempotency key, a timestamp, a content digest, and `evidence_class=operator_reported`.
- Repeating an identical idempotency key returns the same event. Reusing it for different content is rejected. Event reads recompute the digest; ORM updates and deletes are rejected.
- The local publisher can append a PR outcome with explicit `--publish --record-outcome --atlas-api` flags and a signed bearer token in `ATLAS_PUBLICATION_AUTHORIZATION`. It preflights the HTTPS destination and token before publishing, blocks redirects for authenticated reports, and returns the PR details if Atlas recording fails.

The checks endpoint requires a prior publication event and matches the reported PR URL and commit. Aggregate conclusions must agree with check results. These safeguards validate structure and linkage; they do not authenticate GitHub's assertions.

## Verification

- Atlas implementation commit: `d25eb0f24eb37fe1a18e1f4763da02555aa755b3`.
- Fresh detached checkout: `/tmp/atlas-blind-review-fresh`.
- Focused publisher/outbox suite: 9 passed.
- Full backend and frozen experiment suite, from both the working checkout and fresh checkout with `REPOS_ROOT=/workspace`: 102 passed, one Starlette/httpx deprecation warning.
- The integration test calls the publisher reporter through the real FastAPI test client using a signed test token. It verifies event persistence, idempotency, exact validator set, PR/head association, authorization, and tamper detection.
- Hosted Studio backend, production build, and Playwright E2E passed in run `47282733611`; Atlas validation passed in `47282733130`; Atlas CI & Pages passed in `47282733147`.

## Limits

PR URLs and check results are signed-actor operator reports. This app does not query GitHub, verify its API response, or cryptographically prove that the reporting subject is the GitHub actor. Check reports remain an explicit curator action. No live Atlas publication was performed for this implementation, and the feature does not merge PRs or change claims. Events are application-level append-only; the digest detects row edits when read but does not make the database tamper-proof or detect deletion by a privileged database writer.
