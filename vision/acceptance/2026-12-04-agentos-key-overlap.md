# AtlasOS signing-key overlap acceptance — 2026-12-04

Atlas AgentOS protected routes now support operator-configured overlapping RS256 verification keys through `PLATFORM_AUTH_PUBLIC_KEYS_JSON`, a JSON object mapping `kid` values to PEM public keys. When configured, a token must carry a recognized `kid`. Tokens signed by either active key verify during an overlap window; missing or unknown IDs fail with HTTP 401. Invalid key-set configuration fails closed with HTTP 503. The legacy `PLATFORM_AUTH_PUBLIC_KEY_PEM` configuration remains supported for compatibility.

## Verification

- Focused identity tests cover both active keys, missing and retired key IDs, and malformed configuration.
- Run from `platform/backend`: `python -m pytest -q tests/test_identity.py` → 4 passed.

## Boundary

This is operator-managed local key overlap. Atlas does not fetch a remote JWKS, discover keys, refresh a cache, or automate rollover. It does not establish service identity delegation or human identity. Existing local/test-only profile restrictions remain in force, and production operations remain fail-closed.
