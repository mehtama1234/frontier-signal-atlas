# Bend 66 — Verified AgentOS history reads

## North-star connection

Bend 65 made AgentOS run history append-only and hash-linked, then put replay comparison behind verification. The operator-facing run detail, telemetry, Operations summary, and event stream still read the compatibility JSON directly. A corrupted mirror could therefore be displayed or influence a gate even though the ledger was intact.

## Shipped locally

- Routed run detail, tenant telemetry, Operations summary, live event streaming, replay budget selection, plan-review decisions, KPI follow-up approval, and KPI run discovery through the tenant-bound ledger verifier.
- The replan, local KPI context, cancellation, budget, verifier-step accounting, and flywheel paths in AgentOS now check ledger history before using it to authorize, resume, or describe work.
- Integrity mismatch returns HTTP 409 on request/summary endpoints. A stream that detects corruption after it has opened emits a bounded `integrity_error` event and closes without sending later entries.
- Added tampered-history coverage for detail, telemetry, Operations summary, stream, and verifier-origin review.

## Validation and limits

Focused AgentOS, Operations, flywheel, and verifier tests pass (39 tests). The full backend and experiment suite passes (195 passed, 12 skipped). Hosted validation for this bend is pending. External administrators with direct database write access remain outside the ORM integrity boundary; the verifier detects changed or missing ledger state whenever it is consumed.

## Remaining end-state work

Continue hardening database-level immutability and cross-process append behavior, validate PostgreSQL restore and crash recovery against the ledger, and close the remaining AtlasOS ↔ FabricOS ↔ AgentOS acceptance criteria. This bend does not complete the persistent goal.
