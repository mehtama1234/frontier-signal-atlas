# North Star 3: `AtlasOS` — Frontier Signal, Red-Team & Non-Ergodic Decision OS

- **Target Fundamental Limits:** `incentive_or_proxy_gap` (hype narratives, contaminated benchmarks, backward-looking market proxies) and `boundary_constraint` (non-ergodic drawdown ruin, physical supply walls like HBM4/CoWoS/grid power).
- **Grounded Evidence:** `salp-letter-5` (`claim-by-claim-red-team-audit.md`, `2027-falsifiable-watchlist.json`, `lab08_kelly_nonergodic_survival.py`, `lab09_phase_transitions_matrix.py`), `LiveCodeBench` (`arXiv:2403.07974`), `Optimal Leverage from Non-Ergodicity` (`arXiv:0902.2965`).

---

## 1. Product Vision & User Promise
Turn raw research papers, course books, codebases, and market letters into a **live, evidence-pinned intelligence and decision OS**—where every thesis is stress-tested against first-principles physics, mapped to exact 2D flip thresholds, tracked via falsifiable KPIs, and sized for non-ergodic survival.

---

## 2. Core Capabilities & SOTA Mechanisms

1. **SHA-256 Provenance & Paper Findings Graph:**
   - Automatically ingests arXiv papers, course books, HF Spaces, GitHub repos, and PDFs; extracts structured **Paper Findings Cards** (`claim`, `quantitative_evidence`, `fundamental_limit`, `sota_recipe`, `scope_boundary`) and enforces `draft_awaiting_meaning_review` until human sign-off.
2. **3-Lens Triangulation & Red-Team Claim Ledger:**
   - Every major thesis is split into **Academia Signal** (theorems/negative results), **Industrial Lab Signal** (scaling/recipes), **Industry Production Reality** (unit economics/failure modes), and **Gap Diagnosis**—paired with explicit **2027 Flip / Disproof Conditions**.
3. **Interactive 2D Phase-Transition Simulator (`Zero-GPU Lab Engine`):**
   - Users drag sliders across 2D physical/economic parameters (e.g., `physical_exp_share × alg_speedup`, `handoffs × verifier_catch`, `demand_growth × HBM_supply_growth`, `leverage × volatility`) to see the exact phase-transition cliff where a thesis flips from Bull to Bear.
4. **Live Falsifiable Watchlist & Non-Ergodic Survival Guard:**
   - Tracks quarterly/monthly KPIs (`METR 80% horizon`, `HBM4 ASPs`, `Blackwell $/kWh`, `S&P 10-K deep integration %`) and enforces **fractional-Kelly / unlevered drawdown stress tests** (`lab08`, `lab09`) so no single-path shock causes forced liquidation.

---

## 3. Core Data Contracts & APIs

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

## 4. North Star KPIs
- **100% Provenance Coverage:** Zero unpinned claims or invented numbers (`why_ladder.py validate` exit 0).
- **Time-to-Audit:** < 15 minutes from new paper/letter URL to structured Findings Card + Red-Team Flip Conditions.
- **Zero Ruin Breaches:** 100% of simulated capital/compute plans pass the ≥ 95% 10-year survival boundary (`lab09`).
