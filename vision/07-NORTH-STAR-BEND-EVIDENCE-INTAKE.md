# North Star Bend: From Runs to Reviewed Evidence

> **Purpose:** Define the next product step after the synthetic AtlasOS ↔ FabricOS ↔ AgentOS loop: turn an execution or measurement bundle into a portable, independently verifiable, human-reviewed Atlas decision. This is a build direction, not a claim that hardware results or authenticated human approvals exist today.

## The bend

The platform has demonstrated that it can link a source snapshot, a synthetic review, a Fabric plan, a bounded AgentOS plan-review run and replay, and a candidate publication artifact. The next step is to make that evidence loop useful when the run happens elsewhere: a physical accelerator host or an operator's controlled environment.

The product should accept a **measurement bundle** as an immutable evidence object, verify its internal links and hashes, classify its evidence without upgrading its trust level, and route it through independent review before Atlas changes any claim or candidate status. A green validator means “the bundle is structurally consistent with the bytes supplied”; it does not mean “the experiment is true,” “the host is physical,” or “the reviewer is independent.”

This shifts the next milestone from collecting more simulated signals to closing the accountability boundary between a run and a decision.

## North Star contract

Every accepted bundle preserves a traceable chain:

```text
source/workload snapshot
  → run manifest and environment
  → raw outputs and measurements
  → artifact index with content hashes
  → verification report
  → independent human review
  → Atlas candidate or claim decision
  → Git proposal with CI and review history
```

The chain is append-only. Re-running creates a new run; changing an artifact creates a new bundle. Reviewers can reject or annotate evidence without rewriting the underlying run.

### Trust levels stay separate

1. **Synthetic fixture** — deterministic input created for software validation. Never factual evidence.
2. **Simulation or replay** — derived from explicit models or recorded inputs. Useful for reasoning and regression; never hardware measurement.
3. **Operator-attested measurement** — a run reports physical host details and measurements. Host type and reviewer independence remain operator claims until corroborated.
4. **Independently reviewed measurement** — a named, authorized reviewer checks the pinned workload, protocol, raw artifacts, and scope. This is still a scoped measurement, not a universal claim.

The system must not infer one level from another. A repository hash, signature, HMAC, clean worktree, CI pass, or host label proves only the property that mechanism actually checks.

## Product slices

### Slice A — Portable bundle verification

- Add an offline verifier for the existing `signal-desk-hardware-run-v1` manifest, `measurements.json`, and `artifact-index-v1` package.
- Reject path traversal, missing files, extra or omitted indexed artifacts, size/hash mismatch, invalid JSON, mismatched run IDs, unknown schemas, and contradictory evidence labels.
- Confirm the manifest's script hash, source revision fields, model/workload references, measurement run IDs, and artifact hashes are internally consistent where the package provides the necessary bytes.
- Emit a machine-readable and human-readable verification report containing the bundle digest, verified paths, failures, warnings, and limitations. The report itself is not an attestation of physical hardware or truth.
- Keep the verifier read-only. It must never execute commands from a submitted bundle or modify the source artifacts.

### Slice B — Evidence intake and review

- Persist a verified bundle reference and its verification report as an Atlas evidence record, linked to the source/workload revision and any upstream AgentOS run or replay.
- Require an authenticated reviewer action for decisions that alter claim or candidate status. Keep the reviewer identity, decision, rationale, timestamp, and exact bundle/report digests in the append-only review record.
- Preserve human edits and rejection reasons. The reviewer decides whether evidence supports a claim; automated validation only reports package consistency and protocol checks.
- Keep credentials in a deployment identity provider or secret store, never inside a measurement bundle, PR, or public artifact.

### Slice C — Reproducible physical measurement

- Run the paired baseline/speculative protocol on an identified accelerator host with pinned model and workload inputs, repeated trials, raw logs, and telemetry limitations recorded.
- Independently review the selection protocol and source pins before making quality or unit-economics claims.
- Reproduce the verification report from a clean checkout and compare manifest, artifact, and report digests before attaching the bundle to a candidate.
- Publish only scoped findings through a draft Git proposal. Keep CI as validation and require a person to approve promotion and publication.

## Definition of done

The bend is complete when a fresh checkout can verify a fixture bundle and reject deliberate tampering; a physical run produces a separately labeled measurement bundle with full input and output hashes; an authenticated independent human review binds to that exact bundle and report; Atlas records the decision without changing source evidence; and a draft PR/site artifact links the candidate, review, run, hashes, CI result, and reviewer decision. Simulation and replay must remain separately labeled throughout.

## Current position and gates

The existing measurement harness already writes a run manifest, raw output, measurements, and an artifact index. Its `physical` host kind is explicitly an operator attestation, and a clean source revision is required before it labels a run `hardware_measurement`. The quality-corpus review fields are also attestations, not authenticated reviewer proof. This bend therefore starts by verifying package integrity; it does not treat validation as an identity or hardware attestation.

Current CI and synthetic rehearsal provide the software baseline. The workspace has no llama.cpp binaries, GGUF weights, accelerator device, reviewer credential, or configured runtime identity. Until those are provisioned, physical measurements and authenticated review remain `unknown`; the goal can advance on offline verification and intake code but cannot claim the complete evidence loop.

## First implementation increment

`platform/experiments/extraction-speculative-v4/verify_hardware_bundle.py` now provides a read-only verifier for the existing manifest, measurement, raw-log, and artifact-index package. It checks supported schemas, run ID agreement, safe paths, exact artifact coverage, sizes and hashes, per-run raw-log hashes, and required source/model hash fields. It rejects contradictory hardware labels and keeps `hardware_measurement` explicitly operator-claimed and subject to independent review. The report is deterministic for identical bundle bytes and contains a bundle digest; it does not modify or execute bundle contents.

`POST /api/v1/atlas/hardware-evidence` accepts bounded zip uploads from authenticated reviewer credentials, re-verifies each bundle server-side, and stores the original archive, verification report, and digests in append-only database records. `/api/v1/atlas/hardware-evidence/{id}/reviews` appends decisions against both exact digests and requires a reviewer credential distinct from the uploader. Read routes expose the retained bundle/report to authenticated reviewers. Accepting a measurement review does not promote claims or watchlist status.

An accepted review can now seed an unverified Watchlist candidate through `/api/v1/atlas/hardware-evidence/{id}/watchlist-candidates`. The route takes a metric selector, not a client-entered measurement value, and reads the number from the re-verified stored `measurements.json`. Candidate creation is idempotent and rejects conflicting reuses of a request key. A new candidate link table pins the selected accepted review and exact bundle/report digests. Version 1.2 candidate proposals carry that provenance through the draft publisher and static watchlist page without publishing raw evidence or changing canonical signal status.

Focused tests cover valid unknown-class and operator-claimed fixtures, tampered bytes, unsafe paths, contradictory evidence labels, bounded zip intake, persistent archive retrieval, idempotent upload, uploader/reviewer separation, digest-bound append-only review, stored-archive corruption detection, candidate linkage, publisher validation, and site rendering. At commit `6c6206ae9ad7541f663c0bd268207181b95727e9`, the full backend suite passed (129 passed, 4 skipped), `scripts/validate_all.py` passed, and all required PR #5 hosted checks passed: validation, Studio, PostgreSQL recovery, and Playwright. Pages deployment is skipped while the PR remains a draft. A candidate proposal now carries the selected accepted review, bundle and report hashes, evidence class, and host attestation through the draft publisher to the static watchlist page; it does not publish the raw bundle or promote canonical signal status.

The initial clean install exposed an upstream OpenTelemetry API signature change, so the backend currently constrains `opentelemetry-api` to the compatible `>=1.44,<1.46` range until FastAPI updates its telemetry call. These checks establish software behavior on fixtures and validate the integration path. They do not provide a physical measurement or prove a natural person's identity or reviewer independence. The remaining gates are a provisioned accelerator and pinned corpus/protocol, an independently authenticated reviewer identity, a real run and review bound to the resulting bundle/report digests, and a validated draft proposal carrying that evidence. Until those exist, the complete bend remains open.

## Non-goals

- Do not infer physical hardware from a CI runner or from `host_attestation` alone.
- Do not silently upgrade synthetic, simulated, replayed, or operator-attested material into reviewed facts.
- Do not let an agent approve its own claim, promote a candidate, merge a PR, or publish a factual conclusion.
- Do not put private source text, credentials, or unreviewed personal identifiers into public evidence bundles.
- Do not make performance, quality, cost, or ROI claims from a structurally valid bundle alone.
