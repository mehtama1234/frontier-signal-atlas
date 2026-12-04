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
- Limitation: the scanner is an in-process periodic worker, not a durable distributed queue or separate supervisor. It only recovers the local plan-review workflow. Other workflows still use FastAPI `BackgroundTasks`; worker heartbeat/lease renewal and distributed-worker proof remain open. A later separate-process hard-crash proof is recorded below.

## Cooperative cancellation follow-up — 2026-12-04

Atlas AgentOS now accepts tenant-scoped cancellation requests for the deterministic, read-only `roofline-plan-review` workflow only. The request records its signed subject and timestamp in dedicated persisted columns, then the worker observes it between verifier steps. The current verifier may finish; cancellation is cooperative and does not interrupt an in-flight step. A compare-and-set finalization makes a request accepted before completion win the terminal-state race. The run becomes `cancelled`, remaining verifier nodes become `skipped`, and the platform `ExperimentRun` is `aborted`; the `DecisionReceipt` remains `hold` with claims and execution disabled.

- Implementation revision: Atlas `63082a75f481e0aa7fcc37f68aba52d742342ca4`; paired RooflineOS reference revision: `d79a1abf058709f369e0eda40ed8aa224f1c3128`.
- Regression coverage checks tenant denial, request provenance before worker acknowledgement, cancellation during a verifier, cancellation racing the final verifier, non-authorizing receipt state, and idempotent schema migration. `REPOS_ROOT=/workspace python -m pytest platform/backend/tests/test_schema_migrations.py platform/backend/tests/test_agent_verifier_gates.py -q` passed: **71 passed**. `git diff --check` passed.
- A follow-up at Atlas `5bc78c3e6d02881b08c8d564fabc7b3c6845a2ed` makes the AgentOS SSE stream emit `settled` for a cancelled run; the same 71-test suite asserts the terminal event.
- Hosted checks on the SSE follow-up commit passed: CI and GitHub Pages [47345437054](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47345437054), validation [47345437225](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47345437225), and Signal-Desk Studio including Playwright [47345436987](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47345436987).
- This is a narrow cooperative stop seam, not a durable queue, worker heartbeat, hard process cancellation, provider-request interruption, or cancellation support for other blueprints.
- Hosted checks passed on Atlas implementation revision `63082a75f481e0aa7fcc37f68aba52d742342ca4`: CI and GitHub Pages [47343829325](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47343829325), validation [47343829332](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47343829332), and Signal-Desk Studio [47343829424](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47343829424). Paired RooflineOS reference revision `d79a1abf058709f369e0eda40ed8aa224f1c3128` passed Research [47341201177](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47341201177), Platform [47341201457](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47341201457), and RooflineOS & Signal-Desk [47341201327](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47341201327).

## Separate-process crash recovery proof — 2026-12-04

The new [`verify_agentos_process_restart.py`](../../platform/e2e/verify_agentos_process_restart.py) check exercises the automatic recovery boundary with two separate Uvicorn operating-system processes and one persistent SQLite database. The first process is terminated with `os._exit(73)` immediately after the `import_plan` verifier output is committed. The second process starts the real FastAPI lifespan and recovery scanner, resumes from that checkpoint, and reaches a completed read-only plan review.

- Fresh paired checkout: Atlas `9982dbe60b229a84ea9f9a50737ca52bde291581`; RooflineOS `d79a1abf058709f369e0eda40ed8aa224f1c3128`.
- Command: `PYTHONPATH=/workspace/fresh-process-pair-9982dbe/frontier-signal-atlas/platform/backend python /workspace/fresh-process-pair-9982dbe/frontier-signal-atlas/platform/e2e/verify_agentos_process_restart.py` — **passed** from the clean paired checkout. The script builds its own source-pinned contract input from repository fixtures and requires no test-suite imports.
- The persisted recovery event identifies `startup_scanner`; execution recorded zero provider calls and zero external writes. The resulting `DecisionReceipt` is `hold`, `claims_allowed=false`, and the final verifier output has `execution_authorized=false`.
- The test leaves the persisted lease untouched and waits for its configured 30-second expiry before starting the second process. It demonstrates natural lease expiry after a server crash, but does not prove recovery under a distributed worker pool.
- Hosted checks passed on implementation revision Atlas `9982dbe60b229a84ea9f9a50737ca52bde291581`: validation [47347651003](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47347651003), CI and GitHub Pages [47347650965](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47347650965), and Studio including Playwright [47347651014](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47347651014).

## AgentOS Studio plan-review launch — 2026-12-04

The `/agents` surface now accepts a MissionSpec, PlanBundle, and EvidenceBundle list for the deterministic `roofline-plan-review` blueprint. It checks that the JSON parses and contains the contract sections, then relies on the existing AgentOS schema/provenance verifiers for contract acceptance. The surface identifies this workflow as local and read-only, removes the test-failure injection control for this blueprint, and makes no claim of deployment or task success. The same Playwright journey still launches and approves the research workflow, then starts this plan review through the UI and verifies the held, non-authorizing receipt through the API.

- Fresh paired checkout: Atlas `230c2816bf1425c1b0ff3d4e794202036eff7f67`; RooflineOS `d79a1abf058709f369e0eda40ed8aa224f1c3128`.
- From the Atlas frontend, `npm ci && npm run build` passed. `python /workspace/fresh-studio-plan-230c281/frontier-signal-atlas/platform/e2e/test_studio_v4_e2e.py` passed from the clean pair: all five Studio surfaces passed; `/agents` launched both workflows; console errors, page errors, and HTTP errors were all zero.
- Hosted checks passed on Atlas implementation revision `230c2816bf1425c1b0ff3d4e794202036eff7f67`: validation [47349015300](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47349015300), CI and GitHub Pages [47349015308](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47349015308), and Studio/Playwright [47349015392](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47349015392).
- This is a manual JSON handoff into AgentOS. It does not yet discover evidence or plans from Atlas/Fabric, and it does not authorize deployment. The receipt remains `hold`, `claims_allowed=false`, and `execution_authorized=false`.

## Atlas evidence selection in AgentOS Studio — 2026-12-04

The plan-review form now lists Atlas packets and fetches the selected packet through Atlas's source-pinned `EvidenceBundle` export. Studio shows the exact source reference, SHA-256, source revision kind and revision, review status, claim state, claim text, and disproof test. On launch, the exact fetched bundle replaces the pasted bundle payload. The MissionSpec must reference that bundle ID; AgentOS still runs the full contract/provenance verifiers, including the PlanBundle evidence digest. This prevents a stale or unrelated pasted bundle from being treated as the selected Atlas source.

- Fresh paired checkout: Atlas `bed65a09799e2ff6e98f322ae586e507027b8af5`; RooflineOS `d79a1abf058709f369e0eda40ed8aa224f1c3128`.
- From Atlas `platform/frontend`, `npm ci && npm run build` passed. `python /workspace/fresh-atlas-discovery-bed65a0/frontier-signal-atlas/platform/e2e/test_studio_v4_e2e.py` passed all five Studio surfaces from the clean pair. It fetched a real local Atlas evidence export, used its exact bytes-derived bundle in the AgentOS run, and verified the resulting held receipt; console errors, page errors, and HTTP errors were zero.
- Hosted checks passed on Atlas implementation revision `bed65a09799e2ff6e98f322ae586e507027b8af5`: validation [47350923269](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47350923269), CI and GitHub Pages [47350922845](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47350922845), and Studio/Playwright [47350922868](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47350922868).
- The MissionSpec and Roofline PlanBundle still arrive as manually supplied JSON. The Studio does not yet authenticate a RooflineOS service call or discover a compiled PlanBundle. No deployment authority is added; the receipt remains `hold`, `claims_allowed=false`, and `execution_authorized=false`.
