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
- Tenant telemetry reports the configured cap and scoped active/queued counts.
- SQLite local tests cover the same queue eligibility behavior and document
  the single-process limit.
- Operator and security documentation describe configuration, precedence,
  migration, and limits of the local SQLite adapter.
- Local validation and hosted PostgreSQL recovery, Studio, and Playwright pass.

## Status

Selected as the next implementation bend from the open operational gaps in
`platform/backend/README.md`. Design and acceptance are recorded; implementation
has not started.
