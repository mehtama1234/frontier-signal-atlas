# Bend 67 — Database-enforced AgentOS event immutability

## North-star connection

Bend 65 made `DepartmentRun` event appends transactional and rejected ORM updates/deletes to ledger rows. Direct SQL could still change or remove a ledger event, leaving integrity dependent on every writer going through the ORM.

## Shipped locally

- Added revision `0037_agent_event_immutable` with SQLite update/delete triggers and a PostgreSQL trigger/function for the same audit boundary.
- Both database engines reject direct `UPDATE` and `DELETE` on `agent_run_events`; append inserts remain supported.
- The migration refuses unsupported dialects and is intentionally irreversible without restoring a verified backup.
- Migration coverage attempts direct SQL updates and deletions and verifies both fail, while earlier coverage proves append and historical verification still work.

## Validation and limits

The focused migration suite passes (20 tests). A disposable local PostgreSQL database also passes the full migration, stale-mirror append repair, and direct update/delete rejection checks. Hosted workflow `47588134970` passed Studio/backend, PostgreSQL migration/recovery, and full-stack Playwright on `a7fe147`. Database owners with permission to remove or disable triggers remain trusted administrators; the hash-chain verifier detects missing, reordered, or modified events when consumed. No external identity or provider evidence is inferred by this bend.

## Remaining end-state work

The PostgreSQL custom-dump round trip now restores a two-event AgentOS timeline and verifies it through the production reader (focused local PostgreSQL test: 1 passed). Continue with concurrent event append/recovery validation and the remaining tenant-safe AtlasOS ↔ FabricOS ↔ AgentOS lifecycle. This bend does not complete the persistent goal.
