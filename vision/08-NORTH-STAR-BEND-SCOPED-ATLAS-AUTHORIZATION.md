# North Star Bend: From Shared Tokens to Scoped Atlas Roles

> **Purpose:** Move Atlas evidence actions from a shared reviewer-token gate to explicit, auditable capabilities. This bend is software authorization work; it does not establish a production identity provider or prove the identity of a natural person.

## The bend

The evidence intake path now verifies immutable bundles, records digest-bound reviews, and can seed unverified candidates. Its current deployment credential map turns each bearer token into a reviewer label, but a valid token otherwise receives the same mutation access across the API. That is enough for an isolated demo and too broad for a shared product.

The next step is to make each sensitive action require a named capability, fail closed when the deployment policy is missing or malformed, and preserve the mapped actor and authorization outcome in audit evidence. A capability check answers “was this configured principal allowed to perform this operation?” It does not answer “is this person who they claim to be?”

## Authorization contract

- Resolve an opaque bearer token to a configured principal ID and a finite set of capabilities. Never record or return the token.
- V1 capabilities distinguish reading evidence, submitting bundles, reviewing bundles, authoring candidate proposals, and creating a watchlist publication proposal. Other general API mutations require an explicit `api.mutate` capability when the v1 policy is enabled.
- Deny scoped actions by default. Malformed or missing policy and principals without the required capability must not fall back to legacy reviewer access; other general writes require explicit `api.mutate` when v1 is enabled.
- Keep separate trust boundaries for GitHub's HMAC-authenticated workflow event and the AgentOS operator token. Neither is a reviewer session or a capability in this policy version.
- Enforce permissions in the API, not the Studio UI. Include route, mapped actor, decision, and request ID in structured audit logs; omit secrets and payload bodies.
- Preserve existing review invariants: an uploader cannot review their own bundle, review records pin exact bundle/report digests, a review never promotes a claim, and a candidate remains an unverified proposal.
- Keep the deployment configuration explicit and document migration from the current reviewer token map. Do not invent identity-provider assurance or expose personal identity in public artifacts.

## End-to-end slice

1. A configured submitter uploads a synthetic or simulation bundle; the server validates it and persists an immutable record.
2. A reader without submit permission cannot upload, review, or create candidate proposals.
3. A separate configured reviewer can inspect and review the exact stored bundle/report digests; the uploader remains unable to self-review.
4. An authorized candidate author can create an unverified candidate from an accepted review; other roles cannot.
5. A deterministic draft publisher carries only permitted provenance into the proposal/site output. No raw bundle or secret is published, and no canonical signal is promoted.
6. Tests prove allowed and denied requests, actor attribution, malformed or absent configuration failure, and preserved webhook/operator authentication boundaries from a fresh checkout.

## Definition of done

The end-to-end test suite demonstrates the least-privilege workflow and rejects each forbidden cross-capability action. Migration and configuration docs explain the new policy, existing tests and hosted CI pass, and a draft PR contains the implementation and regenerated documentation or fixtures. Synthetic principal IDs are clearly labeled as test identities. The result remains a software authorization boundary, not a certification of natural-person identity, multi-tenant isolation, or production readiness.

## Implementation status

The working implementation adds a strict v1 `ATLAS_ACCESS_POLICY_JSON` parser, capability checks for evidence read/upload/review/candidate creation and watchlist-proposal creation, an `api.mutate` gate for other API writes when v1 is configured, and structured authorization outcomes in request logs. The Docker Compose backend now receives the policy from its deployment environment. Legacy token configuration is not treated as a fallback once v1 is configured; without v1, scoped evidence routes fail closed. GitHub workflow HMAC and AgentOS cancellation stay independent.

The synthetic end-to-end test exercises submitter, reader, reviewer, candidate-author, publisher, and general-writer principals through a fresh migrated SQLite database. It verifies both allowed and denied actions, exact digest review, token-free actor/capability audit logs, the idempotent candidate link, and deterministic draft publisher/site validation. The focused authorization suite passed 20 tests. The full local backend suite passed 133 tests with 4 skipped when the existing environment-sensitive `test_retry_and_stream` was deselected; that test failed twice in this local runner but passed in hosted CI. `make -C platform north-star-e2e`, the five-surface Studio Playwright flow, `scripts/validate_all.py`, Compose/workflow YAML validation, and `git diff --check` passed. GitHub Actions workflow-dispatch run [47432875127](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47432875127) passed the full backend/experiment suite, PostgreSQL recovery, frontend build, and Playwright on implementation commit `9d728e78ff708b5a779daf85f7743a8b4cfe3117`. Draft PR [#9](https://github.com/mehtama1234/frontier-signal-atlas/pull/9) is stacked on PR [#5](https://github.com/mehtama1234/frontier-signal-atlas/pull/5); both remain open and draft.

## Non-goals

- Do not add a login provider or claim verified human identity in this increment.
- Do not mix tenants or claim tenant isolation; that requires a separate data model and migration review.
- Do not merge or publish candidate facts automatically.
- Do not infer physical hardware, source truth, or reviewer independence from valid credentials or a successful verifier.
