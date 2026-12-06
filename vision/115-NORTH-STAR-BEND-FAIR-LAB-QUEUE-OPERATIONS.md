# Bend 115 — Fair lab dispatch and tenant queue visibility

## North-star connection

Durable bounded work needs a predictable turn-taking policy and an operator view of waiting time. This bend makes tenant scheduling fair in the local queue and gives each operator visibility into their own backlog.

## Delivered

- Added a nullable tenant cursor to durable singleton queue state through migration `0040_fair_lab_queue_dispatch`.
- Claims rotate to the next lexically ordered eligible tenant after the last-served tenant, wrapping to the first tenant when needed. Within the chosen tenant, the oldest eligible job is claimed first. Expired-lease recovery uses the same scheduler.
- Operations derives queued/running counts from durable job rows and reports each tenant's oldest queued lab/attempt, queue age, retry delay, and dispatch policy.
- Corrected worker capacity text to distinguish the isolated worker's process limit from the durable backend queue.

## Validation evidence

- Focused lifecycle/Operations tests cover deterministic tenant turn rotation, FIFO within each tenant, queue-age projection, dispatch policy, and cross-tenant identifier redaction.
- PostgreSQL integration coverage verifies the same persisted scheduling order against the row-locked singleton queue state.
- Frontend production build and seven-surface E2E pass.
- Migration `0040` applies from a fresh checkout.

## Limits and next gate

The cursor currently chooses tenants by lexical tenant ID in cyclic order; it prevents a continuously eligible tenant from taking consecutive turns while other eligible tenants wait, but it does not provide weighted service or a production latency SLO. The singleton active lease still limits the queue to one execution at a time. Next, add bounded multi-slot leases with heartbeat/recovery fencing, then validate throughput and isolation with competing PostgreSQL worker processes before raising worker count.
