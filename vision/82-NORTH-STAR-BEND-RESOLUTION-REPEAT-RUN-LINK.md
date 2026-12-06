# Bend 82 — Link resolutions to repeat-measurement runs

## North-star connection

Operations showed the reviewed resolution, pinned repeat measurement, benchmark, and Fabric plan reference. Operators still had to search separately for the AgentOS work that produced the repeat measurement. A reviewed closure should connect directly back to the run and its verified execution history.

## Shipped locally

- For each verified KPI resolution, the Operations API resolves the exact repeat-measurement contract and checks for its AgentOS run under the authenticated tenant.
- The run’s append-only event ledger is re-verified before projecting its mapped creator, status, event count, and latest event type, sequence, and digest.
- The resolution details now include a direct AgentOS run link. This supports both AgentOS follow-up measurements and Fabric replan measurements whose measurement contract is attached to the reviewed follow-up run.
- Synthetic references without a tenant-owned AgentOS run remain unlinked.
- Backend and browser regressions assert the repeat-measurement run link.

## Validation and limits

The focused local KPI outcome test passes, the production frontend build passes, and `make e2e` passes all six surfaces with zero console, page, or HTTP errors. Hosted validation is pending. The linked run proves local workflow lineage and ledger integrity; it does not attest external identity, physical hardware, or target-model performance.

## Next acceptance

Continue connecting reviewed outcomes, reopening, Fabric replans, and resolution into one inspectable tenant-safe chain. Preserve independent review gates and label synthetic or local evidence accurately.
