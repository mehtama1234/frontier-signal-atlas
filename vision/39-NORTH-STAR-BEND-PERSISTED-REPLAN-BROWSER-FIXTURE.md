# North Star Bend 39 — Persisted replan browser lifecycle

> **North Star bend:** Make the reopened-KPI path one persisted, same-database operator journey from earlier resolution through Fabric replan and independent outcome review.

## Why this bend

Bend 38 covered the Operations replan controls with a mocked API fixture, while backend coverage proved persistence separately. The two tests could therefore pass without proving that the browser can operate the records the backend actually stored. This bend shares a deterministic local measurement adapter between the backend lifecycle and browser harness and seeds the reopened chain through the live E2E API and SQLite database.

## Shipped slice

- A deterministic local benchmark fixture is shared by backend KPI lifecycle coverage and the browser E2E app. It produces stable local timing samples and explicitly does not attest provider, model, hardware, live KPI, or public Atlas claims.
- The isolated E2E app installs bounded deterministic local benchmark outputs for the roofline and Fabric replan paths. Production adapters are unchanged.
- Operations browser coverage seeds a persisted initial breach, independently reviewed AgentOS follow-up and resolution, then a later same-rule breach that reopens that exact resolution.
- Playwright then drives proposal review, replan decision, Fabric plan generation and Meaning Review, simulation, measurement, KPI evaluation, and final outcome Meaning Review against that same database.
- The final review uses a reviewer independent of the earlier resolution and all other evidence gates. API reads use `no-store` so the Operations page refreshes from current persisted state.

## Validation

The six-surface Studio browser E2E passed with zero console, page, or HTTP errors. Its Operations step drove the persisted same-rule reopening through a fresh Fabric plan, local measurement, evaluation, and independent final review. The focused local KPI lifecycle suite passed (2 tests), the North Star end-to-end integration passed (1 test), `scripts/validate_all.py` passed (90/90 trend packets and 103 generated site pages/links), Python compilation passed, and `git diff --check` passed. External provider, identity, real KPI, and hardware evidence remain unverified; this milestone exercises only deterministic local adapters.

## Next acceptance

Continue the charter's remaining locally runnable end-state criteria: fresh-checkout operation and operator recovery, plus cross-surface traceability and budget enforcement evidence. Keep external evidence status explicit and do not treat this bend or its PR as completion of the persistent program.
