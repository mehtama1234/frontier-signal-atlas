# North Star Bend 37 — Reopen reviewed replan outcomes from later evidence

> **North Star bend:** Make the closure created by a reviewed Fabric replan measurement durable and legible, then reopen that exact resolution when a later same-rule breach is independently accepted.

## Why this bend

Bend 36 proved that a reviewed replan measurement can produce an on-track KPI outcome and resolve its follow-up. The next same-rule breach must link back to this newer resolution rather than the older closure that started the earlier replan. Operations also needs to identify whether a resolution came from a reviewed Fabric replan measurement or the AgentOS follow-up DAG.

## Shipped slice

- Extend the end-to-end lifecycle test through replan measurement, KPI evaluation, independent resolution review, a newer same-rule benchmark breach, reopening, new proposal review, replan decision, and a new unselected Fabric PlanBundle.
- Operations resolution details identify the repeat-measurement contract type and show the pinned Fabric plan when the measurement came from a reviewed replan.
- The reopened outcome, trigger, proposal, accepted replan, and next plan remain tenant-scoped and digest-verified.
- Execution, provider calls, deployment, and public Atlas claims remain disabled.

## Validation

- Focused KPI lifecycle test: 1 passed, including on-track replan resolution, later same-rule breach, exact-resolution reopening, accepted follow-up/replan, and the next unselected Fabric plan.
- Full backend suite: 168 passed, 10 skipped.
- North Star end-to-end contract test: 1 passed.
- Next.js production build/type check: passed.
- Studio browser E2E: all six surfaces passed with zero console, page, or HTTP errors; Operations resolution shows measurement origin.
- Repository trend, signal, review, bet, generated site, and internal links passed; 103 HTML files validated.
- YAML validation and `git diff --check`: passed.
- Hosted CI on PR #38: PostgreSQL recovery, Studio, and Playwright passed on both hosted runs.

## Next bend

Add browser-level coverage for the reopened replan sequence in Operations and continue the unverified external evidence gates: provider/identity integrations, real KPI attestations, and any physical hardware proof remain outside local adapter evidence.
