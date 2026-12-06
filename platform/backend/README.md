# Signal-Desk backend database migrations

The API applies Alembic migrations at startup. Fresh databases are upgraded to
the current revision before repository seed data is loaded. A database that has
tables but no `alembic_version` is rejected at startup; the application does not
guess whether an unknown schema is safe to upgrade.

## Existing local database

Back up the database first. From `platform/backend`, with `DATABASE_URL` set to
the intended database, run:

```sh
python -m app.db.migrations stamp-existing
```

The command verifies that the existing table and column names match the frozen
baseline, stamps revision `52064225bfd4`, then applies later migrations. It
preserves existing rows. If verification fails, do not manually stamp; reconcile
the schema or prepare a reviewed migration first.

Released migrations refuse downgrades that would delete audit, review, or
outcome history. Restore a verified database backup to roll back an application
deployment.

Extraction DecisionRuns and their outcomes are tenant-owned. Migration `0015`
preserves existing records under the `legacy` tenant; new runs inherit the
authenticated principal's configured tenant. Cross-tenant run, review, blind
session, and outcome access returns 404. Tenant labels represent configured
access policy and are not proof of a natural person's identity.

New blinded extraction sessions persist the owning tenant and mapped reviewer
separately from the request's reviewer label. Session ownership and reviewer
attribution cannot be reassigned after creation. Migration `0033` assigns older
sessions the tenant of their parent DecisionRun and leaves authenticated actor
identity unknown; those sessions remain unavailable to authenticated API
reviewers until an operator establishes a supported recovery process.

Local KPI replan Fabric Plan Meaning Reviews, simulation authorizations, and
measurement authorizations also persist a nullable `authenticated_actor_id`
on their immutable contract rows (migration `0035`). The API response and KPI
operator listing expose this mapped actor separately from the contract's
reviewer label. Historical contract JSON is preserved and its mapped actor
remains unknown; operators must not infer identity from the label. A review
with unknown or inconsistent mapped attribution cannot be replayed for a new
simulation or measurement authorization. New gates require independently
authenticated actors, and their contract records remain append-only.

The reopened-KPI replan decision uses the same mapped actor field. Its mapped
reviewer is returned separately and shown in the KPI listing. Existing decision
contracts remain unchanged with unknown mapped identity; a replan decision
without known consistent attribution cannot authorize Fabric plan generation.

## Local database backup and restore

The local adapter can snapshot SQLite and PostgreSQL while the service is
running. SQLite uses its online backup API (including WAL-backed databases).
PostgreSQL uses `pg_dump` custom archives imported from an exported
repeatable-read snapshot. Both write a new directory with the database plus a
manifest containing its SHA-256 digest, Alembic revision, integrity checks,
and table row counts. Existing output paths are never replaced.

From this directory, with `DATABASE_URL` pointing at the source database:

```sh
python -m app.db.backups create --output ./backups/signal-desk-2026-12-05
python -m app.db.backups verify ./backups/signal-desk-2026-12-05
python -m app.db.backups restore ./backups/signal-desk-2026-12-05 --database ./restored/signal_desk.db
```

For PostgreSQL, use the same `create` and `verify` commands. `pg_dump` and
`pg_restore` from the matching PostgreSQL major version must be on `PATH`. Restore
uses a PostgreSQL URL for a database that does not yet exist and requires
permission to create a database, for example:

```sh
python -m app.db.backups restore ./backups/signal-desk-postgres --database 'postgresql+psycopg://operator@localhost:5432/signal_desk_restored'
```

The PostgreSQL restore creates a new database, restores in one transaction,
checks the schema revision and row counts, and removes the database it created
if verification fails. It never cleans or replaces an existing database.

Restore always targets a new database or file. It verifies the manifest and
digest before restore, then checks SQLite integrity/foreign keys or the
PostgreSQL schema revision/row counts. Open the resulting database with the
same checkout and verify application startup before changing the configured
database URL. Keep backup directories protected like the source database:
they contain the same review, evidence, and operational records. These are
local recovery paths for the supported database engines. The digest detects
accidental changes; the unsigned manifest does not authenticate a backup
against a malicious writer. Encryption, remote retention, production backup
policy, and recovery objectives remain unverified deployment work.

### Restore and resume AgentOS work

For a local recovery rehearsal, keep the failed database unchanged and restore
to a new database name or SQLite path. Verify the backup artifact first, then
start the same checkout against the restored database in an isolated service
instance. `GET /api/v1/health` only confirms database connectivity; it does not check
AgentOS history integrity. For each run being recovered, read its tenant-bound
detail endpoint with the owning reviewer's configured credentials:

```sh
curl --fail --header "Authorization: Bearer $REVIEWER_TOKEN" \
  "http://localhost:$PORT/api/v1/departments/runs/$RUN_ID"
```

The run detail read verifies the hash-linked event history and returns `409`
if it fails integrity verification. Do not edit run events, the compatibility
timeline, or job state by hand. When the restored service starts, its recovery
poller reclaims running jobs after their lease expires (90 seconds by default)
and old queued jobs; inspect the returned run and tenant-scoped Operations view
until the job reaches a terminal state. Deterministic DAG steps resume from
their persisted checkpoints. If a provider call may have completed without a
checkpoint, AgentOS records an uncertain result and halts instead of retrying
the external call. Do not treat a healthy `/health` response as proof that
every run was recovered.

The local PostgreSQL recovery integration test covers a synthetic expired
lease through backup, restore to a fresh database, actual scheduler recovery,
and verified event-chain completion. This is a reproducible rehearsal, not a
production recovery objective or an authenticated backup guarantee.

## Authoring migrations

Add a new revision under `alembic/versions/`, inspect generated operations, and
test both a fresh upgrade and an upgrade from the prior revision. Treat released
revisions as immutable. SQLite is the default local database; PostgreSQL
backup/restore has local/CI coverage but still needs production deployment-lane
validation.

## GitHub CI event ingestion

To enable signed CI observations, configure `GITHUB_WEBHOOK_SECRET` in the
backend environment and set `GITHUB_WEBHOOK_REPOSITORY` to the exact
`owner/name`. Configure a repository webhook for the `workflow_run` event at
`/api/v1/atlas/webhooks/github/workflow-run`, with the same secret. The endpoint
accepts only completed pull-request runs from that repository and associates
them with a publication only when the PR URL, proposal snapshot, and published
commit SHA match. Without the secret, the endpoint returns 503. Manual publisher
reports remain labeled operator-reported and are not upgraded to verified CI.

## AgentOS cancellation

Set `AGENTOS_OPERATOR_TOKEN` to enable the bearer-authenticated
`POST /api/v1/departments/runs/{id}/cancel` endpoint. Requests are persisted by
revision `0003_agent_run_cancellation` and are idempotent. The worker observes
them between DAG steps and before provider calls; a provider request already in
flight is bounded by its request timeout. The shared token is an operator
secret, not individual identity or role-based access control. Keep the API on a
trusted network or behind authenticated ingress as described in
`platform/SECURITY-OPERATIONS.md`.

## Reviewer credentials

All API mutations require a bearer credential by default, except signed GitHub
workflow delivery and AgentOS cancellation, which use their own credentials.
Configure `REVIEWER_TOKENS_JSON` as a JSON object mapping stable
reviewer IDs to unique random tokens of at least 32 characters. The API stores
the mapped ID in its review/audit record, not the token; body-supplied reviewer
labels are ignored for attribution. Missing configuration fails closed. The
`ALLOW_UNAUTHENTICATED_REVIEWER_ACTIONS` switch is only for isolated local
demos and ephemeral E2E servers. The Studio shell accepts the token in memory
and calls `GET /api/v1/reviewer/identity` to validate it; a page reload clears
the token. External identity-provider integration is not included.

New AgentOS Plan Review decisions record the mapped approving principal in
`reviewed_by_actor`, separately from the contract's `reviewer_id` label.
Migration `0034` leaves earlier decision actors unknown instead of inferring
them from JSON. Unknown or inconsistent actor attribution cannot authorize an
idempotent replay of a local simulation decision; run details expose the mapped
actor separately for operator inspection.

For the Atlas hardware-evidence lifecycle, configure versioned
`ATLAS_ACCESS_POLICY_JSON` principals with explicit capabilities. V2 binds each
principal to a configured tenant and scopes hardware evidence, derived
observations, watchlist proposals, and delivery events; V1 remains compatible
and maps principals to the `legacy` tenant. Capabilities include
`evidence.read`, `evidence.submit`, `evidence.review`, `candidate.read`,
`candidate.author`, `candidate.publish`, and `api.mutate`. See
`platform/SECURITY-OPERATIONS.md` for the schema and migration behavior. Tenant
labels are configuration values, not proof of organizational or personal
identity, and other platform domains remain outside this tenant boundary.

Handled API responses include an `X-Request-ID`. Mutations and server errors emit
structured `api_request` logs with the request ID, route, status, duration, and
actor label; request bodies and credentials are excluded. Configure protected
log collection and retention in the deployment environment.

## Durable AgentOS execution

Run launches persist a hash-checked execution context and queue row in
`agent_run_jobs` before dispatch. A database lease elects one worker; each API
process runs one active job and a recovery poller that reclaims queued jobs older
than 2 seconds and running jobs after their 90-second lease expires. The response
path still dispatches the job immediately, while the poller covers process loss. Job claim,
completion, and recovery outcomes are recorded in the run event stream and the
telemetry endpoint reports queued/running/failed jobs and lease age.

On recovery, deterministic DAG steps resume from persisted node checkpoints.
If an external provider call was reserved but its output was not checkpointed,
AgentOS halts with a `provider_call_recovery_escalated` event instead of
retrying a potentially completed call. Replay comparisons share the durable job
context and are idempotent. Legacy running rows without a durable job are
quarantined as halted because their original request context cannot be
verified. The lease and queue live in the application database. PostgreSQL workers hold a lockable coordinator slot for the full job, enforcing
a shared-database limit across API processes. Set
`AGENTOS_GLOBAL_CONCURRENCY_LIMIT` to an integer from 1 to 64; it defaults to
1. `AGENTOS_TENANT_CONCURRENCY_LIMIT` optionally sets an additional per-tenant
ceiling from 1 to 64; it is disabled by default and its effective value is
clamped to the global cap and persisted in scheduler state. PostgreSQL holds tenant-specific durable slot locks
for each job, including across separate API processes. Saturated tenants remain
queued while other eligible tenants receive round-robin turns and FIFO order is
preserved within each tenant. SQLite applies the tenant ceiling with
process-local semaphores and does not coordinate across processes. Dispatch rotates
among eligible tenants in sorted round-robin order and selects each tenant's
oldest queued job, using run ID for stable ties. PostgreSQL serializes scheduler
cursor updates and lease claims through a state-row lock; SQLite uses a
process-local selector lock. Tenant Operations reports the effective tenant cap
and enforcement scope. These are concurrency ceilings, not rate or spend
quotas. Broker-backed dispatch remains open. At startup, configured
capacity reductions reconcile excess PostgreSQL coordinator rows away; active
jobs holding removed slots finish before the reduction completes, and workers
can only claim rows that remain. SQLite's gate remains process-local.
For external provider HTTP calls, AgentOS polls the durable cancellation row
every 100 ms while its killable local transport process waits. Cancellation
terminates that local process immediately, allows up to one second for process
exit, then force-kills it if needed. The run becomes aborted and the provider
attempt result is recorded as
`cancelled_local_transport_terminated_remote_outcome_unknown`; no fallback or
retry uses that uncertain response. This cannot establish that the remote
provider stopped processing or billing. Job contexts contain the
caller-supplied input needed to resume and follow the database's access and
retention controls.

Local KPI evaluation rows retain the mapped evaluator in the dedicated
`evaluated_by` field, checked against the actor in the immutable digest-pinned
outcome contract. Migration `0031_local_kpi_outcome_actor` leaves existing
rows `NULL`; historical payload labels are not treated as verified identity.
The API therefore refuses new independent outcome reviews and follow-up runs
for a migrated row whose evaluator is unknown; replan, plan meaning,
simulation, and measurement gates also require that mapped actor. Resume the
loop with a new evaluation under an authenticated principal rather than relying
on an old payload label to satisfy an identity gate.

Extraction follow-up evidence pins and their Meaning Reviews also retain
first-class tenant-local actors in `submitted_by_actor` and `reviewed_by_actor`.
Migration `0032_outcome_evidence_actors` preserves historic actor identity as
unknown (`NULL`); a legacy payload label cannot establish that a review is
independent, and new evidence-review/Fabric-plan authorization fails closed for
unknown or inconsistent actor records.

## Passing a Fabric call ceiling into AgentOS

`POST /api/v1/fabric/plan` can take an explicit `agent_os_budget_policy` for
`research-paper-to-mml`, an external router mode, a provider-call ceiling
from one through four, and a per-request timeout from one through ten seconds.
Both values are explicit operator policy. Pass the response's `agent_os_budget` object as
`fabric_agent_budget` to `POST /api/v1/departments/runs`. AgentOS verifies the
versioned contract, its digest, the embedded plan-request digest, workflow,
router mode, and ceiling before saving its own enforced `AgentProviderBudget`.
The ceiling is operator policy attached to the Fabric request; simulated
throughput and latency do not determine it. Configure the same
`FABRIC_AGENT_BUDGET_HMAC_SECRET` (at least 32 random bytes) in Fabric and AgentOS: the offer includes an
HMAC-SHA256 signature over its canonical digest, and AgentOS rejects unsigned,
modified, or unverifiable offers. This authenticates possession of the shared
deployment secret; it does not identify an individual operator. AgentOS enforces the provider-call ceiling
and applies the per-request HTTP timeout; provider tokens, aggregate run time,
and spend remain unbounded. This timeout is not a Fabric latency SLA.

## AgentOS run cancellation in Studio

The AgentOS run detail API derives `can_cancel` from the authenticated principal's
`agent.cancel` capability. The cancellation route enforces that capability and
tenant ownership. Studio displays its confirmation control only when the detail
response grants it; the browser uses the existing reviewer credential through
the API proxy and never receives a global operator token. Run detail shows the
durable request actor and time and refreshes through the terminal `aborted`
status. Stopping a local provider transport does not establish whether a remote
provider completed work or charged for it; that outcome remains unknown.
