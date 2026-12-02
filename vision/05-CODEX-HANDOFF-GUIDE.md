# Codex End-to-End Build Specification — Signal-Desk Studio (`AtlasOS` + `FabricOS` + `AgentOS`)

> **Goal:** Build a complete, runnable, end-to-end full-stack platform under `platform/` in `frontier-signal-atlas` (`platform/backend` + `platform/frontend` + `platform/docker-compose.yml`) with **zero mocked-up science**: every theme, claim, MML packet, Zero-GPU simulation, and 2027 watchlist KPI must be seeded from the verified files already in `frontier-signal-atlas` and its sibling `mehtama1234/*-concepts-research` repos.

---

## 1. Exact Target Directory Tree

```text
platform/
├── docker-compose.yml                     # Postgres 16 + Redis + Backend + Frontend
├── Makefile                               # `make dev`, `make seed`, `make test`, `make build`
├── backend/
│   ├── pyproject.toml                     # fastapi, uvicorn, sqlalchemy>=2.0, aiosqlite/psycopg, pydantic>=2, sse-starlette, pytest, httpx
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                        # FastAPI app, lifespan (auto-init DB + seed if empty), CORS, routers
│   │   ├── config.py                      # Settings via pydantic-settings (DATABASE_URL, REPOS_ROOT, BLOB_DIR)
│   │   ├── db/
│   │   │   ├── __init__.py
│   │   │   ├── session.py                 # Engine + AsyncSessionLocal / SessionLocal + Base
│   │   │   ├── models.py                  # Exact ORM models (Section 2)
│   │   │   └── seed_from_repos.py         # Idempotent CLI & startup seeder (Section 3)
│   │   ├── schemas/
│   │   │   ├── atlas.py                   # Pydantic v2 response/request schemas
│   │   │   ├── labs.py
│   │   │   ├── agents.py
│   │   │   └── fabric.py
│   │   ├── services/
│   │   │   ├── atlas_service.py           # Query themes, paper findings, red-team claims, MML packets, watchlist
│   │   │   ├── lab_runner.py              # Safe subprocess runner for `labs/lab*.py` + 2D sweep engine
│   │   │   ├── agent_dag.py               # Verifier-gated WorkNode DAG runtime + /think router + SSE event emitter
│   │   │   └── fabric_router.py           # Roofline calculator, Disaggregated vs Colocated SLO sim, GRPO/KL curve engine
│   │   └── routers/
│   │       ├── health.py                  # GET /api/v1/health
│   │       ├── atlas.py                   # /api/v1/atlas/*
│   │       ├── labs.py                    # /api/v1/labs/*
│   │       ├── agents.py                  # /api/v1/departments/*
│   │       └── fabric.py                  # /api/v1/fabric/*
│   └── tests/
│       ├── conftest.py                    # Temp SQLite DB + TestClient fixture
│       ├── test_seed_and_atlas.py
│       ├── test_labs_and_sweeps.py
│       ├── test_agent_verifier_gates.py
│       └── test_fabric_roofline_and_kl.py
└── frontend/
    ├── package.json                       # next@15, react@19, typescript, tailwindcss, lucide-react
    ├── tsconfig.json
    ├── next.config.ts                     # Proxy `/api/*` -> `http://localhost:8000/api/*` in dev
    ├── src/
    │   ├── app/
    │   │   ├── layout.tsx                 # Persistent left rail nav + top status bar
    │   │   ├── page.tsx                   # Executive Platform Flywheel overview (3 North Stars + live counts)
    │   │   ├── atlas/page.tsx             # Themes x 6 Limits matrix, Paper Cards Drawer, Red-Team Flip Table, 2027 Watchlist
    │   │   ├── labs/page.tsx              # Interactive 2D Phase-Transition Sandbox (sliders -> live API -> heatmap)
    │   │   ├── agents/page.tsx            # Verifier-Gated DAG Builder/Runner + Live SSE Gate Logs + /think Budget Meter
    │   │   └── fabric/page.tsx            # Disaggregated Roofline Plot + EAGLE-3 Knee + GRPO/KL Guard Curve
    │   ├── components/
    │   │   ├── SidebarNav.tsx
    │   │   ├── LimitBadge.tsx             # Color-coded badge for the 6 fundamental limits
    │   │   ├── PaperDrawer.tsx            # Shows SHA-256, page anchor, MML 3-layer brief, disproof test
    │   │   ├── PhaseHeatmap.tsx           # Pure SVG/Canvas 2D phase-transition grid (no bloated chart libs)
    │   │   ├── DagCanvas.tsx              # Interactive SVG/HTML DAG showing node states & retry counters
    │   │   └── RooflinePlot.tsx           # Pure SVG log-log roofline plot + ridge point + KL inverted-U chart
    │   └── lib/
    │       ├── types.ts                   # Exact TypeScript mirrors of Pydantic schemas
    │       └── api.ts                     # Typed fetch client + SSE subscribe helper
```

---

## 2. Exact Database Schema (`backend/app/db/models.py`)

Use SQLAlchemy 2.0 `DeclarativeBase` (compatible with both SQLite for zero-config local dev/tests and PostgreSQL 16 in Docker):

1. **`RepoSource`** (`repo_sources`):
   - `id: str` (PK, e.g., `"salp-letter-5-q3-2026-concepts-research"`)
   - `title: str`, `source_type: str` (`course | book | notes | repo`), `repo_url: str`, `theme_count: int`, `lab_count: int`, `mml_count: int`
2. **`ThemeRecord`** (`themes`):
   - `id: str` (PK, `<repo_id>:<slug>`), `repo_id: str` (FK), `slug: str`, `title: str`, `wave: int`, `fundamental_limit: str` (enum of the 6 limits), `academia_signal: Text`, `industrial_lab_signal: Text`, `industry_signal: Text`, `gap_diagnosis: Text`, `mml_json: JSON`, `deep_survey_md: Text`
3. **`PaperFinding`** (`paper_findings`):
   - `id: str` (PK, e.g. `"arXiv:2503.13657"`), `repo_id: str`, `title: str`, `lens: str`, `source_url: str`, `source_sha256: str`, `theme_slug: str`, `fundamental_limit: str`, `quantitative_finding: Text`
4. **`ClaimAudit`** (`claim_audits`):
   - `id: str` (PK, e.g. `"SALP-CLAIM-01"`), `repo_id: str`, `claim_text: Text`, `page_anchor: str`, `hidden_assumptions: Text`, `supporting_evidence: Text`, `counter_evidence: Text`, `flip_condition: Text`, `watchlist_signal_id: str | None`
5. **`WatchlistSignal`** (`watchlist_signals`):
   - `id: str` (PK, e.g. `"SIG-01"`), `theme_slug: str`, `kpi: str`, `baseline_dec_2026: str`, `bull_confirmation_2027: str`, `bear_disproof_2027: str`, `cadence: str`, `status: str` (`on_track | watch | bull_confirmed | bear_disproved`, default `"watch"`)
6. **`LabDefinition`** (`lab_definitions`):
   - `id: str` (PK, `<repo_id>:<lab_id>`), `repo_id: str`, `lab_id: str`, `file_path: str`, `topic: str`, `fundamental_limit: str`, `last_metrics_json: JSON`, `last_takeaway: Text`
7. **`DepartmentRun`** (`department_runs`) & **`WorkNodeRecord`** (`work_nodes`):
   - `DepartmentRun`: `id: str` (UUID PK), `name: str`, `blueprint_id: str`, `status: str` (`queued | running | completed | halted`), `total_tokens_used: int`, `tokens_saved_by_routing: int`, `created_at: datetime`
   - `WorkNodeRecord`: `id: str` (PK), `run_id: str` (FK), `step_order: int`, `role: str`, `reasoning_mode: str` (`think | no_think`), `depends_on_json: JSON`, `gate_type: str` (`json_schema | shell_exit_0 | citation_pin | human`), `gate_spec: Text`, `status: str` (`pending | running | verifying | retrying | passed | escalated`), `retries: int`, `max_retries: int`, `output_json: JSON`, `gate_log: Text`

---

## 3. Exact Seeding Logic (`backend/app/db/seed_from_repos.py`)

Write an idempotent `seed_all(db, repos_root: Path)` function that scans `repos_root` (default: parent of `frontier-signal-atlas`, i.e., `/home/antigravity/mehtama1234` or mounted `/repos` in Docker):
1. Discover every sibling repo containing `analysis/survey/taxonomy.json` or `mml/*.json` (specifically including `d2l-dive-into-deep-learning-concepts-research`, `jax-ml-scaling-book-concepts-research`, `stanford-cs329h-human-preferences-concepts-research`, `stanford-cs336-lm-from-scratch-concepts-research`, `salp-letter-5-q3-2026-concepts-research`, and `frontier-signal-atlas`).
2. For each repo:
   - Parse `analysis/survey/taxonomy.json` → upsert `ThemeRecord` rows, attaching matching `mml/<slug>.json` and `research/deep-surveys/<slug>.md` if present.
   - Parse `raw-material/frontier-sources/manifest.json` → upsert `PaperFinding` rows (extracting `sha256` / `extracted_sha256`, `url`, `lens`, `title`).
   - Parse `data/exports/lab-verification-results.json` and `labs/lab*.py` → upsert `LabDefinition` rows.
3. From `salp-letter-5-q3-2026-concepts-research/analysis/deep-audit/`:
   - Parse `2027-falsifiable-watchlist.json` → upsert `SIG-01..SIG-08` into `WatchlistSignal`.
   - Parse the Markdown table in `claim-by-claim-red-team-audit.md` → upsert the 10 `ClaimAudit` rows (`SALP-CLAIM-01..10`).
4. Never invent numbers: if a repo is absent in a test environment, seed cleanly from whatever repos exist (plus test fixtures).

---

## 4. Exact API Contracts (FastAPI `/api/v1`)

### Atlas Router (`routers/atlas.py`)
- `GET /api/v1/atlas/overview` → `{ repos_count, themes_count, papers_count, claims_count, labs_count, watchlist_count, limit_distribution: Record<string, number> }`
- `GET /api/v1/atlas/themes?limit=&repo_id=&q=` → list of `ThemeRecord` summaries; `GET /api/v1/atlas/themes/{id}` returns full `mml_json` + `deep_survey_md`.
- `GET /api/v1/atlas/papers?limit=&lens=` → list of `PaperFinding` cards with `source_sha256`.
- `GET /api/v1/atlas/claims` → list of 10 `ClaimAudit` rows.
- `GET /api/v1/atlas/watchlist` & `PATCH /api/v1/atlas/watchlist/{id}` (`{ status }`) → update KPI status.

### Labs & 2D Phase-Transition Router (`routers/labs.py`)
- `GET /api/v1/labs` → all `LabDefinition` rows with baseline metrics.
- `POST /api/v1/labs/{repo_id}/{lab_id}/run` → executes the deterministic Python `simulate()` in an isolated subprocess (5s timeout) and updates `last_metrics_json`.
- `POST /api/v1/labs/phase-sweep` → accepts `{ model: "rsi" | "hpma" | "spot_compute" | "kelly_survival", x_values: number[], y_values: number[], fixed_params?: Record<string, number> }` and returns `{ x_label, y_label, z_label, threshold, matrix: number[][] }` computed deterministically using the exact formulas in `lab09_phase_transitions_matrix.py`!

### AgentOS Router (`routers/agents.py`)
- `GET /api/v1/departments/blueprints` → returns 3 built-in department DAG blueprints:
  1. `research-paper-to-mml` (Ingest → Extract → Why-Ladder Draft → `citation_pin` + `json_schema` gate → `shell_exit_0` Lab Check → Human Meaning Review Gate)
  2. `2027-watchlist-audit` (Fetch KPI → Red-Team Check → `json_schema` gate → Kelly Survival Check)
  3. `code-pr-verifier-dept` (Spec → Implement → `pytest` gate → Security Lint gate)
- `POST /api/v1/departments/runs` (`{ blueprint_id, inject_failure_on_node?: string }`) → creates `DepartmentRun` + `WorkNodeRecord`s and executes the DAG asynchronously in a background task:
  - Uses adaptive `/think` vs `/no_think` routing per node (recording `tokens_saved_by_routing`).
  - If `inject_failure_on_node` is set (for live demo/testing!), the first attempt fails its `VerifierGate`, logs the failure, enters `retrying`, and succeeds on retry #1 (or escalates to `escalated` if `max_retries` exceeded), **blocking all downstream dependent nodes until `passed`**.
- `GET /api/v1/departments/runs/{id}` → full DAG state + node outputs + gate logs.
- `GET /api/v1/departments/runs/{id}/stream` → `EventSourceResponse` (SSE) emitting `{ node_id, status, retries, gate_log, tokens_used }` in real time.
- `POST /api/v1/departments/runs/{id}/gates/{node_id}/approve` → resolves a `human` gate and unblocks downstream nodes.

### FabricOS Router (`routers/fabric.py`)
- `POST /api/v1/fabric/roofline/simulate` (`{ batch_size, seq_len, kv_compression: "mha"|"gqa"|"mla", precision: "bf16"|"fp8", disaggregate: boolean, eagle3_enabled: boolean }`) → returns:
  - `arithmetic_intensity`, `ridge_point`, `regime` (`"memory_bound" | "compute_bound"`), `ttft_ms`, `tpot_ms`, `tokens_per_sec`, `kv_gb_per_step`, `eagle3_active` (auto-enabled when `batch_size < ridge_point`).
- `POST /api/v1/fabric/rl/kl-guard` (`{ beta, kl_steps: number[], reward_noise: number }`) → computes the Gao et al. proxy vs. gold curve and returns `{ points: [{ d, proxy, gold }], peak_d, trigger_stop_d, status: "safe" | "kl_brake_triggered" }`.

---

## 5. Exact Frontend Pages & UX Requirements (`platform/frontend`)

1. **Global Shell (`layout.tsx` + `SidebarNav.tsx`):**
   - Clean dark-slate or crisp editorial light theme (pick one cohesive high-contrast palette—e.g., `#0B0F17` surface with `#131A26` cards, `#E2E8F0` text, `#38BDF8` accent, and distinct semantic colors for the 6 Fundamental Limits).
   - Left sidebar links: **Overview (`/`)**, **AtlasOS (`/atlas`)**, **2D Phase Labs (`/labs`)**, **AgentOS (`/agents`)**, **FabricOS (`/fabric`)**.
2. **Overview (`/`):**
   - Interactive 3-North-Star Flywheel diagram (`AtlasOS` ↔ `FabricOS` ↔ `AgentOS`) + live KPI summary cards from `/api/v1/atlas/overview` + quick-jump buttons into any workspace.
3. **AtlasOS (`/atlas`):**
   - Filter bar by `Fundamental Limit` (6 pill buttons) and `Repo`.
   - Tabs: **Themes & 3-Lens Matrix**, **Paper Findings Cards** (showing SHA-256 pill + lens), **Red-Team Claim Audit** (Steelman vs. Red-Team + 2027 Flip Condition), **2027 Falsifiable Watchlist** (with interactive status dropdown calling `PATCH`).
   - Clicking any Theme opens `PaperDrawer` showing its **5-Rung Why-Ladder**, **Layer 1 Everyday Answer**, **Analogy Break Point**, **Disproof Test**, and **Zero-GPU Lab metrics**.
4. **2D Phase-Transition Sandbox (`/labs`):**
   - Model selector (`RSI Amdahl`, `HPMA Error Cascades`, `Spot Compute Clearing`, `Non-Ergodic Kelly Survival`).
   - Live sliders that call `POST /api/v1/labs/phase-sweep` and render an interactive SVG `PhaseHeatmap` highlighting the **exact phase-transition flip boundary** in color + a button to run any individual `lab*.py` live.
5. **AgentOS (`/agents`):**
   - Blueprint picker + `"Inject Gate Failure (Test Retry)"` toggle + `"Launch Virtual Department"` button.
   - Live `DagCanvas` showing node boxes connected by arrows, updating colors via SSE (`pending` → `running` → `verifying` → `retrying` → `passed` / `escalated`), plus a live **Gate Log Drawer**, **Approve Human Gate** button, and **`/think` vs `/no_think` Token Savings Meter**.
6. **FabricOS (`/fabric`):**
   - Interactive controls for `Batch Size`, `Context Length`, `KV Compression (MHA/GQA/MLA)`, `Precision (BF16/FP8)`, `Prefill-Decode Disaggregation`, and `EAGLE-3`.
   - Live SVG `RooflinePlot` plotting the current workload dot against the hardware ridge point, plus the **GRPO/KL Over-Optimization Guard** curve showing where the KL brake triggers before gold quality collapses.

---

## 6. End-to-End Verification Checklist (Codex Must Run & Pass All Before Finishing)

```bash
# 1. Backend unit + integration tests (must exit 0)
cd platform/backend && pytest -v

# 2. Live API smoke check (seed + overview + 2D sweep + AgentOS retry DAG + FabricOS)
uvicorn app.main:app --port 8000 &
curl -sf http://localhost:8000/api/v1/health
curl -sf http://localhost:8000/api/v1/atlas/overview | python3 -m json.tool

# 3. Frontend typecheck + production build (must exit 0)
cd platform/frontend && npm install && npm run build
```

---

## 7. Ready-to-Paste Prompt for Codex

> *"Read `vision/00-PLATFORM-VISION.md` through `vision/05-CODEX-HANDOFF-GUIDE.md` in `frontier-signal-atlas`. Build the complete end-to-end platform under `platform/` (`docker-compose.yml`, `Makefile`, `platform/backend`, and `platform/frontend`) following every schema, seeder, endpoint, and UI workspace in `vision/05-CODEX-HANDOFF-GUIDE.md`. Run `pytest -v` in `platform/backend`, verify live FastAPI seeding from the mounted `*-concepts-research` repos, and run `npm run build` in `platform/frontend` until all checks exit 0."*
