# North Star Bend: Tenant-Scoped Operations Observability

> **Purpose:** Give each authorized workspace a trustworthy snapshot of durable AgentOS work, evidence-link coverage, and publication delivery without exposing another tenant's records or turning operational counts into product claims.

## Why this advances the North Star

AtlasOS, FabricOS, and AgentOS form a useful loop only when an operator can tell where work is waiting, whether a lease needs recovery, which verifier or budget stopped a run, and whether a candidate has a publication result. The current AgentOS telemetry covers part of this path, but the operator must combine it with proposal and evidence records manually.

This increment adds a read-only operational surface for those persisted records. Every query is scoped to the authenticated tenant, and the response contains counts and timestamps rather than raw evidence, proposal payloads, provider inputs, or error text. This makes the existing feedback loop easier to operate while keeping its privacy and evidence boundaries intact.

## Operational snapshot contract

- Require a dedicated `operations.read` capability and derive tenant ownership from the authenticated principal.
- Report queued/running/failed jobs, expired leases, oldest queued age, run outcomes, verifier failures, budget-related escalations, and provider attempt/result counts.
- Report tenant-owned watchlist proposals with no delivery report, publisher outcome counts, CI pending/success/failure counts, authenticated CI event counts, and event-digest integrity failures. Ignore unverified event contents in outcome counts.
- Report tenant candidate observation counts, source/evidence presence, association to an AgentOS plan/replay or reviewed hardware bundle, and the age of the latest observation/run and publication event.
- Do not return run IDs, proposal bodies, source excerpts, exception strings, reviewer tokens, or other tenants' counts.
- Exclude the legacy shared Meaning Review publication outbox. It has no tenant owner, so counting it in a tenant console would cross a data boundary.
- Label the response as a point-in-time operational snapshot. Queue age is not an SLO; a successful run is not a measured KPI; synthetic records are not research evidence.

## End-to-end acceptance

1. A tenant with `operations.read` can load the operations summary and Studio view; a principal without the capability is denied.
2. Synthetic alpha/beta records demonstrate that counts, provider activity, evidence links, publication failures, and latest activity are tenant-isolated.
3. The response and rendered view expose no raw observation evidence, private event text, or run/proposal identifiers.
4. Local backend tests, frontend production build, repository validation, and hosted PostgreSQL/Studio/Playwright jobs pass.

## Limits and non-goals

This view is not a metrics history, alerting system, retention policy, operator identity system, service-level objective, or production dashboard. It does not mutate jobs or proposals, repair expired leases, publish changes, or infer hardware/model performance. Metrics are computed from the current database snapshot and may be incomplete if older rows lack tenant ownership or provenance links.
