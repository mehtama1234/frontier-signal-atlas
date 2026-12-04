# North Star Bend: Tenant-Safe AgentOS Runs and Fair Dispatch

> **Purpose:** Continue the bounded Atlas tenant boundary through AgentOS run data and durable job scheduling. This is an application-level isolation and queue fairness increment, not identity assurance, platform-wide tenancy, or a production SLO claim.

## The bend

Tenant isolation currently covers Atlas hardware evidence and its candidate publication path. AgentOS still stores runs, source snapshots, events, provider audit rows, cancellation requests, and durable jobs in a shared namespace. Its queue is oldest-first, so a continuously replenished tenant could dominate dispatch. This breaks the platform's closed loop: evidence may be private in Atlas while the execution and audit trail it links to remains shared.

Bind each new AgentOS run to the tenant resolved from the authenticated principal, persist the binding through all run-owned records, and scope run reads and controls to that tenant. Keep the existing global operator credential only within the explicit `legacy` namespace. Dispatch queued work in deterministic round-robin order across tenants, while preserving FIFO order within each tenant and the configured global concurrency ceiling. The policy must be atomic across PostgreSQL workers and deterministic in SQLite's single-process test/development mode.

## Tenant and scheduler contract

- V2 `ATLAS_ACCESS_POLICY_JSON` principal-to-tenant binding is authoritative. V1 principals and legacy operator-token runs map to `legacy`; clients cannot set a tenant in the request body.
- Every AgentOS `DepartmentRun`, durable job, work node, platform contract, provider attempt/result, and cancellation request carries the same immutable tenant ID as its parent run.
- Run detail, stream, telemetry, replay, gate approval, and cancellation must be tenant-scoped. A cross-tenant identifier behaves like an unknown ID; no event, source text, execution context, verifier output, or provider audit may be exposed.
- A replay can only read and link a source run in its own tenant. Atlas candidate links cannot attach an AgentOS run/replay owned by another tenant.
- Among tenants with eligible queued work, select the next tenant after the previously dispatched tenant in sorted tenant-ID order, wrapping to the first. Select that tenant's oldest queued job, with `run_id` as the stable tie-break. If only one tenant has eligible work, it proceeds. Expired leases re-enter their tenant's FIFO queue. No tenant with continuously queued work may be skipped while another tenant receives repeated dispatch turns.
- The scheduler cursor update and job lease claim are one database transaction. PostgreSQL workers serialize that short selection step under a durable state-row lock, then use existing slot locks for the run duration. SQLite serializes dispatcher selection within its supported process boundary.
- Historical runs and owned records are assigned to `legacy` by migration. Missing parents, tenant mismatches, or incomplete backfills fail closed.
- Existing run budgets, verifier contracts, provider-call rules, cooperative cancellation semantics, and human approval gates remain intact. No real provider spend or hardware performance is required for this increment.

## End-to-end slice

1. Configure two synthetic tenants with separate run/read/cancel permissions.
2. Launch concurrent runs for each tenant and prove that run list/detail/stream/telemetry, replay, gate approval, cancellation, provider audit, and linked candidate provenance never cross tenant boundaries.
3. Keep several queued jobs for both tenants and repeatedly dispatch. Verify alternating fair turns when both are active, FIFO within a tenant, correct wraparound when a tenant drains or arrives, and continued progress when leases expire.
4. Repeat the scheduler claim test across independent PostgreSQL workers at configured concurrency greater than one; prove the cursor/claim transaction never double-claims a run or skips an eligible tenant turn.
5. Verify migration preserves historical run data and explicitly binds it to `legacy` in SQLite and PostgreSQL.

## Definition of done

SQLite and PostgreSQL migrations, tenant isolation tests, and fair-dispatch concurrency tests pass. The full hosted Studio and PostgreSQL recovery workflow passes on a draft PR stacked on the Atlas tenant-isolation change. The docs state the bounded AgentOS scope, fairness algorithm, legacy behavior, and limits. No PR is merged and no production-readiness, identity, provider-spend, or hardware claim is made.

## Non-goals

- Do not add an external identity provider or claim configured slugs identify real people or organizations.
- Do not extend tenancy to DecisionRun, Fabric, labs, or other domains without a separate explicit slice.
- Do not add a broker, weighted priority classes, tenant quotas, or live capacity resizing.
- Do not weaken provider-call audit, cancellation, verifier, replay, or human review controls.
