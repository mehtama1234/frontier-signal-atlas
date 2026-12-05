# North Star Bend 22 — Measure local Fabric planning latency

## Why this bend

Bend 21 authorized a second reviewer to select one candidate and run deterministic simulation. This bend adds a separately labeled measurement of the actual local computation used to enumerate Fabric candidate scenarios. It creates a measured operational signal without representing it as target-model or hardware evidence.

## Shipped slice

- Acceptance of a plan decision performs one warmup and exactly five measured calls for the selected candidate's Fabric plan enumeration.
- A fixed two-second wall-time cap bounds the benchmark. Every measured call must return the same selected scenario as the verified snapshot.
- `LocalBenchmarkRun` v1.6.0 stores the raw samples, minimum/median/maximum, runtime metadata, selected candidate, verified PlanBundle digest, independent decision reference, and a digest of the measurement payload.
- Platform-contract records are tenant-scoped and append-only. AgentOS displays the measured local runtime and its measurement limits.
- The contract keeps provider calls and external writes at zero; it disables execution, deployment, and claims, and marks hardware/model KPI evidence unknown.

## Acceptance map

| Check | Expected result |
|---|---|
| Plan decision is rejected by its initiator | Rejected before simulation or measurement |
| Accepted candidate changes during timing | Benchmark fails closed rather than recording samples for a drifted result |
| Benchmark bounds | Exactly one warmup, five samples, and no more than two seconds wall time |
| Provenance | Result pins tenant, selected candidate, verified plan digest, decision, runtime, and sample payload digest |
| Result class | `local_measured_unattested`; the measurement describes plan calculation only |
| Evidence boundary | Hardware and model KPI remain unknown; claims, deployment, and execution remain disabled |
| Retry | Identical approval returns the persisted decision, simulation, and benchmark |

## Evidence limits

These measurements time the deterministic Fabric candidate enumerator inside the current process. They are useful for diagnosing local planning latency and variance. They do not time model inference or an external provider, do not attest the runtime host or hardware, and cannot be used as a public watchlist KPI without a separate reviewed metric mapping.

## Next bend

Define a tenant-scoped, independently reviewed mapping from an eligible measured result to a watchlist KPI and its threshold rule. The mapping must reject unrelated metrics and preserve the existing append-only outcome/reopening path; the local planner timing in this bend is not an Atlas research KPI.
