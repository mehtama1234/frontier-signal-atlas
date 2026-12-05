# Bend 55 — Tenant-bounded AgentOS execution

## North Star

AgentOS should preserve the shared global execution ceiling while allowing an
operator to keep one tenant from consuming the entire worker pool. Tenant
limits must be enforced durably across PostgreSQL API processes, without
breaking the existing tenant round-robin and FIFO policy. The capability is
optional so deployments without a tenant limit keep today's behavior.

## Design constraints

- The global concurrency ceiling remains authoritative and applies to all
  tenants together.
- A configured tenant ceiling is a hard maximum, clamped to the global limit.
- Saturated tenants stay queued; their oldest jobs retain FIFO order, while
  eligible tenants continue to receive fair turns.
- PostgreSQL enforcement must use durable database coordination rather than
  per-process counters. Worker crashes release execution capacity.
- The effective configured ceiling is stored in the shared scheduler row;
  enqueue paths use it to prevent a stale API process from recreating removed
  tenant slots during a rolling reduction.
- Existing SQLite mode remains explicitly single-process and exercises the
  same policy locally.
- Tenant ownership comes from the durable run/job record, never a caller's
  display label or request payload.
- Operations reports configured scope and tenant-local capacity without
  exposing other tenants' job data.
- A migration adds coordination state without inferring historical actor or
  ownership fields.

## Acceptance

- The cap is disabled by default; configured values are validated and never
  exceed the shared global ceiling in effective behavior.
- Two PostgreSQL workers cannot exceed a tenant's configured simultaneous job
  count, even when they claim independently.
- A saturated tenant does not block eligible tenants; round-robin tenant
  selection and FIFO within each tenant remain covered by regression tests.
- Recovered/expired leases and process death release or recover capacity
  without charging a tenant indefinitely.
- A stale process with a higher local setting cannot add slots above the
  persisted shared ceiling.
- Tenant telemetry reports the configured cap and scoped active/queued counts.
- SQLite local tests cover the same queue eligibility behavior and document
  the single-process limit.
- Operator and security documentation describe configuration, precedence,
  migration, and limits of the local SQLite adapter.
- Local validation and hosted PostgreSQL recovery, Studio, and Playwright pass.

## Status

Implementation and hosted validation are complete. The optional setting,
migration-backed tenant slot records and persisted policy, SQLite
saturation-skip and stale-config tests, scoped Operations fields, and operator
documentation are in place. Focused backend/Operations/migration checks pass
(21 passed); eight PostgreSQL-only cases are skipped locally without
`TEST_POSTGRES_URL`. The production frontend build and six-surface browser E2E
pass locally. Hosted workflow 47567721638 passed Studio/backend and frontend
build, PostgreSQL migration/recovery (including the cross-process tenant cap
test), and Playwright E2E. No external identity, live KPI, or provider evidence
is implied by this validation.
