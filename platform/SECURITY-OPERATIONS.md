# Signal-Desk Studio: security and operations posture

This is an engineering handoff for the current Studio code. It records observed boundaries and safe operating conditions; it is not a security certification.

## Current deployment boundary

The FastAPI application currently has no built-in authentication, role checks, tenant isolation, or request-level authorization. Atlas review, watchlist status, and AgentOS endpoints can write data. Run it only on a trusted development network or behind an authenticated, access-controlled reverse proxy. Do not expose the backend directly to the public internet.

The lab runner starts a separate Python interpreter with isolated Python flags, a temporary working directory, a wall-clock timeout, and POSIX limits for CPU time, address space, file size, open descriptors, and core dumps. Bubblewrap creates a per-job user namespace with UID/GID 65534 and network, PID, IPC, and UTS namespaces. It provides a read-only root view, hides workspace, application, repository, experiment, data, home, runtime, and temporary mountpoints, mounts the lab source read-only, and provides one temporary writable scratch directory. Before lab code runs, the worker sets `RLIMIT_NPROC` to 32; the sandbox test verifies that excess child creation is denied. The process ceiling is scoped to the job namespace. The worker process group is killed on timeout, and provider credentials are omitted from its environment. Lab execution fails closed with HTTP 503 if bubblewrap or required namespace setup is unavailable. The backend image installs bubblewrap, but the deployment host must also permit its namespace setup; validate this in the target runtime. These controls do not provide a host-level dedicated worker service identity, CPU/memory cgroup quota, or a minimal filesystem allowlist: other host files remain readable through the read-only root view. Treat lab code as trusted repository code and keep the service off untrusted multi-user networks until that boundary is strengthened.

Model provider credentials are read from environment variables such as `OPENAI_COMPAT_API_KEY`. Do not put provider credentials in source files, review ledgers, run manifests, issue bodies, or browser storage. Restrict outbound network access to the configured provider and local inference endpoint at the deployment layer.

The default database configuration is suitable for local/test use. A production deployment needs a managed database, encrypted transport and storage, backup/restore verification, retention rules, and access controls before it stores sensitive user reviews or private source material.

## Before a shared or production deployment

- Choose an identity provider and define reviewer, operator, and read-only roles. Enforce authorization in the API, not only in the UI or proxy.
- Define tenant boundaries, private-source policy, retention, deletion, and export access before enabling multiple teams.
- Put the service behind TLS and authenticated ingress; use a secret manager and rotate provider credentials.
- Keep bubblewrap namespace and filesystem isolation enabled, add CPU/memory cgroup quotas and a dedicated host-level worker service identity, and verify outbound isolation at the deployment boundary.
- Configure a durable database, backups, restore drills, migration review, and retention for audit logs and raw measurement artifacts.
- Alert on authentication failures, write volume, queue age, verifier failures, budget exhaustion, provider timeouts, migration failures, and publication failures.
- Preserve export hashes and source references during incident snapshots; record repairs as new events rather than overwriting review history.

## Incident response

1. **Suspected unauthorized write:** disable the write route at ingress, preserve the database and audit events read-only, record the deployed revision and time window, and compare ledger/evaluation exports against source hashes.
2. **Provider credential exposure:** revoke and rotate the secret at the provider, disable the affected provider route, inspect logs for accidental credential capture, then restore only after confirming the runtime configuration.
3. **Evidence integrity mismatch:** stop publication, retain the mismatching inputs and hashes, create a new review/evaluation event after investigation, and do not rewrite the historical event.
4. **Runaway job or lab:** request AgentOS cancellation to stop at its next safe step boundary, terminate a lab worker/container if necessary, preserve logs and resource telemetry, and keep external execution disabled until limits and recovery behavior are verified.
5. **Database or migration failure:** stop writes, preserve a backup, inspect migration state, and restore or apply a reviewed forward migration. Do not delete audit tables to recover service.

## Evidence and operations labels

Every reported result must be labeled `simulation`, `replay`, `hardware_measurement`, or `unknown`. A test pass is evidence about the test setup only. The current cloud workspace has no `nvidia-smi`, llama.cpp binary, or GGUF model files; no hardware performance result is available from it.

AgentOS startup and periodic scans resume manifest-verified active runs from persisted node checkpoints. SQL-backed expiring leases prevent multiple processes from owning the same run and cap execution at four shared worker slots. A separate 16-permit database admission pool bounds persisted active or queued runs across service processes. Launch, replay, human approval, and recovery must hold a permit; terminal runs release it. The process-local run dispatcher still caps submissions at two active and eight queued tasks. API requests return 503 when local dispatch or shared admission capacity is full. When all global worker slots are occupied, an admitted run remains in the database and a later recovery scan retries it; duplicate scans for a queued run are coalesced. Task exceptions are logged, and telemetry reports local and shared queue age, rejections, failures, global worker occupancy, and shared admission occupancy. A synthetic worker-process exit while holding live leases after persisting admission state, followed by lease expiry and a fresh FastAPI process running startup recovery, is failure-injection tested in `platform/backend/tests/test_agent_recovery.py`; the local queue is not a broker, and production outage/restart testing remains open.

Atlas review and watchlist publication requests store immutable snapshots and a pinned base commit in `review_publication_requests`. Operators can inspect pending work with `python scripts/process_review_publication_outbox.py --list`, validate one request with `--id <request-id>` (dry-run), or explicitly create/update its human-reviewed PR with `--id <request-id> --publish`. Run the command with the same `DATABASE_URL` as Signal-Desk. Watchlist exports label every status as a candidate for human review and omit free-form raw evidence and notes; they include evidence hashes and sources when supplied. The publisher requires local Git and authenticated `gh` access, never merges, and records the branch, proposal commit, generated file SHA-256 values, PR URL, and append-only processing events in the outbox. After GitHub Actions finish, run `python scripts/process_review_publication_outbox.py --id <request-id> --refresh-ci` to store a snapshot of the PR head's check runs and commit statuses. Repeated snapshots with unchanged results do not duplicate CI events; changing results append a new event. A request in `processing` can be reclaimed after its 30-minute lease expires; rerunning the deterministic branch updates the same proposal if the previous process published before it recorded completion.

The department telemetry endpoint and Studio overview now expose persisted-event counts for active-run age, cancellations, restart recovery, budget exhaustion, manifest coverage, and replay comparisons. These counters describe the current run ledger only; collect representative operational data before setting SLOs. Provider token use is intentionally reported as unknown.

The remaining production gates include API authentication/authorization, CPU/memory cgroup quotas and a dedicated host-level lab worker identity, broker-backed scheduling and production outage/restart tests, operational SLOs based on representative measurements, a named operational owner, and database restore drills. Shared SQL admission control and synthetic local worker-crash recovery are implemented, but do not establish production readiness.
