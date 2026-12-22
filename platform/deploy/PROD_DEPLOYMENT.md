# Production Deployment Profile (`docker-compose.prod.yml`)

This directory contains the production container stack for **Frontier Signal Atlas** (Enterprise Control Plane + Community Review Portal + Signal-Desk Studio).

## Stack Topology

| Service | Image / Build | Purpose | Healthcheck |
| --- | --- | --- | --- |
| `postgres` | `postgres:16-alpine` | Primary transactional store | `pg_isready` |
| `redis` | `redis:7-alpine` | Ephemeral cache, rate-limit counters, worker coordination | `redis-cli ping` |
| `backend` | `../backend` (FastAPI) | Control plane, community review API, evidence & audit bundles | `GET /api/v1/health/ready` |
| `frontend` | `../frontend` (Next.js) | Signal-Desk Studio UI (`/enterprise`, `/community`, research views) | Depends on healthy `backend` |
| `caddy` | `caddy:2-alpine` | Automatic TLS (Let's Encrypt) + `/api/*` & `/` reverse proxy | Ports `80`, `443` |

## Required Environment Variables

```bash
export POSTGRES_PASSWORD="<strong-random-secret>"
export ATLAS_DOMAIN="atlas.yourcompany.com"
export PUBLIC_ORIGIN="https://atlas.yourcompany.com"
export OIDC_ISSUER="https://idp.yourcompany.com/"
export OIDC_JWKS_URL="https://idp.yourcompany.com/.well-known/jwks.json"
```

Launch from `platform/deploy/`:

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

## Honest External Readiness Gates

Deploying this stack makes the software infrastructure production-ready, **not** the external claims. The control plane (`GET /api/v1/enterprise/orgs/{org_id}/usage` and `/audit-bundle`) keeps all three external gates explicitly marked `pending_external` until verified outside the codebase:

1. **Gate 1 — External GPU Hardware Evidence (`pending_external`)**:
   - No synthetic or simulated roofline number is treated as measured hardware truth.
   - Requires uploading signed telemetry bundles from real H100/B200 hardware runs with verified SHA-256 receipts.
2. **Gate 2 — Enterprise OIDC / SSO Identity (`pending_external`)**:
   - `ALLOW_UNAUTHENTICATED_REVIEWER_ACTIONS` is locked to `"false"` in `docker-compose.prod.yml`.
   - Requires provisioning live `OIDC_ISSUER` and `OIDC_JWKS_URL` endpoints from the customer's identity provider and validating JWT signature verification against live JWKS.
3. **Gate 3 — Human Blind Meaning Review Quorum (`pending_external`)**:
   - Every trend packet and community disproof starts with `claims_allowed: false` and `review_status: "draft_awaiting_meaning_review"`.
   - `claims_allowed` flips to `true` only after `accept >= 2` distinct human reviewers and `reject == 0` in the blind review queue (`/api/v1/community/review-queue`).
