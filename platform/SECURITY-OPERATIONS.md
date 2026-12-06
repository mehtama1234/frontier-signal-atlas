# Signal-Desk Studio: security and operations posture

This is an engineering handoff for the current Studio code. It records observed boundaries and safe operating conditions; it is not a security certification.

## Current deployment boundary

The FastAPI application does not provide an external login system or a complete route-wide role model. Its Atlas hardware-evidence and candidate-proposal path supports configured tenant isolation as described below; other Atlas and FabricOS records, and most AgentOS records remain outside that boundary; lab API execution results have their own tenant-scoped records as described below. All API mutation requests require a reviewer bearer token by default, except GitHub workflow delivery (which verifies its HMAC signature) and AgentOS cancellation (which requires the separate operator token). Set `REVIEWER_TOKENS_JSON` to a JSON object mapping operator-provisioned reviewer IDs to unique random tokens of at least 32 characters. The API records the mapped reviewer ID for consequential review actions and never stores the supplied token. Missing or invalid configuration fails closed with 503; missing or invalid credentials return 401. The Studio shell accepts the token in memory for the current page session and validates it through `GET /api/v1/reviewer/identity`; it does not persist the token in browser storage. `ALLOW_UNAUTHENTICATED_REVIEWER_ACTIONS=true` disables this protection and is only suitable for isolated local demos and ephemeral CI test servers. Request body reviewer labels do not authenticate or override the mapped identity. Outside the scoped Atlas routes below, legacy reviewer tokens can still authorize broad general mutations, and actor attribution is not complete for every operation. Keep the service behind authenticated ingress; do not expose the backend directly to the public internet.

For an isolated single-tenant Compose demo, `make -C platform init-local` generates two random independent principal tokens and required local signing/database secrets into Git-ignored files. This is a local credential bootstrap only; it does not authenticate natural people, provide an external identity provider, or meet shared-deployment requirements.

`SIGNAL_DESK_BACKUP_KEYRING_JSON` maps stable key IDs to 32-byte keys encoded as 64 hexadecimal characters; `SIGNAL_DESK_BACKUP_ACTIVE_KEY_ID` selects the key for new backups. The legacy `SIGNAL_DESK_BACKUP_KEY` is treated as key ID `default`. The backup utility uses AES-256-GCM and stores authenticated ciphertext plus a manifest digest; plaintext database payloads are not written into the final backup directory. To rotate, add a new key ID and make it active while retaining previous IDs for every backup still under retention. Legacy encrypted manifests without a key ID require `default`. Keep a recoverable key copy in a separate protected store and test key access before a recovery event. The local `.env` bootstrap keyring is private but is not an independent key-management service. Without the matching key, an encrypted artifact's outer digest can be checked, but its authentication tag and database contents cannot be verified or restored. This does not configure remote retention, encryption at rest for PostgreSQL's live data volume, or a production recovery objective.

Run `make -C platform restore-rehearsal` to test the file-backed SQLite backup, keyed verification, and restore path against the configured local database. Run `make -C platform postgres-restore-rehearsal` with `DATABASE_URL` set to an existing application database to verify a PostgreSQL backup and restore it into a uniquely named temporary database; the drill drops that destination and removes its temporary artifacts on completion. PostgreSQL rehearsal needs database create/drop privileges and matching PostgreSQL client binaries. These local drills do not test remote storage, loss of the host, or an operational RPO/RTO.

### Scoped Atlas evidence capabilities

The hardware-evidence lifecycle and watchlist-proposal path use the versioned `ATLAS_ACCESS_POLICY_JSON` configuration. Docker Compose forwards this variable to the backend along with reviewer tokens, AgentOS operator token and global/optional tenant concurrency limits, Fabric budget-signing secret, GitHub webhook settings, and optional model-provider settings. Supply populated credentials through the deployment environment or secret manager; the root `.gitignore` excludes local `.env` files. Empty optional secrets leave their integrations unavailable and protected routes fail closed. V1 principals have a unique ID, an opaque bearer token (minimum 32 characters), and an explicit capability list. V2 adds a required configured `tenant_id` per principal:

```json
{
  "version": 1,
  "principals": {
    "team-a.submitter": {
      "token": "replace-with-a-unique-random-token-at-least-32-characters",
      "capabilities": ["evidence.submit"]
    },
    "team-a.reviewer": {
      "token": "replace-with-a-different-unique-random-token-at-least-32-characters",
      "capabilities": ["evidence.read", "evidence.review"]
    },
    "team-a.author": {
      "token": "replace-with-a-third-unique-random-token-at-least-32-characters",
      "capabilities": ["candidate.author"]
    },
    "team-a.publisher": {
      "token": "replace-with-a-fourth-unique-random-token-at-least-32-characters",
      "capabilities": ["candidate.publish"]
    }
  }
}
```

For tenant isolation, change `version` to `2` and add the owning tenant to every entry:

```json
{
  "version": 2,
  "principals": {
    "team-a.reader": {
      "token": "replace-with-a-unique-random-token-at-least-32-characters",
      "tenant_id": "team-a",
      "capabilities": ["evidence.read", "candidate.read"]
    }
  }
}
```

Supported capabilities are `evidence.read`, `evidence.submit`, `evidence.review`, `candidate.read`, `candidate.author`, `candidate.publish`, `candidate.status.review`, `agent.read`, `agent.run`, `agent.approve`, `agent.cancel`, `operations.read`, and `api.mutate`. The read-only Studio Operations view requires `operations.read` and scopes its queue, run, candidate, evidence-link, provider, and publication snapshot to the configured principal tenant. It reports stored counts and timestamps without exposing raw evidence or event bodies. Shared review-ledger proposal metrics are limited to records created by the requesting mapped principal, and their delivery events are further filtered to that principal's tenant; legacy proposals with unknown creators are omitted. Hardware-evidence GET, upload, review, and candidate routes require their corresponding capability. Candidate-observation and Meaning Review creation require `candidate.author`; candidate-observation reads, Watchlist status reads, and proposal/event reads require `candidate.read`; shared-catalog status overrides require `candidate.status.review` and are stored as tenant-private transitions without mutating the shared signal; proposal creation and delivery-event writes require `candidate.publish`. Newly evaluated Watchlist observations are assigned to the authenticated principal's tenant even when they have no AgentOS link. Older rows with a NULL tenant remain available as shared legacy references and are not rewritten. AgentOS run creation/replay, run reads/telemetry/streams, gate approvals, and cancellation are bound to the configured principal tenant. A configured global operator cancellation token is restricted to `legacy`; v2 tenant runs require a principal with `agent.cancel`. Other API mutation routes require `api.mutate` when this versioned policy is configured; signed GitHub workflow delivery keeps its separate authentication path. V2 tenant IDs are validated slugs bound to the authenticated principal and cannot be selected by request parameters. Evidence bundles, reviews, hardware candidate links, derived observations, watchlist proposals, delivery events, AgentOS runs/jobs/nodes/contracts, provider call records, and cancellation records are tenant-scoped. Cross-tenant item lookups return 404, lists and telemetry are filtered, and bundle-digest and idempotency uniqueness is per tenant. Shared Watchlist signals and historical NULL-tenant observations remain shared reference data. Existing private evidence and AgentOS execution records are assigned to the explicit `legacy` tenant by migrations; V1 principals also resolve to `legacy`, while V2 principals use their configured tenant. V1 therefore remains compatible but does not separate principals from each other. This implementation does not establish tenant isolation for unrelated platform records. With no versioned policy configured, legacy `REVIEWER_TOKENS_JSON` remains supported for AgentOS operations in `legacy`, but scoped Atlas routes fail closed because there are no scoped capabilities to check. Once the versioned policy is configured, its principal tokens are authoritative and the legacy map is not a fallback.

Extraction outcome observations persist their tenant owner and authenticated recorder in dedicated columns. The evidence payload and attribution are append-only; corrections require a new, linked outcome event. Existing observations inherit the owner of their parent decision run, while historical recorder attribution remains NULL where it cannot be verified.

Atlas Meaning Reviews are shared research decisions rather than tenant-private records. Each persisted decision is append-only through ORM operations; a correction or reversal is a new review event. Evidence-bundle claim authorization and Watchlist review links use the latest review event for the theme, so a later `revise` or `reject` withdraws an earlier `accept`. The ledger export retains the review history. New reviews store the configured principal in a dedicated `created_by` field. Existing rows migrate with `created_by=NULL`; their historical reviewer labels are not treated as verified identity. Direct SQL writers must follow the same append-only policy.

Atlas theme detail responses project `review_status` and `claims_allowed` from the latest Meaning Review event. The mutable `ThemeRecord.mml_json` copy is source-content compatibility data only; it does not authorize claims or determine the displayed review state. Review authorization also requires the latest accepted event's pinned source SHA-256 to match the current MML file. This is a projection change with no schema migration, and existing review rows remain authoritative.

Historical Watchlist observations with no tenant owner remain readable as shared references, but attached AgentOS provenance is shown only when the referenced run and optional replay run belong to the requesting tenant. Hardware-evidence links are shown only when the candidate link, bundle, and review all belong to that tenant; inconsistent links fail closed. This also redacts cross-tenant links attached to legacy shared rows without hiding the shared observation itself or requiring a data migration.

API logs include the mapped principal, required capability, allow/deny outcome, route, and request ID for scoped operations. Tokens and request bodies are not logged. These configured IDs and tenant labels prove token-to-configuration mapping only. They do not verify a natural person's identity, validate organizational membership, or replace an identity provider. The v2 tenant boundary covers only the evidence and candidate-proposal routes listed here; it is not a complete route-wide role model.

The lab runner starts a separate Python interpreter with isolated Python flags, a temporary working directory, a wall-clock timeout, and POSIX limits for CPU time, address space, file size, open descriptors, and core dumps. Bubblewrap creates a per-job user namespace with UID/GID 65534 and network, PID, IPC, and UTS namespaces. A temporary root filesystem exposes only the Python runtime and its discovered shared-library dependencies as read-only mounts, along with `/proc` and `/dev`; host configuration and state paths are absent. The lab source is read-only, and a read-only `/tmp` contains one private writable scratch mount. Before lab code runs, the worker sets `RLIMIT_NPROC` to 32; the sandbox test verifies that excess child creation is denied. The process ceiling is scoped to the job namespace. The worker process group is killed on timeout, and provider credentials are omitted from its environment. Lab execution fails closed with HTTP 503 if bubblewrap or required namespace setup is unavailable. The backend image installs bubblewrap, but the deployment host must also permit its namespace setup; validate this in the target runtime. These controls do not provide a host-level dedicated worker service identity or CPU/memory cgroup quota. The runtime allowlist depends on the installed Python layout and should be validated in the target deployment image. Treat lab code as trusted repository code and keep the service off untrusted multi-user networks until that boundary is strengthened.

Model provider credentials are read from environment variables such as `OPENAI_COMPAT_API_KEY`. Do not put provider credentials in source files, review ledgers, run manifests, issue bodies, or browser storage. Restrict outbound network access to the configured provider and local inference endpoint at the deployment layer.

The default database configuration is suitable for local/test use. A production deployment needs a managed database, encrypted transport and storage, backup/restore verification, retention rules, and access controls before it stores sensitive user reviews or private source material.

For local SQLite or PostgreSQL deployments, `python -m app.db.backups` provides
online snapshots, SHA-256/schema/integrity metadata, verification, and
non-overwriting restore to new destinations. PostgreSQL uses a
repeatable-read-consistent `pg_dump` custom archive and requires matching
major-version `pg_dump`/`pg_restore` tools. See `platform/backend/README.md` for
operator commands. These local adapters do not establish encryption, remote
retention, production backup policy, or recovery targets.

## Before a shared or production deployment

- Replace the provisioned reviewer-token map with the deployment identity provider, define reviewer/operator/read-only roles, and provide a secure web client session flow. Add actor attribution to every relevant mutation audit record and enforce route-specific authorization in the API, not only in the UI or proxy.
- Extend tenant boundaries to the remaining platform domains and define private-source policy, retention, deletion, and export access before enabling broader multi-team workflows.
- Put the service behind TLS and authenticated ingress; use a secret manager and rotate provider credentials.
- Keep bubblewrap namespace and filesystem isolation enabled. The supported Compose smoke checks the live backend has exactly its declared read-only `/repos` and `/experiments` source mounts and is not privileged. For other deployment images, independently validate runtime mounts, add CPU/memory cgroup quotas and a dedicated host-level worker service identity, and verify outbound isolation at the deployment boundary.
- Configure a durable database, production PostgreSQL backup/restore drills, migration review, and retention for audit logs and raw measurement artifacts. The local rehearsal does not satisfy this production requirement.
- Alert on authentication failures, write volume, queue age, verifier failures, budget exhaustion, provider timeouts, migration failures, and publication failures.
- Preserve export hashes and source references during incident snapshots; record repairs as new events rather than overwriting review history.

## Incident response

1. **Suspected unauthorized write:** disable the write route at ingress, preserve the database and audit events read-only, record the deployed revision and time window, and compare ledger/evaluation exports against source hashes.
2. **Provider credential exposure:** revoke and rotate the secret at the provider, disable the affected provider route, inspect logs for accidental credential capture, then restore only after confirming the runtime configuration.
3. **Evidence integrity mismatch:** stop publication, retain the mismatching inputs and hashes, create a new review/evaluation event after investigation, and do not rewrite the historical event.
4. **Runaway job or lab:** When `AGENTOS_OPERATOR_TOKEN` is configured, an operator can submit `POST /api/v1/departments/runs/{id}/cancel` with `Authorization: Bearer <token>`. The request is durably recorded and the run stops cooperatively at the next DAG boundary or before a provider call. An in-flight provider request runs until its configured request timeout. The shared token does not identify an individual or provide role-based authorization. Without the token, the endpoint returns 503. For a lab timeout, the runner kills the worker process group. Preserve the database and logs. Queued AgentOS jobs are recovered by the database-backed lease worker; a run with an uncertain uncheckpointed provider call is halted rather than retried. A `running` row without an `agent_run_jobs` record is quarantined as unrecoverable.
5. **Database or migration failure:** stop writes, preserve a backup, inspect migration state, and restore or apply a reviewed forward migration. Do not delete audit tables to recover service.

## Extraction decision author and review boundary

New extraction decision runs record the authenticated configured reviewer ID that created them. In authenticated deployments, the same reviewer cannot sign the run's final decision; another configured reviewer in the same tenant must sign it. The request body's reviewer label is not used as identity. Existing runs have unknown authorship and retain `NULL` attribution after migration, so the system does not infer an owner for historical work. The unauthenticated local demo switch intentionally does not prove independent review.

Final sign-offs are stored as tenant-owned, append-only review receipts with a canonical payload digest and the mapped reviewer ID for authenticated submissions. The old `DecisionRun.review` JSON column remains a compatibility snapshot; API, outcome, and AgentOS consumers read the verified receipt. Migrated sign-offs preserve their original payload and tenant while leaving authenticated actor attribution `NULL` because older rows do not distinguish configured identity from a request label.

## Tenant-private Watchlist status overrides

The Watchlist signal catalog and its seeded status are shared reference data. `GET /api/v1/atlas/watchlist` requires `candidate.read` and overlays only the authenticated tenant's latest status review. `PATCH /api/v1/atlas/watchlist/{id}` requires the dedicated `candidate.status.review` capability and appends a tenant-owned transition; it does not change the shared `WatchlistSignal.status`. Cross-tenant tenants therefore continue to see the shared baseline or their own override. Historical status reviews have `NULL` tenant ownership, are preserved, and are not applied as tenant overrides. The mapped reviewer ID is retained on each new transition. This is configured-principal scope over the shared catalog, not natural-person identity.

## AgentOS actor attribution

New AgentOS runs persist the configured reviewer ID that submitted the run. Tenant-bound cancellation records persist the mapped reviewer ID, or the explicit `agentos_operator` actor when the separate global operator token authorizes legacy-tenant cancellation. The run detail response exposes these attribution fields only after its tenant check. Existing runs and cancellation requests migrate with `NULL` actors; no actor is inferred from workflow events or current tenant membership. Configured IDs identify credential mappings, not natural persons.

## Shared research catalog and private lab runs

Lab definitions and their source artifacts are shared reference data. Listing a lab requires an authenticated reviewer. Each lab execution is persisted as an append-only record with the configured tenant, mapped actor, timestamp, and result; the API returns only that tenant's latest execution with the shared catalog. Historical `last_metrics_json` and `last_takeaway` values on catalog rows have unknown ownership and are no longer returned. The deterministic `/labs/phase-sweep` endpoint is a stateless calculation; its POST still requires `api.mutate` under the configured access policy. These controls scope API visibility and attribution but do not establish a natural person's identity.

## Evidence and operations labels

Every reported result must be labeled `simulation`, `replay`, `hardware_measurement`, or `unknown`. A test pass is evidence about the test setup only. The current cloud workspace has no `nvidia-smi`, llama.cpp binary, or GGUF model files; no hardware performance result is available from it.

AgentOS run rows, node state, events, cancellation requests, and execution contexts persist in the configured database. `agent_run_jobs` uses a 90-second lease, optimistic database claims, and a recovery poller on each API process. A PostgreSQL coordinator slot is locked for the full job, enforcing the configured shared database capacity across API processes; the lock is released automatically when a worker process dies. `AGENTOS_GLOBAL_CONCURRENCY_LIMIT` supports 1–64 active jobs and defaults to one. `AGENTOS_TENANT_CONCURRENCY_LIMIT` optionally adds a per-tenant simultaneous-job ceiling (1–64), disabled by default and clamped to the global limit. The effective tenant ceiling is stored in scheduler state; PostgreSQL tenant slot rows are held for each job across API processes and released after completion or process death. Enqueue operations read the persisted ceiling, so a stale process does not recreate slots above a completed reduction. At startup, both coordinator tables are reconciled to configured limits; reducing a limit waits for active jobs using excess slots to finish. SQLite uses process-local semaphores and does not provide cross-process coordination. PostgreSQL CI kills a worker after deterministic work claim and after provider-call reservation, then verifies recovery/escalation on a fresh API lifecycle. Deterministic nodes and replay comparisons recover from persisted context. An incomplete external provider call after worker loss is escalated without an automatic retry because its result may have been lost after the remote call completed. During a live provider request, workers poll durable cancellation every 100 ms and terminate the local transport process; cancellation records `cancelled_local_transport_terminated_remote_outcome_unknown`, aborts the run, and does not retry or use a fallback. Local termination cannot prove that the remote provider stopped processing or billing. Dispatch still uses database polling rather than a broker. The fair dispatcher rotates among eligible tenant IDs in sorted round-robin order and selects each tenant's oldest queued job with a stable run-ID tie-break. PostgreSQL selection and lease claim serialize through a short scheduler-state row lock; global and tenant concurrency slots remain locked for the job's duration. SQLite uses a process-local selector lock. Tenant concurrency ceilings do not provide rate limits, spend quotas, weighted scheduling, or a service-level objective. Cancellation is checked between DAG steps, before provider calls, and during in-flight provider waits. The request process receives a one-second graceful termination window before force-kill; remote provider completion and billing remain unknown. `/departments/telemetry` reports tenant-filtered queue counts, expired leases, oldest queued age, and global/tenant concurrency limits and scopes alongside deterministic token estimates, simulated Fabric timing, flywheel alerts, and watchlist audits. It does not establish production SLOs.

Atlas review and watchlist proposal rows store immutable payload snapshots, source IDs, hashes, and a pinned base revision in their database outboxes. `scripts/publish_review_ledger_proposal.py` accepts a saved proposal response, validates it in a detached worktree, and only pushes/opens a PR with explicit `--publish`; it never merges. It emits changed paths and per-file SHA-256 values. With `--report-url` pointed at the matching Atlas proposal-event endpoint, it appends an operator-reported event with the branch, commit, artifact hashes, and PR URL. Signed GitHub `workflow_run` webhooks are verified with `GITHUB_WEBHOOK_SECRET`, restricted to `GITHUB_WEBHOOK_REPOSITORY`, and associated to a proposal only when the event matches the recorded PR, snapshot, and published commit SHA. If the secret is unset, ingestion returns 503. A durable receipt binds each `X-GitHub-Delivery` UUID to the raw payload digest; a lease allows a later identical redelivery to recover after a worker crash. Concurrent retries receive 503 with `Retry-After` instead of acknowledging unfinished work. Matching CI events and completed receipts commit in one transaction, and completed retries return their saved response. The receipt stores no raw payload or signature and is not exposed through tenant APIs. Human reviewer identity and proposal approval are not authenticated by this webhook, and no live webhook secret is configured here.

Publisher delivery events are tenant-owned append-only records. New API submissions store the mapped authenticated principal in `recorded_by`, and the event digest covers that actor along with the event body and tenant. Existing events retain `recorded_by=NULL`; migration does not guess identity from a report field or log. The mapped ID identifies a configured credential, not a natural person. ORM updates and deletes are rejected, and API reads verify the digest before returning the event.

Tenant-scoped Watchlist publication proposals store the mapped principal that froze the selected observation set in `created_by`; that value participates in the immutable outbox digest. Existing proposals retain `created_by=NULL`. The local publisher validates the actor and tenant fields as part of the proposal envelope but never treats them as evidence that a natural person approved the public change; Git review and merge remain separate gates.

Shared Meaning Review ledger proposals store the mapped principal that froze the review snapshot in `created_by`, and the field participates in the immutable outbox digest. Creating a proposal requires `candidate.publish`. Historical proposals retain `created_by=NULL`; no actor is inferred from repository commits or delivery-event payloads. The shared ledger's claim governance remains global, with the latest accepted review governing the public claim.

Tenant-local KPI evaluation rows retain the mapped principal in the dedicated
`evaluated_by` field. Reads and downstream follow-up checks verify that it
matches the evaluator in the outcome's digest-pinned contract. Migration
`0031_local_kpi_outcome_actor` leaves historical values `NULL`; legacy payload
labels are not promoted to verified identity.

Fabric budget offers require `FABRIC_AGENT_BUDGET_HMAC_SECRET` (minimum 32 random bytes) configured for both Fabric and AgentOS. Signatures authenticate possession of this service secret, not operator identity; restrict access to the planner API through authenticated ingress. Rotate the secret deliberately: outstanding offers signed by the previous value will no longer verify.

The Studio overview and telemetry are demo-level summaries, not operational dashboards. Provider token usage and cost are not measured; reported token savings and Fabric timing are deterministic simulation values. Do not set production SLOs from these values.

Every handled API response carries a generated `X-Request-ID`. Mutations and server errors emit a structured `api_request` log containing that ID, route template, method, status, duration, and mapped actor class/ID. Request and response bodies, authorization headers, and bearer tokens are never included. Route application logs to a protected centralized sink with retention and access controls before shared deployment; these logs are operational correlation, not a replacement for the append-only evidence and review ledgers.

The remaining production gates include external identity-provider integration, platform-wide tenancy and retention policies, CPU/memory cgroup quotas and a dedicated host-level lab worker identity, deployment-image mount validation, broker-backed scheduling, provider-side cancellation and billing semantics, operational SLOs based on representative measurements, a named operational owner, webhook-secret provisioning and rotation, and production PostgreSQL backup/restore drills. The local database adapters are not evidence for production recovery. Current application behavior and local sandbox tests do not establish production readiness.
