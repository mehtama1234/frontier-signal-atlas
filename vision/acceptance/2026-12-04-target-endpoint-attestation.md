# Target endpoint attestation — paired acceptance — 2026-12-04

## Result

The paired implementation demonstrates challenge-bound possession of a configured synthetic target endpoint key, verified independently by Atlas AgentOS. This is a narrow provenance improvement in the flagship mission loop. It does not demonstrate model-weight identity, hardware identity, evaluator build identity, human identity, or measured task quality. Keep `target_identity_verified=false`, task quality `operator_supplied`, `claims_allowed=false`, `execution_authorized=false`, and `DecisionReceipt=hold`.

## Exact implementation revisions

| Repository | Revision | Role |
|---|---|---|
| RooflineOS / MIT 6.5940 | `88cad739543bdd5e741a983364293be34a8a1738` | Creates a fresh challenge, binds signed per-case response hashes to the immutable ExperimentRun, and stores attestations in the signed task report. |
| Frontier Signal Atlas / AtlasOS + AgentOS | `db67f2e2db991c3b92b1c962cee01e18c055e7ff` | Independently validates RS256 signatures and trust-map constraints; keeps endpoint attestation distinct from model/hardware verification. |
| Atlas target-response v1 contract and key validity policy | `799af94cd0730a31a4a6016e1deb768ca865cc73` | Defines shared v1 claims schema; requires per-key time windows, bounded to one year, supports overlap, and rejects out-of-window signatures. |
| Atlas target-attestation failure matrix | `e582f81efdbba3d14e204af62c420595c8eee5a9` | Adds regression cases for malformed, mismatched, expired, replayed, unsupported, and unsigned target evidence. |
| RooflineOS CI pin update | `0fdc4780a6e330eb9f635e6287adf1f97177d226` | Pins the paired CI verifier to the exact Atlas implementation above. |

## Checks and journey

- RooflineOS backend suite: 72 passed from a detached checkout with `REPOS_ROOT=/workspace` and `FRONTIER_SIGNAL_ATLAS_ROOT=/workspace/scratch/atlas-target-attestation-db67f2e`.
- Atlas AgentOS suite: 127 passed from a detached checkout with `REPOS_ROOT=/workspace`.
- Cross-repo verifier: 10 synthetic cases scored 0.9; report origin verified; target endpoint attested; model/hardware identity false; seven AgentOS verifiers passed and replay succeeded; final receipt held with claims and execution unauthorized.
- RooflineOS site validation passed (8 files; no broken links, CDN leaks, or flagged clichés). Atlas validation passed (90/90 trends, 111 signals, 23/23 bet memos, 103 HTML pages).
- Hosted checks for `0fdc4780a6e330eb9f635e6287adf1f97177d226` all passed: Research & Signal Desk CI run `47301148619`, RooflineOS & Signal-Desk CI run `47301148641`, and RooflineOS Platform CI run `47301148617`.

The paired smoke used fresh detached worktrees at both implementation revisions. The exact source-pinned Atlas evidence file had SHA-256 `49a7113dabd49d93838607e5b0325383707d058c2a973cc616b39091c0e3d05b`.

## Boundary and next gates

The target trust map is operator-provisioned and separate from RooflineOS report-signing keys. The endpoint signs a per-run challenge, ExperimentRun ID, case ID, canonical request hash, completion hash, target/model labels, origin, and timestamps. This proves possession of the configured endpoint key for the test response. It does not bind actual active weights or accelerator hardware. Shared v1 schema/fixtures, manually managed overlapping key validity windows, and the target-attestation negative/failure matrix are implemented. Automated key distribution/rotation, a named supported runtime adapter, and independently measured workload quality/SLOs remain open. No production writes were enabled.

## Versioned contract follow-up

The target response is explicitly `attestation_type=signal-desk.target-response`, `attestation_version=1`. Both repositories carry byte-identical schema and valid/invalid fixtures under `contracts/target-response-attestation/v1/`; the paired verifier rejects missing or differing copies. The verifier rejects unsupported versions and unexpected JWT claims. This versions the synthetic endpoint protocol; it does not authenticate model weights or hardware.

- Atlas contract and verifier: `241a15bd1b16147b49b83a7bd846cc3ab17027e2`.
- Shared schema SHA-256: `a0e371efa97d95b355f68e1c1f12caf9fc23d6730d892a0840865ba763d8c8af`.
- Valid-claims fixture SHA-256: `bf8a05a4337d038633362f48f8b1f4fafe604365ee105536e194e31ebebf22d0`.
- Unsupported-version fixture SHA-256: `fbcceaad53f560fffb861c5c94732fb5022a8c0bd9afa23ead81bdc7189d14e4`.
- Fresh local checkouts: RooflineOS 73 backend tests passed; Atlas AgentOS 129 backend tests passed; focused paired journey passed (10 synthetic cases, 7 verifiers, replay, hold receipt); site and Atlas corpus/site validators passed.
- RooflineOS CI pins Atlas contract revision `241a15bd1b16147b49b83a7bd846cc3ab17027e2`. Hosted Root checks on `66bc4f6adf141b1e2f3a208868aaed3f564285bc` all passed: Research & Signal Desk [47303104760](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47303104760), RooflineOS & Signal-Desk [47303104935](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47303104935), and RooflineOS Platform [47303104941](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47303104941). The platform job passed backend tests, the paired Atlas → RooflineOS → AgentOS contract journey, frontend build, and seven-workspace Playwright.
- Atlas hosted checks on contract implementation `241a15bd1b16147b49b83a7bd846cc3ab17027e2` all passed: Atlas CI & GitHub Pages [47302904410](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47302904410), validation [47302904486](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47302904486), and Signal-Desk Studio with Playwright [47302904435](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47302904435).

## Target-key validity windows and overlap

Atlas target trust configuration requires per-`kid` Unix-second `not_before` / `not_after` bounds, capped at 365 days. A signed token's entire `iat`-to-`exp` interval must fit within its selected key's window. The trust map may contain old and new key IDs at once; tests sign different cases with both keys. Removing a compromised key ID immediately rejects it. Distribution, scheduled rotation, and revocation workflow remain operator-managed.

- Atlas verifier revision: `799af94cd0730a31a4a6016e1deb768ca865cc73`.
- Full Atlas backend suite: 133 passed; paired RooflineOS → Atlas journey passed with seven verifiers and a hold receipt.
- Root CI now pins Atlas `799af94cd0730a31a4a6016e1deb768ca865cc73`. Hosted Root checks on `a35cc3ea8f319b682c2e059407c6a32f49655319` all passed: Research & Signal Desk [47304251539](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47304251539), RooflineOS & Signal-Desk [47304251460](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47304251460), and RooflineOS Platform [47304251562](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47304251562). The platform run passed backend pytest, the paired contract journey, frontend build, and all seven workspaces in Playwright.
- Atlas hosted checks on the key-window implementation revision `799af94cd0730a31a4a6016e1deb768ca865cc73` all passed: validation [47304023842](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47304023842), Atlas CI & GitHub Pages [47304023843](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47304023843), and Studio/Playwright [47304024080](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47304024080).

## Target-attestation failure matrix

Atlas AgentOS tests fail closed for a bad request/completion digest, signed target/origin/model mismatch, report target/origin/model outside trust policy, invalid time window, malformed token or public key, modified signature, unsupported algorithm/version, unknown key ID, replayed challenge/run, and duplicate result case. A missing target signature remains an explicit unverified result and does not upgrade task quality.

- Atlas test/documentation revision: `e582f81efdbba3d14e204af62c420595c8eee5a9`.
- Focused verifier-gate suite: 55 passed; full Atlas backend suite: 147 passed.
- Atlas validation [47305673317](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47305673317) and CI & Pages [47305673336](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47305673336) passed on failure-matrix revision `e582f81efdbba3d14e204af62c420595c8eee5a9`. Studio/Playwright [47305673310](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47305673310) had an initial AgentOS approval-button timeout; retry attempt 2 passed the full five-surface suite on the same SHA. The paired Root CI pin remains `799af94`, the exact Atlas runtime implementation; this follow-up adds tests and acceptance documentation only.
- Root checks on acceptance head `d8a3abd88630a684b4ce26fcd9f47a4d629eebf4` passed: Research [47305885975](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47305885975), Platform [47305886011](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47305886011), and RooflineOS/Signal-Desk [47305886130](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47305886130).

## Adaptive routing attestation v3

V3 signs each challenge-bound response with the router ID, selected candidate ID, route-plan SHA-256, and that candidate's model/runtime manifest. Atlas requires an exact per-key candidate/route-plan allowlist entry for every response, one route-plan hash for the run, and a stable manifest for each candidate. It does not prove that the route policy executed or that active weights match a digest.

- Atlas implementation: `20c5e89411fa9f388727027c8412a5cf58d8fe74`.
- RooflineOS paired implementation and CI pin: `0594206f06c866cfc9e59f41177e6f4a3f2fa154`.
- Both checked out fresh at `/workspace/fresh-pair-v3-final`; paired workflow verified byte-identical v1/v2/v3 contract files.
- Atlas schema and AgentOS verifier suites: 65 passed, including mixed-candidate acceptance, route-plan drift rejection, and the existing v1/v2 regression cases.
- RooflineOS task-evaluator suite: 3 passed.
- Fresh paired HTTP journey: five simulated plans, ten synthetic cases, two allowlisted candidates under one route-plan hash, seven AgentOS verifiers, deterministic replay, and a held DecisionReceipt. `claims_allowed=false` and `execution_authorized=false` remained intact.
- Synthetic quality stayed `operator_supplied`; model identity and hardware attestation stayed false. Hosted checks passed, while measured workload acceptance remains open.
- Hosted Atlas checks on acceptance head `a9fa728cf62b97ad20e7d14a443ccc39efd98db5` passed: validation [47331885662](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47331885662), CI & GitHub Pages [47331885572](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47331885572), and Studio/Playwright [47331885554](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47331885554).
- Hosted RooflineOS checks on `118f312e2ba1d37cbbf19bd8b10a134b33d01815` passed: paired integration, platform suite, and browser suite; the paired CI workflow pinned Atlas implementation `20c5e89411fa9f388727027c8412a5cf58d8fe74`.
- Measured workload quality/SLOs, active model-weight identity, hardware attestation, and production acceptance remain open.

## Tenant-scoped target-key authorization

Target-response trust entries now require an explicit `allowed_tenant_ids` list. The verifier gets the tenant from the authenticated Atlas `DepartmentRun` owner and includes that tenant and trust basis in the result. It does not accept tenant scope from the imported experiment report. Tests show that the same valid target-key signature accepted for the configured tenant is rejected for a different tenant; the cross-tenant run stays held with claims disabled.

Fresh paired-checkout evidence:

- Atlas revision: `dea02bccf14d9519c7683a76fa7612eac54f820c`.
- RooflineOS revision: `500452d40cbdaa85ee21910551c4a876319bf4ff`.
- These revisions were checked from detached fresh worktrees in `/workspace/fresh-pair-tenant-500452d`.
- Atlas full backend suite: 158 passed; RooflineOS task-evaluator suite: 3 passed.
- Paired journey passed with an explicitly tenant-allowlisted synthetic target, ten responses, two candidates, seven verifiers, replay, and a held receipt. The test suite separately denied cross-tenant reuse.
- This does not verify external target enrollment, tenant allow-list provisioning, measured quality, hardware, or active model weights.
- RooflineOS's CI checkout pin was advanced in `baddf05` to this tenant-scoped Atlas verifier; the paired journey passed again from `/workspace/fresh-pair-tenant-final` at Root `baddf05` + Atlas `dea02bc`.
- Atlas checks passed on acceptance head `779594891bc1d8f6f0702ffc0a3c6d66bc5c7ef4`: validation [47334151133](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47334151133), Atlas CI & Pages [47334151109](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47334151109), and Signal-Desk Studio/Playwright [47334151123](https://github.com/mehtama1234/frontier-signal-atlas/actions/runs/47334151123). RooflineOS checks passed on `baddf050dc473546d695507071ffa5be92ad0250`: Research & Signal Desk [47334326801](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47334326801), RooflineOS & Signal-Desk [47334326612](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47334326612), and RooflineOS Platform [47334326786](https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research/actions/runs/47334326786). The Root workflow pins Atlas runtime `dea02bccf14d9519c7683a76fa7612eac54f820c`; measured workload acceptance, active-weight/hardware identity, and production acceptance remain open.
