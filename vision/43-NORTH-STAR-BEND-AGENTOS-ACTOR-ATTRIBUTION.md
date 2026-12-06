# North Star Bend 43 — AgentOS actor attribution

> **North Star bend:** Preserve which configured principal created each AgentOS run and requested its cancellation.

## Why this bend

AgentOS runs, queue records, provider call reservations/results, and cancellations already carry tenant IDs, and mutations require authenticated capability checks. However, the durable run and cancellation records did not retain the mapped actor ID. Operators could verify that an action belonged to the tenant but could not determine which configured principal initiated it.

## Shipped slice

- New runs store `created_by` from the authenticated `agent.run` principal, and the run response/detail expose it within the tenant boundary.
- Cancellation requests store `requested_by` from the tenant-bound `agent.cancel` principal or the explicit `agentos_operator` token actor.
- Duplicate cancellation requests report the original stored actor; they do not replace attribution with the retrying principal.
- Existing records receive nullable actor fields and remain unknown. No actor is inferred from current tenant configuration or old run events.
- Configured principal IDs establish credential mapping only; external natural-person identity remains unverified.

## Validation

The focused AgentOS run, cancellation, authorization, and migration suites pass (48 tests), verifying new actor attribution, cross-tenant 404 behavior, duplicate request stability, and legacy NULL attribution. The six-surface Studio browser E2E also passes with zero console, page, or HTTP errors. Hosted backend, PostgreSQL recovery, and Playwright checks are pending before this bend is considered fully validated.

## Next acceptance

Continue the platform-wide actor-attribution audit across Atlas, FabricOS, lab operations, provider and webhook records, and remaining shared mutation routes.
