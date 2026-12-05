# North Star Bend 52 — Shared Atlas actor attribution

## Why this bend exists

The Atlas review audit confirmed that Meaning Reviews are intentionally shared research decisions: their latest accepted state authorizes the canonical public claim, and the detached publisher writes one shared review ledger. Splitting that stream by tenant would weaken the existing governance rule and create competing snapshots of one canonical artifact.

The remaining audit gap was explicit actor attribution on the shared review and review-ledger proposal records. New Meaning Reviews already resolve an authenticated reviewer, but the schema had no dedicated field that separates mapped identity from legacy display labels. Frozen shared proposals did not record their creator at all.

## Change

- New Meaning Reviews persist the authenticated mapped principal in `created_by`, separately from the compatibility `reviewer` field.
- New review-ledger proposals persist their mapped creator in `created_by`; the creator participates in the immutable proposal digest and is returned in the verified proposal envelope.
- Review-ledger proposal creation now requires the `candidate.publish` capability so actor attribution always comes from the configured principal map.
- Migration 0028 adds nullable attribution columns. Historical reviews and proposals retain `created_by=NULL`; the migration does not infer identity from old labels or event bodies.
- The shared review stream, latest-event claim rule, global ledger snapshot, and canonical publication path remain intact.

## Evidence

- Review and publisher regressions verify mapped actor attribution, request-label spoofing resistance, digest tamper detection, and unchanged shared ledger behavior.
- Migration coverage inserts legacy rows before upgrade and verifies both actor fields remain unknown after the additive migration.
- The focused Meaning Review, ledger publisher, North Star, and database migration suites pass locally (24 tests).
- Hosted backend/Studio, PostgreSQL recovery, frontend build, and Playwright pass on `dac1838` (workflow runs `47561114656` and `47561110431`).

## Boundary

Configured principal IDs identify a credential mapping, not a natural person or organizational membership. Local demo identities do not establish independent human review. Publishing the shared ledger still requires local validation and a separately reviewed Git pull request.
