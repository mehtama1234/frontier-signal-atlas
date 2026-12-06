# Atlas feedback curator review — 2026-12-04

This paired acceptance extends the held-receipt handoff through a tenant-scoped Atlas curator queue and one immutable, hash-bound review decision. Accept means “accept for research follow-up”; it does not publish a claim, promote a signal, or authorize execution.

## Exact revisions

| Repository | Revision | Branch |
|---|---|---|
| RooflineOS / MIT 6.5940 | `6edd870bd9659682f5bf9e38e001c822795c2ba0` | `codex/operator-task-evaluation-import` |
| Frontier Signal Atlas / AtlasOS + AgentOS + Signal-Desk | `63a47b4f4cf496fb811842c7cc14e7a39f95fec8` | `codex/agentos-fail-fast-plan-verifiers` |

Both revisions were freshly checked out into a clean nested pair matching the GitHub Actions layout. The harness verified the evidence source path came from the selected Atlas checkout.

## Verified transitions

- Atlas supplied the source-pinned MML packet `frontier-signal-atlas/mml/ai-native-software-factories-and-vericoding.json`, SHA-256 `49a7113dabd49d93838607e5b0325383707d058c2a973cc616b39091c0e3d05b`.
- RooflineOS produced five simulated candidates. Ten cases against a synthetic target scored `0.9`; this is not measured model quality or target SLO evidence.
- Atlas AgentOS completed seven verifiers and replay, then stored an `ExperimentRun` and `DecisionReceipt=hold` with `claims_allowed=false` and `execution_authorized=false`.
- The service principal created an idempotent, append-only feedback proposal. A read-only service principal was denied submission, and another tenant could not read it.
- A same-tenant Atlas curator listed the proposal and recorded an `accept` decision against its exact `proposal_sha256`. A stale digest was rejected; a second decision could not overwrite the first. Another tenant's review queue was empty.
- The immutable proposal preserves the Atlas document path, repository, revision kind, pinned revision, inspection scope, access class, and source SHA-256. Signal-Desk's `AtlasOS → Feedback proposals` view shows this lineage and opens GitHub sources only when both the repository host and commit hash satisfy the pinned-source rule.
- The original proposal remained `draft_awaiting_meaning_review` with `reviewed_by=null`, `claims_allowed=false`, and `atlas_promotion_authorized=false`. The separate append-only review event records the curator subject, decision, rationale, digest, and time, while retaining both authorization flags as false.

Atlas backend verification passed **176 tests**. `npm run build` passed, and a headless browser smoke exercised the queue with a contract-shaped API fixture: it rendered task evidence, opened the exact pinned source URL, submitted the proposal hash and rationale, and displayed the recorded decision. The paired E2E passed on the exact clean revisions above. Hosted checks on RooflineOS `6edd870bd9659682f5bf9e38e001c822795c2ba0` passed: [Platform CI 47368531123](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47368531123), [RooflineOS & Signal-Desk CI 47368530956](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47368530956), and [MIT Research CI 47368530945](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47368530945). Platform CI checked out Atlas `63a47b4f4cf496fb811842c7cc14e7a39f95fec8` and passed the cross-repo journeys, frontend build, and seven-workspace Playwright.

## Signed browser-session handoff

The curator surface now supports a trusted upstream session through the host-only `atlas_curator_session` cookie. The application does not issue or refresh this credential. The gateway must set it with `Secure`, `HttpOnly`, `SameSite=Strict`, and `Path=/api/v1/platform/feedback`; it must represent a signed JWT carrying the curator role and the required `atlas:feedback:review:read` and/or `atlas:feedback:review:record` scope. Configure normal JWT verification with `PLATFORM_AUTH_ISSUER`, `PLATFORM_AUTH_AUDIENCE`, and exactly one of `PLATFORM_AUTH_PUBLIC_KEY_PEM`, `PLATFORM_AUTH_PUBLIC_KEYS_JSON`, or `PLATFORM_AUTH_JWKS_URL`. Cookie-based review writes additionally require the exact HTTPS `PLATFORM_AUTH_PUBLIC_ORIGIN` and a `PLATFORM_AUTH_CSRF_SECRET` of at least 32 characters. The Studio fetches the CSRF token and sends it with the review request; Atlas checks both token and exact request origin. Bearer-authenticated API clients retain their existing route behavior.

The production opt-in is limited to these three curator endpoints. All other identity-gated operations keep the default production-off behavior. Backend tests set a production profile and verify cookie-authenticated queue access, CSRF issuance, missing-token and wrong-origin rejection, accepted same-origin validation, and default-deny behavior for unrelated routes. Frontend build and mocked browser smoke pass with cookie credentials and CSRF attached to review writes. This proves the application contract, not an actual organization identity: no IdP or gateway issuer is configured here. Before describing browser review as operational, deploy the trusted issuer, bind curator roles/scopes to real people, and verify session issuance, expiry, revocation, and audit attribution in that environment.

## Boundaries and next work

The recorded review and paired E2E still use synthetic local test identities; those signed subjects do not prove a natural person's identity or independence. The browser-session contract is implemented, but it has not been connected to a real issuer. There is no identity-provider enrollment or lifecycle, Atlas claim/signal mutation from this loop, publication proposal, real model measurement, or production write. The ORM append-only guard is application-level and is not database tamper resistance. Continue by configuring and verifying a trusted browser-session issuer, then complete the reviewed-evidence-to-publication workflow without changing the claim boundary.

See the preceding [held receipt handoff](2026-12-04-atlas-feedback-handoff.md) and the matching [RooflineOS acceptance record](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/blob/6edd870bd9659682f5bf9e38e001c822795c2ba0/vision/acceptance/2026-12-04-atlas-feedback-curator-review.md).
