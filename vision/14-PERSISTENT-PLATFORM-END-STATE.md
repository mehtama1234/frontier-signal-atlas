# Persistent Program: Reach the Signal Atlas Platform End State

> **This is the long-horizon execution charter for the platform.** It continues across successive implementation bends; completing one feature or opening one draft PR does not complete the program.

## End state

Deliver one locally runnable, evidence-first operating loop across AtlasOS, FabricOS, and AgentOS:

1. AtlasOS ingests or receives a source, pins its bytes and provenance, and keeps derived claims in draft until a human Meaning Review permits their use.
2. Reviewed changes and watchlist observations become deterministic, validated Git proposals. A person reviews the diff and merges it; the platform never silently changes canonical truth or bypasses the merge gate.
3. FabricOS builds a versioned plan from named assumptions and explicit operator policy. Every estimate is labeled; only a supported, measured, or explicitly chosen resource value may govern execution.
4. AgentOS runs durable, restart-safe, verifier-gated workflows against an immutable evidence/plan snapshot, records its resource use, and emits artifacts with reproducible hashes.
5. Outcomes return to AtlasOS as traceable candidate observations or decision reopenings. They preserve the source, reviewer, plan, run, replay, verifier, and publication links needed to inspect or reverse each step, and the operator UI opens the exact linked record.
6. A fresh checkout can run the complete loop using synthetic or local adapters. External providers, identity services, private repositories, and accelerator hardware add validated adapters and evidence, but are never required to exercise the core software lifecycle.
7. Operators can see tenant-scoped state, investigate failures, recover from crashes, cancel work at documented boundaries, and restore service from reviewed procedures.

## Delivery gates

| Gate | Outcome | Completion evidence |
|---|---|---|
| A. Trusted baseline | Public checkout, fixtures, backend, frontend, static atlas, and browser tests work without private data. | Fresh-checkout instructions and green local/hosted validation. |
| B. Reviewable Atlas changes | Evidence, reviews, and observations have append-only history; users can create and download frozen review/watchlist proposals; validation and site regeneration run in an isolated worktree; Git changes stay behind a human-reviewed PR. | Deterministic export, stale-base and conflict tests, proposal diff/hash coverage, browser flow. |
| C. Explicit Fabric policy | Plans keep estimates separate from hard operator limits and carry typed budgets into supported AgentOS workflows. | Contract validation, tamper/replay tests, enforcement at each declared boundary. |
| D. Durable AgentOS work | DAG runs persist context, leases, attempts, gates, budgets, cancellation, restart recovery, and replay comparison. | SQLite and hosted PostgreSQL failure-injection coverage plus tenant-safe operations visibility. |
| E. Closed feedback loop | Run outcomes and watchlist evidence create linked candidates or reopenings without automatic factual promotion. | One clean-checkout integration exercise from pinned source through review, plan, run, outcome, regenerated site, and traceable PR proposal. |
| F. Operator-ready local deployment | Supported tenant boundaries, sandbox, logs, backup/restore, recovery and incident procedures are complete for the declared deployment mode. | Threat-model-linked tests and a reproducible deployment/restore rehearsal; no unsupported production claim. |
| G. External evidence adapters | Real model and hardware runs, identity-backed review, provider/webhook delivery, and their measurements are reproducible where configured. | Separately attested provider, reviewer, and hardware artifacts; unavailable inputs remain `unknown`. |

The charter is complete when Gates A–F are implemented and demonstrated, all product claims match their evidence class, and the culminating release is reviewable in a draft PR. Gate G is an evidence track that can proceed when the relevant equipment, credentials, and independent reviewer are available; it does not hold the local software end state hostage or permit proxy claims.

## Current execution order

1. **Completed:** Ship the restart-preserving AgentOS wall-time budget bend; hosted PostgreSQL, Studio, and E2E checks are green on its draft PR.
2. **Completed locally:** Connect a saved Meaning Review to a frozen, downloadable ledger proposal and the local Git publisher; clearly separate credential-free validation from optional draft-PR publication.
3. **Demonstrated locally with synthetic evidence:** A clean-checkout integration now runs source pin → Meaning Review → Fabric simulation → bounded AgentOS plan/replay → Atlas candidate → DecisionOutcome reopening → frozen site proposal. Outcome records expose origin digests and open linked Atlas/AgentOS records.
4. **Bend 15 implemented and locally validated:** A reopening can now be closed only by appending an evidence-backed resolution event with a new sample ID, the same hash-pinned origin, and a target naming that unresolved reopening. A uniqueness constraint prevents two resolution events from racing to close one item; identical retries are idempotent. The UI preserves the opening and resolution history, and the open DecisionDesk status returns to the signed disposition once all reopenings are resolved. Backend, clean-checkout, browser, frontend, static-atlas, and contract validations pass locally. Hosted review is pending.
5. **Bend 16 implemented and validated:** `python -m app.db.backups` now creates consistent online SQLite snapshots and PostgreSQL logical backups from a shared repeatable-read snapshot, verifies their manifests, and restores only to new destinations. Tests preserve open/resolved DecisionOutcome history and reject corrupt artifacts and destination overwrites. Local PostgreSQL 16 backup/restore and all ten PostgreSQL backup/recovery tests pass, as do the local backend, browser, frontend, static-atlas, and contract validations. Both hosted runs passed PostgreSQL recovery, Studio, and Playwright with PostgreSQL 16 client tools. This proves the local recovery adapters only; production backup policy, encryption, remote retention, and recovery objectives remain open.
6. **Bend 17 implemented and validated:** Extraction DecisionRuns now carry tenant ownership, legacy history is assigned to the `legacy` tenant, and decision/outcome APIs plus AgentOS links enforce matching tenant ownership. Migration and two-tenant regressions pass. Local backend, clean-checkout, frontend, six-surface browser, atlas, and contract validation passed; hosted Studio, PostgreSQL recovery, and both Playwright E2E checks passed on draft PR #19. This closes a prerequisite for safe replanning; it does not yet launch a replan from a resolved outcome.
7. **Bend 18 validated:** [Bend 18](18-NORTH-STAR-BEND-OUTCOME-REPLANNING.md) adds a human-visible local replan action. A deterministic, tenant-bound AgentOS DAG rechecks the signed DecisionRun, unresolved opening event, and origin hash before producing a typed AgentReplanProposal and stopping at a human gate. It enforces zero provider calls, zero external writes, no execution, and no claims. Local backend, contract, browser, frontend, Atlas, and integration checks pass; hosted PostgreSQL recovery, Studio, and Playwright checks all pass on draft PR #20.
8. **Bend 19 validated — pinned follow-up evidence:** [Bend 19](19-NORTH-STAR-BEND-PINNED-FOLLOWUP-EVIDENCE.md) adds append-only, tenant-bound OutcomeEvidencePin records. The API pins decision/opening/origin digests, source revision and locator, and only a SHA-256 of the submitted excerpt; it explicitly leaves independence unverified until Meaning Review. Local backend/experiment (155 passed, 10 PostgreSQL-only skipped), migration, contract, Atlas, frontend, and browser validation pass; hosted PostgreSQL recovery, Studio, and both Playwright runs pass on draft PR #21.
9. Next, compare pinned evidence against the recorded requirement and prepare a revised Fabric PlanBundle on the existing human-gated AgentOS path. Continue the remaining deployment and security items in Gate F one bounded operational capability at a time; retain local mode and synthetic adapters as executable references.
10. Keep real provider, identity, and hardware findings in Gate G and never report them as complete without the corresponding evidence.

Every bend must update this map and the end-to-end roadmap, ship code or an evidence-backed finding, add focused regression coverage, validate the relevant layers, and remain reviewable through a draft PR. A bend is progress toward the end state, not a replacement for it.

9. **Bend 20 implemented — Meaning Review to Fabric planning:** [Bend 20](20-NORTH-STAR-BEND-EVIDENCE-MEANING-REVIEW-PLAN.md) records a second-person review over pinned decision/opening/origin digests. Accepted pins create simulated, unselected Fabric candidates and enter AgentOS plan review with claims and execution disabled. Local adapter evidence does not establish live identity, KPIs, or physical hardware.

10. **Bend 21 implemented — independent plan decision and local simulation:** [Bend 21](21-NORTH-STAR-BEND-PLAN-DECISION-LOCAL-SIMULATION.md) records a second-person decision over the verified PlanBundle digest. Acceptance reruns one bounded simulated candidate and stores a tenant-scoped ExperimentRun while keeping claims, deployment, and execution authorization disabled. The result is simulation evidence, not measured KPI or hardware evidence.
