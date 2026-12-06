# Bend 117 — Drain lab claims and observe active slots

## North-star connection

Bend 116 made sandbox concurrency bounded and leases renewable. Operators need a safe way to pause that durable queue before maintenance, see when running jobs finish, and let graceful shutdown wait for active work. Forced loss must still leave jobs reclaimable under the existing lease fence.

## Delivered

- Added migration `0041_lab_queue_drain` with durable `serving` / `draining` state and request attribution on the queue coordinator row.
- Added `operations.manage` authorization and tenant-independent `POST /operations/labs/drain` and `/operations/labs/resume` controls. A drain prevents new claims under the same PostgreSQL coordinator lock used for bounded admission.
- Operations shows global drain mode/completion and each requesting tenant's own active execution IDs, lab IDs, attempts, and lease expiry. It does not return other tenants' job identifiers.
- During application shutdown, the backend persists a system-owned drain before stopping queue consumers and waits for current `to_thread` sandbox calls to finish. Startup clears only a system-shutdown drain; an operator-requested pause remains until resumed.
- Extended the browser flow to use the Operations drain/resume buttons and verify the queue returns to serving mode.

## Validation evidence

- Focused lab lifecycle, queue, worker, Operations, and Compose security tests: 43 passed; one host-dependent bubblewrap boundary case was intentionally deselected because the host lacks the required sandbox runtime.
- SQLite tests prove authorized drain/resume, tenant slot redaction, claim suppression during drain, and graceful shutdown waiting for an active sandbox while the next job stays queued.
- PostgreSQL queue integration tests run against a disposable database and cover the new migration, persisted drain claim suppression/resume, concurrency cap, fair dispatch, token fencing, and expired-lease recovery.
- `make -C platform validate`, Compose parsing, and frontend production build pass.
- The full seven-surface browser suite passes, including drain/resume and the replan/measurement/review lifecycle, with zero console, page, or HTTP errors.

## Limits and next gate

The local tests do not terminate a host during an RPC write or verify a production orchestrator's termination grace period. A deliberate drain remains in effect across backend restarts until an authorized operator resumes the queue. On forced process loss, existing lease expiry and fencing still provide recovery, but a timeout around the backend-to-worker RPC can leave ambiguity about whether the worker completed before its response was lost. The next bend will inject loss at each RPC boundary and make retry decisions visible after restart.
