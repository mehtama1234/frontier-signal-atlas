# Signal-Desk Studio: security and operations posture

This is an engineering handoff for the current Studio code. It records observed boundaries and safe operating conditions; it is not a security certification.

## Current deployment boundary

The FastAPI application currently has no built-in authentication, role checks, tenant isolation, or request-level authorization. Atlas review, watchlist status, and AgentOS endpoints can write data. Run it only on a trusted development network or behind an authenticated, access-controlled reverse proxy. Do not expose the backend directly to the public internet.

The lab runner starts a separate Python interpreter with isolated Python flags, a temporary working directory, and a wall-clock timeout. It does not currently provide an OS sandbox, network namespace, memory quota, filesystem allowlist, or CPU quota. Treat lab code as trusted repository code and keep the service off untrusted multi-user networks until that boundary is strengthened.

Model provider credentials are read from environment variables such as `OPENAI_COMPAT_API_KEY`. Do not put provider credentials in source files, review ledgers, run manifests, issue bodies, or browser storage. Restrict outbound network access to the configured provider and local inference endpoint at the deployment layer.

The default database configuration is suitable for local/test use. A production deployment needs a managed database, encrypted transport and storage, backup/restore verification, retention rules, and access controls before it stores sensitive user reviews or private source material.

## Before a shared or production deployment

- Choose an identity provider and define reviewer, operator, and read-only roles. Enforce authorization in the API, not only in the UI or proxy.
- Define tenant boundaries, private-source policy, retention, deletion, and export access before enabling multiple teams.
- Put the service behind TLS and authenticated ingress; use a secret manager and rotate provider credentials.
- Limit outbound hosts and isolate generated code/labs with OS-level CPU, memory, process, filesystem, and network controls.
- Configure a durable database, backups, restore drills, migration review, and retention for audit logs and raw measurement artifacts.
- Alert on authentication failures, write volume, queue age, verifier failures, budget exhaustion, provider timeouts, migration failures, and publication failures.
- Preserve export hashes and source references during incident snapshots; record repairs as new events rather than overwriting review history.

## Incident response

1. **Suspected unauthorized write:** disable the write route at ingress, preserve the database and audit events read-only, record the deployed revision and time window, and compare ledger/evaluation exports against source hashes.
2. **Provider credential exposure:** revoke and rotate the secret at the provider, disable the affected provider route, inspect logs for accidental credential capture, then restore only after confirming the runtime configuration.
3. **Evidence integrity mismatch:** stop publication, retain the mismatching inputs and hashes, create a new review/evaluation event after investigation, and do not rewrite the historical event.
4. **Runaway job or lab:** terminate the worker/container, preserve logs and resource telemetry, and keep external execution disabled until limits and recovery behavior are verified.
5. **Database or migration failure:** stop writes, preserve a backup, inspect migration state, and restore or apply a reviewed forward migration. Do not delete audit tables to recover service.

## Evidence and operations labels

Every reported result must be labeled `simulation`, `replay`, `hardware_measurement`, or `unknown`. A test pass is evidence about the test setup only. The current cloud workspace has no `nvidia-smi`, llama.cpp binary, or GGUF model files; no hardware performance result is available from it.

The remaining production gates include API authentication/authorization, OS-level execution isolation, durable job cancellation/recovery, operational metrics and SLOs, a named operational owner, and restore/failure-injection evidence.
