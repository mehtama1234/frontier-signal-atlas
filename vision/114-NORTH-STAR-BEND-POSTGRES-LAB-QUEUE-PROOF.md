# Bend 114 — PostgreSQL lab queue concurrency and recovery proof

## North-star connection

Bend 113 made lab execution durable and bounded in the local lifecycle. This bend exercises the database locks and fencing against the PostgreSQL deployment target so the queue's critical concurrency claims do not rest on SQLite's process-local adapter.

## Delivered

- Added PostgreSQL integration coverage for two competing workers attempting the same durable queue: only one claims while its lease is valid.
- Proved an old worker token cannot persist a completed result after a newer claim owns the job.
- Simulated a worker process death by persisting an expired running lease; the recovery worker advances the attempt and appends a recovery lifecycle event before completion.
- Started two admissions concurrently with one tenant slot remaining; the singleton admission lock allows one submission and rejects the other with HTTP 429.
- Applied the current migrations to a disposable PostgreSQL database during local validation and dropped that database afterward.

## Validation evidence

- PostgreSQL 16 local integration tests: 2 passed.
- The tests use the repository's PostgreSQL service but a newly created uniquely named disposable database; no existing application database was modified.
- `git diff --check` and Python compilation are included before commit.

## Limits and next gate

The test proves lock/fencing behavior for this service path; it does not demonstrate hosted deployment, network partition handling, broker semantics, worker fairness, or queue-age SLOs. Jobs are globally ordered by creation time today. The next bend will add tenant-scoped oldest-job age and backlog visibility in Operations, then specify and test starvation bounds before enabling multiple production workers.
