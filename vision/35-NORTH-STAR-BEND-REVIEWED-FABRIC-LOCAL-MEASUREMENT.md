# North Star Bend 35 — Independently authorized local Fabric measurement

> **North Star bend:** Close the measured-planner loop after a reviewed replan and its separately authorized simulation, while keeping local timing separate from model, provider, hardware, live KPI, and public Atlas evidence.

## Why this bend

Bend 34 persisted a replayable ExperimentRun for one simulated candidate. The planner still lacked a separate, durable authorization for a measured local timing run. This bend introduces that authorization and a five-sample `LocalBenchmarkRun`, pinned to the accepted Plan Meaning Review, simulation authorization, ExperimentRun, candidate, source KPI outcome, source benchmark, and rule.

## Shipped slice

- Operations offers the measurement authorization only after the plan meaning review and local simulation are accepted and persisted.
- A distinct reviewer authorizes one bounded local benchmark: one warmup and five samples under a two-second wall cap.
- The append-only authorization and benchmark are tenant-scoped and digest-pinned. Reads verify the upstream plan, review, simulation, original KPI evidence, and reviewer separation.
- The Operations view presents median, range, sample count, evidence class, and explicit scope limitations.
- Provider calls, external writes, execution, deployment, and public claims remain disabled. The local measurement does not establish target-model performance, accelerator performance, or a live KPI.

## Validation

- Focused local KPI and contract suite: 17 passed.
- Full backend suite: 167 passed, 10 skipped.
- North Star end-to-end contract test: 1 passed.
- Next.js production build: passed with type checking.
- Studio browser E2E: all six surfaces passed with zero console, page, or HTTP errors.
- Repository validation: trend, signal, review, bet, generated site and internal links passed; 103 HTML files validated.
- YAML configuration validation: passed.
- Hosted CI on PR #37: PostgreSQL recovery, Studio, and Playwright passed on both hosted runs.

## Next bend

Evaluate this separately authorized local measurement against a reviewer-approved KPI interpretation rule, append a new durable outcome, and require independent Meaning Review before it can reopen replanning. Preserve the `local_measured_unattested` label and prevent any automatic public Atlas promotion.
