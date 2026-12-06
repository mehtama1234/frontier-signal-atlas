# Bend 116 — Bounded multi-slot lab execution with renewable leases

## North-star connection

Bends 113–115 made the lab queue durable, recoverable, tenant-fair, and visible. This bend lets the operator use a small, explicit amount of parallel sandbox capacity while keeping database claims, backend consumers, and the isolated worker in agreement.

## Delivered

- Added `LAB_EXECUTION_CONCURRENCY_LIMIT`, bounded from one to two and defaulting to one. Compose forwards the same value to backend and sandbox worker.
- Backend starts one durable queue consumer per configured slot. The PostgreSQL queue coordinator lock counts unexpired `running` jobs before claiming, so competing API processes cannot exceed the configured active lease limit.
- Active claims renew every five seconds under the coordinator lock. Renewal requires the same current token and a lease that has not expired; after expiry, the claim must be recovered with a new token.
- Completion/retry paths lock the queue coordinator and remain token-fenced against stale workers.
- The dedicated worker replaces its single lock with a bounded semaphore, reports active execution count and limit, and rejects excess calls with HTTP 429.
- Compose raises only the dedicated lab worker's local resource ceiling to one CPU and 1536 MiB memory/swap so two separately limited 512 MiB sandboxes can fit. Parallelism remains opt-in.
- Operations states the configured backend lease capacity and displays worker active count/limit with tenant-private queue age/count details.

## Validation evidence

- Focused lab lifecycle, queue, Operations, worker, and Compose security tests: 41 passed; one host-dependent bubblewrap boundary test was intentionally deselected because the host lacks the required sandbox runtime.
- SQLite queue tests prove configured capacity saturation, two concurrent consumers, and heartbeat renewal through a worker run longer than the original test lease.
- PostgreSQL integration tests: four queue-focused cases passed, covering admission, token fencing, recovery, tenant fairness, and configured two-slot claims stopping at two across the coordinator lock.
- `make -C platform validate` and Docker Compose config validation pass.
- Frontend production build and all seven browser surfaces pass, including the end-to-end replan/measurement/review loop, with zero console, page, or HTTP errors.

## Limits and next gate

The default remains one active job. The maximum of two is a conservative local Compose bound, not a capacity recommendation for production. The worker still relies on privileged namespace setup and does not establish a host-level security boundary. No production throughput/fairness SLO is claimed. The next bend will add a drain mode that stops new claims, waits for bounded active sandboxes, and proves both graceful shutdown and forced process-loss recovery with operator-visible slot state.
