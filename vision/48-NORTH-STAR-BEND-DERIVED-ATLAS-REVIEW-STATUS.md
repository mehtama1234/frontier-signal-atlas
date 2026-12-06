# Bend 48 — Derive Atlas review status from the review ledger

## North Star connection

Atlas review events decide whether claims are usable. The operator view, evidence exports, and Watchlist links must report the same current decision, even when an old theme snapshot is stale.

## Gap found

The append-only `MeaningReviewRecord` ledger was authoritative for the latest decision, but `ThemeRecord.mml_json` still held mutable `review_status` and `claims_allowed` flags. Theme detail and some claim paths could therefore disagree with the event history; seeding could restore old flags, and a manually stale accepted flag could block or misreport current state.

## Change

- Stop writing review state into `ThemeRecord.mml_json` when a review is created.
- Project theme detail `review_status` and `claims_allowed` from the newest immutable Meaning Review event, with an explicit draft/denied state when no event exists.
- Gate evidence-bundle claims on the latest accepted event and a matching source SHA-256. Do not use cached review flags for authorization.
- Validate Watchlist review links against the latest event and its pinned source digest, without consulting cached flags.
- Document the projection and unchanged-schema migration behavior in `platform/SECURITY-OPERATIONS.md`.

## Acceptance and validation

- A stale denied theme snapshot cannot suppress the display or evidence authorization of a current accepted, correctly source-pinned event.
- A stale accepted theme snapshot cannot re-authorize a claim after a newer revise/reject event.
- Latest event and source digest remain the only review authorization inputs; changed source bytes invalidate the accepted claim.
- Meaning Review, Atlas, North Star, and database migration suites pass locally (19 tests).
- Hosted backend/experiment, frontend build, PostgreSQL recovery, and Playwright checks pass on `0cbd145`.
