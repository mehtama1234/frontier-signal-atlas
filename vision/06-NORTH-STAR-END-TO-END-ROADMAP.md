# Signal-Desk OS: North Star Review and End-to-End Roadmap

> **Purpose:** Turn the three North Star documents into a buildable, evidence-led sequence for AtlasOS ↔ FabricOS ↔ AgentOS. This is an execution plan, not a claim that the future capabilities or targets below already exist.

## Executive direction

Build Signal-Desk as a **reviewable decision and execution loop** whose durable outputs remain inspectable in Git:

1. **AtlasOS** keeps evidence, claims, watchlist observations, and human decisions linked to source revisions and hashes.
2. **FabricOS** estimates resource plans and reports what assumptions produced them. Its plans are advisory until measured against a named runtime and hardware profile.
3. **AgentOS** executes bounded work against an immutable input snapshot, verifies artifacts, and records model, budget, tool, and evidence provenance.
4. The loop proposes changes back to AtlasOS. A person reviews consequential claim promotions and repository changes before they become published knowledge.

The governing rule is: **simulation, replay, and hardware measurement are separate evidence classes**. A result cannot silently move from one class to another. A green test suite proves software behavior under the test setup; it does not prove a production SLO, hardware speedup, forecast, or investment outcome.

The cross-plane service identity contract is specified in the [platform authorization boundary](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/blob/codex/operator-task-evaluation-import/vision/platform-authorization-boundary.md#service-token-decision). The intended integration uses short-lived, receiver-audience tokens from a deployment workload-identity provider or its trusted exchange. Repository services verify credentials but do not mint them or fall back to shared static tokens. Existing paired tests use local test principals and signed report provenance; they do not establish workload identity or production authorization. Keep this gate open until a named provider binding, tenant propagation, distinct service audiences, audit events, and fail-closed cases pass in a fresh paired checkout.

## Review of the current North Star

The existing vision has a coherent product shape: a falsifiable knowledge atlas, a resource planning fabric, and verifier-gated agent workflows share one feedback loop. The repository already contains useful vertical slices across all three systems, including source-pinned trend packets, deterministic lab simulations, review records, watchlist evaluations, cluster planning, model routing, DAG gates, and telemetry.

The current gap is **operational closure and evidence maturity**, not a missing fourth product. Several documents describe future services and numerical outcome targets as if they were near-term specifications. Before pursuing those targets, the platform needs to prove that it can safely persist, replay, audit, and publish a complete decision cycle. The sequence below makes those boundaries explicit.

### Implemented baseline observed in this repository

- Atlas has seeded research records, watchlist evaluation, Meaning Review records, and a review-ledger export endpoint.
- EvidenceBundle source provenance now identifies the exact last Git commit when the MML file bytes match a clean committed file, or emits a content-addressed `worktree:<sha256>` snapshot when they do not. The producer revision is pinned the same way. This identifies the packet and adapter bytes read by this checkout; it does not independently verify upstream claims or the truth of the packet.
- Fabric has deterministic roofline, speculative, KL-guard, and cluster-plan calculations. The cluster response exposes simulated RL rollout planning context with explicit units; it is not an AgentOS execution budget and does not bound provider calls, tokens, wall time, or spend.
- AgentOS has persistent-in-database DAG runs, verifier gates, a model router, a human meaning-review gate, and telemetry including watchlist audit events and shadow outcome records.
- AgentOS now has a `roofline-plan-review` blueprint that accepts a MissionSpec, source-pinned EvidenceBundles, a RooflineOS PlanBundle, and optionally a RooflineOS operator-supplied task-evaluation ExperimentRun. Independent local verifiers recompute canonical digests, check candidate bounds, require the plan to remain simulated/unselected/non-executable, and independently recompute a supplied task report's digest and case pass ratio against the MissionSpec suite pin, expected case count, and task-quality floor. A source report remains `operator_supplied`; AgentOS cannot authenticate its evaluator or target. The path caps payload size at 1 MiB, verifier steps at five without an imported task report and seven with one, active advance time at ten seconds, provider calls at zero, and external writes at zero. Verifier failures after launch retain the supplied payload in run history for inspection.
- RooflineOS now has a separate bounded task-suite runner for text cases sent to an exact-origin allowlisted OpenAI-compatible endpoint. It uses its own `ROOFLINE_TASK_EVALUATION_ALLOWED_ORIGINS` allowlist, separate from router-inspection egress. It checks the MissionSpec suite hash and case count, enforces a 100-case/55-second/64 KB-per-response ceiling, and records per-case pass/fail, completion hashes, duration, errors, and a transcript digest. Task-report writes verify RS256 tokens against an explicit issuer, audience, and configured key source; they require `task-eval:run` and the `operator` role, and record the signed subject and tenant claims without storing the token. Those routes are enabled only in explicit `local` or `test` profiles; the default profile is production and fails closed. RooflineOS contract records and Atlas AgentOS workflow runs have tenant ownership and filtered reads within the accepted route families; this is not platform-wide tenant isolation. A signed subject is not proof of a human identity. The evaluator derives p50/p95 evaluator-host HTTP round-trip time from per-case durations; the scope includes network, server queue/compute, response transit, and JSON parse, and excludes suite scheduling and target-internal TTFT/TPOT. AgentOS recomputes the percentile and reports cross-service timing as `operator_supplied` because the payload is not signed by an authenticated runtime. Target/evaluator identity stays unverified, and no prompt/completion text is retained. TTFT, TPOT, goodput, and hardware performance remain unavailable. The cross-repository E2E uses a local synthetic target double and is not evidence of real model execution.
- New AgentOS `DepartmentRun` records store tenant-owner and creator-subject claims. Launch requires `agent:run` plus an operator/service role; read, stream, and telemetry queries filter by tenant; replay is tenant-bound; approval requires `agent:approve` plus reviewer role, rejects the creator subject, and records the approving subject. A startup migration adds these columns to existing databases; legacy rows with no tenant owner are not returned by the protected run endpoints. An explicit local-only fixture keeps the browser E2E usable and never activates in the default production profile.
- Extraction `DecisionRun` records now also store tenant owner and creator subject. Launch/read/review/observe scopes are distinct; histories, review receipts, blinded sessions, and outcome access resolve through the owning tenant. Published fixture replays use stable tenant-specific IDs. A startup migration adds nullable ownership fields; legacy unowned decision runs are hidden from these protected routes.
- The cross-repository E2E uses separate audiences and tokens for RooflineOS evaluation and AgentOS lifecycle operations, proving anonymous and read-only launch rejection, same-subject AgentOS approval rejection, and cross-tenant AgentOS run denial. Atlas tests additionally prove extraction DecisionRun tenant isolation, scope/role rejection, hidden legacy data, and idempotent ownership migration. These checks do not isolate Atlas claims/reviews, imported MissionSpec/PlanBundle data, arbitrary artifacts, or all other API routes. The API principal verifiers support static PEM, operator-managed key sets, or an operator-configured HTTPS JWKS URL with bounded response handling and an in-memory cache; local tests use a mocked endpoint and do not establish a deployed identity provider or service-token exchange. Service subjects require receiver-side policy and cannot receive human reviewer roles. See the [paired JWKS verifier acceptance](acceptance/2026-12-04-jwks-verification.md).
- The remaining serving-loop gates are deliberately ordered: extend tenant ownership/filtering to every durable record and protected read/write route; bind a deployment workload-identity provider and prove receiver-specific token exchange, service authorization, tenant propagation, and identity-aware audit across each cross-plane hop; then authenticate the evaluator/target runtime; define artifact retrieval, retention, and deletion; and only then collect workload-matched target SLO/hardware evidence on a named supported runtime. An allowlisted URL, supplied target API key, self-reported model name, or synthetic target does not alone establish the model or hardware being measured.
- AgentOS plan-review runs persist schema-validated `ExecutionPlan`, `ExperimentRun`, and `DecisionReceipt` records in dedicated application-level append-only contract rows, with content hashes checked on read. HTTP review-ledger export is now a read-only proposal response; repository-file materialization stays outside the API process.
- The shared schema now includes `ExecutionPlan`. The read-only plan-review workflow records its exact input, verifier-step, per-advance time, provider-call, and external-write hard ceilings with workflow-policy provenance; it remains approval-required, provider-free, and non-executable. Other workflow budgets and any Fabric-to-provider budget mapping remain future work.
- The read-only `roofline-plan-review` workflow assigns a zero-retry ceiling to each deterministic verifier because retrying an unchanged, immutable input cannot repair a failed check. The ceiling is stored with the run budget and copied into the ExecutionPlan's AgentOS extension; a verifier failure halts and produces a failed, non-authorizing receipt. Other workflows retain their separately bounded retry policy, and external provider calls remain governed by their own per-run call ceiling.
- When a valid imported task report passes its quality floor, AgentOS retains the report hash and `operator_supplied` task score in its own ExperimentRun but still issues a `hold` receipt requiring human review. A report below the floor becomes a failed run with its observed score preserved. A digest, suite, candidate, or case-count mismatch halts at the integrity verifier; missing task and target metrics remain unavailable. This is independent report consistency checking, not target authentication or evaluation execution.
- Meaning Review ledger proposals are persisted in an append-only outbox with source review IDs, frozen payload, payload/snapshot/record digests, target base revision, and idempotency checks. `scripts/publish_review_ledger_proposal.py` validates in a disposable worktree by default; explicit `--publish` creates or reuses a deterministic proposal branch and opens/reuses a PR without merging. A separate append-only event stream records curator-reported publication steps and can store public GitHub API check snapshots bound to the exact proposal branch and base/head commits; see the publication acceptance records.
- The proposal publisher has an integration test against a disposable bare Git remote and a local `gh` shim. It exercises validation, deterministic proposal-branch publication, PR creation and retry reuse, and confirms the source branch remains unchanged. Local publisher tests do not authenticate a write to GitHub; the check snapshot reader is read-only and only validates public GitHub data.
- A validated `roofline-plan-review` run can be replayed from its persisted MissionSpec/EvidenceBundle/PlanBundle and optional task-report snapshot into a new run; the replay records its source run and input digest, and the original run history remains unchanged. Replay support is limited to this local deterministic workflow.
- Watchlist evaluation now stores application-level append-only, operator-supplied candidate observations with numeric value, unit, evidence note, source URL, evaluator label, timestamp, and `candidate_unverified` state. It does not change the signal’s current status; authenticated review and publication of an accepted status remain future work.
- External model routing is limited to an explicitly selected research workflow with caller-supplied source text capped at 16 KiB and the rendered prompt capped at 32 KiB; each extraction attempt permits at most two provider calls, and the workflow’s single extract step and one retry cap the run at four calls. Each request uses a 10-second HTTP timeout setting, which is not a strict total wall-time guarantee. Roofline plan review rejects external routing and remains local-only.
- An external research run can set an operator policy `max_provider_calls_per_run` from one through four (default four). Each provider-call attempt is appended to the run history before network I/O, and budget exhaustion escalates without retry. This is a call-count guard with per-request timeout configuration; it does not enforce total wall time or infer token or spend budgets from Fabric estimates.
- RooflineOS's `platform/e2e/verify_cross_repo_plan_review.py` launches both applications against temporary databases over local HTTP, obtains an actual source-hashed Atlas bundle, compiles a PlanBundle, and runs the Atlas verifier DAG. It asserts the final state remains pending human decision with claims and execution disabled.
- The studio exposes `/atlas`, `/fabric`, and `/agents`, with local E2E coverage intended to exercise the main workflows.
- Static site generation and validation produce a reviewable GitHub Pages artifact from repository data.

These are useful foundations. The new plan-review blueprint verifies a handoff; it does not yet enforce FabricOS resource budgets through the AgentOS model router, authorize deployment, or certify human identity. The repositories do **not** yet establish that review exports reach Git through a safe PR workflow, that automatic watchlist changes are based on observed real-world KPIs, or that model results were measured on physical hardware. Re-check these statements against code and tests when each phase starts; this document records the current handoff baseline, not a permanent certification.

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
- Maintain the versioned cross-plane interchange contracts in `contracts/platform/v1/`: `EvidenceBundle`, `MissionSpec`, `PlanBundle`, `ExecutionPlan`, `ExperimentRun`, and `DecisionReceipt`. Atlas owns the canonical JSON Schema; application models stay local and are checked against this contract in both repositories.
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

**Acceptance:** An authorized human decision can produce a validated PR; the PR diff contains only the intended ledger/watchlist and regenerated site changes; required validators run; merge remains a human action; the resulting commit is traceable from the original review/evaluation.

### Phase 3 — Close the AtlasOS ↔ FabricOS ↔ AgentOS control loop

**Outcome:** Atlas context and Fabric resource budgets shape bounded AgentOS runs, and run outcomes produce reviewable Atlas candidates.

- Extend the versioned `ExecutionPlan` from its current read-only plan-review scope to workflow-specific hard ceilings, stop/escalation rules, model/provider constraints, and authenticated approvals. Enforce the same persisted contract values at each execution boundary.
- Connect a Fabric estimate to ModelRouter only through an explicit, validated mapping in that contract. A planner's throughput, rollout-token, GPU-memory, and latency quantities have different units and workload semantics; they are not interchangeable with provider token, call, wall-time, or spend ceilings. If a plan cannot supply a budget for the selected workflow, require a separately declared operator policy or stop/escalate. Never synthesize a token budget from an unrelated throughput estimate.
- Make each budget name its resource, unit, scope, enforcement point, provenance, and whether it is estimated or a hard ceiling. The router reports the plan and budget versions and enforces only hard ceilings it can measure; estimated Fabric values remain planning context until a supported adapter proves the mapping.
- Keep separate budgets for deterministic local verification and external model execution. For example, the read-only Roofline plan-review DAG's current step/time/provider-call/write limits do not imply a valid budget for research extraction or a production serving run.
- Keep actual observed resource use separate from estimates. Record variance and failed/aborted attempts; do not feed estimates back as measurements.
- Have `2027-watchlist-audit` produce evidence-linked **candidate** observations. Promotion to confirmed/falsified status requires a configured deterministic rule or human review; an agent summary alone cannot change truth status.
- Link reopened DecisionOutcomes to the originating observation and record what additional evidence would resolve the reopening.
- Add replay tooling that reruns a workflow from a recorded input snapshot and compares outputs, gate results, and resource use.

**Acceptance:** Integration tests prove the plan budget reaches and constrains the router; an exhausted budget halts/escalates; a synthetic drift creates a candidate and traceable outcome reopening without silently promoting a public claim; replay preserves the original event history.

### Phase 4 — Measure real model and hardware behavior

**Outcome:** A reproducible measurement lane distinguishes actual GGUF/model behavior from deterministic simulation.

- Add a hardware-run manifest containing host/device model, memory, driver/runtime versions, power/thermal context when available, model file hashes and quantization, llama.cpp revision/build flags, workload/corpus revision, and command line.
- Run the same fixed workload for relevant models and baselines with warmup, repeated measurements, acceptance-quality checks, and raw output retention. Report variance and failure cases; do not select only favorable runs.
- Retain prompts, completions, or other potentially sensitive raw artifacts only after Phase 5 access-control, tenant-isolation, retention, and deletion gates are implemented and independently verified. Until then, store minimized outcomes and hashes and report raw artifacts as unavailable.
- For Cascade/speculative comparisons, compare accepted answer quality and end-to-end latency/cost on matched examples. A token/s result alone is insufficient evidence of useful speedup.
- Build a blinded timing workflow that records reviewer identity privately, randomized presentation, inclusion/exclusion rules, and completion state. Publish unit economics only after the protocol and sample are reviewed.
- Mark all existing CPU estimates and simulated values according to their evidence class until reproduced on physical hardware.

**Acceptance:** Another operator can identify the exact artifacts and commands behind every reported measurement; the result is reproducible within the stated measurement limits; missing hardware or reviewer data remains `unknown` rather than filled with a proxy.

For sensitive raw artifacts, acceptance also requires authenticated artifact ownership, role-checked retrieval, tenant-isolation tests, an explicit retention/deletion rule, and an audit event for reads and deletion. A digest without retrievable authorized bytes is not described as a retained raw artifact.

### Phase 5 — Operate, secure, and scale the product

**Outcome:** The system can safely support real users and long-running work without assuming a local demo environment.

- Define authentication, role-based permissions, secret handling, tenant/data isolation, retention, and deletion policies before connecting external providers or public write access.
- Isolate arbitrary labs, model tools, and generated code; apply network, filesystem, CPU, memory, and time limits. Audit every external tool invocation.
- Generalize durable execution, cancellation, leases/recovery, bounded concurrency, backpressure, and observable failure handling across long-running DAGs. The deterministic read-only `roofline-plan-review` path now has persisted recovery snapshots, database leases, a startup recovery scanner, separate-process crash recovery, and cooperative cancellation. Its proof is limited to this local workflow and does not provide a shared durable queue, worker heartbeats/lease renewal, distributed-worker coordination, or provider-backed recovery; see the [AgentOS recovery acceptance](acceptance/2026-12-04-agentos-plan-review-recovery.md).
- Add operational metrics for queue age, success/escalation, verifier failures, budget overruns, publication failures, provenance completeness, and data freshness. Establish SLOs only after collecting a representative baseline.
- Provide an operator workflow for rollback, data repair, provider outage, and suspected evidence-integrity incidents.

**Acceptance:** Failure injection demonstrates restart recovery and safe cancellation; authorization tests prevent cross-user reads/writes; sandbox tests cover the supported execution boundary; operational dashboards distinguish product outcomes from model estimates.

## Work sequencing and decision gates

1. Finish Phase 0 before using CI status as a release signal.
2. Complete the event/data contracts in Phase 1 before adding Git writes.
3. Ship Phase 2 as PR creation only; direct `main` mutation and auto-merge are out of scope until an explicit governance decision.
4. Do not connect Fabric budgets to live external model spend until Phase 3 has hard enforcement, cancellation, and audit coverage.
5. Do not retain raw prompt/completion artifacts until the relevant Phase 5 identity, authorization, tenant-isolation, and deletion controls have passed independent checks.
6. Do not publish hardware speedup or reviewer unit-economics claims until Phase 4 has reproducible artifacts and reviewed protocols.
7. Do not call the platform production-ready until Phase 5 has an agreed threat model, operational owner, and measured service objectives.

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

### Current acceptance checkpoint — 2026-12-04

Atlas watchlist observations now require signed `watchlist:observe` or `watchlist:read` scopes and an operator/reviewer role. New observations bind to the verified tenant and subject; recent and per-signal history queries filter in the database by tenant. Caller-supplied evaluator labels do not set the recorded actor. Existing rows migrate with null ownership and remain hidden from tenant-scoped history. Candidate observations remain `operator_supplied` and `candidate_unverified`; evaluation does not change the shared signal status. The separate shared-status route now requires a signed reviewer scope, a non-empty rationale, and writes an append-only status history event; its status is limited to `watch` or `on_track` and does not promote a claim. Meaning Review promotion and review-ledger proposal surfaces now require signed Atlas curator scopes, persist the verified subject and tenant, reject ORM update/delete operations, and exclude unsigned legacy rows from claim promotion and proposal snapshots; cached legacy claim promotions without an attributed acceptance are reset to draft during migration. Caller-supplied reviewer labels are ignored. Blinded extraction sessions now bind ownership to the signed tenant and creator subject, permit only that subject to resume or submit judgments, and store the verified actor on every judgment. The UI treats the supplied reviewer label as a blind alias, while the receipt exposes the signed audit identity. Legacy sessions without owner metadata are inaccessible through protected routes. See the [watchlist observation tenant-isolation acceptance record](acceptance/2026-12-04-watchlist-observation-tenant-isolation.md), [shared-status review acceptance record](acceptance/2026-12-04-watchlist-status-review-authorization.md), [Meaning Review authorization acceptance record](acceptance/2026-12-04-meaning-review-authorization.md), and [blind-session identity acceptance record](acceptance/2026-12-04-blind-session-identity.md). These controls are application-level gates and do not establish external human identity or database-level tamper resistance.

Publication lifecycle results use a separate append-only event stream linked to each frozen outbox proposal. Signed curator reports can record local validation, a PR URL, and operator-reported checks. A distinct `github_checks_verified` event now reads public GitHub API check-runs and commit statuses, binds them to the proposal's repository, deterministic branch, and frozen base/head commits, and records them as `github_api_verified`. The observation is time-scoped and does not approve, merge, or promote a claim. See the [publication outbox events acceptance record](acceptance/2026-12-04-publication-outbox-events.md) and [GitHub check snapshot verification record](acceptance/2026-12-04-github-checks-verified.md).

Extraction decision review now rejects a reviewer whose signed subject matches the run creator. Migrated runs with no creator subject fail closed with a conflict because independence cannot be established. A separate same-tenant reviewer may read only a completed blind-session receipt; that access does not grant session resume or judgment-write access. This enforces distinct signed principals, not verified distinct humans. See [extraction review separation acceptance](acceptance/2026-12-04-extraction-review-separation.md).

Atlas AgentOS and RooflineOS API principal verifiers accept either operator-managed PEM key sets or a configured HTTPS JWKS endpoint. JWKS responses are bounded to 64 KiB and 32 keys, fetched without redirects or ambient proxy settings, and cached in-process for a configured 30–3600 second window. Unknown key IDs fail against the active cache without triggering a network fetch; newly published keys become visible after cache expiry. Service subjects also require a receiver-side `PLATFORM_AUTH_SERVICE_POLICIES_JSON` allowlist; configured roles replace token-supplied roles and configured scopes are intersected with token scopes. Human reviewer roles cannot be assigned to services. Static PEM modes remain for compatibility. The verifiers do not fetch discovery documents, mint tokens, exchange workload credentials, or connect to a deployed provider, and report-attestation key configuration remains a separate mechanism. Production writes remain disabled. See the [paired JWKS verifier acceptance](acceptance/2026-12-04-jwks-verification.md) and earlier [AtlasOS key-overlap acceptance](acceptance/2026-12-04-agentos-key-overlap.md).

The [paired service-policy E2E acceptance](acceptance/2026-12-04-service-policy-e2e.md) proves the local AgentOS receiver policy on a fresh pair of checkouts: a read-only service token cannot launch a run, and a different tenant cannot read it. The synthetic workflow finishes with a held receipt and replay; this does not prove external workload identity or real runtime performance.

The [receipt-to-Atlas feedback acceptance](acceptance/2026-12-04-atlas-feedback-handoff.md) adds a tenant-owned, immutable, schema-validated draft proposal sourced from a completed held `DecisionReceipt`. The follow-on [curator-review acceptance](acceptance/2026-12-04-atlas-feedback-curator-review.md) adds a tenant-scoped API queue and a separate immutable decision bound to the proposal digest. The proposal preserves source document paths, repositories, pinned revisions, access classes, inspection scopes, and hashes. Signal-Desk's Atlas workspace shows those sources and records accept-for-follow-up, revise, or reject decisions; none changes claims, signals, publication, or execution authority. The paired run verified the Atlas source path from clean nested checkouts.

The Studio queue now supports a trusted upstream-set `atlas_curator_session` cookie, same-origin CSRF token flow, and only the narrowly opted-in queue, token, and review endpoints. Its contract, cookie attributes, JWT verifier configuration, required public origin and CSRF secret, and negative tests are recorded in the [signed browser-session acceptance](acceptance/2026-12-04-atlas-feedback-curator-review.md). No session issuer is configured: signed subject claims are not proof of a real person's identity or reviewer independence. There is also no decision-to-publication PR path yet. The next independent gates are connecting and verifying a real identity provider or trusted gateway, then creating an explicit reviewed research publication proposal. The earlier service-policy record's shared-root source issue remains documented and is superseded for source identity by the exact clean-pair acceptance above.

Atlas AgentOS now records the declared task-report origin (`operator_import`, `rooflineos_task_evaluator`, or `legacy_unclassified`) and verifies an optional RooflineOS RS256 signature over the canonical report digest and its mission/plan/run/candidate/origin bindings. A present invalid signature or unknown `kid` halts; an absent signature stays unverified. Task-quality evidence and cross-service timing remain `operator_supplied`; target identity remains unverified; and the receipt stays on hold. The attestation verifies the configured service key's statement, not the evaluator binary, target, model weights, hardware, or requesting human. See [task-report origin acceptance](acceptance/2026-12-04-task-report-origin.md) and the [paired implementation and fresh-checkout record](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/blob/codex/operator-task-evaluation-import/vision/acceptance/2026-12-04-task-report-origin.md).

AgentOS also rejects a nested report that self-asserts `target_identity_verified=true` and requires its target label to match the parent ExperimentRun environment; omission of the identity field remains compatible with older reports, while the resulting AgentOS record continues to mark target identity false. These are integrity guards, not target authentication. The regressions and current-checkout evidence are recorded in [target identity self-assertion acceptance](acceptance/2026-12-04-target-identity-self-assertion.md).

Before extending the serving loop to target-backed claims, use the separate [target runtime attestation contract](acceptance/2026-12-04-target-attestation-contract.md). It separates RooflineOS report origin, evaluator identity, target endpoint identity, model manifest, hardware attestation, and human identity; a passing endpoint challenge cannot stand in for model, hardware, task-quality, or SLO evidence.

AgentOS can now recover an interrupted `roofline-plan-review` from its hash-checked persisted input after a worker lease expires. A test reopens the SQLite database through a new FastAPI lifespan, resumes after a committed checkpoint, and verifies the held receipt and disabled claims. This is a narrow recovery seam for deterministic plan review; the service still uses request-scoped `BackgroundTasks`, and provider-backed or other workflows do not yet have durable queue/recovery semantics. See the [plan-review recovery acceptance](acceptance/2026-12-04-agentos-plan-review-recovery.md).
