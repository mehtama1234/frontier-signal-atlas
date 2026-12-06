# North Star 3: `AtlasOS` — Evidence and Decision Intelligence

> **Status:** This is a product direction, not a description of current live capabilities. The [Signal-Desk end-to-end roadmap](06-NORTH-STAR-END-TO-END-ROADMAP.md) and its acceptance records define the implemented scope. In particular, source pinning does not prove a source's claims, operator-supplied watchlist values are not independently observed KPIs, and simulated drawdown results are not financial advice or a guarantee of survival.

- **Target Fundamental Limits:** `incentive_or_proxy_gap` (hype narratives, contaminated benchmarks, backward-looking market proxies) and `boundary_constraint` (non-ergodic drawdown ruin, physical supply walls like HBM4/CoWoS/grid power).
- **Grounded Evidence:** `salp-letter-5` (`claim-by-claim-red-team-audit.md`, `2027-falsifiable-watchlist.json`, `lab08_kelly_nonergodic_survival.py`, `lab09_phase_transitions_matrix.py`), `LiveCodeBench` (`arXiv:2403.07974`), `Optimal Leverage from Non-Ergodicity` (`arXiv:0902.2965`).

---

## 1. Product Vision & User Promise
Help a team turn reviewed sources into a **traceable, falsifiable decision record**. Preserve the source and its limits, separate evidence from interpretation, make uncertainty and counterevidence visible, and propose concrete tests that could change the decision. Connect reviewed Atlas evidence to FabricOS plans and bounded AgentOS work without allowing an agent to promote a claim or authorize deployment on its own.

---

## 2. Product Capabilities to Build

1. **Source-Pinned Evidence and Findings:**
   - Target: support source-specific ingestion and structured findings. Each path must record source bytes or a content hash, inspected spans, parser version, and extraction limits. A hash establishes byte identity, not truth. Drafts remain `claims_allowed: false` until the applicable human review gate passes.
2. **3-Lens Triangulation and Counterevidence:**
   - Each thesis should separate **Academia Signal** (theorems/negative results), **Industrial Lab Signal** (scaling/recipes), **Industry Production Reality** (unit economics/failure modes), and **Gap Diagnosis**—then name a dated, observable condition that could change the conclusion.
3. **Reproducible Analytical and Simulation Tools:**
   - Users can explore explicit assumptions and parameter ranges in deterministic labs. The result is analytical or simulated evidence; a modeled threshold is not an observed market transition or an exact forecast. Each tool names its input sources, scope, and disproof test.
4. **Reviewed Watchlist and Scenario Analysis:**
   - Preserve source-linked candidate observations, units, timestamps, and reviewer decisions. Operator-supplied or model-generated values remain unverified until an independent source and review support promotion. Kelly and drawdown labs illustrate assumptions; they do not size a user's portfolio, promise survival, or prevent losses.

---

## 3. Target Data Contracts and API Shape

The following interfaces and routes are design examples, not evidence that these exact APIs or automatic ingestion paths exist. The running implementation and the roadmap's acceptance records are authoritative.

```typescript
interface ClaimAuditRecord {
  id: string;
  claim_text: string;
  source_sha256: string;
  page_or_section: string;
  fundamental_limit: FundamentalLimit;
  steelman_evidence: string[];
  red_team_counter: string[];
  flip_condition: string;
  watchlist_signal_id?: string;
}

interface WatchlistSignal {
  id: string;                         // e.g., "SIG-05"
  kpi: string;
  baseline_value: string;
  bull_threshold: string;
  bear_disproof_threshold: string;
  status: "on_track" | "watch" | "bull_confirmed" | "bear_disproved";
}
```

- `POST /api/v1/atlas/ingest` — Trigger smart ingestion (URL/PDF/GitHub/HF Space) + SHA-256 pinning.
- `GET /api/v1/atlas/claims` — Query Red-Team claim ledger filtered by `fundamental_limit` or `theme`.
- `POST /api/v1/atlas/simulate/{lab_id}` — Run deterministic parameter sweep returning 2D phase-transition matrix.
- `GET /api/v1/atlas/watchlist` — Return live 2027 falsifiable KPI status and threshold alerts.

---

## 4. Outcome Measures to Validate
- **Provenance completeness:** Measure the share of reviewed claims with verified source paths, hashes, inspected spans, scope limits, and counterevidence. A validator passing proves structure, not source truth.
- **Review effort:** Measure time from source selection to a human-reviewed decision on a named, representative source set; do not treat a target time as achieved.
- **Scenario coverage:** Report which assumptions and shocks were tested, with run artifacts and failures. A simulated survival threshold is not a real-world safety guarantee.
