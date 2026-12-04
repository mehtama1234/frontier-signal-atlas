# Atlas AgentOS task-report origin acceptance — 2026-12-04

The `roofline-plan-review` verifier now preserves a RooflineOS report's declared origin (`operator_import` or `rooflineos_task_evaluator`) without treating the declaration as verified identity. New reports must duplicate the same origin in the report and namespaced extension, keep `report_origin_verified=false`, and use timing flags consistent with the origin. A mismatch halts at the integrity gate. Older reports with neither origin field remain readable as `legacy_unclassified`.

AgentOS copies the origin into its own ExperimentRun as `declared_task_report_origin`. When configured with the RooflineOS report verification key set, it verifies a signed RS256 attestation bound to the canonical report digest, MissionSpec, PlanBundle, ExperimentRun, candidate, and origin; it requires `kid` selection and rejects unknown IDs or mismatched claims. The resulting `task_report_origin_verified=true` means the configured RooflineOS service key signed this report/origin binding. Reports without an attestation stay unverified, and a present invalid attestation halts the integrity gate.

Task-quality observations remain `operator_supplied`; evaluator-host timings are independently recomputed, retain their source class in verifier output, and are exposed downstream as `operator_supplied`. Target identity remains unverified, target hardware telemetry remains unavailable, and the DecisionReceipt stays on hold. The signature does not prove which evaluator binary ran, identify the target endpoint/model weights/hardware, or verify the human who requested the run. Signing is optional and key discovery/rotation remain manual.

## Fresh detached-checkout evidence for the attestation

- RooflineOS signer and journey: `7c1cceba5993638c443bcc4e1bffe7385df01b38`.
- Atlas AgentOS verifier: `9f5bdb9266b379f0e6f592cd7c7693760521f266`.
- RooflineOS backend: **72 passed**. Atlas backend: **120 passed**. Atlas `scripts/validate_all.py` passed (90/90 trends, 23/23 bet memos, 103 valid HTML pages).
- The paired service journey passed with a fresh detached checkout pair and ephemeral RSA report key. It verified `kid` selection and signature binding, then ran ten synthetic cases (score 0.9), seven verifiers, and replay. AgentOS recorded `task_report_origin_verified=true`, kept task quality `operator_supplied` and target identity false, and produced a hold receipt with claims/execution disabled.
- The source was Atlas evidence SHA-256 `49a7113dabd49d93838607e5b0325383707d058c2a973cc616b39091c0e3d05b`; the local synthetic target and its result do not establish a real model or hardware measurement.

Both implementation checkouts were clean detached worktrees. Hosted checks passed for Atlas PR head `69f34a9e91910e22b080d4a6fcca5596c6e5c8e2`: [Validate Frontier Signal Atlas 47295841364](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47295841364), [Atlas CI & GitHub Pages 47295841581](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47295841581), and [Signal-Desk Studio including Playwright E2E 47295841412](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47295841412).

## Revisions and verification

- Atlas implementation: `e4c97fb80b1919f18415f30aae8edb669d192605`.
- RooflineOS implementation: `f004c29aa6c2d39b64238b330f52c0613ecd60cf`.
- Fresh Atlas test revision, including mismatch, self-asserted-verification, and legacy-origin checks: `512b6a2e387aee26da7db2f6566fea6669e1c6b0`.
- Fresh Atlas backend suite: 115 passed; `scripts/validate_all.py` passed (90/90 trends, 23/23 bet memos, 103 valid HTML pages).
- Fresh paired RooflineOS → Atlas → AgentOS smoke passed with five simulated plans, ten synthetic cases, seven verifiers, and replay. The receipt remained `hold`, with claims and execution disabled.

Full paired checks and the evidence-class boundary are in the [RooflineOS acceptance record](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/blob/codex/operator-task-evaluation-import/vision/acceptance/2026-12-04-task-report-origin.md).
