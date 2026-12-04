# Extraction review separation — 2026-12-04

## Outcome

Atlas extraction decision sign-off now requires a reviewer principal whose signed subject differs from the comparison creator. If a migrated comparison has no recorded creator subject, review fails closed with HTTP 409 because reviewer independence cannot be established. Same-subject sign-off is rejected with HTTP 403.

An independent reviewer can inspect the completed blind-review audit receipt for a session in the same tenant. This receipt access is read-only and requires a reviewer scope/role; it is available only after all judgments are submitted. That reviewer cannot resume or submit judgments to another subject's session. Receipt output preserves reviewer subject, tenant, case, policy assignment, and judgment records while omitting source items.

## Verification

- Focused decision, blind-review, outcome, AgentOS verifier, and frozen extraction-review checks: 15 passed.
- Detached fresh checkout at `f8f294306044582dfba477e0a9d5e3c099b76b1f`, with a new virtual environment and backend install: `REPOS_ROOT=/workspace /tmp/atlas-extraction-fresh-env/bin/pytest -q platform/backend/tests platform/experiments/extraction-factorial-v3` — 115 passed, one upstream Starlette/httpx deprecation warning (13.68 seconds).
- Implementation commits: `848d8eed2bef5b93f0ceb928980744eaa513b62e` (distinct principal enforcement and finalized receipt access), `f8f294306044582dfba477e0a9d5e3c099b76b1f` (portable isolated local verifier execution).
- Paired RooflineOS/Atlas smoke: RooflineOS `c0e5d00` and Atlas `79e1c9dc1d04d7d1e4709202f22e5f04b683651a`; `FRONTIER_SIGNAL_ATLAS_ROOT=/workspace/frontier-signal-atlas python3 platform/e2e/verify_cross_repo_plan_review.py` completed with pinned evidence SHA `49a7113dabd49d93838607e5b0325383707d058c2a973cc616b39091c0e3d05b`, five simulated candidates, ten synthetic task cases (score 0.9), seven AgentOS verifiers, replay, and a hold receipt with claims/execution disabled. This is a simulated handoff check, not measured serving quality.
- Hosted Actions on Atlas commit `79e1c9dc1d04d7d1e4709202f22e5f04b683651a`: Validate run `47285897914`, Atlas CI & Pages run `47285897947`, and Signal-Desk Studio run `47285898024` all passed; Studio included backend/frozen experiment, frontend build, and Playwright E2E.

## Limits

This enforces distinct signed subjects, not distinct natural persons or independent identity providers. It is scoped to extraction decision runs and the finalized blind-session receipt; it does not establish tenant isolation for every Atlas artifact, identity federation, or production readiness.
