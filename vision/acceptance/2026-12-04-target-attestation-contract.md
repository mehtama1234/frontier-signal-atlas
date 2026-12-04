# Target runtime attestation contract — design gate — 2026-12-04

**Status: proposed contract; not implemented and not evidence of target identity.** This document defines the next identity boundary for the serving mission. Until its acceptance tests pass against a supported runtime, the platform must keep `target_identity_verified=false`, task quality `operator_supplied`, and the decision receipt on hold.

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

1. The evaluator creates a cryptographically random, single-run challenge before sending any workload request. It records the challenge digest, run ID, mission/plan IDs, candidate ID, declared target ID, and exact allowlisted origin.
2. For each case, the evaluator sends the challenge, case ID, and a hash of the exact serialized request to the selected target adapter. The adapter does not send bearer credentials across service boundaries.
3. A supported target runtime returns its response and a signed attestation over the challenge, case ID, request hash, completion hash, target ID, canonical target origin, model ID, and issue time. The signed claims include an explicit schema version, issuer, audience, and `kid`.
4. RooflineOS stores the challenge-bound attestations and response hashes in the immutable task report. Its report signature binds the complete report digest as it does today; it does not replace target signature verification.
5. AgentOS independently verifies the RooflineOS report signature and each target attestation. Trusted-key policy maps each `kid` to the expected target ID and allowed origin; request data cannot add or change that trust map.
6. AgentOS records separate results: `report_origin_verified`, `target_endpoint_attested`, `model_manifest_verified`, and `hardware_attested`. Each stays false or unavailable unless its own evidence and verifier pass. Endpoint attestation alone does not promote task quality to independently measured or authorize execution.

The evaluator challenge is one-use for a run and expires. Unknown keys, stale or reused challenges, duplicate case attestations, unsupported algorithms, origin/target/model mismatch, malformed hashes, signature failure, and response-hash mismatch halt the integrity gate. Missing attestation is compatible with the existing operator-supplied path and keeps the receipt on hold. No raw prompt or completion text is retained by this contract; any future retention requires the separate artifact access, tenant, audit, and deletion gates.

## Acceptance before a target claim is enabled

- Version the wire contract and validate it in both repositories against shared fixtures.
- Use independent RooflineOS, evaluator, and target trust keys, with issuer, audience, algorithm, `kid`, rotation overlap, and fail-closed unknown-key behavior tested.
- Generate a fresh challenge for every run; prove that replaying a prior target signature in another run fails.
- Verify every per-case signature binds the exact request and completion hashes and agrees with the parent report and ExperimentRun target label.
- Test tampered request/response hashes, wrong origin/model/target, wrong run bindings, unknown `kid`, expiry, duplicate cases, absent signatures, and malformed keys. Every invalid present signature must halt; absent signatures must stay unverified.
- Exercise a fresh paired checkout with an isolated synthetic signing target and inspect the signed bytes and final evidence labels. Clearly mark this as protocol integration evidence; it is not a real model or hardware measurement.
- Keep `claims_allowed=false` and `execution_authorized=false`. Preserve `DecisionReceipt=hold` until a separately named deployment lane produces workload-matched quality and operational SLO evidence on an identified supported target.

## Current boundary

Atlas AgentOS currently verifies an optional RooflineOS report-origin attestation and checks that nested target claims cannot self-assert verification or contradict the parent target label. It does not verify a target signature, evaluator build identity, model digest, or hardware attestation. See [task-report origin acceptance](2026-12-04-task-report-origin.md) and [target identity self-assertion acceptance](2026-12-04-target-identity-self-assertion.md).
