# Bend 85 — Inspect pinned KPI benchmark evidence

## North-star connection

The Operations loop records digest-pinned local benchmarks that feed reviewed KPI outcomes and later resolution or reopening. Operators could see the benchmark identifier and digest in lineage, but could not navigate to a compact record view that showed the checked measurement context. The evidence-first loop needs a direct path from each decision back to the measured input it interpreted.

## Shipped locally

- Operations lists tenant-scoped benchmark contracts after the API has integrity-checked them, showing measurement class, median, plan, candidate, contract identifier, digest, and recorded time.
- Each benchmark card links to its AgentOS source run.
- KPI outcomes and repeat-measurement resolutions link to the exact benchmark card by contract ID.
- Browser coverage confirms a resolution’s benchmark link lands on exactly one displayed benchmark record and continues through the persisted reviewed replan lifecycle.

## Validation and limits

The frontend production build and `make e2e` pass; all six surfaces report zero console, page, or HTTP errors. The linked evidence is local measured planner timing (`local_measured_unattested`). The view does not turn local timing into hardware, model, or public performance evidence. Hosted validation is pending.

## Next acceptance

Extend the operator evidence chain from the benchmark and reviewed outcome to the exact source proposal and frozen Atlas or Fabric inputs. Keep every record tenant-scoped, digest-verified, and clear about the evidence class and reviewer authority. The persistent goal remains active.
