# Unified Platform Vision & Production Architecture

## 1. Platform Vision

Turn any research question or course concept into **source-pinned, hardware-bounded, human-reviewed AI execution** with an immutable audit trail from first principles to silicon.

Every idea moves through six explicit stages without hidden steps or unverified claims:

1. **Question & Constraint Capture** — Declare the research question, everyday plain-language framing (4–6 ordinary words, zero jargon), and hard latency/memory/safety constraints.
2. **Source-Pinned Evidence Organization** — Attach exact source paths, SHA-256 hashes, 3-Lens Triangulation (`Academia`, `Industrial Lab`, `Industry`, `Gap Diagnosis`), and 5-Rung Why-Ladders bottoming out in one of the 6 fundamental limits (`information`, `waiting_or_movement`, `feedback_or_delay`, `sample_support`, `boundary_constraint`, `incentive_or_proxy_gap`).
3. **Hardware-Bounded Planning & Execution** — Encode a digest-pinned `MissionSpec` + `EvidenceBundle` (`?handoff_b64=`) into **RooflineOS** and **AgentOS**, compile against roofline ceilings across 5 hardware families (`Serving`, `Quantization`, `Edge/MCU`, `Cluster`, `Visual`), and enforce a fail-closed Preflight Gate.
4. **Governed Evaluation & Rollback** — Run deterministic Zero-GPU labs or governed canary rollouts (`ElasticServe` / `roofline-router`) with automatic latency rollback and append-only ledger logging.
5. **Human Meaning Review Gate** — Route runtime drift (`?drift_b64=`) and draft research packets back to the blind **Human Meaning Review** queue (`/blind`). Machines harvest, compile, and test; only an independent human reviewer may flip `claims_allowed` from `false` to `true`.
6. **Immutable Audit Trail** — Preserve SHA-256 digests, request IDs, tenant boundaries, and replayable receipts across both SQLite WAL / PostgreSQL and JSONL ledgers.

---

## 2. Modular Four-Plane Architecture

| Plane | Repository / Routes | Responsibility | Contract Boundary |
| --- | --- | --- | --- |
| **Signal-Desk Studio** | `frontier-signal-atlas` (`/floor`, `/studio`, `/landscape`, `/courses`, `/blind`, `/operations`) | 44-repo constellation, 582 MML briefs, 20 topics / 97 subtopics (94 counted trends plus 3 draft notes; Measured, counted on 2026-12-24), 3-Lens synthesis, Blind Review Gate | Emits `?handoff_b64=` `MissionSpec`; ingests `?drift_b64=` draft proposals |
| **RooflineOS** | `mit-65940-efficient-ai-concepts-research` (`MissionControl`, `ElasticServe`, `BitSmith`, `TinyForge`, `ClusterCoPilot`, `FastGen`) | Roofline physics compiler, fail-closed Preflight Gate, SQLite WAL append-only ledger, Prometheus `/metrics`, `/api/v1/ready` | Enforces tenant/OIDC auth, security headers, rate limits, and canary rollback |
| **AgentOS** | `frontier-signal-atlas` (`/agents`) + backend runs API | Multi-step agent run execution, SSE event streaming, terminal-run abort cleanup, `TaskProgress` & `ConsentLedgerTable` | Scoped RBAC + structured JSON request logging + graceful shutdown drain |
| **World Models & Physical AI OS** | `upenn-cis6280` + `/landscape` | Learned dynamics, model predictive control (MPC) safety envelopes, partial differential equation (PDE) surrogates, and falsifier-gated claims | Disproof-test contract + `claims_allowed: false` until verified |

Shared visual language and accessible primitives are provided by `@mehtama1234/signal-desk-ui` (`PanelBoundary`, `StateBanner`, `EvSealedBoard`, `ScLedgerBoard`, `ArchitectureDiagram`, `TaskProgress`, `ConsentLedgerTable`).

---

## 3. Production Readiness & Horizontal Scaling Topology

### Implemented Software Hardening
- **Observability & Tracing:** `X-Request-Id` propagation and structured JSON HTTP latency logs in both Atlas (`platform/backend/app/main.py`) and RooflineOS (`platform/backend/app/middleware.py`).
- **Health vs. Readiness:** Dedicated `GET /api/v1/ready` probe in RooflineOS verifying SQLite `WAL` journal mode and append-only table readability (`simulation_runs`, `platform_contract_records`).
- **Security Posture:** Env-driven CORS allowlists (`ROOFLINE_CORS_ORIGINS`), strict response security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy`), and optional sliding-window rate limiting (`ROOFLINE_RATE_LIMIT_RPM`) on compute POST endpoints.
- **Database Concurrency:** SQLite configured with `PRAGMA journal_mode=WAL`, `PRAGMA busy_timeout=5000`, `PRAGMA synchronous=NORMAL`, and `PRAGMA foreign_keys=ON` for concurrent multi-worker local/single-node deployments.
- **Frontend Modularity:** `/floor` decomposed into single-responsibility modules (`floorData.ts`, `PlatformFloorSheet.tsx`, `CoverageMatrixSheet.tsx`, `HardwareBudgetSimulator.tsx`, `EvidenceRegisterSheet.tsx`) backed by Vitest unit tests and Chromium responsive E2E checks (`360px`, `768px`, `1280px`).

### Multi-Node Scaling Path (When External Infrastructure Is Attached)
1. **Edge & TLS:** Reverse proxy (Caddy / Envoy / Cloud Load Balancer) terminating TLS and routing `/api/*` to stateless API replicas and `/` to static Next.js / Vite CDN bundles.
2. **Stateless API Replicas:** Scale FastAPI workers horizontally behind `/api/v1/ready` readiness checks.
3. **Shared State & Coordination:** Move append-only ledgers from single-node SQLite WAL to PostgreSQL (preserving `BEFORE UPDATE` / `BEFORE DELETE` immutability triggers) and back rate-limiting / SSE pub-sub with Redis.
4. **Isolated Execution Workers:** Run GPU serving (`vLLM` / `TensorRT-LLM`), low-bit number packing calibration, and Zero-GPU Python labs on isolated worker queues with digest-pinned inputs.
5. **Telemetry & Alerting:** Scrape RooflineOS `/metrics` into Prometheus + Grafana with alerts on canary latency breaches and preflight denials.

---

## 4. Honest External Acceptance Gates (Still `HOLD`)

Software readiness does not substitute for external physical or human verification. The following gates remain explicitly `hold` (`claims_allowed: false`) until external resources are supplied:

- **External GPU Hardware:** Live NVIDIA H100/A100/B200 or edge MCU target for real hardware telemetry calibration (currently local CPU/Zero-GPU rehearsal only).
- **Production OIDC / JWKS Identity Provider:** External issuer configuration for multi-tenant operator/reviewer word pieces.
- **Independent Human Meaning Review:** Human sign-off in `/blind` to promote verified draft briefs from `claims_allowed: false` to `true`.
