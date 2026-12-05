# North Star Bend 53 — Operations view for shared Atlas publication

## Why this bend exists

The Operations page already summarized tenant-owned Watchlist proposals and their delivery/CI events. Its security note excluded shared Meaning Review ledger proposals because those proposals have no tenant owner. Bend 52 added a mapped creator to new shared proposals, making it possible to show an operator a useful, bounded view without assigning false tenant ownership to a canonical shared artifact.

## Change

- The Operations summary counts shared ledger proposals created by the currently authenticated mapped principal.
- It summarizes delivery and CI results only for those proposal IDs and only from events recorded in the requesting tenant.
- The summary reports publisher successes/failures, CI pending/success/failure, missing tenant delivery reports, and digest integrity failures. It returns no proposal IDs, event bodies, error text, rationale, or other actors' proposal counts.
- Legacy proposals whose creator is unknown are omitted. Shared canonical review semantics and publication remain unchanged.
- Operations integrity checks now include `recorded_by` when validating publication-event digests, consistent with the Atlas serializer.
- The Studio Operations page presents this actor-scoped shared ledger panel separately from tenant-owned Watchlist publication metrics.

## Validation

- A two-tenant backend regression verifies creator scoping, same-tenant different-principal privacy, tenant-filtered events, actor-bound digest verification, redaction of private event text, and fail-closed integrity counts.
- The 22-test Operations, review-ledger, and database migration suites pass locally; `git diff --check` passes.
- The production frontend build and six-surface Studio E2E pass. Hosted backend/Studio, PostgreSQL recovery, and Playwright pass on `2b88e7f` (workflow run `47563298056`).

## Boundary

The Operations summary is a point-in-time count of durable database records. Operator-reported publisher outcomes are not independently authenticated, and authenticated CI observations are reported separately. Mapped principal IDs are configuration labels, not proof of natural-person identity.
