# AgentOS receiver service policy E2E — 2026-12-04

The paired clean-checkout plan-review E2E verifies an exact receiver-side service policy for `service:rooflineos-e2e` and `service:other-tenant`. Atlas assigns the `agent_service` role and `agent:run` / `agent:read` scopes; token scopes are intersected with that policy. A read-only service token receives HTTP 403 when it attempts to launch a run, and a different tenant receives HTTP 404 when it reads the run. Reviewer authority is not granted to either service.

The exact Atlas revision is `9560cc8930adb22a999ac07d6162fea159d7dac7`; the paired RooflineOS revision is `e857e388f87ba8f08429e828250fd87bc876060e`. Both were tested from clean shallow sibling checkouts. RooflineOS and Atlas backend suites passed 86 and 175 tests respectively. The E2E completed seven Atlas verifiers and replayed successfully. Its ten-case task score (`0.9`) came from a synthetic target, so the resulting `DecisionReceipt` remains `hold` with claims and execution disabled.

This verifies local receiver policy and workflow wiring only. It does not connect to a deployed identity provider, issue or exchange workload tokens, authenticate model/evaluator/hardware identity, measure real serving behavior, or authorize production writes.

**Source-root correction:** the first E2E launched Atlas with `REPOS_ROOT=/workspace`; it read the packet from a different existing checkout rather than the selected test pair. Treat its policy result as valid, but not its source-pair claim. The corrected [receipt-to-Atlas feedback acceptance](2026-12-04-atlas-feedback-handoff.md) reruns from an isolated paired root and checks that the source path names that checkout.
