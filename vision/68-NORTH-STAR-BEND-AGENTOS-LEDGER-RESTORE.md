# Bend 68 — Restore-verifiable AgentOS event history

## North-star connection

Bend 65 made AgentOS run history durable and hash-linked, and Bend 67 enforced append-only writes in SQLite and PostgreSQL. The recovery story also needs verified database restores to preserve those histories as usable evidence.

## Shipped locally

- Extended the PostgreSQL custom-dump round-trip fixture with a tenant-owned AgentOS run and two events.
- Restored the dump into a fresh database, loaded the run through the ORM, and verified that `verified_agent_run_events` returns the original timeline.
- Kept the existing Alembic revision and ordinary row round-trip checks.

## Validation and limits

The PostgreSQL backup/recovery integration file passes locally (5 passed). Hosted workflow `47588750513` passed Studio/backend, PostgreSQL recovery, and full-stack Playwright on `092e7c8`, including this restore check. This checks event history on the supported custom-dump path; it does not claim administrator-resistant backups or external identity/provider evidence.

## Next acceptance

Concurrent appends and worker-kill lease recovery are covered in Bends 69–70. Continue with the complete source-to-reviewed-outcome lifecycle and broader operator backup/restore procedures. The persistent goal remains active.
