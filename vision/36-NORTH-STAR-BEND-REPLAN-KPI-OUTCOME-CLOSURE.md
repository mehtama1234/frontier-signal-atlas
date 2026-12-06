# North Star Bend 36 — Close reviewed replan measurements into KPI outcomes

> **North Star bend:** Carry the independently authorized local planner measurement back through the existing reviewed KPI outcome lifecycle, preserving source integrity and human authority for resolution or reopening.

## Why this bend

Bend 35 produced a durable five-sample `LocalBenchmarkRun`, but the repeat-outcome verifier recognized only measurements created by the earlier AgentOS follow-up DAG. As a result, the new replan benchmark could not complete the established KPI evaluation and resolution loop.

## Shipped slice

- Persist an `AgentLocalKpiReplanFabricMeasurement` summary that pins the benchmark, distinct measurement authorization, plan, simulation, source outcome, and KPI rule.
- Let the existing reviewed KPI evaluator consume the benchmark and mark its origin as a reviewed replan measurement in Operations.
- Treat that summary as durable repeat-measurement lineage, so an outcome can be independently accepted as resolved or returned as an accepted breach for continuation/reopening.
- Require the KPI Meaning Reviewer to differ from the evaluator, measurement author, plan author, Plan Meaning Reviewer, simulation author, and prior outcome/proposal/resolution reviewers.
- Verify lineage and threshold comparisons on read. Mutating the summary and recomputing its row digest still fails the benchmark verification.
- Keep all result classifications `local_measured_unattested`; public claims and execution remain disabled.

## Validation

- Focused KPI and contract tests: 18 passed, including replan measurement → outcome evaluation → independent acceptance → durable resolution, recomputed-digest tamper detection, and contract non-promotion guards.
- Full backend suite: 167 passed, 10 skipped.
- North Star end-to-end contract test: 1 passed.
- Next.js production build/type check: passed.
- Studio browser E2E: all six surfaces passed with zero console, page, or HTTP errors.
- Repository trend, signal, review, bet, generated site, and internal link validation passed; 103 HTML files validated.
- YAML validation and `git diff --check`: passed.
- Hosted CI on PR #38: PostgreSQL recovery, Studio, and Playwright passed on both hosted runs.

## Next bend

Use a reviewed accepted breach from this measurement to continue AgentOS work, or use the independently accepted on-track result to close the follow-up. Then exercise the entire operator lifecycle through UI/browser E2E, including an explicitly observed same-rule reopening after resolution.
