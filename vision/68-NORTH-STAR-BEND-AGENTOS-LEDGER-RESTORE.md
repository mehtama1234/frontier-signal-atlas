# Bend 68 — Restore-verifiable AgentOS event history

## North-star connection

Bend 65 made AgentOS run history durable and hash-linked, and Bend 67 enforced append-only writes in SQLite and PostgreSQL. The recovery story also needs verified database restores to preserve those histories as usable evidence.

## Shipped locally

- Extended the PostgreSQL custom-dump round-trip fixture with a tenant-owned AgentOS run and two events.
- Restored the dump into a fresh database, loaded the run through the ORM, and verified that `verified_agent_run_events` returns the original timeline.
- Kept the existing Alembic revision and ordinary row round-trip checks.

## Validation and limits

The focused PostgreSQL round-trip test passes against the local disposable PostgreSQL service (1 passed). Hosted Studio/backend and PostgreSQL migration/recovery checks passed on `a7fe147`; hosted full-stack Playwright was still running when recorded. This checks event history on the supported custom-dump path; it does not claim administrator-resistant backups or external identity/provider evidence.

## Next acceptance

Validate concurrent AgentOS event appends under PostgreSQL process contention and crash/restart recovery, then continue the remaining lifecycle and operator runbook criteria. The persistent goal remains active.
