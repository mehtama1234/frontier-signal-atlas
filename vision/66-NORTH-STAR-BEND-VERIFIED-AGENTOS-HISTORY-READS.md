# Bend 66 — Verified AgentOS history reads

## North-star connection

Bend 65 made AgentOS run history append-only and hash-linked, then put replay comparison behind verification. The operator-facing run detail, telemetry, Operations summary, and event stream still read the compatibility JSON directly. A corrupted mirror could therefore be displayed or influence a gate even though the ledger was intact.

## Shipped locally

- Routed run detail, tenant telemetry, Operations summary, live event streaming, replay budget selection, plan-review decisions, KPI follow-up approval, and KPI run discovery through the tenant-bound ledger verifier.
- The replan, local KPI context, cancellation, budget, verifier-step accounting, and flywheel paths in AgentOS now check ledger history before using it to authorize, resume, or describe work.
- When a compatibility JSON mirror is a valid prefix of the ledger, reads return the full verified ledger and the next append repairs the mirror from it. PostgreSQL appends lock the run row so concurrent writers serialize and preserve events.
- Integrity mismatch returns HTTP 409 on request/summary endpoints. A stream that detects corruption after it has opened emits a bounded `integrity_error` event and closes without sending later entries.
- Added tampered-history coverage for detail, telemetry, Operations summary, stream, and verifier-origin review.

## Validation and limits

Focused AgentOS, Operations, flywheel, and verifier tests pass, including a stale-mirror recovery case. The full backend and experiment suite passes (196 passed, 12 skipped). The six-surface local Playwright end-to-end flow passes with zero console, page, or network errors. Hosted workflow `47590859750` passed Studio/backend, PostgreSQL recovery, and Playwright on cumulative PR #38 commit `029cc65`. External database owners who can disable triggers remain trusted administrators; the verifier detects changed or missing ledger state whenever it is consumed.

## Remaining end-state work

Database-level immutability, PostgreSQL restore, concurrent append, and worker-kill recovery now have local and hosted coverage in Bends 67–70. Continue the remaining AtlasOS ↔ FabricOS ↔ AgentOS acceptance criteria and broader operator recovery rehearsal. This bend does not complete the persistent goal.
