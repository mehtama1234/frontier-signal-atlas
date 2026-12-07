# Signal-Desk Product Experience

This document defines the user journey contract for Signal-Desk Studio. The long-term product end state remains in [`vision/14-PERSISTENT-PLATFORM-END-STATE.md`](../../vision/14-PERSISTENT-PLATFORM-END-STATE.md); this file makes its browser experience explicit and testable.

## Product promise

An operator can follow evidence through AtlasOS, compare or plan resource choices with FabricOS, run bounded work through AgentOS or Labs, and inspect the resulting decisions and recovery history in Operations. Each step is connected to its backend record and preserves the human review gate. The browser must distinguish drafts, simulations, operator supplied observations, and hardware evidence instead of presenting them as interchangeable facts.

## Core journeys

| Journey | Entry and screens | Backend connection | User-visible completion |
| --- | --- | --- | --- |
| Orient and connect | `/overview`, persistent reviewer control in the app shell | `/health`, `/reviewer/identity`, `/atlas/overview`, `/departments/telemetry` | The user knows which workspace they are in, whether the API is reachable, and which reviewer is connected. Signing in or out refreshes protected page data immediately. |
| Inspect and review research | `/atlas` → theme or signal detail → review history | Atlas theme, evidence bundle, review, and Watchlist APIs | The reviewer can inspect pinned source context, record a reasoned decision, and understand whether claims are still gated. |
| Publish reviewed knowledge | `/atlas` → frozen proposal → Operations/proposal status | Review-ledger and Watchlist proposal APIs, publication delivery events | A frozen, digest-bound proposal can be downloaded, validated, and followed through CI; only a human merges repository changes. |
| Compare extraction decisions | `/` → decision run → `/blind` when independent timing is needed | Decisions and blind-review APIs | The user can inspect source-grounded comparisons, cost assumptions, independent review, and signed outcome history. |
| Review hardware evidence | `/evidence` → upload → independent review → Watchlist candidate | Hardware evidence intake, digest-bound reviews, archive download, and candidate APIs | Bundle integrity, evidence class, reviewer history, and derived unverified candidate remain visible; canonical Watchlist truth is unchanged. |
| Plan and run bounded work | `/fabric` → `/agents` → run detail, replay, or human gate | Fabric simulation/planning and durable AgentOS run, gate, replay, cancellation, and feedback-proposal APIs | Inputs and policy are inspectable, execution stays within declared limits, and an accountable person owns the next decision. A completed `roofline-plan-review` run can be sent from its detail screen to Atlas with a dedicated signed proposer identity. |
| Run and recover experiments | `/labs` → run history → Operations when admission/recovery needs attention | Lab catalog, run lifecycle, replay/disposition, audit packet, and queue APIs | Busy, running, interrupted, failed, and completed attempts have distinct explanations and safe next actions. |
| Close the feedback loop | AgentOS completed run → `/agents` submit to Atlas → `/atlas` curator review → follow-up or publication flow | Signed proposal submission, tenant-scoped feedback queue, append-only independent review, candidate, local KPI, outcome, and publication APIs | The user sees the immutable proposal ID and digest, reviews the pinned evidence in Atlas, and records an independent accept/revise/reject decision. Accept means research follow-up only; claims and Atlas promotion stay disabled. |

## Interaction and design acceptance

- **Auth is a real browser-to-API path.** The token entered in the shell is the bearer credential used by workspace requests. Page queries refetch when the reviewer session changes. Atlas proposal submission and curator review use distinct signed identities with their own scopes; those credentials are used only for their respective actions and stay in memory. Workspace sign-out clears the workspace token.
- **Permissions are explained at the point of action.** The UI separates read, author, review, publish, run, cancel, and operations capabilities. A 401 asks the user to connect again; a 403 preserves the backend reason and directs the user to check required scope and reviewer independence. Neither appears as an unexplained raw server response.
- **Every request has a designed state.** Each data-backed view has loading, empty, retryable error, and populated states; loading must not appear as a premature empty result, and async status/error changes are announced. Mutations have pending, success, and recoverable failure states, with duplicate submissions prevented.
- **Workflow transitions are linked.** The overview keeps the four-stage research-to-action path clear and exposes hardware evidence intake and lab recovery as focused workflows. IDs, evidence digests, review decisions, candidate status, CI delivery, run history, replays, and outcomes link to their exact next screen. Deep links preserve the selected record after reload.
- **The evidence boundary stays visible.** Simulation is not measurement; integrity verification is not scientific validation; an observation is not canonical status; a proposal is not a merge; and an approval gate is not execution authority.
- **Screens work at desktop and mobile widths.** Navigation, dense evidence, review forms, tables, plots, dialogs, and sticky controls reflow without horizontal page overflow at 360, 768, and 1440 CSS pixels.
- **Keyboard and assistive technology paths work.** Focus is visible, controls have accessible names, status changes are announced, semantic headings are ordered, and interactive charts have textual summaries or data alternatives. Each screen names its current workspace in the browser title. The browser route sweep checks every visible link, button, and form control for a usable accessible name at desktop width, verifies route-specific titles, and checks keyboard focus moves from the skip link into the first journey action with a visible indicator.
- **A coherent system spans every route.** Shared type, spacing, color, status, field, alert, table, and button patterns are used across `/`, `/overview`, `/atlas`, `/evidence`, `/blind`, `/fabric`, `/agents`, `/labs`, and `/operations`.
- **Journeys are verified end to end.** Playwright covers the critical browser-to-backend transitions, real reviewer token switching, 401 recovery, 403 scope denial, and evidence/review gates with no uncaught page or console errors. Focused component behavior and the production build run in CI.

## Delivery order

1. Stabilize reviewer-session refresh and verify UI credentials against protected backend routes.
2. Group navigation around user tasks and make the cross-product journey discoverable from the landing surface.
3. Establish shared interaction and visual primitives, then apply them to one representative screen from each workspace before migrating the remaining routes.
4. Close and test the full Atlas → Fabric → AgentOS → outcome/publication journey, including hardware intake and lab recovery.
5. Run desktop/mobile/keyboard accessibility checks, full browser-to-backend tests, and a clean production build; resolve every observed blocker before release.

## Current journey coverage

The browser suite covers the AgentOS-to-Atlas handoff with a valid, completed run: the workspace reviewer loads the run, a signed proposer submits its verified contracts, a separate curator records a hash-bound decision, and the suite verifies that the workspace identity and no-promotion boundary remain intact. It also forces evidence bundle, decision outcome history, overview, Operations summary, AgentOS blueprint, Atlas theme list, Labs catalog, Fabric roofline, and saved Blind Review session restoration requests to fail once, then recovers through each screen's retry action. Switching tenants clears the Decision Desk's prior comparison and outcome details, then restores the selected tenant's data after reconnection. The Blind Review recovery preserves the same tenant-scoped session and masked item after a temporary outage. AgentOS cancellation is verified through its terminal `aborted` event, and both its stream and detail polling stop when the run settles. The suite exercises all nine routes at 360, 768, and 1440 CSS pixels. Operations exposes individual recovery actions for local KPI records and verified audit packets; evidence intake has independent retry actions for retained bundles and Watchlist signals. AgentOS supports retrying its Atlas theme and source-pinned evidence requests; Atlas supports retrying list, detail, and delivery history reads; Labs supports retrying its phase sweep, catalog, and run history; Fabric exposes separate recovery controls for each simulation and serving plan. It does not replace a production identity provider, browser-based SSO, or deployment acceptance testing.

This is an incremental completion contract. A single screen, feature, or successful build does not complete the persistent frontend goal.
