# North Star Bend 41 — Independent extraction review

> **North Star bend:** Preserve creator attribution for extraction decision runs and require a distinct configured reviewer to sign off in authenticated deployments.

## Why this bend

Decision runs were tenant-bound, and later reviews were authenticated, but the run record did not retain its creator. A reviewer could therefore sign their own comparison while the interface and charter described the decision as independently reviewed.

## Shipped slice

- New authenticated runs store the mapped principal ID as immutable `created_by` attribution.
- Opening a published comparison also records the principal that first materializes that tenant's run.
- Authenticated sign-off by the run creator returns 403; a different configured reviewer in the same tenant can review it.
- Existing rows migrate with unknown (`NULL`) creator attribution; historical actors are not inferred or rewritten.
- Local unauthenticated demo mode remains explicitly non-evidence for independent review.

## Validation

The targeted extraction decision, blinded-review, and database migration suites pass (12 tests). The six-surface Studio browser suite also passes with zero console, page, or HTTP errors after updating the Decision Desk scenario to sign a run with a different configured reviewer. These checks verify creator attribution, same-principal sign-off rejection, same-tenant peer sign-off, tenant isolation, and preservation of unknown historical authorship. Tenant separation remains based on configured bearer principals; natural-person identity is not established.

## Next acceptance

Continue the platform-wide tenant and actor-attribution audit across the remaining Atlas, FabricOS, AgentOS, and lab record families.
