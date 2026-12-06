# Bend 70 — Verify AgentOS history across worker recovery

## North-star connection

Bend 69 proved that simultaneous PostgreSQL appends serialize without losing events. Restart recovery also needs to preserve the event chain across a process dying after its durable job claim and a new worker taking the expired lease.

## Shipped locally

- Strengthened the PostgreSQL worker-kill recovery scenario to verify the committed `agent_job_claimed` event before recovery.
- After lease recovery, verifies the entire event history through `verified_agent_run_events`, with exactly attempts 1 and 2 recorded as claims and exactly one completion on attempt 2.
- Configured the test's unauthenticated local reviewer adapter explicitly so the scenario runs without external identity credentials; this setting is scoped to the test.

## Validation and limits

The focused PostgreSQL worker-kill/recovery test passes locally (1 passed). Hosted workflow `47590221273` passed Studio/backend, PostgreSQL recovery, and Playwright on `d60885f`, including this scenario. The test kills a worker after a durable claim and before DAG advancement; it does not simulate a power failure during the database transaction itself or an external provider's uncertain completion.

## Next acceptance

Continue the documented end-state criteria for the full source-to-reviewed-outcome loop and operator recovery procedures. The persistent goal remains active.
