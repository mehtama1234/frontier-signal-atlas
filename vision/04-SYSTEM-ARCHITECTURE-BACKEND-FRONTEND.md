# Full-Stack System Architecture: Backend & Frontend Space

This document defines the unified **Backend** and **Frontend** architecture powering **AtlasOS**, **FabricOS**, and **AgentOS** as a single cohesive platform (**Signal-Desk Studio**).

---

## 1. Backend Architecture (Service Topology & Data Plane)

```text
                        ┌────────────────────────────────────┐
                        │   API Gateway (FastAPI / Next BFF) │
                        │  Auth (RBAC) · Rate Limit · SSE/WS │
                        └──────┬──────────┬──────────┬───────┘
                               │          │          │
       ┌───────────────────────┘          │          └───────────────────────┐
       ▼                                  ▼                                  ▼
┌─────────────────────┐      ┌─────────────────────────┐      ┌──────────────────────────┐
│  1. Atlas Service   │      │   2. AgentOS Runtime    │      │  3. FabricOS Control     │
│  - Smart Ingestor   │      │   - DAG Orchestrator    │      │  - Prefill/Decode Router │
│    (PDF/GH/HF/Web)  │      │   - Verifier Gate Runner│      │  - EAGLE-3 Policy Engine │
│  - SHA-256 Pinner   │      │   - /think Router       │      │  - GRPO/RLVR + KL Guard  │
│  - Red-Team Graph   │      │   - Hybrid Memory Store │      │  - WSD + Roofline Prof.  │
│  - Zero-GPU Lab Svc │      └───────────┬─────────────┘      └────────────┬─────────────┘
│  - Watchlist Cron   │                  │                                 │
└──────────┬──────────┘                  └────────────────┬────────────────┘
           │                                              │
           ▼                                              ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              Shared Persistence & Event Bus                            │
│  PostgreSQL 16 + pgvector (Claims, Taxonomy, Run State, Watchlist)                     │
│  NATS / Redis Streams (WorkNode events, Verifier results, Telemetry metrics)           │
│  S3 / Local Blob Store (SHA-256 pinned PDFs, extracted text, WSD checkpoints, traces)  │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### Key Backend Design Decisions
1. **Provenance-First Storage (PostgreSQL + Blob Store):**
   - Core tables: `sources(id, url, sha256, kind, fetched_at)`, `papers_findings(id, source_id, theme_id, limit_type, claims_json, embedding)`, `claim_audits(id, claim, steelman, red_team, flip_condition, watchlist_id)`, `mml_packets(id, json_payload, review_status, claims_allowed)`, `lab_runs(id, lab_id, params_json, metrics_json)`, `department_runs(id, dag_json, status)`, `work_nodes(id, run_id, role, mode, gate_status, retries)`.
   - Every artifact carries an immutable `source_sha256` foreign key—making ungrounded claims impossible at the schema level.
2. **Sandboxed Deterministic Lab & Verifier Execution:**
   - Both `AtlasOS` Zero-GPU phase-transition labs (`labs/*.py`) and `AgentOS` `VerifierGate` checks run inside isolated ephemeral containers/subprocesses with strict CPU/RAM/timeout limits, emitting structured JSON metrics over NATS/SSE.
3. **Disaggregated Fabric Control Plane:**
   - `FabricOS` separates **Prefill workers** (high-compute TP) from **Decode/Rollout workers** (high-HBM-BW + MLA KV cache + conditional `EAGLE-3` drafting), exposing a unified OpenAI-compatible + RL-rollout RPC endpoint.

---

## 2. Frontend Architecture (`Signal-Desk Studio` — Next.js + TypeScript)

### Design Aesthetic & UX Philosophy
- **Editorial First-Principles Workbench:** Clean high-contrast typography, scannable limit badges (`information`, `waiting_or_movement`, `feedback_or_delay`, `sample_support`, `boundary_constraint`, `incentive_or_proxy_gap`), zero clutter, instant drill-down from high-level North Star thesis down to exact page/SHA-256 evidence.

### Four Interconnected Workspaces (App Router `/`)

| Route | Workspace Name | Primary User Job | Key Interactive Components |
|---|---|---|---|
| **`/atlas`** | **Atlas Radar & Red-Team Explorer** | Browse Themes, Paper Findings Cards, Red-Team Flip Conditions, and live 2027 Watchlist KPIs. | `ThemeLimitMatrix`, `PaperFindingsDrawer` (shows SHA-256 + page span), `RedTeamFlipTable`, `WatchlistKpiCards` (Green/Amber/Red thresholds). |
| **`/labs`** | **2D Phase-Transition Sandbox** | Stress-test assumptions interactively using the Zero-GPU simulation engine. | `ParameterSweepSliders` (e.g. `f_exp`, `verifier_catch`, `leverage`, `volatility`), `PhaseTransitionHeatmap` (Canvas/SVG), `SurvivalCliffChart`. |
| **`/agents`** | **AgentOS Virtual Department Monitor** | Launch, inspect, and approve verifier-gated multi-agent DAG workflows. | `DepartmentDagCanvas` (live node colors: running/passed/retrying/escalated), `VerifierGateInspector` (diff + test output), `ThinkBudgetMeter` (`/think` vs `/no_think` token savings). |
| **`/fabric`** | **FabricOS Roofline & RL Telemetry** | Monitor disaggregated prefill/decode SLOs, speculative acceptance, and GRPO/KL curves. | `RooflineScatterPlot` (live ops vs ridge point), `TtftTpotSloHistogram`, `GrpoKlOveroptChart` (live proxy vs gold/KL brake), `WsdBranchTimeline`. |

### Frontend Tech Stack & State Flow
- **Framework:** Next.js 15 (App Router) + React 19 + TypeScript + Tailwind CSS.
- **Data & Streaming:** TanStack Query for REST/cached taxonomy & paper graphs + native `EventSource` (SSE) for real-time `AgentOS` DAG transitions and `FabricOS` roofline/KL telemetry.
- **Visualizations:** Lightweight SVG/Canvas components (no heavy bloat) for the **2D Phase-Transition Heatmap**, **Roofline Ridge Plot**, **KL Inverted-U Guard**, and **DAG Inspector**.
- **Static-First Compatibility:** Can boot in **Zero-Backend Static Mode** reading directly from the repo's JSON exports (`taxonomy.json`, `2027-falsifiable-watchlist.json`, `lab-verification-results.json`, `mml/*.json`) for instant GitHub Pages / local preview, then progressively upgrade to live FastAPI/Postgres endpoints!
