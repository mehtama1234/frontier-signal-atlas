# Bend 71 — Restore and resume a durable AgentOS job

## North-star connection

Bends 68–70 validated database restore, cross-process appends, and recovery after a worker dies. Operators still lacked one rehearsal proving those capabilities compose: restore a snapshot with an expired lease, run the real recovery scheduler on the restored database, and validate the resulting history.

## Shipped locally

- Added a PostgreSQL integration test that creates a synthetic tenant run through the API and records its first durable job claim.
- Expires the lease, verifies the pre-recovery event chain, backs up the live PostgreSQL database, and restores it to a new database.
- Runs the actual AgentOS scheduler against the restored database and asserts the DAG completes on attempt 2 with a verified event chain containing both claims and one completion.
- Added a local operator procedure to the backend README: restore to a new target, verify service connectivity separately from run history, inspect tenant-bound run detail, allow the recovery poller to reclaim expired work, and preserve uncertain provider outcomes without retry.

## Validation and limits

The focused combined backup/restore integration test passes locally (1 passed); the complete local PostgreSQL backup/restore file passes (6 passed). Hosted workflow `47593978435` passed PostgreSQL recovery, Studio/backend, and Playwright on `609d750`. The test uses synthetic local identity and data and does not validate production backup retention, encryption, disaster recovery objectives, or uncertain external provider outcomes.

## Next acceptance

Validate the combined rehearsal in hosted PostgreSQL CI, then continue remaining operator recovery and full AtlasOS ↔ FabricOS ↔ AgentOS lifecycle criteria. The persistent goal remains active.
