# North Star Bend 17 — Tenant-owned decisions and outcomes

> **North Star bend:** A signed decision and its follow-up evidence belong to the same tenant as the reviewer who created them. A run ID must never act as a cross-tenant access path.

## Why this bend

Atlas evidence and AgentOS work already have tenant ownership, while extraction DecisionRuns and their append-only DecisionOutcome events were global. A signed review could therefore be read, followed up, or linked from an AgentOS run by another tenant if its identifier was known. That gap blocks safe replanning: a future replan must not cross a decision's evidence boundary.

## Contract

- Every new DecisionRun stores a non-null `tenant_id` from the authenticated Atlas principal.
- Migration `0015_decision_run_tenants` assigns existing history to `legacy`; no historical decision or outcome is rewritten or discarded.
- DecisionDesk history, run retrieval, review, cost preview/receipt, blinded review, and outcome reads/writes resolve the run inside the caller's tenant. Unknown and other-tenant IDs both return 404.
- AgentOS accepts a linked DecisionRun only when its tenant matches the AgentOS run tenant. A verifier alert is linked only when the decision remains in that same tenant and has a signed review.
- Published comparison fixtures are materialized under a stable per-tenant ID so one tenant's review cannot become another tenant's state.
- Tenant IDs track configured principals; they do not prove a person's real-world identity. Historical rows remain in the migration tenant until an operator explicitly reviews any future reassignment process.

## Validation

Migration tests verify the legacy backfill. Two-tenant API tests prove that DecisionDesk history, the signed decision, and its outcome ledger are hidden across tenants. Existing decision review, append-only outcome resolution, AgentOS behavior, and full local platform checks remain required.

**Verified on 2026-12-05:** `make -C platform test` passed (152 passed, 10 PostgreSQL-only skipped); the focused two-tenant test, `make -C platform north-star-e2e`, production frontend build, six-surface Studio browser E2E (zero console, page, and HTTP errors), `python3 scripts/validate_all.py`, `make -C platform validate`, and `git diff --check` passed. Hosted `studio`, `postgres-recovery`, and both `e2e-playwright` jobs passed on PR #19 head `a5623d0076f775d7a94e7c5b95d36269894616d5`. Draft PR #19 is open and stacks on PR #18; no merge or public factual promotion occurred.

## Limits

This bend does not implement automatic replanning, promote public claims, authenticate natural-person identity, or create production tenants. It establishes the ownership invariant that later closed-loop work must preserve.
