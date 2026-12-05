# Shared AI platform contracts, version 1

`schema.json` is the canonical wire contract for AtlasOS, FabricOS/RooflineOS, and AgentOS. It is owned here because Frontier Signal Atlas is the cross-plane integration workspace; each application may keep its internal database and API models, but adapters must map to this shared version at their boundaries.

## Contract chain

1. **EvidenceBundle** — source identity, revision plus optional `revision_kind` (`git_commit`, `tag`, `content_hash`, `worktree`, or `unknown`), SHA-256, inspection scope, claims, counterevidence, fundamental limits, disproof tests, and review gate. `revision_kind: unknown` must stay explicit when the ingest commit was not retained; the content hash proves byte identity only.
2. **MissionSpec** — user outcome, supported workload family, evaluation context, evidence links, and explicit constraints.
3. **PlanBundle** — one or more candidate plans, assumptions, evidence-classified metrics, and verification steps. Keep alternatives visible.
4. **ExecutionPlan** — immutable mission/plan digests, selected workflow, scope, provider policy, stop conditions, approval requirement, and per-resource budget limits. Each limit states its unit, scope, hard-ceiling or planning-estimate class, provenance, and enforcement point; a Fabric estimate cannot be relabeled as an enforced ceiling.
5. **ExperimentRun** — immutable links to mission and plan, execution mode, actual budget use, verifier results, output hashes, and observations.
6. **DecisionReceipt** — what was decided, why, which gates and human approvals apply, and which Atlas candidates can be reviewed next. It always sets `claims_allowed` to `false`; a receipt cannot approve research claims.
7. **AgentReplanProposal** — a hash-pinned response to one still-open DecisionOutcome. It records the additional evidence requirement and bounded next steps; it allows no provider calls, external writes, execution, or claims and always returns to human Meaning Review.
8. **FabricAgentBudget** (contract 1.1.0) — an explicit operator-supplied `provider_calls` ceiling and per-request timeout (1–10 seconds) attached to a Fabric plan request, with the complete request snapshot and digest. Neither limit is derived from simulated throughput or latency; the timeout bounds each HTTP request, not total run time. The application envelope carries an HMAC-SHA256 signature over the digest; deployments must configure the same `FABRIC_AGENT_BUDGET_HMAC_SECRET` in Fabric and AgentOS. AgentOS validates the signature, contract and request hashes, then embeds the source contract in its enforced 1.1.0 `AgentProviderBudget`. The shared secret authenticates possession by the service boundary, not an individual operator.
9. **OutcomeEvidencePin** (contract 1.3.0) — a tenant-bound reference, revision, locator, and excerpt digest attached to one still-unresolved outcome, preserving the signed decision and origin hashes. The excerpt itself is discarded. A submitter may attest to source independence, but the pin remains operator-supplied and awaits Meaning Review; it cannot authorize claims or a Fabric plan.

All objects require `contract_type`, exact `contract_version`, stable `id`, UTC `created_at`, and `producer` repository/revision. Existing contract types remain at 1.0.0, except Fabric-linked `AgentProviderBudget` and `FabricAgentBudget`, which use 1.1.0, and `OutcomeEvidencePin`, which uses 1.3.0. `AgentReplanProposal` remains at 1.0.0. A change that changes meaning or removes a field requires a new major contract version. Additive optional fields are introduced only in a published minor version. Consumers must reject unsupported major/minor versions. Patch releases may clarify or correct validation without changing the accepted data model. Experimental application data belongs under a namespaced `extensions` key.

AgentOS plan-review records use `ATLASOS_BUILD_REVISION` when a deployment provides a full Git object ID. In a checkout, they resolve the repository commit directly; a dirty checkout is labeled `worktree:<base-commit>`. If neither build metadata nor Git history is available, the producer revision remains `unknown` rather than inventing a commit.

The schema is deliberately stricter than internal models. Adapters must not infer missing evidence, invent measurements, or copy private source text into public artifacts. For each metric, `evidence_class` distinguishes analytical, simulated, in-process, operator-supplied, measured, and unavailable. A measured metric requires evidence references; an unavailable value must have `value: null`, an explanation, and `evidence_class: unavailable`.

`MissionSpec.workload.profile` is a family-specific namespace. The initial RooflineOS serving adapter accepts `profile_version: "rooflineos.serving.v1"` with `modality`, `hardware_id`, `model_params_b`, `num_devices`, and optional `outlier_magnitude_x`, `target_bits`, and `context_tokens`. It requires one `ttft_ms` and one `tpot_ms` constraint using `operator: "lte"` and `unit: "ms"`, plus a non-empty `task_evaluation_ref`. Other workload families need their own named profile versions and adapters before they are supported.

## Fixtures and compatibility tests

`examples/` contains synthetic schema fixtures only. They are not Atlas claims, mission results, benchmark results, or evidence. The Atlas backend tests validate every fixture and reject invalid provenance. RooflineOS tests in the sibling `mit-65940-efficient-ai-concepts-research` checkout load this same schema and fixture set, so both applications validate one source of truth. CI must check out the Atlas revision pinned by the consuming repository before running its compatibility test.

To validate the schema and fixtures locally:

```bash
python -m pip install jsonschema
python -m pytest -q platform/backend/tests/test_platform_contracts_v1.py
```

Contract updates require compatibility tests in both repositories, a reviewed version change, and explicit pin updates in consuming workflows.
