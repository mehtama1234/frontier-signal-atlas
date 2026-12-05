# North Star Bend 52 — Tenant-isolated Meaning Reviews

## Why this bend exists

The Atlas audit found that `meaning_reviews` and review-ledger publication proposals still used one global stream. A V2 tenant could see another tenant's review history, have its theme status projected from that tenant's decision, or publish a mixed ledger snapshot. Proposal lookups and publisher event routes also treated review-ledger proposals as global. That shared state was inconsistent with the existing tenant boundaries around Watchlist evidence and downstream KPI reviews.

## Change

- Meaning Reviews now belong to the authenticated principal's configured tenant. Review creation requires `candidate.author`; listing, theme-detail projections, and EvidenceBundle authorization are tenant-aware.
- Each new review records `created_by` from the mapped bearer identity. The request body's reviewer label remains non-authoritative. Existing rows migrate to `legacy` and keep `created_by=NULL` because historical labels cannot establish mapped identity.
- Review-ledger exports and frozen proposals include only the caller's tenant's reviews. Proposal reads and delivery-event reads/writes verify tenant ownership.
- Review-ledger proposal records store `tenant_id` and `created_by`; both fields are included in the canonical outbox digest. Request-key and snapshot uniqueness is now per tenant, so tenants can safely choose the same idempotency key.
- Watchlist links accept only a Meaning Review in the current tenant, and review projections on shared theme source packets are tenant-local.
- Migration 0028 adds nullable historical actor attribution, preserves old rows under `legacy`, and rekeys publication uniqueness with additive composite indexes. It does not rewrite source packets or historical decisions.

## Evidence

- A two-tenant regression creates accept/reject decisions on the same source theme and verifies tenant-private history, projected claim authorization, export contents, proposal snapshots, same-key idempotency, and cross-tenant proposal denial.
- Migration coverage checks legacy ownership and unknown creator preservation plus composite proposal uniqueness.
- Focused Meaning Review, publisher, North Star, and migration suites are run before hosted validation.

## Remaining boundary

Configured tenant IDs represent credential mapping, not natural-person identity or organizational membership. A local demo reviewer resolves to `legacy`. A tenant must review a source packet within its own scope before that tenant's review can authorize claims. Publication still requires the detached-worktree checks and a separate human-reviewed Git pull request.
