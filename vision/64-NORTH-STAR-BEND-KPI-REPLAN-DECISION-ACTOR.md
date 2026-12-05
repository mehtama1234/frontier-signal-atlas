# Bend 64 — Mapped actor for reopened-KPI replan decisions

## North Star connection

Reviewed evidence must pass through independently attributable decisions as it moves from AtlasOS KPI evaluation into FabricOS planning and AgentOS execution review. A decision that accepts the replan is the first human gate on this route and must carry durable tenant-scoped actor attribution.

## Gap found

`AgentLocalKpiOutcomeReplanDecision` was stored as an immutable tenant-owned `PlatformContractRecord`, but its independent reviewer's identity was only in `reviewer_id` inside the contract JSON. That decision is the prerequisite for Fabric plan generation. Migration `0035` already provides nullable `authenticated_actor_id` on these records, but the replan-decision writer had not populated it and plan generation did not require it.

## Change

- Persist the authenticated reviewer in `PlatformContractRecord.authenticated_actor_id` for each new replan decision.
- Verify stored mapped identity against the contract label; idempotent replay requires a known matching actor.
- Require mapped replan-decision attribution before creating a Fabric plan or accepting its AgentOS DAG input, while preserving read-only inspection of legacy contract data.
- Return the authenticated reviewer separately and expose it in the tenant-local KPI listing.
- Keep existing contract JSON and hashes unchanged. Historical decision actor fields stay `NULL`, and unknown attribution cannot authorize planning.
- Document the behavior in the backend operator README.

## Acceptance and validation

- New decision writes persist actor attribution and idempotent replay returns it separately.
- Fabric plan generation returns 409 and AgentOS DAG input is rejected when the accepted decision's mapped actor is unknown or inconsistent.
- KPI listing exposes mapped decision reviewer separately from contract text.
- Historical and cross-tenant records remain isolated; contracts remain append-only.
- Focused KPI/migration suites pass (20 passed); the full backend/experiment suite passes (191 passed, 12 skipped), and the frontend production build passes.
- Persisted full-stack Playwright coverage checks that Operations displays mapped actors for the replan decision, plan meaning review, simulation authorization, and measurement authorization.
- Hosted workflows `47582421215` and `47582426008` passed Studio/backend and frozen experiments, frontend production build, PostgreSQL 16 migration/restart recovery, and full-stack Playwright E2E.

## Limits

Mapped principal IDs identify the configured application principal, not a natural person or external identity-provider assertion. This gate grants permission to generate an unselected local simulated plan only; it does not authorize simulation, deployment, execution, or claims.

## Hosted validation

Implementation commit `9f2eaae` passed hosted workflows `47582421215` and `47582426008` on cumulative draft PR #38. The persistent end-state goal remains active.
