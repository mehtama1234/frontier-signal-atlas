# North Star 1: `AgentOS` — Verifiable Virtual Department OS

- **Target Fundamental Limits:** `feedback_or_delay` (exponential $p^H$ error cascades across unverified agent handoffs), `information` (context-window saturation), and `incentive_or_proxy_gap` (always-on chain-of-thought token waste).
- **Grounded Evidence:** `arXiv:2503.13657` (MAST 14 failure modes), `arXiv:2603.04474` (MAS error cascades & false consensus), `salp lab02` (25 handoffs: 21.3% unverified → 79.3% with 90% local verifier), `cs336 lab04` (`/think` vs `/no_think` saves 64.8% tokens), `d2l lab04` (hybrid lookup memory).

---

## 1. Product Vision & User Promise
Turn fragile, single-shot "virtual intern" chatbots into **reliable, multi-day "virtual departments"** that execute 20–100+ step engineering, research, and analytical workflows **without compounding hallucinations**.

**Core Design Rule:** *No agent handoff advances without passing an explicit, machine-checkable Verification Gate.*

---

## 2. Core Capabilities & SOTA Mechanisms

1. **Verifier-Gated DAG Execution Engine (Error-Correcting Repeaters):**
   - Every task compiles into a typed DAG of **WorkNodes**.
   - Each edge between WorkNodes carries a **VerifierGate** (`json_schema`, `unit_test`, `type_check`, `citation_sha_check`, `deterministic_sim`, or `human_approval_gate`).
   - Failed gates trigger **bounded local retries** (with exact error trace injected) *before* downstream agents ever see the artifact—preventing false-consensus echo chambers (`arXiv:2603.04474`).
2. **Adaptive Compute Router (`/think` vs. `/no_think`):**
   - Classifies each WorkNode's complexity: routine extraction/formatting routes to fast `/no_think` mode (~30–100 tokens); synthesis, debugging, and planning route to `/think` mode (`cs336 lab04`), cutting total token spend >60% at matched accuracy.
3. **Two-Tier Hybrid Working Memory:**
   - **Compressed Summary State** (rolling department brief) + **Exact Verbatim Lookup Index** (pinned file/line/SHA spans), avoiding the fixed-state copying wall (`arXiv:2402.01032`).
4. **Escalation & Budget Circuit Breakers:**
   - Hard per-node token, retry, and wall-clock caps; automatic escalation to human review when a gate fails $K$ times instead of burning infinite loops.

---

## 3. Core Data Contracts & APIs

```typescript
interface WorkNode {
  id: string;
  role: string;                       // e.g., "verifier_engineer", "red_team_auditor"
  reasoning_mode: "think" | "no_think";
  inputs: ArtifactRef[];              // SHA-256 pinned inputs
  verifier_gate: {
    type: "pytest" | "json_schema" | "shell_exit_0" | "citation_pin" | "human";
    command_or_schema: string;
    max_retries: number;              // default: 2
  };
  budget: { max_tokens: number; timeout_sec: number; };
}
```

- `POST /api/v1/departments/runs` — Launch a persistent multi-agent workflow from a blueprint.
- `GET /api/v1/departments/runs/{id}/stream` — SSE stream of node transitions, verifier pass/fail logs, and retry counts.
- `POST /api/v1/departments/runs/{id}/gates/{node_id}/approve` — Human-in-the-loop sign-off for non-verifiable gates.

---

## 4. North Star KPIs
- **End-to-End 25-Step Autonomous Completion Rate:** ≥ 80% (vs. ~21% unverified baseline).
- **False-Consensus Escape Rate:** < 2% (caught by deterministic external verifiers).
- **Token Cost per Verified Deliverable:** ≥ 50% lower than always-`/think` baselines.
