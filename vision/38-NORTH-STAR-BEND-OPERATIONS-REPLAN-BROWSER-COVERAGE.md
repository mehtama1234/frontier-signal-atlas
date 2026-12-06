# North Star Bend 38 — Exercise reopened replan controls in Operations

> **North Star bend:** Make the reopened-KPI path operable and reviewable in the Studio browser, from an accepted proposal through Fabric plan meaning, local simulation, and a separately authorized measurement.

## Why this bend

Bend 37 made the loop durable and digest-verifiable in the backend, and Operations can render its resolution and reopening lineage. The browser suite did not exercise the replan controls when a same-rule reopening appeared. This bend covers that operator path and pairs it with the backend lifecycle test, which remains authoritative for persisted contracts, reviewer separation, and reopening integrity.

## Shipped slice

- The Studio browser E2E keeps its real API scenario for the existing AgentOS follow-up and KPI-review flow.
- A deterministic Operations API fixture then presents a prior resolved Fabric measurement and later same-rule reopening. The browser drives independent proposal review, AgentOS replan decision, pinned Fabric plan generation, Fabric Meaning Review, separately authorized local simulation, and separately authorized local planner measurement.
- The fixture labels its benchmark as local and unattested. The UI continues to state that no provider, model, hardware, live KPI, or public Atlas claim is established.
- The focused backend lifecycle test separately validates the persisted, digest-pinned resolution, later breach, reopening, and next-plan chain against the real local API and database.

## Validation

- Studio browser E2E: all six surfaces passed; Operations exercised every reopened-replan control; zero console, page, or HTTP errors.
- Backend local KPI lifecycle integration test: covered separately by the focused backend suite.
- `git diff --check` and Python compilation passed.

## Limits and next bend

The browser replan progression uses a controlled API fixture; it does not claim that the browser test itself persists the whole chain. The backend integration test verifies that chain independently. Next, share a deterministic backend fixture between the browser and backend suites so Playwright can operate on the real persisted reopened-replan records, then continue the remaining identity, provider, live KPI, and physical hardware evidence gates. Those external gates remain unverified.
