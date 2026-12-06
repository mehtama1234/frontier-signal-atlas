# Bend 60 — Dedicated actors for extraction follow-up evidence

## North Star

Tenant-owned follow-up evidence pins and their Meaning Reviews must retain the
authenticated mapped submitter/reviewer as first-class immutable ledger fields.
Contract payload labels remain tied to those fields for new records; old rows
whose actor cannot be verified remain explicitly unknown.

## Repository evidence

`OutcomeEvidencePinRecord` and `OutcomeEvidenceMeaningReviewRecord` are
tenant-scoped and append-only, but new submitter/reviewer IDs were stored only
inside JSON payloads. The review endpoint used the payload's `submitted_by`
string to distinguish the submitter from a Meaning Reviewer. Neither ledger
had a typed actor column or a consistency check between payload identity and a
mapped principal. This was the next actor-attribution gap after the KPI actor
gate.

## Acceptance

- Migration `0032` adds nullable `submitted_by_actor` and `reviewed_by_actor`
  fields without backfilling historical payload labels.
- New pin and review writes store mapped actor IDs in both immutable fields and
  payloads; responses expose the authenticated IDs separately.
- Review and Fabric-plan gates use the dedicated fields and fail closed when a
  historical actor is unknown or payload/field identity disagrees.
- ORM update/delete guards continue to protect both ledgers and the new actor
  fields.
- Migration tests prove old actors stay `NULL`; API/ledger tests cover actor
  attribution, unknown historical actors, tamper consistency, and normal
  independent review and planning.
- Operator documentation, local validation, and hosted Studio, PostgreSQL
  recovery, and Playwright validation pass.

## Status

Implemented locally. Migration `0032` adds nullable dedicated actor fields and
leaves historical rows unknown. New pin/review writes populate the fields,
outcome reads expose authenticated actor values separately, and review/plan
gates compare the immutable fields with their contract payloads before
authorizing work. Unknown historical actors cannot satisfy new review or plan
gates. The focused extraction and migration checks pass (3 passed), and the
full backend suite passes (181 passed, 12 PostgreSQL-only skipped). The
reopened-KPI async test now polls for the persisted WorkPlan after the accepted
run request instead of racing the background worker. Hosted workflow
`47576637448` passed Studio/backend, PostgreSQL recovery, and Playwright E2E.
