# Bend 51 — Attribute frozen Watchlist proposals

## North Star connection

Atlas changes remain reviewable proposals that operators can trace from source evidence through the publishing workflow. A tenant-owned proposal must retain who selected and froze its candidate set, while the later Git review and merge remain separate approval gates.

## Gap found

`WatchlistPublicationOutboxRecord` stored tenant ownership and a frozen digest but not the mapped principal who created the proposal. Its `created_at` timestamp could not distinguish the proposal author, and request JSON must not be trusted to provide that identity.

## Change

- Add nullable `created_by` through an additive migration; historical proposals remain unknown.
- Set it from the mapped `candidate.publish` principal, return it with the tenant-scoped proposal, and include it in the immutable outbox digest.
- Extend the local proposal publisher to validate optional actor and tenant metadata as part of the digest envelope.
- Keep `created_by` separate from the payload promoted to the Atlas site, so actor attribution does not imply factual endorsement.
- Document that a mapped credential ID is not proof of a natural person or a substitute for Git review.

## Acceptance and validation

- Caller-supplied actor labels cannot override the configured principal.
- Two-tenant proposal tests retain the correct creator while filtering the other tenant's provenance.
- Tampering with creator attribution fails the outbox integrity check; ORM updates and deletes remain blocked.
- A pre-migration proposal upgrades with `created_by=NULL`; fresh and existing baseline migration tests pass.
- The detached-worktree publisher accepts the new tenant/actor envelope and validates its digest.
- Watchlist, publisher, review-ledger, migration, and North Star integration suites pass locally (32 passed).
- Hosted backend/Studio, PostgreSQL recovery, and Playwright pass on `385dc00`.
