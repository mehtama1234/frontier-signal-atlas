# Production Deployment & Enterprise Launch Guide

This guide takes **Frontier Signal Atlas** from local/GitHub Pages mode to a full-stack, multi-user, enterprise-ready production deployment connecting the **Next.js Signal-Desk Studio** frontend (`platform/frontend/`) to the **FastAPI + PostgreSQL 16 + Redis** backend (`platform/backend/`).

## 1. Architecture Overview

| Layer | Technology | Hosting Target | Config File |
|---|---|---|---|
| **Public Distribution Portal & 17 PDFs (8 decks, 9 whitepapers; Measured, counted on 2026-12-24)** | Static Coffee & Cream HTML + Vector PDFs | GitHub Pages (already live) | `.github/workflows/ci-pages.yml` |
| **Interactive Studio Frontend** | Next.js 15 + React + `signal-desk-ui` | Vercel / Cloudflare | `platform/frontend/vercel.json` |
| **Verification & Review API** | FastAPI + Alembic + 5 Platform OS Engines | Render / Fly.io / Cloud Run | `platform/render.yaml` |
| **State & Audit Ledger** | PostgreSQL 16 + Redis | Managed Postgres + Redis | `platform/render.yaml` |

## 2. One-Click Backend Deployment (Render)

1. Connect `mehtama1234/frontier-signal-atlas` in Render and choose **New → Blueprint**, selecting `platform/render.yaml`.
2. Set `CORS_ALLOW_ORIGINS` to your production frontend origin (for example `https://studio.yourdomain.com`).
3. Verify health at `GET https://<api-host>/api/v1/health/live` and live prototype execution at `GET https://<api-host>/api/v1/prototypes/fabric-roofline?params_b=70&bytes_per_param=0.5&batch_size=16`.

## 3. One-Click Frontend Deployment (Vercel)

1. Import `mehtama1234/frontier-signal-atlas` in Vercel and set **Root Directory** to `platform/frontend`.
2. Set environment variable `NEXT_PUBLIC_API_URL=https://<api-host>`.
3. Deploy and verify `/whitepapers`, `/decks` (including `DECK-06` Investor Pitch), `/prototypes` (click **Run Live via Backend API**), and `/blind` (Community Meaning-Review Workbench).

## 4. Enterprise Security & Community Governance Checklist

- Keep `ALLOW_UNAUTHENTICATED_REVIEWER_ACTIONS=false` in production so all `POST/PUT/PATCH/DELETE /api/v1/*` mutations require signed reviewer word pieces.
- Enable automated daily `pg_dump` backups (already verified by `platform/backend/tests/test_postgres_backup_restore.py`).
- Keep every newly ingested trend, whitepaper, and deck at `review_status: "draft_awaiting_meaning_review"` and `claims_allowed: false` until a verified reviewer logs an Accept decision in `/blind`.
