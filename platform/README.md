# Signal-Desk Studio

Signal-Desk Studio connects a source-indexed research catalog, deterministic simulation labs and verifier-gated department runs.

## Review an extraction policy

Open the Decision desk at `/`. The paper card links to the versioned FrugalGPT abstract. The local question is whether routine extraction can move to a cheaper model while contested claims and missing evidence still receive deep review.

Select **Open published** to load the latest measured comparison into the local decision history. Opening it again retrieves the same run and any signed review. For a blinded review, give the reviewer the **Open blinded reviewer session** link before showing them the outcomes. After they finish, use their session ID and documented labor and compute rates to attach the timed receipt. Interrupted time is excluded from labor.

Run the worked example with single-source routing, then repeat with the all-cases stress test. Each run freezes the tested outputs, source notes, criteria, routing scope and reviewer rate. Inspect a case to compare both outputs against its source. Flag unsupported outputs even when their wording passes the automatic check. Before approving a scoped pilot, the reviewer must inspect every pair and record a rationale and a reopening condition. Signed reviews can be revisited in Decision history.

For a deployment review, select **Team traces**, download the example format and paste a paired JSON dataset containing the team’s measured outputs. Each case supplies its source note, expected citation, required qualifiers and one output for each model. Charges include all attempts, and review time is in minutes. Cost per accepted brief includes spend on rejected outputs. The example uses authored traces and illustrative costs. Its signed result is a rehearsal. Recording a pilot leaves rollout to the accountable team.

The catalog counts and flywheel remain accessible from **Overview** at `/overview`.

## Start locally

Keep the research checkouts beside `frontier-signal-atlas`, or set `REPOS_ROOT` to their common parent. From `platform/backend`, use Python 3.11 or newer.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
uvicorn app.main:app --port 8000
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1`. The backend creates SQLite tables and seeds an empty database on startup. Run `python -m app.db.seed_from_repos` to refresh it after changing the research checkout. Existing watchlist decisions are preserved.

In a second terminal, from `platform/frontend`, run `npm install` followed by `npm run dev`. Open [the studio](http://localhost:3000). The [API reference](http://localhost:8000/docs) exposes the request contracts. Set `API_ORIGIN` before building for a different backend host.

## Docker

From `platform`, run `make dev` (or `docker compose up --build`). The stack includes PostgreSQL 16 with a named data volume, Redis, FastAPI and Next.js. Source checkouts are mounted read-only. Before a shared installation, set `POSTGRES_PASSWORD` and provide reviewer credentials through `REVIEWER_TOKENS_JSON` or `ATLAS_ACCESS_POLICY_JSON`; the backend otherwise fails closed on authenticated routes. `FABRIC_AGENT_BUDGET_HMAC_SECRET` enables signed Fabric-to-AgentOS budgets, `SIGNAL_DESK_BACKUP_KEYRING_JSON` plus `SIGNAL_DESK_BACKUP_ACTIVE_KEY_ID` enable versioned AES-256-GCM backup keys, and `AGENTOS_OPERATOR_TOKEN` enables the legacy operator cancellation path. `GITHUB_WEBHOOK_SECRET` plus `GITHUB_WEBHOOK_REPOSITORY` enable authenticated workflow receipts. Keep populated values in the deployment environment or secret manager, never in the repository. Empty optional credentials keep those integrations disabled. `OPENAI_COMPAT_BASE_URL` and `OPENAI_COMPAT_API_KEY` configure an optional provider; local deterministic flows need no provider key. `AGENTOS_GLOBAL_CONCURRENCY_LIMIT` defaults to one; set `AGENTOS_TENANT_CONCURRENCY_LIMIT` to add a tenant ceiling. PostgreSQL credentials in URLs must be URL-safe.

For a credential-free first-run setup, use `make init-local` before `make dev-docker`. It creates ignored `platform/.env` and `platform/.local-credentials` files with random credentials for two independent principals in one local-only tenant, plus a private backup-encryption key. Use those bearer tokens to sign in to the Studio. The command refuses to overwrite either file; move the existing files aside before rotating local credentials. Once the stack is running, `make verify-local-compose-auth` checks both principal tokens against the configured API and confirms invalid tokens are rejected. These credentials are not an identity provider and must not be reused for a shared or production deployment.

After starting the stack, run `python3 scripts/verify_compose_mounts.py` from `platform` to compare the Compose backend's declared source mounts and resource policy with running containers. It requires exactly the `/repos` and `/experiments` backend binds, both read-only, checks the isolated lab worker's read-only source mount, constrained scratch space, private RPC network, credential boundary and capability profile, rejects privileged mode, and confirms Docker enforces CPU, memory, and swap caps for all five services. The hosted Compose smoke runs the same check; limits are local development defaults and do not establish production capacity.

### Encrypted database backups

When `SIGNAL_DESK_BACKUP_KEYRING_JSON` and `SIGNAL_DESK_BACKUP_ACTIVE_KEY_ID` are configured, `python -m app.db.backups create --output <new-directory>` writes only an AES-256-GCM encrypted database payload and its digest manifest. The keyring maps stable IDs to 32-byte keys encoded as 64 hexadecimal characters. Keep old key IDs in the ring while backups encrypted with them must remain recoverable. To rotate, add a fresh key ID, set it active, create and verify a new backup, and retain previous keys until their backups expire. Older artifacts without a key ID use the `default` key ID. The legacy `SIGNAL_DESK_BACKUP_KEY` setting remains supported as key ID `default`. Run `verify <directory>` before restore; when a matching key is configured it authenticates and checks the decrypted database inventory. `restore <directory> --database <new-database>` restores only to a destination that does not already exist. Without the required key, verification checks the encrypted artifact digest but cannot authenticate or restore the database. Store key material in a separate protected secret store; this is not a managed key service or a production backup/retention policy.

To rehearse recovery for an existing local SQLite database, run `make restore-rehearsal` from `platform` (or override `DATABASE_URL` with another file-backed SQLite URL). For PostgreSQL, run `make postgres-restore-rehearsal` with `DATABASE_URL` set to an existing application database. The PostgreSQL command makes and verifies a temporary backup, restores to a uniquely named temporary database, compares the migration and row-count inventory, prints a short result, and drops the restored database and temporary artifacts. It preserves the source database. Both commands use the configured backup keyring when present. PostgreSQL rehearsal requires permission to create and drop databases, matching `pg_dump`/`pg_restore` clients, and the source at the current single Alembic head; it refuses the maintenance database as a source.

## Verification

Run `pytest -v` under `backend` and `npm run build` under `frontend`. Each integration test uses its own temporary SQLite database. To run the clean-checkout synthetic Atlas → Fabric → AgentOS → site proposal flow, use `make north-star-e2e` from `platform`; it creates a Git-pinned synthetic source, records a test reviewer event, and validates both proposal artifacts in disposable worktrees without pushing or merging a PR. `make test` includes this integration test.

## Model and runtime scope

- The phase grid uses SALP lab09's equations, seeded random path order and threshold units. Matrix rows correspond to y and columns to x. HPMA returns a probability and Kelly returns a percentage.
- The roofline is an analytic 70B-model scenario derived from the Atlas bandwidth lab. It assumes 80 layers at width 8192, 8× GQA or 28× MLA KV compression, and three accepted tokens per speculative verification step. TTFT includes a decode step of queue interference in the colocated scenario.
- KL steps are distances `d = sqrt(KL)`. The CS329H lab04 gold curve uses `d × (1 − β × log(1+d))`. Optional noise subtracts a linear penalty. The brake marks the first sampled distance at or beyond the analytic peak.
- Departments run deterministic local tasks. The PR blueprint verifies a built-in arithmetic contract with pytest and a syntax-tree check. The token meter compares per-node routing budgets. It estimates spend without calling a model provider.
- Lab submissions persist in a tenant-owned queue and return HTTP 202. The queue admits at most eight pending/running attempts per tenant and 64 total. A database-locked singleton lease keeps one sandbox attempt active across backend workers; its persistent tenant cursor schedules eligible tenants in round-robin order and eligible jobs FIFO within each tenant. Jobs use a 20-second claim lease, recover after expiry, fence stale workers with a lease token, retry worker-busy/unavailable responses at most three times, and preserve every transition in the immutable event ledger. Studio polls queued/running attempts and shows terminal results or failures. Operations reports only the requesting tenant's queue counts and oldest queued job age. This is a small local database scheduler with one active job, not a multi-slot broker or production fairness SLO. In Compose, lab scripts execute one at a time in a dedicated worker with no database or provider credentials, an authenticated backend-only RPC path, a read-only repository bind, bounded scratch storage, and a five-second execution budget. Bubblewrap builds a minimal read-only runtime and isolates network/PID/IPC/UTS; a minimal `setpriv` wrapper drops the capability sets, switches to UID/GID 65534, and prevents privilege gains before the script runs. The worker container still requires a narrow set of powerful Linux capabilities and an unconfined seccomp profile for namespace setup; treat this as a local trusted-checkout boundary, not production-grade host isolation. Seed only trusted checkouts.

