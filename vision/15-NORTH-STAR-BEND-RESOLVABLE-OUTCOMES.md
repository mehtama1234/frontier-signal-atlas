# Bend 15 — Close Reopened Decisions with Append-Only Evidence

> **North Star bend:** A decision reopening is an unresolved work item, not a permanent label. Preserve the original observation and close it only by appending a new evidence-backed resolution event.

## Gap

The platform already records append-only DecisionOutcome observations. A reopening keeps its origin ID and digest, and the review page can navigate to the linked Atlas observation or AgentOS run. However, `needs_review` is currently true forever after the first reopening. There is no event that records which new evidence resolved a specific opening, so operators cannot complete the feedback loop without overwriting or deleting history.

## Resolution contract

- A resolution is a new observation with a fresh `sample_id` and `resolves_sample_id` that names one unresolved reopening in the same DecisionRun.
- It must preserve the same origin kind, origin ID, and SHA-256. For an AgentOS verifier event, origin resolution rechecks the immutable verifier snapshot. For an Atlas observation, the resolution stays tenant-scoped.
- The resolution carries explicit `resolution_evidence`, source, observer, and a note. It cannot also assert that the reopening condition still holds.
- The API rejects unknown, already-resolved, cross-run, origin-mismatched, or evidence-free resolutions. Retrying the identical request is idempotent; reusing its sample ID with changed contents conflicts.
- Historical reopening rows remain visible. `needs_review` and DecisionDesk history status derive from unresolved reopenings after applying their resolution events.

## Completion evidence

Backend tests and the clean-checkout synthetic flow prove that one new event closes a reopening without changing the original decision or outcome rows, that a second resolution conflicts, and that changed source hashes cannot be used to close an AgentOS-origin reopening. The browser flow records the resolution and shows the decision return to follow-up status while preserving the full event history. Synthetic evidence remains labeled and cannot be reported as a production KPI.
