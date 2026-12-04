# Signal-Desk OS: North Star Review and End-to-End Roadmap

> **Purpose:** Turn the three North Star documents into a buildable, evidence-led sequence for AtlasOS ↔ FabricOS ↔ AgentOS. This is an execution plan, not a claim that the future capabilities or targets below already exist.

## Executive direction

Build Signal-Desk as a **reviewable decision and execution loop** whose durable outputs remain inspectable in Git:

1. **AtlasOS** keeps evidence, claims, watchlist observations, and human decisions linked to source revisions and hashes.
2. **FabricOS** estimates resource plans and reports what assumptions produced them. Its plans are advisory until measured against a named runtime and hardware profile.
3. **AgentOS** executes bounded work against an immutable input snapshot, verifies artifacts, and records model, budget, tool, and evidence provenance.
4. The loop proposes changes back to AtlasOS. A person reviews consequential claim promotions and repository changes before they become published knowledge.

The governing rule is: **simulation, replay, and hardware measurement are separate evidence classes**. A result cannot silently move from one class to another. A green test suite proves software behavior under the test setup; it does not prove a production SLO, hardware speedup, forecast, or investment outcome.

## Review of the current North Star

The existing vision has a coherent product shape: a falsifiable knowledge atlas, a resource planning fabric, and verifier-gated agent workflows share one feedback loop. The repository already contains useful vertical slices across all three systems, including source-pinned trend packets, deterministic lab simulations, review records, watchlist evaluations, cluster planning, model routing, DAG gates, and telemetry.

The current gap is **operational closure and evidence maturity**, not a missing fourth product. Several documents describe future services and numerical outcome targets as if they were near-term specifications. Before pursuing those targets, the platform needs to prove that it can safely persist, replay, audit, and publish a complete decision cycle. The sequence below makes those boundaries explicit.

### Repository review snapshot — 2026-12-04

The review snapshot was captured from `mehtama1234/frontier-signal-atlas`, branch `codex/north-star-phases-1-3`, at commit `c76806ed94f18129a541721da2322b726e2cd5e2`. Draft PR [#5](https://github.com/mehtama1234/frontier-signal-atlas/pull/5) is the review and publication boundary; it must remain a draft until a human reviews it. The hosted checks on the subsequent review-doc commit passed repository validation, Studio backend and measurement checks, PostgreSQL recovery, and full-stack Playwright E2E. The Pages deployment job is intentionally skipped by workflow policy, so green CI does not assert that a deployment occurred.

This is a coherent, evidence-led product direction: Atlas owns claims and review history; Fabric makes explicit, advisory plans; AgentOS performs bounded, verifier-gated work; and repository publication remains a human-reviewed proposal. The existing code has meaningful vertical slices and durable records across these planes. The most important remaining work is to close the path between them with a fresh-checkout demonstration and to operationalize identity, webhook delivery, storage, scheduling, and measurement. Do not expand aspirational performance numbers into product claims without reproducible evidence.

Immediate priorities are: (1) persist a structural link from successful AgentOS run/replay receipts to candidate observations and publication snapshots, then rehearse actual proposal-branch PR creation without auto-merging; (2) validate the PostgreSQL migration/deployment path and configure authenticated CI-event ingestion; (3) define identity, role, tenant, retention, and operator ownership before real-user rollout; (4) add broker-backed scheduling and cross-tenant fairness only with measurable queue/operational requirements; and (5) run the existing hardware harness on an attested physical host after independent corpus/protocol review. The current workspace has no `nvidia-smi`, llama.cpp executable, GGUF weights, or physical accelerator, so hardware performance remains unknown and is not a local task that can be honestly completed here.

The supplied handoff's CI-only watchlist seed failure is resolved in the current tree: E2E seeds isolated data independently of private sibling repositories, and the latest hosted Playwright job passes. The old handoff's 31-repository course harvest and private `salp-letter-5` material are outside this checkout's verified evidence; public claims must continue to exclude private raw source material.

### Implemented baseline observed in this repository

- Atlas has seeded research records, watchlist evaluation, Meaning Review records, and a review-ledger export endpoint.
- EvidenceBundle source provenance now identifies the exact last Git commit when the MML file bytes match a clean committed file, or emits a content-addressed `worktree:<sha256>` snapshot when they do not. The producer revision is pinned the same way. This identifies the packet and adapter bytes read by this checkout; it does not independently verify upstream claims or the truth of the packet.
- Fabric has deterministic roofline, speculative, KL-guard, and cluster-plan calculations. The cluster response exposes simulated RL rollout planning context with explicit units; it is not an AgentOS execution budget and does not bound provider calls, tokens, wall time, or spend.
- AgentOS has persistent-in-database DAG runs, verifier gates, a model router, a human meaning-review gate, and telemetry including watchlist audit events and shadow outcome records.
- AgentOS now has a `roofline-plan-review` blueprint that accepts a MissionSpec, source-pinned EvidenceBundles, and a RooflineOS PlanBundle. Independent local verifiers recompute canonical digests, check candidate bounds, and require the plan to remain simulated, unselected, and non-executable. The path caps payload size at 1 MiB, verifier attempts (including retries) at five per run, active advance time at ten seconds, provider calls at zero, and external writes at zero. Verifier failures after launch retain the supplied payload in run history for inspection.
- Backend schema creation now uses Alembic revisions at startup. Fresh databases upgrade before seeding; an existing unversioned database fails closed until `python -m app.db.migrations stamp-existing` verifies the frozen table/column baseline, stamps it, and applies new revisions. SQLite upgrade paths are tested; the PostgreSQL deployment path still needs validation.
- AgentOS DAG launches persist a hash-pinned execution context and lease row in `agent_run_jobs`. Startup recovery resumes deterministic work after queued or expired leases, quarantines legacy running rows without contexts, and escalates instead of repeating external provider calls whose output checkpoint is uncertain. Replay comparisons are durable and idempotent. Each API process uses a bounded worker semaphore, and PostgreSQL workers hold one coordinator slot for each active job across the shared database; SQLite enforces the process-local cap. PostgreSQL process-kill recovery is covered in CI. The default cap remains one, but `AGENTOS_GLOBAL_CONCURRENCY_LIMIT` configures shared capacity from 1 to 64. The database queue selects the oldest waiting job first with a stable run-ID tie-break; it is still polling-based and does not provide cross-tenant fairness.
- AgentOS plan-review runs persist schema-validated `ExecutionPlan`, `ExperimentRun`, and `DecisionReceipt` records in dedicated application-level append-only contract rows, with content hashes checked on read. HTTP review-ledger export is now a read-only proposal response; repository-file materialization stays outside the API process.
- The shared schema includes `ExecutionPlan`, `AgentProviderBudget`, and the version 1.1.0 `FabricAgentBudget`. The read-only plan-review workflow records its exact input, verifier-step, per-advance time, provider-call, and external-write hard ceilings with workflow-policy provenance; it remains approval-required, provider-free, and non-executable. External research runs use a persisted, hash-checked provider-call budget contract enforced before every provider call. A Fabric plan can carry an explicit operator-supplied call ceiling into that contract; simulator estimates never determine the ceiling. Fabric offers now use an HMAC signed envelope when `FABRIC_AGENT_BUDGET_HMAC_SECRET` is configured; this proves service-secret possession, not individual operator identity. Other workflow budgets and identity-backed authorization remain future work.
- Meaning Review ledger proposals are persisted in an append-only outbox with source review IDs, frozen payload, payload/snapshot/record digests, target base revision, and idempotency checks. `scripts/publish_review_ledger_proposal.py` validates in a disposable worktree by default; explicit `--publish` creates or reuses a deterministic proposal branch and opens/reuses a PR without merging. Publication events retain operator-reported publisher results separately from CI results received through an HMAC-authenticated GitHub `workflow_run` webhook. CI events bind to the allowlisted repository, known PR URL, published proposal snapshot, and exact published commit SHA. Webhook ingestion remains disabled until its secret and repository are configured.
- A validated `roofline-plan-review` run can be replayed from its persisted MissionSpec/EvidenceBundle/PlanBundle snapshot into a new run; the replay records its source run and input digest, compares canonical per-node output hashes and gate statuses, and records verifier-step/provider-call/write comparisons. Wall time is explicitly unavailable because it is not currently recorded. The original run history remains unchanged. Replay support is limited to this local deterministic workflow.
- Watchlist evaluation now stores application-level append-only, operator-supplied candidate observations with numeric value, unit, evidence note, source URL, evaluator label, timestamp, and `candidate_unverified` state. It does not change the signal’s current status; authenticated review and publication of an accepted status remain future work.
- External model routing is limited to an explicitly selected research workflow with caller-supplied source text capped at 16 KiB and the rendered prompt capped at 32 KiB; each extraction attempt permits at most two provider calls, and the workflow’s single extract step and one retry cap the run at four calls. Each request uses a 10-second HTTP timeout setting, which is not a strict total wall-time guarantee. Roofline plan review rejects external routing and remains local-only.
- An external research run can use a caller-supplied `max_provider_calls_per_run` from one through four (default four), or a version 1.1.0 Fabric budget offer with the same cap. The budget event records caller/default/Fabric-policy provenance, unit, per-run scope, hard-ceiling class, enforcement point, per-request timeout scope, measured elapsed-time source, and the unbounded token, total wall-time, and spend resources. Each provider-call attempt is appended before network I/O, and budget exhaustion escalates without retry. Returned/raised status and client-monotonic elapsed time are appended per call; failure to persist either audit event escalates instead of falling back or retrying. Each request has a 10-second timeout setting, but the system does not enforce total run wall time or infer token or spend budgets from Fabric simulation estimates.
- `platform/backend/tests/test_north_star_end_to_end.py` exercises a fresh synthetic source repo without sibling/private checkout data: it hash-pins a draft EvidenceBundle, records an authenticated test reviewer decision, publishes that review into a proposal snapshot, emits a candidate observation, generates explicitly simulated Fabric alternatives, runs and replays the bounded AgentOS plan-review DAG, validates both proposal types and regenerates the site in disposable worktrees, then records append-only operator-reported validation receipts. It never promotes the watchlist status. This is an API integration test with synthetic reviewer credentials; it is not proof of a live identity provider, a real external source, a physical measurement, a persisted successful-run-to-observation link, or successful GitHub PR creation. The previously described `platform/e2e/verify_cross_repo_plan_review.py` does not exist in this repository. A live deployment rehearsal and actual proposal-branch PR creation remain open.
- The studio exposes `/atlas`, `/fabric`, and `/agents`, with local E2E coverage intended to exercise the main workflows.
- Static site generation and validation produce a reviewable GitHub Pages artifact from repository data.
- The clean-checkout synthetic integration at `platform/backend/tests/test_north_star_end_to_end.py` verifies source, review, candidate, plan, run/replay, proposal, regenerated site hashes, and publication-event records in one sequence. Some references remain test-level rather than a durable cross-plane join: successful AgentOS runs do not yet attach to the candidate observation or proposal. It does not push a proposal branch or create an additional PR.

These are useful foundations. The plan-review blueprint verifies a handoff, and the external research workflow can enforce an explicit operator call ceiling passed through FabricOS. There is no mapping from Fabric simulation estimates to provider calls, tokens, wall time, or spend, and the transferred offer is not authenticated. The system does not authorize deployment or certify human identity. Consequential review writes now use deployment-provisioned reviewer bearer tokens and record the mapped reviewer ID; this authenticates token possession, not a verified person or external identity-provider account. The Studio accepts the token in memory and uses it for review writes; a secure identity-provider login flow and full human promotion approval remain open. Automatic watchlist changes are not based on observed real-world KPIs, and no current model result establishes physical hardware performance. Re-check these statements against code and tests when each phase starts; this document records the current handoff baseline, not a permanent certification.

## Product contract and invariants

Every end-to-end run should carry an immutable `RunManifest` (or equivalent) that records:

- input repository revision(s), source paths, and content hashes;
- Atlas claim/watchlist snapshot IDs and human review state;
- Fabric plan inputs, assumptions, chosen budget, and simulator or hardware evidence class;
- AgentOS blueprint revision, model/provider identity, prompts or prompt-template revision, tool versions, verifier results, retry counts, and final artifact hashes;
- any human approvals, edits, and publication commit or pull request identifiers.

The implementation may evolve the data model, but it must preserve these rules:

- Unreviewed claims stay `draft_awaiting_meaning_review` with `claims_allowed: false`.
- A numeric claim must point to evidence and state its scope; missing evidence is `unknown`, not a guessed value.
- A simulation/replay result is labeled as such in storage, API responses, and UI. Hardware results include enough environment metadata to reproduce or qualify them.
- No agent can grant its own human approval. Automated outputs may recommend changes; explicitly authorized people approve promotions and publication.
- Retrying or replaying a run is idempotent with respect to durable ledger writes. The system records new attempts rather than overwriting history.
- External execution has bounded time, token, and tool budgets; a verifier failure stops or escalates work instead of silently bypassing the gate.
- Private source material remains outside public repositories. Public artifacts contain only permitted derived claims with provenance and review status.

## Delivery sequence

### Phase 0 — Establish a trustworthy baseline

**Outcome:** A reproducible checkout and CI baseline with the current demo paths passing.

- Keep backend, frontend, static-site, and browser E2E checks in CI, each reporting its own result.
- Make E2E fixtures independent of private repositories. Seed the isolated test database with a clearly labeled fallback only when the watchlist is empty.
- Ensure clean-checkout setup, seed behavior, and generated-file changes are documented. Test fixtures must not be mistaken for real Atlas evidence.
- Fix failures exposed by the baseline rather than weakening assertions.

**Acceptance:** A fresh public checkout can install dependencies, seed local data without private files, run the documented validators and tests, build the frontend, and execute the browser flow. CI logs identify any unavailable optional/private data explicitly.

**Implemented increment:** The public GitHub Actions checkout at commit `60cb7d05b798a4a861d74443d30876d0b419b9ad` passed the repository validator, Studio backend and measurement checks, frontend build, and full-stack Playwright E2E. The [Studio workflow](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47264697662), [repository validation](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47264697717), and [Pages workflow](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47264697751) provide the current clean-checkout baseline. These checks establish software behavior in CI; hardware performance and production readiness remain separate evidence requirements.

### Phase 1 — Make the evidence loop durable and auditable

**Outcome:** Each review and evaluation has stable identity, a complete history, and a reproducible export.

- Define canonical IDs and revision/hash fields for claims, watchlist signals, observations, Meaning Reviews, evaluations, DAG runs, Fabric plans, and artifacts.
- Maintain the versioned cross-plane interchange contracts in `contracts/platform/v1/`: `EvidenceBundle`, `MissionSpec`, `PlanBundle`, `ExecutionPlan`, `FabricAgentBudget`, `AgentProviderBudget`, `ExperimentRun`, and `DecisionReceipt`. Atlas owns the canonical JSON Schema; application models stay local and are checked against this contract in both repositories.
- Add database migrations and explicit transaction boundaries; keep SQLite as a supported local/test option if useful, while validating the production storage path separately.
- Store append-only review/evaluation events. Derive current status from history so corrections do not erase prior decisions.
- Export a deterministic ledger with schema/version metadata, source hashes, review provenance, and validation errors. Detect drift between DB state and repository state.
- Add an outbox or equivalent durable queue for publication requests so a process restart cannot lose an accepted export.

**Acceptance:** Replaying an export yields the same serialized artifact for the same input revision; conflicting changes are surfaced; histories preserve who/what changed a status and why; validators reject missing or mismatched evidence pins.

### Phase 2 — Publish through Git with a human merge gate

**Outcome:** Accepted reviews and watchlist updates can create a reviewable repository change and regenerated static site.

- Turn `export-ledger` into a **proposal** workflow: produce a branch or patch, run ledger validation and site generation, and open or update a pull request. Do not write directly to `main` or auto-merge.
- Record the source database snapshot, target base commit, generated file hashes, CI status, and PR URL with the publication request.
- Make requests idempotent; repeated requests for the same snapshot update the existing proposal rather than create duplicate history.
- Treat watchlist evaluation as an observation with a timestamp, source, unit, and evidence attachment. Status changes create a proposed data change and are reviewable in the same way.
- Define conflict behavior for a stale base branch and for concurrent human edits. Never silently overwrite a newer repository revision.

**Implemented increment:** Meaning Reviews and watchlist observations can be frozen into idempotent, hash-checked database outbox proposals tied to a Git base revision. Watchlist candidate exports contain source links, units, timestamps, evaluator labels, and evidence hashes while leaving raw evidence text and notes in the database. The static watchlist labels merged observations as candidates and says they do not change canonical status. `scripts/publish_review_ledger_proposal.py` validates a frozen proposal in a detached worktree, validates the ledger and generated site, restricts staged changes to the selected Atlas artifact plus `site/`, and only pushes/opens a PR with explicit `--publish`; it never merges. Stale-base checks reject publication. Publisher reports now include per-file hashes and can be appended through `POST /api/v1/atlas/publication/{artifact_type}/{proposal_id}/events` using `--report-url`; event IDs are idempotent, event payloads are digest-checked, and proposal snapshot/base mismatches fail. Reports state `operator_reported_publisher_result`; they are not independent GitHub attestations. CI status can be appended with a distinct report key and observation timestamp. A local watchlist proposal dry run has passed; no externally published watchlist candidate PR has been created. Authentication and trusted CI ingestion remain open.

**Trusted CI ingestion increment:** `POST /api/v1/atlas/webhooks/github/workflow-run` validates the GitHub SHA-256 webhook signature, configured repository, pull-request trigger, publisher-recorded PR URL and proposal snapshot, and exact published head commit before it appends a digest-checked, idempotent CI event. CI events have a separate `github_hmac_authenticated_workflow_run` provenance label and preserve the raw workflow conclusion. Manual `--report-url` CI values remain operator-reported. Configure `GITHUB_WEBHOOK_SECRET` and `GITHUB_WEBHOOK_REPOSITORY` to enable ingestion; the running environment has no secret configured, so the endpoint currently fails closed.

**Acceptance:** An authorized human decision can produce a validated PR; the PR diff contains only the intended ledger/watchlist and regenerated site changes; required validators run; merge remains a human action; the resulting commit is traceable from the original review/evaluation.

### Phase 3 — Close the AtlasOS ↔ FabricOS ↔ AgentOS control loop

**Outcome:** Atlas context and Fabric resource budgets shape bounded AgentOS runs, and run outcomes produce reviewable Atlas candidates.

- Extend the versioned `ExecutionPlan` from its current read-only plan-review scope to workflow-specific hard ceilings, stop/escalation rules, model/provider constraints, and authenticated approvals. Enforce the same persisted contract values at each execution boundary.
- Connect Fabric to ModelRouter only through an explicit, validated budget offer in that contract. The supported provider-call ceiling is supplied by operator policy; a planner's throughput, rollout-token, GPU-memory, and latency quantities have different units and workload semantics and are not interchangeable with provider token, call, wall-time, or spend ceilings. If a plan cannot supply a budget for the selected workflow, require a separately declared operator policy or stop/escalate. Never synthesize a token budget from an unrelated throughput estimate.
- Make each budget name its resource, unit, scope, enforcement point, provenance, and whether it is estimated or a hard ceiling. The router reports the plan and budget versions and enforces only hard ceilings it can measure; estimated Fabric values remain planning context until a supported adapter proves the mapping.
- Keep separate budgets for deterministic local verification and external model execution. For example, the read-only Roofline plan-review DAG's current step/time/provider-call/write limits do not imply a valid budget for research extraction or a production serving run.
- Keep actual observed resource use separate from estimates. Record variance and failed/aborted attempts; do not feed estimates back as measurements.
- Have `2027-watchlist-audit` produce evidence-linked **candidate** observations. Promotion to confirmed/falsified status requires a configured deterministic rule or human review; an agent summary alone cannot change truth status.
- Link reopened DecisionOutcomes to the originating observation and record what additional evidence would resolve the reopening.
- Add replay tooling that reruns a workflow from a recorded input snapshot and compares outputs, gate results, and resource use.

**Implemented increment:** AgentOS verifier failures attach to a DecisionRun only when launch names that specific run and it has a signed review; the system no longer selects the newest unrelated DecisionRun. A linked shadow outcome records a stable reference to the failing AgentOS run/node/attempt and states the evidence needed to close the reopening. Its origin digest and a later reviewer reopening use the same canonical verifier-event snapshot; changed run history is rejected against the original outcome digest. Manual reopened outcomes must identify a case in that DecisionRun, a stored Atlas watchlist observation, or an AgentOS verifier alert from a run explicitly linked to that DecisionRun; the API resolves and hashes the referenced snapshot and requires a concrete additional-evidence condition. Without an explicit decision link, the failure remains an AgentOS flywheel alert and does not mutate a DecisionRun outcome ledger.

**Budget enforcement increment:** The `roofline-plan-review` verifier-step ceiling is now enforced against actual verifier attempts, including retries. The shared ExecutionPlan classifies the ceiling as a per-run hard budget. Exhausting the ceiling before a retry escalates the current node and records an incomplete receipt instead of silently spending an extra verifier attempt.

**External provider budget increment:** External research runs now persist a versioned `AgentProviderBudget` contract with resource, unit, run scope, caller/default provenance, hard-ceiling classification, enforcement point, request limits, and explicit unbounded token, total wall-time, and spend resources. `advance` verifies the contract hash and its agreement with the launch event before running, then reserves each attempt in a separate append-only table before network I/O. Results and measured per-request duration are persisted append-only. A modified, missing, or inconsistent contract halts before the next provider call. This bounds only calls under the current single-step/two-attempt workflow; it does not cancel an in-flight request, enforce aggregate run time or spend, or connect Fabric estimates to provider budgets.

**Fabric-to-Agent budget increment:** The Fabric planner accepts an optional, explicit operator policy for the supported research workflow and returns a version 1.1.0 `FabricAgentBudget` with a request snapshot, request digest, provider-call ceiling, per-request timeout (1–10 seconds), resource/unit/scope, provenance, enforcement point, and the resources it cannot bound. Neither limit is derived from simulation. Its application envelope is signed with HMAC-SHA256 using `FABRIC_AGENT_BUDGET_HMAC_SECRET`; without that deployment secret Fabric refuses to issue an offer and AgentOS refuses to accept one. AgentOS validates the signature, schema, digest, workflow, router mode, call ceiling, and timeout against the embedded Fabric request; it then copies the source contract into its persisted provider budget, enforces the call limit before each request, and applies the timeout to each HTTP request. A tampered offer is rejected, and each provider attempt links back to the source offer. The shared secret proves service-boundary possession, not operator identity. The timeout is not a total run wall-time guarantee or Fabric latency SLA. Fabric estimates for tokens, total wall time, and spend remain non-enforceable.

**Acceptance:** Integration tests prove a hash-pinned Fabric budget offer reaches and constrains the router; an exhausted budget halts/escalates; a synthetic drift creates a candidate and traceable outcome reopening without silently promoting a public claim; replay preserves the original event history.

### Phase 4 — Measure real model and hardware behavior

**Outcome:** A reproducible measurement lane distinguishes actual GGUF/model behavior from deterministic simulation.

- Add a hardware-run manifest containing host/device model, memory, driver/runtime versions, power/thermal context when available, model file hashes and quantization, llama.cpp revision/build flags, workload/corpus revision, and command line.
- Run the same fixed workload for relevant models and baselines with warmup, repeated measurements, acceptance-quality checks, and raw output retention. Report variance and failure cases; do not select only favorable runs.
- For Cascade/speculative comparisons, compare accepted answer quality and end-to-end latency/cost on matched examples. A token/s result alone is insufficient evidence of useful speedup.
- Build a blinded timing workflow that records reviewer identity privately, randomized presentation, inclusion/exclusion rules, and completion state. Publish unit economics only after the protocol and sample are reviewed.
- Mark all existing CPU estimates and simulated values according to their evidence class until reproduced on physical hardware.

**Implemented increment:** `platform/experiments/extraction-speculative-v4/measure_hardware.py` provides a paired baseline/speculative measurement lane with alternating run order, warmups, repetitions, command timeouts, raw output retention, pinned model/prompt/binary/corpus hashes, host/runtime inventory, per-example quality checks, and variance summaries. The versioned quality corpus requires per-answer ground-truth provenance, either a source pin and locator or an explicitly synthetic method, plus a selection method, inclusion/exclusion criteria, and reviewed/unreviewed state. The harness validates source-pin metadata shape; it does not fetch or independently adjudicate sources. Any failed quality fragment fails the run; unreviewed corpus counts are descriptive only. A hardware run requires a physical-host attestation and clean revision-pinned worktree, records the script hash and Git state, and hashes the manifest, measurements, and raw logs. It captures untimed GPU temperature/power point samples when available and labels unavailable sensors explicitly. This workspace has no llama.cpp binaries, GGUF models, or physical accelerator, so no hardware performance result is claimed. Independent review of the representative corpus, physical-device execution, and sustained thermal/power capture remain open.

**Blinded review status:** The existing flow randomizes baseline/candidate assignment, masks policy labels during judgments, records phase timing and interruptions, and reveals the receipt after completion. Reviewer identity comes from the authenticated server-side token map; client labels are ignored, and only the mapped session owner can resume, record, or reveal a receipt. This establishes token possession under a deployment-provisioned label, not verified natural-person identity. Independent protocol review and explicit inclusion/exclusion handling remain open.

**Acceptance:** Another operator can identify the exact artifacts and commands behind every reported measurement; the result is reproducible within the stated measurement limits; missing hardware or reviewer data remains `unknown` rather than filled with a proxy.

### Phase 5 — Operate, secure, and scale the product

**Outcome:** The system can safely support real users and long-running work without assuming a local demo environment.

- Define authentication, role-based permissions, secret handling, tenant/data isolation, retention, and deletion policies before connecting external providers or public write access.
- Isolate arbitrary labs, model tools, and generated code; apply network, filesystem, CPU, memory, and time limits. Audit every external tool invocation.
- Add durable job execution, cancellation, leases/recovery, bounded concurrency, backpressure, and observable failure handling for long-running DAGs.
- Add operational metrics for queue age, success/escalation, verifier failures, budget overruns, publication failures, provenance completeness, and data freshness. Establish SLOs only after collecting a representative baseline.
- Provide an operator workflow for rollback, data repair, provider outage, and suspected evidence-integrity incidents.

**Implemented increment:** `platform/SECURITY-OPERATIONS.md` records the current access-control gaps, deployment boundary, credential handling, and incident-response steps. All API mutation requests now require an API-provisioned reviewer token by default, with separate authentication for signed GitHub workflow delivery and AgentOS cancellation. The Studio validates and holds reviewer credentials in memory without browser persistence. This proves credential possession only. Identity-provider login, route-specific roles, tenant isolation, and complete actor attribution remain open. Handled API responses carry request IDs, while mutations and server errors emit structured route/status/duration logs without request bodies or credentials; deployment log collection and retention still need configuration. Lab workers run with POSIX CPU, address-space, file-size, descriptor, and core-dump limits in a process group that is killed on timeout. Bubblewrap provides per-job user, network, PID, IPC, and UTS namespaces. The temporary root exposes the read-only Python runtime and discovered shared-library dependencies, `/proc`, and `/dev`; source is read-only and the job scratch directory is the only writable mount. Setup fails closed when namespace or runtime configuration is unavailable, and provider credentials are excluded from the worker environment. UID/GID 65534 and `RLIMIT_NPROC=32` bound each worker within its user namespace. Sandbox tests verify hidden host paths, denied excess forks, and scratch-only writes. An opt-in bearer-token cancellation endpoint persists each request, checks between DAG steps and before provider calls, and appends a cancellation event; in-flight calls remain subject to their request timeout. AgentOS execution contexts and jobs now persist to the database with atomic leases, automatic recovery of expired/abandoned jobs, and queue health metrics. PostgreSQL workers hold coordinator slot locks for each active job across the shared database; SQLite enforces the same cap within one process. The PostgreSQL cap defaults to one and is configurable up to 64; the oldest queued job is selected first with stable tie-breaking. Broker-backed dispatch and cross-tenant fairness remain open. A provider attempt whose artifact was not checkpointed is escalated without retry. A host-level worker identity, CPU/memory cgroup quotas, deployment-image mount validation, route-specific authorization, tenant and retention policies, broker-backed scheduling with configurable capacity and fairness, and production outage testing remain open. This is not a security certification.

**PostgreSQL recovery increment:** A dedicated CI job starts PostgreSQL 16 and applies the startup migrations. One test kills a separate worker after it claims a durable deterministic job, expires its lease, and verifies that a fresh API lifecycle recovers and completes the DAG from persisted state. A second kills a worker after it persists an external provider-call reservation, then verifies recovery escalates the extract node without a second attempt or false result record. A third test starts two separate worker processes and proves the coordinator lock keeps the second job queued while the first executes; after the first worker is killed, both finish serially. Tests shorten lease expiry through explicit database state rather than waiting for the production lease duration. Real provider outage testing, broker-backed scheduling with configurable capacity/fairness, and production deployment tests remain open.

**Acceptance:** Failure injection demonstrates restart recovery and safe cancellation; authorization tests prevent cross-user reads/writes; sandbox tests cover the supported execution boundary; operational dashboards distinguish product outcomes from model estimates.

## Work sequencing and decision gates

1. Finish Phase 0 before using CI status as a release signal.
2. Complete the event/data contracts in Phase 1 before adding Git writes.
3. Ship Phase 2 as PR creation only; direct `main` mutation and auto-merge are out of scope until an explicit governance decision.
4. Do not connect Fabric budgets to live external model spend until Phase 3 has hard enforcement, cancellation, and audit coverage.
5. Do not publish hardware speedup or reviewer unit-economics claims until Phase 4 has reproducible artifacts and reviewed protocols.
6. Do not call the platform production-ready until Phase 5 has an agreed threat model, operational owner, and measured service objectives.

## Deferred claims and explicit non-goals

- Existing aspirational percentages in the North Star documents are hypotheses or project goals unless tied to a named, reproducible measurement. This roadmap does not re-endorse them as achieved facts.
- This plan does not promise that one architecture dominates every agent framework, GPU provider, investment strategy, or training recipe.
- Automatic collection of arbitrary web, PDF, GitHub, or market data requires source-specific rights, parsing quality checks, and provenance before it can enter a decision record.
- Automated portfolio recommendations, financial execution, auto-merging code/data, unrestricted shell access, and unattended publication are outside the safe initial product contract.
- Private `salp-letter-5` source text/PDFs must not be copied into public repos. Public derived artifacts require a review and disclosure check.

## End-to-end definition of done

A complete closed-loop release can be demonstrated from a fresh checkout:

1. An evidence source is ingested and hash-pinned; the generated Atlas claim remains a draft.
2. A named human reviews it; the review decision and rationale are appended to the audit history.
3. Atlas emits a candidate signal/evaluation tied to a source and timestamp.
4. Fabric creates a versioned plan from explicit assumptions and labels whether the values are estimates, replay, or measurements.
5. AgentOS executes a bounded DAG using that plan, records each verifier and any human gate, and produces hashed artifacts.
6. Telemetry/outcome evidence creates a traceable candidate update or reopening without silently promoting a claim.
7. A deterministic export creates a validated PR and regenerated site; a human reviews and merges it.
8. The final repository commit links back to the original inputs, reviews, plan, run, artifacts, and CI checks.

The loop is complete when every transition is inspectable and reversible through a new event, and every published factual claim can be traced to reviewed evidence. The loop is **not** complete merely because an agent run succeeded or an API returned HTTP 200.
