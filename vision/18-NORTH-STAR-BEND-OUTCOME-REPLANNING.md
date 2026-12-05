# North Star Bend 18 — Replan from an unresolved outcome

> **North Star bend:** An outcome reopening becomes bounded, tenant-safe AgentOS work with its source hashes intact. Replanning prepares a reviewable next step; it cannot silently run external work or promote a claim.

## User-visible operation

From an unresolved DecisionDesk outcome, an authorized operator can choose **Prepare local replan**. The AgentOS run opens from a deep link and shows the pinned origin, the evidence requirement, the drafted next steps, and the human review gate.

## Contract and lifecycle

- `AgentReplanProposal` ties one open sample to its signed DecisionRun snapshot and hash-pinned origin.
- The API creates the workflow only for a signed, tenant-owned DecisionRun and an outcome that is still unresolved. Other-tenant IDs are hidden as 404; closed samples conflict.
- The deterministic AgentOS DAG re-reads the DecisionRun, opening sample, and origin before drafting and again before the human gate. Changed or resolved evidence halts the work.
- The proposal asks the operator to pin independent evidence, run bounded local verifiers, and return to human Meaning Review. The proposal is not new KPI evidence.
- The workflow has a cumulative active wall-time budget, zero provider calls, zero external writes, no execution authorization, no claim authorization, and an explicit final human gate. It does not mutate the outcome ledger or public Atlas status.

## Acceptance

Backend and contract tests prove hash retention, rejection after closure, tenant isolation, zero external budgets, no promotion, and rejection of stale approval. The browser flow creates the proposal from an unresolved synthetic Atlas-origin outcome, follows its AgentOS run link, and validates all six platform surfaces with zero console/page/HTTP errors. Local backend/experiment tests (154 passed, 10 PostgreSQL-only skipped), the focused north-star integration, production frontend build, atlas validation, contract/YAML validation, and browser flow pass. Hosted PostgreSQL recovery, Studio, and both Playwright runs pass on draft PR #20.

## Limits and next work

This is a deterministic evidence checklist rather than a newly measured Fabric workload plan. The next increment should accept independently pinned additional evidence, compare it against the recorded requirement, and only then offer a revised Fabric PlanBundle for the same human-gated AgentOS plan-review path. Live KPI measurements, natural-person identity, external providers, and accelerator results remain separate unverified evidence tracks.
