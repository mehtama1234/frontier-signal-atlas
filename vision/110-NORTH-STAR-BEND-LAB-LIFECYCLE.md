# North Star Bend 110: Preserve and inspect lab execution lifecycle

Bend 109 made a busy lab worker retryable in Studio. The backend still recorded successful results only; failed requests vanished, and a process crash left no operator-visible evidence of an interrupted attempt.

## Implementation

- Added a migrated, database-enforced append-only `lab_execution_events` ledger. Every valid attempt writes a tenant-owned `running` event before calling the worker, followed by a terminal `completed`, `rejected`, `timed_out`, or `failed` event.
- Successful attempts retain the existing append-only result record and now share its execution ID with the lifecycle history.
- Added authenticated `GET /api/v1/labs/runs`, scoped to the mapped tenant. It returns recent event histories and presents a `running` attempt older than 30 seconds as `interrupted`; the underlying event is not rewritten.
- Studio displays recent lab status, timestamp, and safe failure reason. It refreshes the history after each attempt, including failures.
- The browser regression presents synthetic rejection and completion event histories and verifies both states appear in the operator view.

## Validation evidence

- Fresh E2E SQLite startup applied Alembic revision `0038_lab_execution_lifecycle` successfully.
- Focused API regression selection: 6 passed. It covers deterministic lab references, completed lifecycle events, result/history tenant isolation, rejected worker persistence, and stale-run interruption projection.
- Frontend production build/type checking passed.
- The live seven-surface browser run passed the Labs busy/retry/history assertions and Atlas assertions, then timed out later at the existing AgentOS “Approve human gate” wait. The full E2E run is therefore not green.
- The broader `test_labs_and_sweeps.py` suite also contains direct sandbox execution checks; those two checks cannot pass in this workspace because its isolated worker runtime is unavailable. The lifecycle API tests above avoid claiming that the sandbox ran.

## Limits

The supported local worker is still one synchronous process behind a process-local admission lock. These events do not create a durable queue or worker lease. A stale `running` attempt is an operator signal that the API did not record completion; it does not prove the lab process or remote side effect stopped. The ledger is tenant-scoped, but it does not yet expose worker health or provide an Operations recovery action.

## Acceptance map

- [x] Running state is durably recorded before worker execution.
- [x] Completion and safe failure outcomes are appended without updating prior events.
- [x] Tenant-scoped history exposes terminal state and presents stale running work as interrupted.
- [x] Studio displays recent attempt history after refresh and after an attempted run.
- [ ] Operations reports worker health/admission state and offers an explicit recovery workflow.
- [ ] Full seven-surface E2E suite passes, including the AgentOS human-gate flow.
- [ ] A multi-worker deployment has durable queueing and lease recovery.

The operator can now distinguish a rejected attempt from a completed result and see when the backend stopped recording progress. The persistent platform goal remains active for Operations recovery and the remaining deployment and evidence gates.
