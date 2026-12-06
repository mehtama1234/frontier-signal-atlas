# Bend 65 — Durable AgentOS run event ledger

## North-star connection

The end state requires durable AgentOS DAG execution and recovery whose decisions can be independently inspected. A mutable JSON event array was the remaining weak point in the run record: replay comparison and recovery context relied on it, but there was no per-event immutable sequence or integrity check.

## Shipped locally

- Added migration `0036_agent_run_event_ledger`, creating a tenant-bound event table with per-run sequence, canonical event JSON, previous-event hash, and event hash.
- Backfilled existing `DepartmentRun.events` in order without inventing actor attribution. Malformed legacy timelines fail the migration instead of being silently dropped.
- New runs write their initial timeline to the ledger in the same database transaction. Updates may only append; rewrites, removals, tenant changes, sequence gaps, hash mismatch, and compatibility-snapshot divergence fail closed.
- AgentOS replay comparison now reads verified ledger histories for both source and replay runs before deriving or persisting comparison evidence.
- Added migration/backfill, ordered append, immutable update, and tamper rejection coverage.

## Validation and limits

The focused migration suite passes (20 tests); the full backend and experiment suite passes (193 passed, 12 skipped); the production frontend build, clean-checkout synthetic North Star end-to-end test, and workflow/Compose YAML validation pass. Hosted workflow runs `47584905036` and `47584909165` passed Studio/backend, frontend build, PostgreSQL migration/recovery, and Playwright on `f3ac649`. App-level ORM writes enforce the append boundary, and the verifier detects database alteration when a replay comparison or verifier-origin review consumes history; direct database administrators with write access remain outside this application integrity boundary. External provider outcomes remain unverified where the platform records them as unknown.

## Remaining end-state work

This is one foundation milestone, not completion. Continue by routing all operator-facing run history and recovery decisions through ledger verification, adding PostgreSQL-specific concurrency and restore validation, and closing the remaining tenant-safe lifecycle gaps across AtlasOS, FabricOS, and AgentOS. Keep all new evidence and claims pinned and independently reviewed.
