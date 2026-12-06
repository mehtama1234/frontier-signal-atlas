# Bend 47 — Append-only shared Atlas Meaning Reviews

## North Star connection

Meaning Reviews gate whether Atlas claims can move into shared evidence and Watchlist planning. Review history must remain durable, and a later decision must supersede earlier authorization without rewriting it.

## Gap found

`MeaningReviewRecord` fed evidence bundles, Watchlist links, and ledger exports but had no ORM update/delete guards. Evidence bundle authorization searched for the latest accepted review, so an older acceptance could continue to authorize claims after a later revision.

## Change

- Make existing Meaning Review rows append-only at the ORM layer. Reversal and correction use a new review event.
- Let the newest review event govern evidence bundle claim authorization and Watchlist review links. A later revise or reject withdraws authorization from an earlier accept.
- Keep reviews shared across the research catalog; this bend does not change tenant ownership or claim that reviewer IDs are identity-provider verified.
- Preserve the existing schema. The immutability and supersession rules apply to existing database rows without a data migration.
- Document operator expectations in `platform/SECURITY-OPERATIONS.md`.

## Acceptance and validation

- ORM update and delete attempts against a persisted review fail closed.
- Accept followed by revise remains in the ledger, while the evidence bundle no longer authorizes the claim or references the superseded acceptance.
- Existing review records retain their table shape and remain readable; no schema migration is required.
- Meaning Review, review-ledger, North Star, Atlas seed/contract, and Watchlist focused suites pass locally (24 passed); migration suite passes (10 passed).
- Hosted backend/Studio, PostgreSQL recovery, and Playwright checks pass on `cefd454`.
