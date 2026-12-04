# Atlas blind-session verified identity — 2026-12-04

## Outcome

Blinded extraction review sessions now store `owner_tenant_id` and `created_by_subject` from the verified `decision:review` reviewer principal. Only that same signed subject in that tenant can resume the session, submit judgments, or retrieve its receipt. Every judgment records the authenticated subject and tenant alongside its timing and selection.

The caller-supplied reviewer string remains a pseudonymous display alias. The review receipt now includes the signed reviewer subject and tenant separately. The Studio labels the field as a blind-review alias and explains that identity comes from the signed session.

A startup migration adds nullable owner/creator columns and a compound index. Legacy sessions remain unowned and protected routes return not found for them.

## Verification

- Focused blind-review, identity, and migration tests: 10 passed before the final legacy-session assertion was added; the corresponding full-suite run below covers the final test set.
- Repository-wide validation: all 90 trend packets and 23 bet memos passed; review, signal, lab generation, and site validation completed.
- Next.js production build passed, including TypeScript checks.
- Full backend suite in an isolated project virtual environment: 94 passed, one Starlette/httpx deprecation warning. The host interpreter’s earlier run could not discover pytest under `-I`; installing the project into a venv resolved that environment issue.

## Limits

The authenticated subject is still a signed token claim, not proof of a natural person. This is subject-level session isolation within one tenant; it does not enforce reviewer/creator separation for an extraction run or make the database tamper-proof. Review alias remains user-supplied by design but is not used as authenticated identity.

## Independent checkout evidence

- Atlas commit: `bc99861c99621f55437c034e9bd3a653096e4fbc`.
- Detached fresh worktree at that commit: `/tmp/atlas-blind-review-fresh`.
- Backend suite from the fresh worktree with `REPOS_ROOT=/workspace`: 94 passed, one deprecation warning.
- Frontend dependency lock install and production build from the fresh worktree: passed; `/blind` statically rendered.
- The backend fixtures seed source repositories from `REPOS_ROOT`; the explicit setting is required because a standalone Atlas checkout does not contain its sibling sources.

The signed replay verifier reconstructs review sessions directly in a fresh database. It now restores the signed owner identity along with the historical session so replay remains compatible with the same-owner access rule. The combined backend and frozen experiment suite passes 100 tests locally.

The preceding hosted run exposed this direct-construction fixture path (99 passed, 1 failed). The correction and final hosted results will be recorded after publication.
