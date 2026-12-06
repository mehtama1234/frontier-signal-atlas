# Bend 120 — Compare lab replay outcomes and record a disposition

## Outcome

The Labs history presents each operator replay as a child of its uncertain source execution. Operators can navigate between both attempts, inspect terminal statuses and recorded result evidence, compare metrics and takeaways, and record one final disposition for the pair.

## Contract

- Run history exposes only the authenticated tenant's jobs, event history, results, replay links, and dispositions.
- A final disposition requires `operations.manage` and `api.mutate`, an unknown-outcome source, and a terminal linked replay.
- The operator records one of: accept the replay result, reject the replay result, or leave the prior outcome unresolved. Accepting requires a persisted replay result.
- The receipt stores the mapped operator, rationale, source/replay metric digests when available, and creation time. It is append-only in the ORM and enforced with SQLite/PostgreSQL triggers. A unique source key prevents a second final disposition.
- Lab metrics are labeled deterministic local simulation evidence. They are not measurements or proof of external execution effects.

## Validation

Focused SQLite tests cover lineage, evidence projection, authorization, tenant privacy, one final receipt, digest persistence, and append-only rejection. PostgreSQL integration applies migration `0044_lab_replay_disposition` and validates replay lineage across independent sessions. Frontend production build and the full seven-surface E2E pass; the browser uses a synthetic replay pair and does not claim sandbox execution evidence.

## Next step

Add tenant-scoped Operations visibility for disposition status and an audit-friendly review view that links each decision back to its replay pair.
