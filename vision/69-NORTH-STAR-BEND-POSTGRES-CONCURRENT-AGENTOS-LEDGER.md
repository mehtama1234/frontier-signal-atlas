# Bend 69 — Concurrent PostgreSQL AgentOS event appends

## North-star connection

The AgentOS event ledger is now append-only and survives verified PostgreSQL backup and restore. Multiple worker or API processes can still update one durable run, so their writes must serialize without losing events or breaking the hash chain.

## Shipped locally

- Added a PostgreSQL integration fixture that starts two transactions from the same `DepartmentRun` snapshot and releases both to append simultaneously.
- Verifies both events survive, the compatibility timeline matches the ledger, and sequences remain contiguous after lock serialization.

## Validation and limits

The full local PostgreSQL backup/recovery integration file passes (5 passed), including the concurrent append case. Hosted validation is pending. This covers concurrent append behavior against PostgreSQL; broader process crash/restart acceptance remains in progress.

## Next acceptance

Run the test in hosted PostgreSQL recovery CI, then exercise a worker interruption around the append boundary and continue the remaining end-state lifecycle and operator recovery criteria. The persistent goal remains active.
