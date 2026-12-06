# Bend 67 — Database-enforced AgentOS event immutability

## North-star connection

Bend 65 made `DepartmentRun` event appends transactional and rejected ORM updates/deletes to ledger rows. Direct SQL could still change or remove a ledger event, leaving integrity dependent on every writer going through the ORM.

## Shipped locally

- Added revision `0037_agent_event_immutable` with SQLite update/delete triggers and a PostgreSQL trigger/function for the same audit boundary.
- Both database engines reject direct `UPDATE` and `DELETE` on `agent_run_events`; append inserts remain supported.
- The migration refuses unsupported dialects and is intentionally irreversible without restoring a verified backup.
- Migration coverage attempts direct SQL updates and deletions and verifies both fail, while earlier coverage proves append and historical verification still work.

## Validation and limits

The focused migration suite passes (20 tests). A disposable local PostgreSQL database also passes the full migration, stale-mirror append repair, and direct update/delete rejection checks. Hosted PostgreSQL migration/recovery validation is pending. Database owners with permission to remove or disable triggers remain trusted administrators; the hash-chain verifier detects missing, reordered, or modified events when consumed. No external identity or provider evidence is inferred by this bend.

## Remaining end-state work

Validate repeated append behavior under PostgreSQL concurrency and restore/recovery, then continue closing the tenant-safe AtlasOS ↔ FabricOS ↔ AgentOS lifecycle and acceptance map. This is one milestone; the persistent goal stays active.
