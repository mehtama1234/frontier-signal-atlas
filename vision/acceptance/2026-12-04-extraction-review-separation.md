# Extraction review separation — 2026-12-04

## Outcome

Atlas extraction decision sign-off now requires a reviewer principal whose signed subject differs from the comparison creator. If a migrated comparison has no recorded creator subject, review fails closed with HTTP 409 because reviewer independence cannot be established. Same-subject sign-off is rejected with HTTP 403.

An independent reviewer can inspect the completed blind-review audit receipt for a session in the same tenant. This receipt access is read-only and requires a reviewer scope/role; it is available only after all judgments are submitted. That reviewer cannot resume or submit judgments to another subject's session. Receipt output preserves reviewer subject, tenant, case, policy assignment, and judgment records while omitting source items.

## Verification

- Focused decision, blind-review, outcome, AgentOS verifier, and frozen extraction-review checks: 15 passed.
- Detached fresh checkout at `f8f294306044582dfba477e0a9d5e3c099b76b1f`, with a new virtual environment and backend install: `REPOS_ROOT=/workspace /tmp/atlas-extraction-fresh-env/bin/pytest -q platform/backend/tests platform/experiments/extraction-factorial-v3` — 115 passed, one upstream Starlette/httpx deprecation warning (13.68 seconds).
- Implementation commits: `848d8eed2bef5b93f0ceb928980744eaa513b62e` (distinct principal enforcement and finalized receipt access), `f8f294306044582dfba477e0a9d5e3c099b76b1f` (portable isolated local verifier execution).

## Limits

This enforces distinct signed subjects, not distinct natural persons or independent identity providers. It is scoped to extraction decision runs and the finalized blind-session receipt; it does not establish tenant isolation for every Atlas artifact, identity federation, or production readiness.
