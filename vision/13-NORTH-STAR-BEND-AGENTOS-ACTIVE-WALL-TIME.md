# Bend 13 — Restart-Preserving AgentOS Active Wall-Time Budgets

> **Vision bend:** Durable work should make progress under a visible, operator-chosen execution budget. A worker restart must not grant a fresh clock, and waiting for a human decision must not consume the agent's active-work allowance.

## Why this advances the platform

AtlasOS, FabricOS, and AgentOS already preserve evidence, plans, work queues, and provider-call records across the decision loop. The remaining gap is temporal: individual provider requests have timeouts, but an AgentOS run has no total execution ceiling. Retries can therefore extend work without a stable limit.

The platform should make execution time an explicit policy, carry that policy across FabricOS and AgentOS without deriving it from simulated latency, and leave durable evidence when the allowance is exhausted. This builds the safety substrate needed for future long-running, multi-step workflows and operator scheduling. It makes no claim about production latency or provider performance.

## Budget semantics

- Every durable run has a `max_run_wall_time_seconds` policy, from 1 to 300 seconds, defaulting to 120 seconds. The selected value is part of the hash-pinned execution context. External research provider budgets also record it in version 1.2.0 of the cross-plane contract.
- The allowance measures **cumulative active worker time**. A human approval pause closes the active interval and resumes with prior usage retained. A worker crash does not close the interval: elapsed time through lease recovery counts conservatively against the same allowance.
- AgentOS checks remaining allowance before every DAG step and provider attempt. A provider request timeout is capped by the lesser of its per-request policy and the time remaining in the run.
- Exhaustion halts the run, escalates the current node, and appends a distinct `run_wall_time_budget_exhausted` event. Cancellation remains a separate cooperative stop reason.
- The request timeout passed to the HTTP client bounds client waiting according to that client's timeout behavior. The cooperative deadline does not forcibly terminate arbitrary Python code or prove a hard real-time process kill.
- Fabric accepts the value only as an explicit operator policy. Simulator estimates remain advisory and never select or widen the ceiling. Unbounded calendar time, provider tokens, and spend remain declared as unbounded.
- AgentOS run detail and Operations expose tenant-scoped configured, consumed, remaining, and exhausted state. These are stored operational observations, not an SLO.

## Evidence and completion gate

The behavior is checked with synthetic local providers and deterministic workflows: the normal path, deadline exhaustion, a delayed response, cancellation, lease recovery without timer reset, approval pause/resume, and signed Fabric-to-AgentOS value propagation. SQLite migration coverage is local; hosted PostgreSQL and Studio/E2E CI validate the shared deployment path. Real provider credentials, external identity rollout, physical hardware, and performance claims remain outside this bend.

## Follow-on frontier

This bend establishes a per-run active-time ceiling. A later bend can add tenant-wide concurrent-time quotas and budget-aware fair dispatch after queue measurements identify a real need. Any such policy must preserve this bend's explicit provenance and durable audit trail.
