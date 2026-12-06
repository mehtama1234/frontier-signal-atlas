# North Star Bend 94: Configure the full local runtime through Compose

## North-star connection

The Docker Compose deployment starts PostgreSQL, FastAPI, and the Studio frontend, but key service settings were not forwarded to the backend. As a result, the documented container deployment could not use configured reviewer identity, signed Fabric budgets, operator cancellation, provider adapters, or authenticated GitHub workflow receipts without editing the Compose file.

## Shipped

- Compose now forwards Atlas access policy, legacy reviewer tokens, AgentOS cancellation token and global/optional tenant concurrency limits, Fabric budget-signing secret, GitHub webhook secret/repository, and optional OpenAI-compatible/llama.cpp settings.
- Secret values remain supplied by the deployment environment or Compose `.env`; no credential value is committed. `.env` files are now ignored by Git.
- Empty optional secrets retain fail-closed behavior. Local deterministic workflows do not require a provider API key.
- `make -C platform validate` parses the workflow and Compose YAML and asserts the backend runtime settings remain exposed. PyYAML is declared as an install dependency so a clean CI checkout can run this gate; the Studio hosted workflow now runs it. Compose's own normalized configuration check also passes.

## Boundaries

Forwarding an environment variable does not provision or validate its credential. Real identity-provider integration, production secret rotation, live webhook delivery, provider access, and hardware measurement remain external gates. Docker environment variables are visible to authorized container administrators; use the deployment's secret manager for shared installations. PostgreSQL still requires a strong deployment-supplied password.

## Acceptance

- The Compose backend can receive all settings needed for the local tenant-safe lifecycle without a source edit.
- Secret values remain out of version control and empty integrations remain unavailable.
- The documented single-host Compose deployment still exposes the frontend/backend only on loopback by default.
- The persistent platform goal remains active; this bend does not assert production readiness.
