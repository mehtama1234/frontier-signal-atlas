# Bend 119 — Operator approved replay for uncertain lab results

## Outcome

An operator can queue one deliberate replay after the durable lab queue has stopped automatic retries because the sandbox outcome remains unknown. The replay does not overwrite the original job or its attempt history.

## Contract

- The action is tenant scoped and requires both `operations.manage` and `api.mutate`.
- The caller must send `acknowledge_possible_duplicate: true`; the Operations UI presents the warning before sending that acknowledgement.
- Only a failed or timed-out job in `terminal_outcome_unknown` state is eligible.
- A source execution can have only one operator replay. The new queue job stores `replay_of_execution_id`, the mapped operator, and a queued lifecycle event describing the possible duplicate.
- The queue summary exposes replay lineage and whether replay remains available only to the authenticated tenant.

## Evidence and limits

SQLite API coverage checks explicit acknowledgement, hidden cross-tenant sources, duplicate replay rejection, actor attribution, and persisted parent linkage. Browser coverage checks the duplicate-risk confirmation and acknowledged request. PostgreSQL coverage confirms the source link and immutable event survive independent sessions and that duplicate and cross-tenant service calls fail closed. These controls provide an operator decision and audit trail; they cannot determine whether a lost-response sandbox already completed, and replay may therefore duplicate execution.

## Next step

Verify this flow on PostgreSQL, then make the replay parent and child attempt histories navigable together in Labs so operators can compare both outcomes and record a final disposition.
