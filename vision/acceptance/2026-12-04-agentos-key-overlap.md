# AtlasOS signing-key overlap acceptance — 2026-12-04

Atlas AgentOS protected routes now support operator-configured overlapping RS256 verification keys through `PLATFORM_AUTH_PUBLIC_KEYS_JSON`, a JSON object mapping `kid` values to PEM public keys. When configured, a token must carry a recognized `kid`. Tokens signed by either active key verify during an overlap window; missing or unknown IDs fail with HTTP 401. Invalid key-set configuration fails closed with HTTP 503. The legacy `PLATFORM_AUTH_PUBLIC_KEY_PEM` configuration remains supported for compatibility.

## Verification

- Focused identity tests cover both active keys, missing and retired key IDs, and malformed configuration.
- Atlas implementation revision: `f817dd0d6cd96a6614fba5b6fb638870a1f9a3dd`.
- Fresh canonical checkout: backend suite `python -m pytest -q` → 113 passed, one existing Starlette/httpx deprecation warning; `python scripts/validate_all.py` → all gates passed, including 90/90 trend packets and 103 valid HTML pages.
- Paired fresh-checkout smoke used RooflineOS `347737a5a559e62d3b7691b143e66d7990c59b75` and AtlasOS `f817dd0d6cd96a6614fba5b6fb638870a1f9a3dd`. `platform/e2e/verify_cross_repo_plan_review.py` passed with pinned Atlas evidence SHA-256 `49a7113dabd49d93838607e5b0325383707d058c2a973cc616b39091c0e3d05b`, five simulated plans, ten synthetic task cases (score 0.9), seven verifiers, replay, and a `hold` receipt. `claims_allowed=false` and `execution_authorized=false`; the target identity remains unverified. This demonstrates integration behavior, not target or hardware performance.

## Boundary

This is operator-managed local key overlap. Atlas does not fetch a remote JWKS, discover keys, refresh a cache, or automate rollover. It does not establish service identity delegation or human identity. Existing local/test-only profile restrictions remain in force, and production operations remain fail-closed.
