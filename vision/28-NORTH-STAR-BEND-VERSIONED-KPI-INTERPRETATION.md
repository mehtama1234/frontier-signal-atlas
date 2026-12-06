# North Star Bend 28 — Versioned KPI interpretation criteria

## Why this bend

Bend 27 made a repeat KPI result explicitly close or continue a breach. The numeric threshold mapping was independently reviewed, but the meaning of each boundary was implicit in implementation code. That makes historical results harder to audit if classification behavior changes.

## Shipped slice

- New `LocalKpiRule` v1.8.0 contracts include an explicit interpretation policy v1.0.0 and its canonical SHA-256 digest.
- Policy v1.0.0 classifies the five-sample median: `value <= target` is on track; `target < value <= breach` is watch; `value > breach` is breach. Equality stays in the lower-severity class. Missing, nonfinite, or nonpositive medians are rejected.
- The policy requires independent Meaning Review and keeps claims disabled. Rule review already pins the full rule digest, so it now covers both numeric thresholds and their interpretation criteria.
- New `LocalKpiEvaluation` v1.8.0 results echo the policy version and digest next to the measured value and classification. Follow-up proposal verification also checks this policy link.
- Operations shows the criteria version and digest for both the proposed rule and each evaluation. Pre-v1.8 rules continue through their legacy classification path; new rules use the verified policy.

## Acceptance map

| Check | Expected result |
|---|---|
| Rule is created | Canonical versioned criteria and digest are persisted in the immutable rule |
| Rule policy criteria drift or digest does not match | Rule approval, listing, or evaluation is rejected |
| Value equals target maximum | Classified as `on_track` |
| Value is above target and equals breach maximum | Classified as `watch` |
| Value exceeds breach maximum | Classified as `breach` |
| Median is missing, nonfinite, or nonpositive | Evaluation is rejected |
| Evaluation is recorded | It pins the exact interpretation policy version and digest |
| Legacy v1.7 rule is evaluated | Existing behavior remains available and is not mislabeled as policy v1.0.0 in a v1.8 outcome |
| Provider, deployment, hardware, or public claim authority | Remains false or unknown |

## Validation

- Backend and extraction experiment suite: 165 passed, 10 PostgreSQL-only skipped.
- Focused local KPI and contract checks: 16 passed; exact boundary, invalid value, policy drift, v1.8 policy pins, and legacy v1.7 compatibility are covered.
- North-star integration passed. The production frontend build and all six browser surfaces passed, including display of the rule's criteria version and the evaluation's policy digest; console, page, and HTTP error counts were zero.
- Workflow/Compose validation and repository Atlas/site/ledger checks passed; all 103 generated HTML files and internal links validated.

External provider, identity, model, and hardware evidence remains unverified. Hosted CI evidence is recorded in the subsequent Bend 29 handoff; it passed on draft PR #30.

## Next bend

Add independent positive-path browser coverage for a repeat result accepted as resolved, then continue the durable AgentOS-to-AtlasOS outcome reopening path while preserving the separation between local Fabric timing and public claims.
