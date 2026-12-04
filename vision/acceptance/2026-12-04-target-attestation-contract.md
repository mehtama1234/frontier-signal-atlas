# Target runtime attestation contract — design gate — 2026-12-04

**Status: v1 and v2 protocol verification exercised against a synthetic target; not evidence of real model or hardware identity.** Both repositories carry identical JSON Schemas and shared valid/invalid claims fixtures for each version. The paired journey checks byte-for-byte parity and exercises v2. V1 verifies challenge-bound endpoint key possession. V2 additionally verifies that the same key signed a model/runtime manifest digest tuple present in its operator-managed allowlist. This is not proof of active device weights and is not a supported deployment adapter. Keep target/model/hardware identity unverified, task quality `operator_supplied`, claims disabled, and the decision receipt on hold until a named runtime and remaining acceptance gates are independently verified.

## Separate identity claims

The platform must not collapse these statements into one `verified` flag:

| Claim | What can support it | What it does not prove |
|---|---|---|
| RooflineOS report origin | RooflineOS service signature over the report digest and mission/run bindings | Which evaluator binary ran or what target answered |
| Evaluator service identity | Separate workload identity or measured deployment evidence bound to an evaluator build digest | A natural-person operator or the model/hardware at the target |
| Target endpoint identity | A fresh challenge response signed by a key mapped in trusted operator configuration to a named endpoint | Which model weights or accelerator hardware served the request |
| Model manifest identity | A trusted launcher/runtime statement binding the active model digest and runtime image to the endpoint key | Physical hardware identity or task quality by itself |
| Hardware identity | A supported, independently verifiable hardware attestation source bound to the running process | Task quality or production SLOs without workload-matched measurement |
| Human identity and approval | An independently verified user identity and role with an audited approval event | Runtime, model, or hardware identity |

The existing RooflineOS RS256 signature remains the **report-origin** claim only. Target keys and evaluator keys must use separate trust configuration and key IDs.

## Proposed target exchange

1. The evaluator creates a cryptographically random, per-run challenge before sending any workload request. It records the challenge digest, immutable run ID, mission/plan IDs, candidate ID, declared target ID, and exact allowlisted origin.
2. For each case, the evaluator sends the challenge, immutable RooflineOS ExperimentRun ID, case ID, and a hash of the canonical request payload to the selected target adapter. The adapter does not send bearer credentials across service boundaries.
3. A supported target runtime returns its response and a signed attestation over the challenge, run ID, case ID, request hash, completion hash, target ID, canonical target origin, model ID, and issue time. The signed claims include `attestation_type=signal-desk.target-response`, `attestation_version=1`, an explicit issuer and audience, and a JWT `kid`. The v1 schema is `contracts/target-response-attestation/v1/schema.json` in both repositories.
4. RooflineOS stores the challenge-bound attestations and response hashes in the immutable task report. Its report signature binds the complete report digest as it does today; it does not replace target signature verification.
5. AgentOS independently verifies the RooflineOS report signature and each target attestation. The operator-managed `ATLAS_TARGET_ATTESTATION_TRUST_JSON` map ties each `kid` to a public key, expected target ID, allowed Atlas tenant IDs, origins, and model labels; request data cannot add or change that trust map. Atlas selects the tenant from the authenticated DepartmentRun owner, not from the RooflineOS report.
6. AgentOS records separate results: `report_origin_verified`, `target_endpoint_attested`, `model_manifest_verified`, and `hardware_attested`. Each stays false or unavailable unless its own evidence and verifier pass. Endpoint attestation alone does not promote task quality to independently measured or authorize execution.

The evaluator creates a fresh challenge for each run; target signatures bind to the immutable RooflineOS ExperimentRun ID so the signature cannot be replayed into another run. Unknown keys, stale challenges, duplicate case attestations, unsupported algorithms, run/origin/target/model mismatch, malformed hashes, signature failure, and response-hash mismatch halt the integrity gate. Missing attestation is compatible with the existing operator-supplied path and keeps the receipt on hold. No raw prompt or completion text is retained by this contract; any future retention requires the separate artifact access, tenant, audit, and deletion gates.

## Acceptance before a target claim is enabled

Completed against the synthetic target:

- RooflineOS carries fresh per-run challenges, immutable run IDs, case IDs, request hashes, completion hashes, and signed target tokens.
- AgentOS independently verifies RS256 target signatures using a trust map separate from RooflineOS report-signing keys. The map binds key IDs to target ID, exact origins, and allowed model labels.
- Atlas trust-map entries require bounded Unix-second `not_before` and `not_after` values, with a maximum one-year interval. The verifier requires the signed `iat` through `exp` interval to fit inside the key window. Multiple trusted `kid`s may overlap during operator-managed rotation; removing a `kid` is the immediate revocation path.
- Both repositories validate the shared v1 schema and valid/unsupported-version fixture; the paired journey fails if the schema, README, or either fixture differs between checkouts.
- Unknown `kid`, mismatched challenge or run ID, and mismatched completion hashes fail closed. Missing attestations stay unverified.
- The integration failure matrix also covers tampered request/completion hashes, wrong signed target/origin/model, wrong report target/origin/model policy, expired tokens, malformed JWTs and keys, signature corruption, unsupported algorithms, duplicate case IDs, unsupported protocol version, invalid target-key windows, replayed challenges/runs, and the no-attestation unverified path.
- A fresh paired checkout reached `target_endpoint_attested=true` while retaining `target_identity_verified=false`, task quality `operator_supplied`, `claims_allowed=false`, `execution_authorized=false`, and `DecisionReceipt=hold`.

Remaining before enabling target-backed claims:

- Automate trusted-key distribution and scheduled rotation, and publish named supported runtime adapters. Current target-key overlap and emergency revocation are operator-managed.
- Exercise a named supported runtime and independently inspect its signed bytes. Synthetic protocol integration is not real model or hardware measurement.
- Keep `claims_allowed=false` and `execution_authorized=false`. Preserve `DecisionReceipt=hold` until a separately named deployment lane produces workload-matched quality and operational SLO evidence on an identified supported target.

## Current boundary

Atlas AgentOS verifies an optional RooflineOS report-origin attestation and, when present, per-case target signatures against an operator-managed trust map and the versioned v1/v2 claim contracts. V2 requires an exact manifest tuple in the signing key's configured allowlist. The paired synthetic journey exercises v2, but does not verify evaluator build identity, active model weights, physical hardware, or task-quality evidence. A mismatched tuple halts the workflow. See [target endpoint attestation acceptance](2026-12-04-target-endpoint-attestation.md), [task-report origin acceptance](2026-12-04-task-report-origin.md), and [target identity self-assertion acceptance](2026-12-04-target-identity-self-assertion.md).

## V2 paired fresh-checkout evidence

- RooflineOS: `ccc5784163b7e02b7962bbde954a13ec05758eb4`.
- Frontier Signal Atlas: `09ae69032f26384d3e5260c72f0ae54bd712b9e5`.
- Detached-checkout Atlas AgentOS verifier and contract tests: 59 passed. `REPOS_ROOT=/workspace/fresh-checkouts` was supplied so fixture seeding used the two paired worktrees.
- RooflineOS task-evaluator tests: 3 passed; RooflineOS site verification passed.
- The paired journey passed with five simulated plan candidates, ten synthetic target cases, seven AgentOS verifiers, replay, allowlisted v2 manifest signature verification, task quality `operator_supplied`, `DecisionReceipt=hold`, `claims_allowed=false`, and `execution_authorized=false`.
- This verifies the protocol and configured allowlist behavior against a synthetic test double. It does not prove active weights, hardware, evaluator identity, real task performance, or production readiness.
