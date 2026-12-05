# Bend 62 — Dedicated reviewer attribution for AgentOS Plan Review

## North Star connection

Fabric plans stay unselected until an independent human reviewer decides whether one candidate can enter the bounded local simulation path. That durable authorization must identify the authenticated principal directly, independently of a JSON contract label.

## Gap found

`AgentPlanReviewDecisionRecord` was tenant-scoped and append-only, but the approving actor existed only as `payload.reviewer_id`. The local simulation gate compared the request principal against that payload value, and the record had no dedicated actor field to distinguish a mapped principal from historical or tampered contract text.

## Change

- Add nullable `reviewed_by_actor` to the append-only decision record and set it from the authenticated `agent.approve` principal for new decisions.
- Verify the mapped actor against the contract reviewer on run detail and idempotent decision replay; unknown or mismatched actor state cannot authorize a replay.
- Return authenticated reviewer identity separately from the decision contract and expose it as a separate field on run detail.
- Migration `0034` leaves existing actor identity unknown (`NULL`) rather than trusting prior JSON labels.
- Document the migration and operator-visible behavior.

## Acceptance and validation

- A different authenticated principal from the run initiator may record a plan decision; the mapped approver is returned and persisted separately.
- Repeating the same accepted decision remains idempotent only when the mapped actor is known and agrees with the payload.
- Unknown or inconsistent mapped actor state fails closed; ORM changes and deletes to the decision remain blocked.
- Migration regression preserves the old payload with a `NULL` mapped actor.
- Focused and full backend/experiment suites pass, followed by hosted Studio/backend, PostgreSQL migration/recovery, frontend build, and Playwright validation.

## Limits

Principal IDs come from the configured reviewer credential map. They are not proof of a natural person's identity or an external identity-provider assertion. The bounded simulation still labels live hardware and KPI evidence unknown and does not authorize execution, deployment, or claims.

## Validation

The combined backend and frozen experiment suite passes (190 passed, 12
skipped). Hosted workflow `47578853011` passed Studio/backend, frontend build,
PostgreSQL migration/recovery, and Playwright E2E.
