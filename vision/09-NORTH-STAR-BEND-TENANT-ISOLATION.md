# North Star Bend: Tenant Boundaries for Atlas Evidence

> **Purpose:** Extend the scoped Atlas capability flow into a tenant-aware evidence path. This is application-level data isolation for a bounded Atlas domain, exercised with synthetic tenants; it is not a claim of production identity assurance or whole-platform isolation.

## The bend

Capability checks answer which configured principal may perform an action. They do not yet partition the bundles, reviews, candidate observations, proposals, or delivery records that the action touches. Two principals with the same capability can currently read the same evidence namespace.

The next step is to assign each configured principal a tenant, persist that tenant on every private record in the hardware evidence path, and enforce the partition at every read, write, idempotency lookup, and publication-outbox boundary. The catalogue of shared public Watchlist signals stays available to each tenant as reference data. Private measurement data stays private until an authorized tenant publisher creates an explicit draft proposal; human review and merge remain required before public site changes.

## Tenant contract

- Resolve bearer credentials to a principal ID, tenant ID, and explicit capabilities. Tenant IDs are stable opaque slugs; the caller cannot choose a tenant in request bodies or query parameters.
- Every private hardware bundle, review, evidence-candidate link, hardware-derived observation, watchlist proposal, and delivery event belongs to exactly one tenant.
- List operations return only that tenant's records. Reads and writes for an identifier owned by another tenant return the same 404 as an unknown identifier.
- Idempotency and duplicate-digest checks are tenant-scoped. Identical archive bytes submitted by two tenants create separate records and reveal no cross-tenant metadata.
- Reviewers, authors, and publishers must have the required capability in the resource's tenant. Uploader/reviewer separation still applies within that tenant.
- A proposal may include only observations from one tenant. Its frozen snapshot and delivery events preserve tenant binding. Raw archives, verifier reports, review rationale, bearer tokens, and personal identifiers never enter the public site artifact.
- Existing records receive an explicit legacy tenant during migration. There is no implicit cross-tenant fallback, and the migration must verify the complete backfill before the application accepts requests.
- Keep the disclosure boundary explicit: a tenant publisher can create a draft proposal from that tenant's approved records, but cannot merge, promote canonical signal status, or publish without the existing human gate.

## End-to-end slice

1. Configure two synthetic tenants with distinct principal IDs and minimal capabilities.
2. Each tenant uploads a bundle, reads and reviews only its own exact bundle/report digests, and creates a candidate from an accepted review.
3. Cross-tenant list, detail, archive download, review, candidate creation, proposal lookup, and delivery-event lookup return 404 and do not reveal whether another tenant's record exists.
4. Uploading identical bytes under both tenants remains idempotent within each tenant while yielding separate tenant records and IDs.
5. Each publisher can create and retrieve only a proposal containing its tenant's candidate IDs. The validated draft site contains only the explicitly proposed public-safe entries, never raw evidence or private review text.
6. Migration tests prove pre-existing rows are assigned to the declared legacy tenant and that incomplete or ambiguous backfills fail closed.

## Definition of done

Fresh SQLite and PostgreSQL migration paths pass. An end-to-end two-tenant test proves isolation at every listed API and outbox boundary, including same-digest uploads, and validates a tenant-specific draft proposal/site build. Repository validation and hosted CI pass on a draft PR stacked on PR #9. The docs state that this covers only the hardware-evidence and related candidate-proposal domain and that tenant IDs are configured labels, not verified organizations or people.

## Non-goals

- Do not require accelerator hardware, a quality-corpus adjudication, or a real identity provider.
- Do not claim tenant isolation for unrelated Atlas, FabricOS, AgentOS, or lab records.
- Do not treat configured tenant labels as legal-entity verification or proof of identity.
- Do not publish measurement bundles or claims automatically, merge a PR, or promote canonical signal status.
- Do not let tenant IDs supplied by clients override the authenticated principal's configured tenant.
