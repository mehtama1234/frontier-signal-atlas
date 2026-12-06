# Bend 113 — Durable bounded lab queue and lease recovery

## North-star connection

AtlasOS and FabricOS can produce reviewed, pinned work, but AgentOS still needs an operable execution path that survives worker restart. This bend makes allowlisted lab execution durable and inspectable while preserving the existing isolated worker boundary and the immutable event history.

## Delivered

- Added migration-backed `lab_execution_jobs` queue state and a singleton queue lease row.
- Lab submissions persist as tenant-owned `queued` jobs and return HTTP 202. The append-only `lab_execution_events` ledger records queued, running, retry, and terminal transitions.
- Admission is capped at eight active jobs per tenant and 64 globally.
- A database singleton lease serializes execution. Per-job lease tokens fence stale workers from recording a result after a later attempt has reclaimed the job.
- Expired running leases are reclaimed after process restart. Retryable worker busy/unavailable responses are bounded to three attempts; exhausted work becomes a terminal failure.
- Studio refreshes queued/running history and Operations shows queued/running attempts and worker state.

## Validation evidence

- Focused lab, Operations, and worker API tests: 21 passed; one sandbox-runtime fixture was intentionally deselected because this host does not provide a working bubblewrap worker.
- Frontend production build passed.
- The seven-surface browser suite passed with zero console, page, or HTTP errors. Its lab execution adapter is synthetic and is not evidence for sandbox isolation.
- Clean test database bootstrap applied the new migration.

## Limits and next gate

SQLite is the exercised local adapter. PostgreSQL `FOR UPDATE` semantics are implemented but need a live competing-worker and forced-restart proof. The queue does not promise fairness, cross-host scheduling SLOs, or broker-level delivery semantics. Existing worker isolation constraints still apply. The next bend will test fencing, admission, retry exhaustion, and tenant isolation against concurrent PostgreSQL workers, then add queue-age visibility and define fairness before increasing worker count.
