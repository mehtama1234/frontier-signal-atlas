# Atlas AgentOS task-report origin acceptance — 2026-12-04

The `roofline-plan-review` verifier now preserves a RooflineOS report's declared origin (`operator_import` or `rooflineos_task_evaluator`) without treating the declaration as verified identity. New reports must duplicate the same origin in the report and namespaced extension, keep `report_origin_verified=false`, and use timing flags consistent with the origin. A mismatch halts at the integrity gate. Older reports with neither origin field remain readable as `legacy_unclassified`.

AgentOS copies the origin into its own ExperimentRun as `declared_task_report_origin` and explicitly keeps `task_report_origin_verified=false`. Task-quality observations remain `operator_supplied`; evaluator-host timings are independently recomputed, retain their source class in the verifier output, and are exposed downstream as `operator_supplied`. Target identity remains unverified, and the DecisionReceipt stays on hold. These checks do not cryptographically authenticate the RooflineOS service, evaluator, target endpoint, model weights, or hardware.

## Revisions and verification

- Atlas implementation: `e4c97fb80b1919f18415f30aae8edb669d192605`.
- RooflineOS implementation: `f004c29aa6c2d39b64238b330f52c0613ecd60cf`.
- Fresh Atlas test revision, including mismatch, self-asserted-verification, and legacy-origin checks: `512b6a2e387aee26da7db2f6566fea6669e1c6b0`.
- Fresh Atlas backend suite: 115 passed; `scripts/validate_all.py` passed (90/90 trends, 23/23 bet memos, 103 valid HTML pages).
- Fresh paired RooflineOS → Atlas → AgentOS smoke passed with five simulated plans, ten synthetic cases, seven verifiers, and replay. The receipt remained `hold`, with claims and execution disabled.

Full paired checks and the evidence-class boundary are in the [RooflineOS acceptance record](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/blob/codex/operator-task-evaluation-import/vision/acceptance/2026-12-04-task-report-origin.md).
