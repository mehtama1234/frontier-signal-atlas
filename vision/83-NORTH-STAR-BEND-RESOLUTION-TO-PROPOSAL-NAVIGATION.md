# Bend 83 — Navigate from resolution to reviewed proposal

## North-star connection

The resolution recorded the digest-pinned preceding follow-up proposal, and Operations displayed that reference. The proposal card held its independent review, Fabric replan stages, and AgentOS work-plan inspection link farther down the page. Operators had to find that card manually to understand which reviewed work produced the resolution.

## Shipped locally

- The resolution’s preceding-proposal reference now links to the matching tenant-scoped follow-up proposal card in Operations.
- The target card continues to display the independently reviewed proposal, any replan decision, Plan Meaning Review, separate simulation and measurement authorizations, and AgentOS work-plan link.
- Browser coverage follows the resolution link to the exact proposal card and confirms the AgentOS work-plan deep link is available there.

## Validation and limits

The frontend production build and `make e2e` pass. The E2E suite reports all six surfaces passed with zero console, page, or HTTP errors. Hosted validation is pending. The new link navigates records already returned by the authenticated tenant-scoped API; it does not change review or execution authority.

## Next acceptance

Continue the closed-loop operator journey so reopening, new evidence, reviewed replan, repeat measurement, and resolution can be followed through their exact pinned records. Preserve tenant isolation, independent review, and honest local-versus-external evidence labels.
