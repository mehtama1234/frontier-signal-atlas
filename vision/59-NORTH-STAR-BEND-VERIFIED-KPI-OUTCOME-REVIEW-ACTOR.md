# Bend 59 — Verify the KPI outcome review actor

## North Star

Independent review of a tenant-local KPI outcome must use the immutable mapped
evaluator field. Legacy payload labels remain displayable contract content, not
proof of historical identity.

## Repository evidence

Migration `0031_local_kpi_outcome_actor` intentionally leaves `evaluated_by`
NULL for historical rows, and `_local_kpi_outcome_integrity_valid` explicitly
does not infer identity from their payload. However,
`review_local_kpi_outcome` currently compares the reviewer to
`outcome.payload["evaluator"]`, which treats an unknown historical actor label
as an authenticated principal for the independent-review gate.

## Acceptance

- New review requests first verify the stored outcome digest and actor/payload
  consistency.
- The self-review check compares against the dedicated `evaluated_by` field.
- A historical outcome with unknown `evaluated_by` cannot receive a new
  independent review; the API returns a clear conflict and leaves the actor
  unknown instead of upgrading payload text into identity.
- Downstream replan, Plan Meaning Review, simulation, and measurement gates use
  the mapped actor for reviewer separation; follow-up work-plan inputs refuse
  to carry an unknown evaluator into a new AgentOS run.
- Regression coverage proves a mapped self-review is denied and an unknown
  historical actor cannot be reviewed, while a distinct mapped reviewer can
  still complete the normal flow.
- Operator guidance, full local validation, and hosted validation are updated.

## Status

Implemented locally. The outcome review route now verifies the stored outcome
digest and mapped actor consistency first, compares self-review against
`evaluated_by`, and returns 409 when migrated history has no verified evaluator.
Downstream reviewer separation uses the mapped field, and AgentOS follow-up
context refuses a new run when that identity is unknown. The focused KPI
outcome suite passes (2 passed), and the full backend suite passes (179 passed,
12 skipped). Hosted workflow 47574512768 passed Studio/backend and frontend
build, PostgreSQL migration/restart recovery, and Playwright E2E.
