# Watchlist Observation Tenant Isolation Acceptance — 2026-12-04

## Scope

Atlas watchlist observations are operator-supplied candidate evidence, not canonical signal updates. This slice binds new observations to the signed principal's tenant and subject, requires separate read and observe scopes, and filters history in storage queries. It does not tenant-isolate Atlas's shared seeded watchlist catalog, the legacy direct status `PATCH`, Meaning Reviews, claim records, or publication proposals. Existing observations with no owner remain unassigned and hidden from tenant-scoped history.

## Exact paired revisions

- AtlasOS / Signal-Desk: `25e8f117ae798136ebd163b233722fb820136d50`
- RooflineOS/FabricOS integration checkout: `f03f4cd720a8fcc712a9d14e7cee61870b4d1ab7`

## Fresh-checkout verification

From paired clean checkouts at the revisions above:

- Atlas backend: `/workspace/.venv-atlas/bin/pytest -q` — 89 passed.
- Atlas validation: `python3 scripts/validate_all.py` — 90/90 trends, 111 signals, 23/23 bets, and 103 HTML files validated.
- Studio frontend: `npm ci && npm run build` — passed.
- Studio browser E2E: `python3 platform/e2e/test_studio_v4_e2e.py` — all five surfaces passed with zero console, page, or HTTP errors. The Atlas flow persisted a candidate without changing the shared signal status.
- Cross-repo mission journey: `python3 platform/e2e/verify_cross_repo_plan_review.py` — passed against the paired Atlas checkout. The run consumed the source packet `mml/ai-native-software-factories-and-vericoding.json`, SHA-256 `49a7113dabd49d93838607e5b0325383707d058c2a973cc616b39091c0e3d05b`; it produced five simulated plan candidates and ten synthetic task cases, then ended with `DecisionReceipt=hold`, `claims_allowed=false`, and `execution_authorized=false`.

The checked-out Atlas branch was clean at the implementation commit before this acceptance record was written. The paired root checkout was clean at `f03f4cd`. CI for this Atlas revision will run after the branch push.

## Enforced boundary

- `watchlist:observe` with the operator role is required to append an observation.
- `watchlist:read` with the operator or reviewer role is required for per-signal and recent observation history.
- Records store signed `owner_tenant_id` and `created_by_subject`; the displayed evaluator is derived from the verified subject, not the submitted evaluator label.
- Queries filter by tenant. A different tenant sees an empty observation history for the same global signal identifier.
- Observations remain append-only, `operator_supplied`, and `candidate_unverified`. Writing one does not promote or revise the shared watchlist signal status.
- Startup migration adds nullable identity fields and an owner index. Legacy rows remain null-owned and therefore invisible through the tenant-scoped history endpoints.
- Browser E2E uses the explicit local fixture principal. This is local test behavior, not verified human identity or production authentication.

## Remaining gates

The direct shared status `PATCH` and static signal catalog still need a signed, auditable publication/review model. This work provides no tenant isolation for claim, Meaning Review, decision, or publication proposal records beyond the boundaries already documented elsewhere. Atlas identity tokens still do not establish human identity, and no production write is authorized by this acceptance.
