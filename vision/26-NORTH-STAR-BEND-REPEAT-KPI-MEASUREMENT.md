# North Star Bend 26 — Independently authorized repeat KPI measurement

## Why this bend

Bend 25 stopped at a reviewed work plan. Measurement needs its own deliberate authorization, separated from the proposal review and plan approval. This bend adds that second boundary and carries the fresh result back into the existing tenant-private KPI evaluation and Meaning Review path.

## Shipped slice

- Operations now offers a distinct measurement authorization only after an independently accepted proposal and completed, independently approved AgentOS work plan.
- The authorizer must differ from the AgentOS starter, work-plan reviewer, proposal author/reviewer, KPI evaluator, and KPI rule author.
- The authorization is append-only and pins the tenant, proposal, work plan, work-plan review, original breach outcome, reviewed rule, and source benchmark digests.
- AgentOS resolves the original reviewed PlanBundle and selected deterministic Fabric candidate from those pins, then measures one warmup plus five candidate-enumeration samples under a full-operation two-second ceiling.
- The durable `LocalBenchmarkRun` pins the new authorization and its original source; `AgentLocalKpiFollowupMeasurement` also records the baseline median, repeated median, signed change, sample range, and rule-threshold comparison.
- The result appears in tenant Operations and the reviewed-rule selector. Creating a `LocalKpiEvaluation` and accepting it for internal follow-up still require separate evaluation and independent Meaning Review actions.
- The measurement cannot make provider calls, write externally, authorize target execution or deployment, change public Atlas status, or support model/hardware claims. Evidence remains `local_measured_unattested`.
- New artifacts reuse the append-only generic platform contract ledger; no database table migration was needed.

## Acceptance map

| Check | Expected result |
|---|---|
| Proposal or accepted work-plan review is missing | Measurement is denied |
| Measurement authorizer is any prior author, evaluator, or reviewer | Measurement is denied |
| Identical authorization request is retried after completion | Same durable authorization and measurement are returned |
| Repeat measurement | Exactly five timed samples plus warmup; total operation stays within two seconds |
| Source proposal/outcome/rule/benchmark or plan digest is changed | Authorization or benchmark verification is denied |
| Measurement contract | Pins source and follow-up benchmarks, original outcome/rule, median delta, range, and threshold comparison |
| Follow-up benchmark enters KPI evaluation | Only after its authorization and lineage verify |
| Follow-up KPI outcome affects future follow-up | Requires the existing independent outcome review; accepted breach creates a new pinned proposal |
| Deployment, provider calls, public claims, or hardware/model evidence | Remain disabled or unknown |

## Validation evidence

- Backend and experiment suite: 163 passed, 10 PostgreSQL-only skipped.
- North-star source-to-review integration: passed.
- Production frontend build and all six browser surfaces: passed, including the measurement authorization, repeat measurement, KPI evaluation, and independent outcome review flow; zero console, page, or HTTP errors.
- Workflow/Compose YAML validation and repository-wide Atlas/site/ledger validation: passed; 103 generated HTML files and internal links validated.
- Measurement-specific contract and source-integrity regressions cover distinct reviewer enforcement, cross-tenant denial, stale source rejection, deterministic retries, follow-up benchmark verification, and independent KPI review.

Hosted CI is pending the stacked draft PR. Local evidence remains synthetic: identity-backed reviewer independence, external providers, target-model KPIs, physical hardware, and public Atlas evidence are unverified.

## Next bend

Turn a reviewed repeat outcome into a durable, digest-pinned replanning proposal that compares the new result with the original breach, identifies persistent versus resolved conditions, and requires a second-person decision before any KPI threshold or Fabric workflow changes. Preserve the public Atlas claim boundary and verify resumed runs after source changes.
