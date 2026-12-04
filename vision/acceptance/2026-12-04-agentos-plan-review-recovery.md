# AgentOS deterministic plan-review recovery — 2026-12-04

This acceptance covers recovery for the local, read-only `roofline-plan-review` workflow. It does not make all AgentOS jobs restartable.

## Recovery boundary

- New plan-review runs persist the input contract with its canonical SHA-256 before scheduling execution.
- An atomic database update grants one worker a 30-second lease. A second worker cannot advance the same running plan review while that lease is live.
- `POST /api/v1/departments/runs/{id}/recover` requires the existing signed `agent:run` permission and operator or agent-service role. It only schedules a run owned by the caller's tenant, only when it is still `running`, and only when the stored snapshot matches its digest and its lease has expired.
- Recovery reloads the saved inputs and continues from already committed nodes. Repeated dispatches cannot execute a completed run again because lease acquisition also requires `status=running`.
- Recovery requests append the actor, tenant, input digest, and deterministic execution scope to run history. The snapshot is cleared after a completed run; verified node outputs remain available for replay.
- Other workflow families, non-running runs, legacy runs without a recoverable snapshot, tampered snapshots, and active leases are rejected.

## Fresh paired-checkout evidence

| Repository | Exact revision |
|---|---|
| RooflineOS | `e69b00f6206bafce7c8ec3ae4eaadb6ebcd266d0` |
| Frontier Signal Atlas / AgentOS | `a873f3dd042e6dfd3c46d0239123c44220be9234` |

Both repositories were checked out under a clean parent directory containing exactly the two canonical repository names.

- Atlas backend suite: `REPOS_ROOT=/workspace/goal-fresh-pair python -m pytest tests -q` — **153 passed**.
- RooflineOS task-evaluator tests — **3 passed**; `scripts/verify_site.py` passed.
- Paired `platform/e2e/verify_cross_repo_plan_review.py` passed with five simulated candidates, ten synthetic cases, seven AgentOS verifiers, and replay. The v2 manifest statement verified against the synthetic target allowlist; task quality remained `operator_supplied`; model/hardware identity remained unverified; receipt remained `hold`, with claims and execution disabled.
- The recovery test commits the import node, leaves an expired worker lease as an interruption fixture, closes and reopens the SQLite database through a new FastAPI lifespan, then recovers the run from the saved checkpoint. It also checks cross-tenant denial, live-lease rejection, tamper rejection, and snapshot clearing after completion.
- The database reopen is a restart simulation in the test process. It does not demonstrate recovery after killing an OS process or under a distributed production worker pool.

## Remaining operational boundary at the explicit-recovery revision

At the explicit-recovery revision above, AgentOS still scheduled work with FastAPI `BackgroundTasks`; it had no automatic stale-job scanner. The explicit lease and recovery route covered only deterministic plan review. That limitation is partially narrowed by the scanner follow-up below. It still does not provide a durable queue, cancellation, lease renewal, worker heartbeats, or recovery for provider-backed workflows. Continue to keep production writes and claims disabled until the broader identity, persistence, monitoring, rollback, and human-review gates pass.

## Automatic recovery scanner follow-up — 2026-12-04

Atlas AgentOS now starts a polling recovery worker for `roofline-plan-review` only. Every 5 seconds by default (configurable with `AGENTOS_PLAN_REVIEW_RECOVERY_INTERVAL_SECONDS`, bounded to 1–300 seconds), it finds running records that have a persisted recovery snapshot and no live lease, then resumes them through the same hash-verifying, database-leased `advance()` path used by explicit recovery. Scans examine at most 25 eligible records per interval. A successful automatic claim appends an audit event identifying the system actor, recovery origin, input digest, and read-only execution scope. The workflow remains local and deterministic, with no provider calls or external writes; the final receipt remains subject to the existing human decision gate.

- Fresh detached pair: RooflineOS `070cfc8b47ac9273ef7c5d4eeced35c7b3b42ab4`; Atlas `f08cecfd265ef28b5b992b60ec950e636a21cdfe`.
- Atlas backend suite: **154 passed**. RooflineOS task-evaluator tests: **3 passed**. Atlas `scripts/validate_all.py` passed (90/90 trend packets, 111 signals, 23/23 bet memos, 103 valid HTML pages); RooflineOS `scripts/verify_site.py` passed.
- The paired cross-repository journey passed from those clean detached checkouts: five simulated plans, ten synthetic cases, seven AgentOS verifiers, deterministic replay, v2 manifest allowlist statement verified, task quality `operator_supplied`, and `DecisionReceipt=hold` with claims and execution disabled. The auto-recovery regression separately confirms scanner resume and audit provenance.
- Fresh hosted checks on the implementation heads all passed: Atlas CI/Pages [47319602743](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47319602743), validation [47319602753](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47319602753), and Studio/Playwright [47319602739](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47319602739); RooflineOS Research [47319684720](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47319684720), RooflineOS/Signal-Desk [47319684899](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47319684899), and Platform [47319684781](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47319684781).
- A regression test reopens the API lifespan against a run with an expired lease, observes automatic resume from its committed checkpoint, and confirms audit provenance, zero provider calls/writes, snapshot cleanup, and the held receipt.
- Limitation: the scanner is an in-process periodic worker, not a durable distributed queue or separate supervisor. It only recovers the local plan-review workflow. Other workflows still use FastAPI `BackgroundTasks`; worker heartbeat/lease renewal, cancellation, and hard-kill process testing remain open.
