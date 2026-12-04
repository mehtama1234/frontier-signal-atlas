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

### Implemented baseline observed in this repository

- Atlas has seeded research records, watchlist evaluation, Meaning Review records, and a review-ledger export endpoint.
- Fabric has deterministic roofline, speculative, KL-guard, and cluster-plan calculations. The cluster response includes an AgentOS budget recommendation.
- AgentOS has persistent-in-database DAG runs, verifier gates, a model router, a human meaning-review gate, and telemetry including watchlist audit events and shadow outcome records.
- The studio exposes `/atlas`, `/fabric`, and `/agents`, with local E2E coverage intended to exercise the main workflows.
- Static site generation and validation produce a reviewable GitHub Pages artifact from repository data.

These are useful foundations. They do **not** yet establish that review exports reach Git through a safe PR workflow, that FabricOS budgets govern live AgentOS work, that automatic watchlist changes are based on observed real-world KPIs, or that model results were measured on physical hardware. Re-check these statements against code and tests when each phase starts; this document records the current handoff baseline, not a permanent certification.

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

### Phase 1 — Make the evidence loop durable and auditable

**Outcome:** Each review and evaluation has stable identity, a complete history, and a reproducible export.

- Define canonical IDs and revision/hash fields for claims, watchlist signals, observations, Meaning Reviews, evaluations, DAG runs, Fabric plans, and artifacts.
- Add database migrations and explicit transaction boundaries; keep SQLite as a supported local/test option if useful, while validating the production storage path separately.
- Store append-only review/evaluation events. Derive current status from history so corrections do not erase prior decisions.
- Export a deterministic ledger with schema/version metadata, source hashes, review provenance, and validation errors. Detect drift between DB state and repository state.
- Persist each publication request in an outbox with its immutable ledger snapshot and base commit so a process restart cannot lose an accepted export.

**Implemented increment:** Atlas watchlist evaluations and manual status changes are recorded as append-only rows. Each row retains the previous/current status, observation fields and optional evidence hash, plus a snapshot of the signal thresholds used at that time. API evaluations accept an idempotency key, reject key reuse with a different payload, and expose a bounded history query; the Atlas page displays that history. Meaning Review submissions also accept idempotency keys, reject conflicting reuse, and export stable review/theme IDs and the packet’s source hash when a valid hash is supplied. Export/list ordering is deterministic for equal timestamps. Alembic baseline `0001_full_schema` covers the existing platform tables and audit tables; it creates missing tables while safely adopting tables that startup already created. Local and Docker startup apply it before serving. Startup `create_all` remains for local compatibility; future schema changes should use new Alembic revisions.

**Additional audit hardening in progress:** Ledger export now rejects malformed optional source hashes and refuses to invent timestamps for legacy records missing creation time. Explicit disk export uses an atomic replace. These controls preserve the evidence boundary when an export is interrupted or contains incomplete historical provenance.

**Acceptance:** Replaying an export yields the same serialized artifact for the same input revision; conflicting changes are surfaced; histories preserve who/what changed a status and why; validators reject missing or mismatched evidence pins.

### Phase 2 — Publish through Git with a human merge gate

**Outcome:** Accepted reviews and watchlist updates can create a reviewable repository change and regenerated static site.

- Turn `export-ledger` into a **proposal** workflow: produce a branch or patch, run ledger validation and site generation, and open or update a pull request. Do not write directly to `main` or auto-merge.
- Record the source database snapshot, target base commit, generated file hashes, CI status, and PR URL with the publication request.
- Make requests idempotent; repeated requests for the same snapshot update the existing proposal rather than create duplicate history.
- Treat watchlist evaluation as an observation with a timestamp, source, unit, and evidence attachment. Status changes create a proposed data change and are reviewable in the same way.
- Define conflict behavior for a stale base branch and for concurrent human edits. Never silently overwrite a newer repository revision.

**Implemented increment:** `scripts/propose_review_publication.py` prepares a deterministic proposal in an isolated Git worktree. It pins and checks the base commit, validates the selected export, regenerates and validates the static site, and stages only the selected Atlas data file plus generated `site/` output. Dry-run is the default. `--publish` pushes the proposal branch and opens or updates a pull request; it never merges. The export snapshot digest, base revision, proposal commit, and generated-artifact manifest digest are included in the PR body. `POST /api/v1/atlas/reviews/publication-requests` stores a canonical review ledger snapshot and base commit in an idempotent database outbox. `POST /api/v1/atlas/watchlist/publication-requests` stores an append-only snapshot of evaluation candidates in the same outbox, labeling each candidate's evidence state and leaving promotion for human review. Raw evidence text and notes stay in the database; the proposed artifact carries the metric, unit, source URL, evidence digest, evaluator, status transition, and timestamp. The static Watchlist page displays merged candidates as candidates and states that they do not change the canonical signal ledger. `scripts/process_review_publication_outbox.py` leases one request at a time, checks the stored snapshot digest, validates the artifact kind, supports dry-run validation, and publishes only with an explicit `--publish`; it records status, branch, proposal commit, per-file SHA-256 hashes, PR URL, errors, and append-only processing events. Operators can fetch the PR head's check runs and commit statuses with `--id <request-id> --refresh-ci`; the outbox stores an aggregate state and snapshots, appending an event when the result changes. Expired claims can be retried, and deterministic proposal branches make publishing idempotent across a worker crash. Synthetic review and watchlist requests were exercised through validated/published states with a mocked Git proposal command; a synthetic review proposal dry run validated the ledger and all 103 generated HTML files. A real watchlist proposal PR has not yet been opened or merged.

**Acceptance:** An authorized human decision can produce a validated PR; the PR diff contains only the intended ledger/watchlist and regenerated site changes; required validators run; merge remains a human action; the resulting commit is traceable from the original review/evaluation.

### Phase 3 — Close the AtlasOS ↔ FabricOS ↔ AgentOS control loop

**Outcome:** Atlas context and Fabric resource budgets shape bounded AgentOS runs, and run outcomes produce reviewable Atlas candidates.

- Define a versioned `ExecutionPlan` contract: Atlas input snapshot, selected workflow, Fabric estimate, hard token/time/tool ceilings, model/provider constraints, and stop/escalation conditions.
- Connect the Fabric plan response to ModelRouter through that contract. The router must enforce the returned limits, report the plan version, and stop on unavailable or invalid budgets according to an explicit policy.
- Keep actual observed resource use separate from estimates. Record variance and failed/aborted attempts; do not feed estimates back as measurements.
- Have `2027-watchlist-audit` produce evidence-linked **candidate** observations. Promotion to confirmed/falsified status requires a configured deterministic rule or human review; an agent summary alone cannot change truth status.
- Link reopened DecisionOutcomes to the originating observation and record what additional evidence would resolve the reopening.
- Add replay tooling that reruns a workflow from a recorded input snapshot and compares outputs, gate results, and resource use.

**Implemented increment:** AgentOS launch obtains a versioned Fabric cluster plan and stores the request, plan version, simulation evidence class, output-token ceiling, runtime ceiling, tool-call ceiling, and router mode on the run. Before each small-model or verifier-escalation request, the router appends a reservation for that request's maximum output cap; retries draw from the same run-level token budget. Actual provider token use remains `unknown`. The DAG also reserves one tool-call slot before each `produce` invocation (including retries); the Fabric-provided ceiling is enforced before invocation and exhaustion halts through the verifier path. The AgentOS and FabricOS views expose the configured cap and usage. Model-provider timeouts and sandboxed lab execution are clamped to the remaining active runtime. Append-only time-budget checkpoints preserve remaining active budget across human review pauses, and an exhausted budget halts through the verifier path. The watchlist audit accepts an operator-submitted observation with an explicit metric unit, timestamp, source URL, evaluator, and verified evidence SHA-256; it appends an idempotent candidate record linked to the AgentOS run, labels it `candidate_for_review`, and leaves the signal's truth status unchanged. The unit is carried through the audit event, database history, export PR, and Atlas display; legacy rows are labeled `unspecified`. The candidate is queryable by run ID in the bounded evaluation history. Every run stores a bounded, versioned launch input snapshot and canonical SHA-256 in its execution-plan event. The replay endpoint verifies this digest, permits only local-replay plans, creates a separate run marked with evidence class `replay`, and preserves the source run's event history. Replaying a watchlist candidate does not append a duplicate Atlas ledger entry. A comparison endpoint appends a replay-class event with per-node output hashes, gate-state matches, retry counts, and estimated token/Fabric resource comparisons; actual provider usage remains `unknown`. Startup recovery validates the input manifest, skips passed nodes, consumes a retry for an interrupted active node, and leaves human-gated runs halted. Missing or tampered manifests and exhausted retry allowances are halted with audit events. SQL-backed per-run leases prevent duplicate ownership, and four shared expiring worker slots cap execution across service processes. A separate pool of 16 database-backed admission slots now caps persisted active or queued runs across service processes; launch, replay, gate approval, and recovery all reserve through the shared pool, terminal runs release their permit, and the Studio reports pool occupancy. Startup and periodic recovery scans retry admitted runs that could not claim a worker slot. This bounds the persisted backlog but does not replace a broker or prove restart behavior under process failure. Existing token counters remain estimates, not actual provider usage. Hardware-aware execution policy also remains open work.

**Acceptance:** Integration tests prove the plan budget reaches and constrains the router; an exhausted budget halts/escalates; a synthetic drift creates a candidate and traceable outcome reopening without silently promoting a public claim; replay preserves the original event history.

### Phase 4 — Measure real model and hardware behavior

**Outcome:** A reproducible measurement lane distinguishes actual GGUF/model behavior from deterministic simulation.

- Add a hardware-run manifest containing host/device model, memory, driver/runtime versions, power/thermal context when available, model file hashes and quantization, llama.cpp revision/build flags, workload/corpus revision, and command line.
- Run the same fixed workload for relevant models and baselines with warmup, repeated measurements, acceptance-quality checks, and raw output retention. Report variance and failure cases; do not select only favorable runs.
- For Cascade/speculative comparisons, compare accepted answer quality and end-to-end latency/cost on matched examples. A token/s result alone is insufficient evidence of useful speedup.
- Harden the existing blinded timing workflow so reviewer identity is protected by authentication/access control, randomized presentation and completion state are auditable, and inclusion/exclusion rules are recorded. Publish unit economics only after the protocol and sample are independently reviewed.
- Mark all existing CPU estimates and simulated values according to their evidence class until reproduced on physical hardware.

**Implemented increment:** `platform/experiments/extraction-speculative-v4/measure_hardware.py` defines a paired baseline/speculative lane with alternating run order, warmups, repetitions, command timeouts, raw output retention, model/prompt/binary hashes, host/runtime inventory, literal quality checks across a versioned multi-example corpus, and variance summaries. The corpus source, each prompt, and each expected answer are hash-pinned; results include per-example passes/failures, and any missed expected fragment fails the run. Quality corpus schema v2 requires per-answer ground-truth provenance, either a pinned source reference and locator or an explicit synthetic generation method; the manifest carries these provenance fields and answer hashes without embedding source text. The harness validates source-pin metadata shape only; it does not fetch or adjudicate referenced sources. Corpus files also require a selection method, inclusion/exclusion criteria, and explicit reviewed/unreviewed state. Reviewed status requires an opaque reviewer reference, UTC timestamp, and hash of a retained review record; the manifest copies these fields while making clear that they are attestations, not authenticated identity or proof of independent review. The measurement summary also marks unreviewed quality counts as descriptive only and calls out that an attested review record still needs verification before claims. Hardware evidence requires both an operator's physical-host attestation and a clean revision-pinned worktree; the exact measurement-script hash and Git state are recorded, and an artifact index hashes the manifest, measurements, and raw logs. Each invocation also stores untimed GPU temperature/power point samples immediately before and after the measured command, with unavailable sensors explicitly recorded. The schema and invocation are documented in `platform/experiments/extraction-speculative-v4/README.md`. This cloud workspace has neither `nvidia-smi` nor the llama.cpp executables and GGUF files, so no physical result can be claimed here. Independent review and selection of a representative quality corpus, a real device run, and sustained thermal/power measurement remain open; point samples do not establish sustained thermal behavior or energy use.

**Existing blinded review flow:** `platform/backend/app/routers/blind_review.py` gives each source-pinned extraction example a randomized baseline/candidate assignment, masks the policy label during judgments, records phase timing and interruptions, and only returns the unblinded receipt after all examples are complete. Starting a session now requires an explicit reviewer label; the UI no longer fills a generic name. This label is not authenticated identity: there is no API authorization, private identity store, or per-reviewer access control. All pinned rows are included, while explicit inclusion/exclusion handling and independent protocol review remain open.

**Existing blinded review flow:** `platform/backend/app/routers/blind_review.py` gives each source-pinned extraction example a randomized baseline/candidate assignment, masks the policy label during judgments, records phase timing and interruptions, and only returns the unblinded receipt after all examples are complete. Starting a session now requires an explicit reviewer label; the UI no longer fills a generic name. This label is not authenticated identity: there is no API authorization, private identity store, or per-reviewer access control. All pinned rows are included, while explicit inclusion/exclusion handling and independent protocol review remain open.

**Acceptance:** Another operator can identify the exact artifacts and commands behind every reported measurement; the result is reproducible within the stated measurement limits; missing hardware or reviewer data remains `unknown` rather than filled with a proxy.

### Phase 5 — Operate, secure, and scale the product

**Outcome:** The system can safely support real users and long-running work without assuming a local demo environment.

- Define authentication, role-based permissions, secret handling, tenant/data isolation, retention, and deletion policies before connecting external providers or public write access.
- Isolate arbitrary labs, model tools, and generated code; apply network, filesystem, CPU, memory, and time limits. Audit every external tool invocation.
- Add durable job execution, cancellation, leases/recovery, bounded concurrency, backpressure, and observable failure handling for long-running DAGs.
- Add operational metrics for queue age, success/escalation, verifier failures, budget overruns, publication failures, provenance completeness, and data freshness. Establish SLOs only after collecting a representative baseline.
- Provide an operator workflow for rollback, data repair, provider outage, and suspected evidence-integrity incidents.

**Implemented increment:** `platform/SECURITY-OPERATIONS.md` records the current access-control and execution-isolation gaps, safe deployment boundary, credential handling, and incident-response steps. Code inspection found no application-level authentication or role checks. The lab worker receives POSIX CPU, address-space, file-size, descriptor, and core-dump limits, runs in its own process group, and is group-killed on timeout. Bubblewrap now provides a per-job user namespace and network/PID/IPC/UTS namespaces. A temporary root filesystem exposes only the read-only Python runtime and discovered shared-library dependencies, plus `/proc` and `/dev`; host configuration and state paths are absent. The source is read-only and the only writable mount is the job scratch directory under a read-only `/tmp`; it fails closed if required namespace or runtime setup is unavailable. The worker environment excludes provider credentials. Each job uses UID/GID 65534 in its own user namespace and receives `RLIMIT_NPROC=32` before running lab code; the sandbox test verifies that excess child creation is denied. The per-job process ceiling is scoped to its namespace. A dedicated host-level worker service identity and CPU/memory cgroup quotas remain open, and the runtime mount list still needs validation in the deployment image. AgentOS exposes an auditable cancellation request, stops at the next step boundary, and prevents a cancelled human gate from resuming. SQL-backed per-run leases and four shared worker slots prevent duplicate run ownership and cap execution across service processes. A 16-permit database admission pool bounds persisted active and queued runs across service processes; launch, replay, approval, and recovery all use it, and terminal runs release capacity. The process-local run dispatcher still caps submissions at two active and eight queued tasks. Recovery scans coalesce by run; admitted runs without a free global worker slot remain in the database and are retried by periodic scans. Task exceptions are logged; telemetry and Studio expose local queue depth/age/rejections/failures, global worker occupancy, shared admission occupancy, and the oldest cross-process wait age. A restart failure-injection test starts a separate worker process, persists live admission and leases, exits abruptly without cleanup, then advances their expiry to model downtime and boots a fresh FastAPI process against the same database. Startup recovery reclaims the slots, resumes from the persisted node checkpoint, and releases capacity on completion. This proves the local SQL-backed recovery path under a synthetic worker crash; a durable broker and production restart/outage testing remain open. Department telemetry also reports cancellations, budget exhaustion, launch-manifest completeness, replay comparison rates, and unknown provider-token usage; these observations do not establish SLOs. This handoff is not a security certification. Production readiness remains blocked on identity/tenant/retention decisions, sandbox completion, broker-backed scheduling, and production restart/outage testing.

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
