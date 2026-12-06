# Bend 118 — Explain sandbox RPC loss and persist retry decisions

## North-star connection

Bend 117 made draining and shutdown safe. A worker call can still finish its sandbox but lose the response on the way back. Durable execution must distinguish a connection that never started from an ambiguous response, record each replay decision, and keep the operator view truthful after restart.

## Delivered

- Added migration `0042_lab_rpc_recovery` with per-job `last_failure_class` and `recovery_state`.
- The backend classifies connection establishment failures separately from read/response loss. A lost response is explicitly outcome-unknown because the sandbox may have completed.
- Local allowlisted labs use bounded at-least-once retries. A terminal attempt-limit state says the outcome may be unknown and directs the operator to inspect history; it no longer claims a retry is scheduled.
- Expired leases record the backend-loss ambiguity. A later successful run retains the previous failure class and sets `resolved_after_retry`; immutable lifecycle events preserve each queued/running/terminal decision.
- Operations lists only the authenticated tenant's queued/active/terminal recovery items, recently resolved retries, and expired leases pending reclaim, with failure class, decision, retry delay, and safe reason. The browser test checks the operator-facing ambiguity explanation.

## Validation evidence

- Focused lab lifecycle, queue, worker, Operations, and Compose security tests: 46 passed; one host-dependent bubblewrap boundary case was intentionally deselected because the host lacks the required sandbox runtime.
- Fault-injection tests cover connection error vs read timeout, bounded retry to terminal unknown outcome, bounded retry to success, and expired-lease recovery after backend loss.
- PostgreSQL integration applies the new migration and verifies claim, drain, fairness, capacity, token fencing, and lease recovery on a disposable database.
- `make -C platform validate`, Compose parsing, frontend production build, and the full seven-surface browser suite pass with zero console, page, or HTTP errors.

## Limits and next gate

Automatic at-least-once replay is safe only for these deterministic, read-only local labs. This does not promise exactly-once execution, and it does not cover arbitrary workers with external side effects. A terminal unknown job can currently be inspected but has no lineage-preserving manual replay action. The next bend will add an operator-approved replay flow with explicit duplicate-execution acknowledgement and tenant-safe audit history.
