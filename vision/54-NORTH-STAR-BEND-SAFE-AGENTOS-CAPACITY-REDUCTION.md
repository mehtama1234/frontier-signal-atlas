# Bend 54 — Safe AgentOS capacity reduction

## North Star

AgentOS capacity must remain bounded across API processes during both increases
and reductions. Operators need to lower `AGENTOS_GLOBAL_CONCURRENCY_LIMIT`
without allowing already-running jobs to be interrupted or stale workers to
continue using capacity that the new deployment removed.

## Design

The PostgreSQL coordinator's durable lock rows are the shared capacity
authority. At startup, reconciliation inserts missing rows up to the configured
limit and deletes rows above it in one transaction. A running job holds its
coordinator row lock for the full execution, so deleting a slot in use waits
until that job releases the lock. Workers, including older instances during a
rolling deployment, select only existing rows and therefore cannot claim a
removed slot after reconciliation commits. Process death releases the row lock
through PostgreSQL and permits startup reconciliation to continue.

SQLite uses this mechanism for local configuration consistency, while its
execution gate remains process-local and is not a cross-process production
coordinator.

## Acceptance

- Increasing the configured cap provisions exactly the additional slot rows.
- Reducing the configured cap removes excess slot rows idempotently.
- PostgreSQL integration coverage holds an excess slot lock and verifies that
  reconciliation waits for the active job to release it.
- Existing databases need no schema migration; the coordinator table is
  reconciled at each application startup.
- Operator documentation explains the draining behavior and SQLite scope.
- Local migration-safe tests cover repeated increase and reduction.
- Hosted PostgreSQL recovery and application validation pass before this bend
  is marked hosted-validated.

## Validation status

**Hosted-validated on `00c2ce1` and `fab5445`.** The local migration-safe
increase/reduction suite passes (13 passed). Hosted run `47564652402` passed
Studio, PostgreSQL recovery, and Playwright against the capacity implementation.
Hosted run `47564988635` passed Studio (backend suite and frontend build) and
PostgreSQL recovery against the follow-up test commit. PostgreSQL recovery
includes the regression that holds an excess slot lock, confirms reduction
waits, then confirms reconciliation completes at the lower capacity. The
follow-up Playwright job also passed. This validates the implementation and its
drain test together across backend, PostgreSQL recovery, frontend, and browser
E2E.
