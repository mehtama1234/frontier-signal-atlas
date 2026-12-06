# Bend 56 — Tenant-local KPI outcome actor attribution

## North Star

Every newly recorded Local KPI evaluation should retain the authenticated
mapped principal in a dedicated immutable audit field, bound to the outcome
contract's evaluator identity. Tenant-scoped access and independent review
remain separate controls. Historical display labels cannot be promoted into
identity during migration.

## Repository evidence

Local KPI rules record `authored_by`; rule and outcome reviews record their
reviewers; the outcome contract includes an evaluator string in its digest.
However, `local_kpi_outcomes` has no dedicated actor column. Auditing therefore
depends on reading the contract payload rather than a typed database field.

## Acceptance

- New outcome rows store the mapped principal in `evaluated_by` and verify it
  matches the digest-pinned evaluator before returning, reviewing, or using the
  outcome in follow-up flows.
- Existing rows gain a nullable column with no actor backfill; `NULL` means
  identity is unknown.
- Outcome actor attribution is immutable with the append-only outcome row.
- Tenant scoping, idempotent request keys, and independent-review rules remain
  unchanged.
- Migration and actor/payload consistency tests cover fresh and upgraded local
  schemas; operator documentation explains legacy identity handling.
- Local and hosted Studio, PostgreSQL recovery, and Playwright validation pass.

## Status

Implementation is complete locally. The dedicated nullable column, migration, read
integrity checks, and actor-consistency and historical-null tests are in place.
The full backend suite passes (176 passed, 12 skipped), and the frontend
production build passes. Hosted workflow 47568984326 passed Studio/backend and frontend build, PostgreSQL migration/recovery, and Playwright E2E. This bend makes no claim
about identity-provider integration or retroactive knowledge of historical actors.
