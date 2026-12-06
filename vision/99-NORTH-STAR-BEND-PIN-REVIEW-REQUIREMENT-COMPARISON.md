# North Star Bend 99: Compare pinned evidence with the reopening requirement

## Why this bend

Bends 19–20 let operators pin follow-up evidence, independently review it, and prepare a simulated Fabric plan. The review stored a general rationale but did not record its comparison with the exact requirement that opened the follow-up. That made the crucial evidence-to-plan judgment hard to inspect later.

## Shipped

- OutcomeEvidenceReview v1.5.0 binds the exact requirement text, its SHA-256 digest, and the independent reviewer’s explicit assessment to the existing decision, opening, origin, and pin hashes.
- The API rejects a review when there is no recorded requirement, and a changed comparison is not treated as an idempotent retry.
- The revised Fabric EvidenceBundle carries both the requirement and the reviewer assessment in its planning-context claim. Plan verification keeps claims and execution disabled.
- DecisionDesk shows the recorded requirement beside the pinned source and asks the reviewer to state how it addresses that requirement.
- Historical v1.4.0 reviews remain readable. They cannot authorize a new Fabric plan without a fresh current comparison.

## Validation

Focused backend and contract tests pass (26 passed), as do the local KPI outcome suite (2 passed) and AgentOS verifier gate suite (24 passed). The production frontend build and `make -C platform validate` pass. `make -C platform e2e` passes all six surfaces with zero console, page, or HTTP errors, including this review → revised Fabric plan handoff. Hosted workflow confirmation is pending.

## Limits

The comparison is a mapped human reviewer’s assessment of operator-supplied provenance and an excerpt digest. The excerpt is not stored. This does not establish source independence, source truth, external identity, KPI validity, measured hardware results, public claims, or execution authorization.

## Acceptance

- A new review includes the exact requirement and a matching digest; altered digests fail closed.
- The review form requires an explicit comparison and displays it after save.
- A revised Fabric plan carries the comparison through a digest-verified EvidenceBundle into the existing independent AgentOS plan-review gate.
- Old reviews remain readable but cannot authorize a new plan without a current requirement comparison.
