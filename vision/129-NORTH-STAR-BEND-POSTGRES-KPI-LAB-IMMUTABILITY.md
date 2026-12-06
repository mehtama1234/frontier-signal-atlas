# North Star Bend 129: Prove KPI/lab provenance immutability on PostgreSQL

Bend 128 completed the local browser flow for KPI-to-lab provenance, but the link's database trigger had only been exercised on SQLite. The optional PostgreSQL regression was also not included in the hosted PostgreSQL job.

This bend adds the regression to the existing PostgreSQL recovery job. It creates a complete temporary tenant-owned provenance chain and issues direct SQL `UPDATE` and `DELETE` statements against the link table, requiring both to fail with the migration's append-only trigger. Parent rows are inserted in explicit FK order so the same fixture is deterministic on PostgreSQL.

## Validation and limits

The regression passed against a disposable local PostgreSQL 16 container (1 passed). The combined focused migration suite passed locally (21 passed, 1 PostgreSQL-only test skipped when no server URL was configured). `make validate`, compilation, and `git diff --check` passed. The hosted CI workflow will now invoke the PostgreSQL regression with its configured PostgreSQL service; the hosted run has not yet been observed.

This confirms database-level append-only enforcement in PostgreSQL. It does not establish production service availability, operator identity, external evidence truth, or production deployment.
