# Task-report target identity self-assertion gate — 2026-12-04

AgentOS now halts a RooflineOS task-report review when the nested report says `target_identity_verified` is anything other than `false`. The AgentOS extension was already required to say `false`; checking the report body closes a conflicting, self-asserted identity path before digest and observation review.

The nested report's `target_id` must also match `ExperimentRun.environment.host.target_id`. This prevents one signed/pinned contract from carrying two contradictory operator labels for the target under review.

This check does not authenticate a target or model. It only rejects a report's attempt to claim target identity without a separately trusted target-attestation mechanism. A report with no nested identity field remains compatible with older reports; the AgentOS output continues to preserve target identity as unverified.

## Verification

- Regressions: `test_roofline_plan_review_rejects_self_asserted_target_identity` submits an operator report with `target_identity_verified=true`; `test_roofline_plan_review_rejects_target_label_conflicting_with_run_environment` supplies inconsistent target labels. Both verify that the run halts at the task-report integrity gate.
- Focused regressions: **2 passed**.
- Full Atlas backend suite: **122 passed**.
- `python3 scripts/validate_all.py`: passed (90/90 trends, 111 signals, 23/23 bet memos, 103 HTML pages).

The fresh signed-origin journey remains bounded to the configured RooflineOS signing key. Task quality remains `operator_supplied`; target identity remains unverified; receipts remain on hold with claims and execution disabled. Actual authenticated target identity and target-backed SLO measurement remain open acceptance gates.
