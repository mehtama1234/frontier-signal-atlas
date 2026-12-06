# Watchlist Status Review Authorization Acceptance — 2026-12-04

## Scope

The shared watchlist catalog permits only low-stakes operational status values `watch` and `on_track`. Its status route now requires a signed `watchlist:review` scope and reviewer role, records the prior/new status, rationale, tenant claim, subject claim, and timestamp in an append-only ORM event, and exposes the shared history only to authorized reviewers. Evaluation observations remain tenant-scoped separately under the preceding [observation acceptance record](2026-12-04-watchlist-observation-tenant-isolation.md). No change here promotes a factual claim or writes source files.

## Exact paired revisions

- AtlasOS / Signal-Desk: `6ffdf7618429e5560b9cc8451cc81887980cc43c` (implementation commit)
- RooflineOS/FabricOS integration checkout: `f03f4cd720a8fcc712a9d14e7cee61870b4d1ab7`

## Fresh-checkout verification

From clean paired checkouts at these revisions:

- Atlas backend: `/workspace/.venv-atlas/bin/pytest -q` — 90 passed.
- Atlas validation: `python3 scripts/validate_all.py` — 90/90 trends, 111 signals, 23/23 bets, and 103 HTML files validated.
- Studio frontend: `npm ci && npm run build` — passed.
- Studio browser E2E: `python3 platform/e2e/test_studio_v4_e2e.py` — all five surfaces passed with zero console, page, or HTTP errors.
- Cross-repo mission journey: `python3 platform/e2e/verify_cross_repo_plan_review.py` — passed against the paired Atlas checkout. It consumed source SHA-256 `49a7113dabd49d93838607e5b0325383707d058c2a973cc616b39091c0e3d05b`, evaluated five simulated plan candidates and ten synthetic task cases, and ended with a hold receipt, `claims_allowed=false`, and `execution_authorized=false`.

## Enforced boundary

- The status mutation route requires `watchlist:review` and the `reviewer` role; missing identity returns 401, and a correctly signed operator without that scope/role is denied.
- The status body accepts only `watch` or `on_track` and requires a non-empty rationale. The Studio prompts the reviewer for that rationale.
- A changed status and its append-only history event are committed together. The event includes previous status, new status, rationale, signed tenant and subject claims, and creation time. Repeating the current status is a no-op.
- The shared status history route also requires `watchlist:review` and returns the reviewer subject and rationale for audit.
- These signed claims are not verified human identity. ORM guards reject application-level edits/deletes; independent database-level tamper resistance is not claimed.
- The local browser fixture works only with the explicit local auth fixture. No production writes are authorized by this acceptance.

## Remaining gates

The shared watchlist status history is a protected reviewer surface, while other Atlas catalog, claim, Meaning Review, and publication-proposal writes still need their own explicit authorization and human-reviewed PR model. Hardware SLO evidence, external identity assurance, and production operations remain outside this slice.
