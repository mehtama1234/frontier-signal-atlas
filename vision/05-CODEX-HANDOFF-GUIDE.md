# Codex Build Handoff Guide — Signal-Desk Studio (AtlasOS + FabricOS + AgentOS)

Use this handoff blueprint to instruct Codex (or any engineering agent) to implement the full-stack platform cleanly in bounded, testable milestones—starting from the verified JSON/Python artifacts already in this repository.

---

## 1. Target Monorepo Layout (To Be Created Under `apps/` or `platform/`)

```text
platform/
├── backend/
│   ├── pyproject.toml
│   ├── app/
│   │   ├── main.py                  # FastAPI app + CORS + SSE endpoints
│   │   ├── config.py                # DB, BlobStore, and Repo-Root settings
│   │   ├── db/
│   │   │   ├── models.py            # SQLAlchemy models (sources, claims, runs, work_nodes)
│   │   │   └── seed_from_repos.py   # Idempotent loader from taxonomy.json, watchlist.json, mml/, labs/
│   │   ├── services/
│   │   │   ├── atlas_service.py     # Provenance, Paper Findings, Red-Team Claims, Watchlist
│   │   │   ├── lab_runner.py        # Safe subprocess runner for labs/*.py + 2D sweep API
│   │   │   ├── agent_dag.py         # Verifier-gated WorkNode state machine + /think router
│   │   │   └── fabric_router.py     # Prefill/Decode roofline & GRPO/KL telemetry simulator/proxy
│   │   └── routers/
│   │       ├── atlas.py
│   │       ├── labs.py
│   │       ├── agents.py
│   │       └── fabric.py
│   └── tests/
│       ├── test_atlas_seed.py
│       ├── test_lab_sweeps.py
│       └── test_agent_gates.py
└── frontend/
    ├── package.json                 # Next.js 15, React 19, TypeScript, Tailwind CSS
    ├── src/
    │   ├── app/
    │   │   ├── layout.tsx           # Sidebar nav across /atlas, /labs, /agents, /fabric
    │   │   ├── atlas/page.tsx       # Themes, Paper Cards, Red-Team Table, 2027 Watchlist
    │   │   ├── labs/page.tsx        # Interactive 2D Phase-Transition Sandbox
    │   │   ├── agents/page.tsx      # Verifier-Gated DAG Monitor + /think Budget Meter
    │   │   └── fabric/page.tsx      # Roofline Plot + TTFT/TPOT + GRPO/KL Guard
    │   ├── components/
    │   │   ├── LimitBadge.tsx
    │   │   ├── PhaseHeatmap.tsx
    │   │   ├── DagCanvas.tsx
    │   │   └── RooflineChart.tsx
    │   └── lib/
    │       └── api.ts               # Typed client with static-JSON fallback mode
```

---

## 2. Phased Codex Execution Plan (4 Clean Milestones)

### Milestone 1 — Data Loader & Atlas API (`backend/app/db/` + `routers/atlas.py` + `routers/labs.py`)
- **Task:** Build FastAPI backend + SQLite/PostgreSQL schema and `seed_from_repos.py` that reads:
  - `taxonomy.json`, `mml/*.json`, `data/exports/lab-verification-results.json` from mounted Signal-Desk repos, plus `analysis/deep-audit/2027-falsifiable-watchlist.json`.
- **Acceptance Criteria:**
  - `GET /api/v1/atlas/themes` returns all themes grouped by `fundamental_limit`.
  - `GET /api/v1/atlas/watchlist` returns `SIG-01..SIG-08` with thresholds.
  - `POST /api/v1/labs/{lab_id}/run` executes deterministic simulation and returns JSON in < 500 ms.
  - `pytest backend/tests/test_atlas_seed.py backend/tests/test_lab_sweeps.py` passes (`exit 0`).

### Milestone 2 — AgentOS Verifier-Gated Runtime (`services/agent_dag.py` + `routers/agents.py`)
- **Task:** Implement the `WorkNode` state machine (`pending -> running -> verifying -> retrying | passed | escalated`), supporting `json_schema`, `shell_exit_0`, and `human` gates plus `/think` vs `/no_think` token budgeting and SSE streaming.
- **Acceptance Criteria:**
  - Unit test proves a failing `VerifierGate` triggers local retry and blocks downstream node execution until passed or escalated (`test_agent_gates.py` passes).

### Milestone 3 — FabricOS Control & Telemetry Plane (`services/fabric_router.py` + `routers/fabric.py`)
- **Task:** Implement disaggregated prefill/decode SLO estimator, `EAGLE-3` ridge-point toggle, and `GRPO/KL` over-optimization guard metrics stream.
- **Acceptance Criteria:**
  - `GET /api/v1/fabric/telemetry/roofline` returns valid arithmetic intensity, TTFT/TPOT, and KL-guard series.

### Milestone 4 — Signal-Desk Studio Frontend (`frontend/`)
- **Task:** Build Next.js + TypeScript + Tailwind UI with the 4 workspaces (`/atlas`, `/labs`, `/agents`, `/fabric`), supporting both live FastAPI mode and static-JSON preview mode.
- **Acceptance Criteria:**
  - `npm run build` and `npm run lint` pass with zero TypeScript errors.
  - All 4 routes render real seeded data from `frontier-signal-atlas` and `salp-letter-5` with interactive 2D phase-transition sliders and live DAG gate status.

---

## 3. Ready-to-Paste Prompt for Codex

> *"Read `vision/00-PLATFORM-VISION.md` through `vision/05-CODEX-HANDOFF-GUIDE.md` in `frontier-signal-atlas`. Implement Milestones 1–4 under `platform/backend` and `platform/frontend` in order, running `pytest` after Milestones 1–3 and `npm run build` after Milestone 4. Seed initial data directly from the existing `taxonomy.json`, `mml/*.json`, `labs/`, and `2027-falsifiable-watchlist.json` artifacts without inventing any numbers."*
