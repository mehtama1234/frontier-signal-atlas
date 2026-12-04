# Atlas AgentOS JWKS verification

Atlas AgentOS now accepts `PLATFORM_AUTH_JWKS_URL` as one of three mutually exclusive API principal key sources. The endpoint must be an operator-configured HTTPS URL; the verifier rejects redirects, disables environment-derived proxies, bounds the response to 64 KiB and three seconds, accepts at most 32 public RSA RS256 keys with unique `kid` values and 2048–8192-bit moduli, and caches the result for 30–3600 seconds. The default cache duration is 300 seconds. Unknown IDs fail against a current cache without a fetch; additions become visible on cache refresh. Static PEM and operator-managed PEM-set modes remain supported.

Service subjects prefixed `service:` now also require an exact receiver-side `PLATFORM_AUTH_SERVICE_POLICIES_JSON` mapping. Its roles replace token-supplied roles and its scopes are intersected with token scopes. The policy refuses `reviewer` and `atlas_curator` roles for service subjects, so a service cannot approve itself or promote Atlas claims. Missing policy configuration fails closed; an unlisted workload is denied.

The implementation is paired with RooflineOS at source revisions:

- RooflineOS / FabricOS: [`072351fbcbcc235f688a0082d2214a66b83a5e1e`](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/commit/072351fbcbcc235f688a0082d2214a66b83a5e1e)
- Frontier Signal Atlas / AgentOS: `25fc7ce33b2e2ccf242ef8b2f35e1c1b14711cc0`

Fresh sibling checkouts passed:

- Atlas `python -m pytest -q platform/backend/tests`: **175 passed**.
- Atlas `python scripts/validate_all.py`: **passed**, including 90/90 trend packets, 23/23 bet memos, and all 103 generated HTML files with no internal-link errors.
- RooflineOS `python -m pytest -q platform/backend/tests`: **86 passed**.
- RooflineOS `python scripts/verify_site.py`: **passed**, with no broken links, CDN leaks, or clichés.

Tests served JWKS through an in-process HTTP mock, configured the receiver-side service allowlist, and used temporary RSA keys. No external provider or real workload token was used. This proves local verifier and policy behavior only: it does not issue or exchange service tokens, discover the JWKS URL, establish a deployed service identity trust relationship, or enable production writes. See the paired details in [RooflineOS's acceptance record](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/blob/072351fbcbcc235f688a0082d2214a66b83a5e1e/vision/acceptance/2026-12-04-jwks-verification.md).
