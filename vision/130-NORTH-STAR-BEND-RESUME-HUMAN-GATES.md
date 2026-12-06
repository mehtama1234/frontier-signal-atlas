# North Star Bend 130: Resume verified human gates in durable AgentOS runs

The research-to-MML lifecycle halted at a human gate, but its persisted work node remained `pending` while the append-only run history recorded the gate as `verifying`. The approval endpoint only accepted `verifying`, so the operator-facing gate could not be approved. Accepting a pending node alone would allow approving a gate that the run had not reached, so the endpoint now also requires a halted run and a verified `verifying` event for that exact tenant-scoped node.

The gate regression tests use a deterministic synthetic lab-check adapter. This keeps the gate and AgentOS resume lifecycle test independent from host sandbox capabilities; it is not sandbox evidence. PostgreSQL queue integration fixtures now reset durable drain state and prior jobs before testing claims and slot limits, preventing unrelated state from changing those tests' results. The direct host sandbox boundary test skips only when bubblewrap cannot launch its namespaces, and the Compose smoke job runs the boundary probe directly against the isolated worker container. Principal authentication/catalog checks stay separate from worker execution, and the worker probe reports its bounded HTTP failure detail if it cannot start.

## Validation and limits

- The human-gate resume and Fabric telemetry lifecycle tests pass with the synthetic lab-check adapter (2 passed).
- The complete PostgreSQL job-recovery module passes on a fresh PostgreSQL 16 database after applying migrations (14 passed). This includes worker claim, capacity, drain, FIFO fairness, lease recovery, and tenant-isolated replay coverage.
- `make validate` and `git diff --check` pass.
- `make test` now passes (247 passed, 23 skipped). The skips are optional PostgreSQL checks without `TEST_POSTGRES_URL` and the host sandbox boundary where nested namespaces are unavailable; the direct boundary test retains all assertions when the host can launch bubblewrap.
- Hosted Studio passed with 247 tests and 23 skips on workflow `47642411768`; the extra pass is the Compose principal/catalog regression.
- Local execution of the backup/restore suite also needs matching `pg_dump` and `pg_restore` clients; hosted CI provisions those clients before running it.
- The local Compose build could not fetch Python build dependencies because this environment's TLS interception CA is unavailable inside the Docker build. The required hosted Compose sandbox smoke remains pending.
- Hosted workflow `47643891718` passed Studio (247 passed, 23 skipped), PostgreSQL recovery, and Compose startup, health, auth, and filesystem checks. Its direct worker boundary probe again got `503: Isolated lab worker could not start`. The stderr was captured as a structured log field, but the Compose log formatter dropped that field; Bend 131 makes the bounded diagnostic part of the warning message so the next hosted run can identify the namespace/mount failure.

The gate fix preserves the human review boundary and event integrity check. Synthetic gate-test execution does not claim real sandbox isolation, hardware measurement, external source truth, or production recovery behavior.
