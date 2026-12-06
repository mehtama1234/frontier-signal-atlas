"""Build a local simulated Fabric PlanBundle after accepted outcome evidence review."""

from __future__ import annotations

from datetime import datetime, timezone

from ..schemas.fabric import ClusterPlanRequest
from .fabric_router import plan_cluster
from .provenance import producer_revision


def canonical_digest(value: dict) -> str:
    import hashlib
    import json

    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def canonical_digest_text(value: str) -> str:
    import hashlib

    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def build_revised_fabric_plan(decision, opening, pin: dict, review: dict, request) -> dict:
    """Return MissionSpec + EvidenceBundle + unselected simulated PlanBundle.

    The outcome evidence authorizes planning only. Candidate measurements come
    solely from Fabric's deterministic physics-kernel simulator and stay marked
    simulated; no measurement, claim, or deployment target is inferred.
    """
    requirement = opening.payload.get("additional_evidence_required")
    if not isinstance(requirement, str) or not requirement.strip():
        raise ValueError("A recorded follow-up requirement is required before planning")
    requirement = requirement.strip()
    if (
        review.get("contract_version") != "1.5.0"
        or review.get("requirement_text") != requirement
        or review.get("requirement_sha256") != canonical_digest_text(requirement)
        or not isinstance(review.get("requirement_assessment"), str)
        or len(review["requirement_assessment"].strip()) < 10
    ):
        raise ValueError("A digest-matched reviewer comparison is required before planning")
    request_data = request.model_dump(mode="json")
    simulation = plan_cluster(
        ClusterPlanRequest(
            seq_len=request.seq_len,
            batch_size=request.batch_size,
            output_tokens=request.output_tokens,
            ttft_sla_ms=request.ttft_sla_ms,
            tpot_sla_ms=request.tpot_sla_ms,
            rl_rollout_fraction=request.rl_rollout_fraction,
            reward_noise=request.reward_noise,
        ),
        include_candidate_scenarios=True,
    )
    feasible = [
        scenario for scenario in simulation["candidate_scenarios"]
        if scenario["kv_gb_per_step"] <= request.device_memory_gb
    ]
    if len(feasible) < 2:
        raise ValueError("At least two simulated candidates must fit the operator-supplied memory cap")

    chosen: list[dict] = []
    seen: set[tuple] = set()

    def add_best(key):
        for item in sorted(feasible, key=key):
            signature = (
                item["precision"], item["kv_compression"], item["disaggregate"],
                item["draft_model"], item["kl_beta"],
            )
            if signature not in seen:
                seen.add(signature)
                chosen.append(item)
                return

    add_best(lambda item: (not item["sla_met"], item["total_ms"], -item["tokens_per_sec"]))
    add_best(lambda item: (not item["sla_met"], -item["tokens_per_sec"], item["total_ms"]))
    add_best(lambda item: (item["kv_gb_per_step"], not item["sla_met"], item["total_ms"]))
    for item in sorted(feasible, key=lambda item: (not item["sla_met"], item["total_ms"], -item["tokens_per_sec"])):
        signature = (
            item["precision"], item["kv_compression"], item["disaggregate"],
            item["draft_model"], item["kl_beta"],
        )
        if signature not in seen:
            seen.add(signature)
            chosen.append(item)
        if len(chosen) == 8:
            break

    now = datetime.now(timezone.utc).isoformat()
    producer = {
        "system": "fabric",
        "version": "1.0.0",
        "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
        "revision": producer_revision(),
    }
    bundle_id = f"atlas:outcome-evidence-bundle:{canonical_digest({'pin': pin['id']})[:20]}"
    source_id = pin["id"]
    source_ref = f"{pin['source_reference']}#{pin['locator']}"
    evidence_bundle = {
        "contract_type": "EvidenceBundle",
        "contract_version": "1.0.0",
        "id": bundle_id,
        "created_at": now,
        "producer": {**producer, "system": "signal_desk"},
        "sources": [{
            "source_id": source_id,
            "repository": pin["producer"]["repository"],
            "revision": pin["source_revision"],
            "revision_kind": "unknown",
            "source_ref": source_ref,
            "sha256": pin["excerpt_sha256"],
            "inspection_scope": "selected_sections_read",
            "access_class": "restricted",
            "location": pin["locator"],
            "observed_at": pin["created_at"],
        }],
        "claims": [{
            "claim_id": f"planning-context:{canonical_digest({'pin': pin['id']})[:20]}",
            "text": (
                "A reviewer accepted this pinned source for planning against the recorded requirement. "
                f"Requirement: {review['requirement_text']} "
                f"Reviewer comparison: {review['requirement_assessment']} "
                "This is not validation of the source contents or the original KPI."
            ),
            "support_source_ids": [source_id],
            "counter_source_ids": [],
            "fundamental_limits": ["sample_support"],
            "disproof_test": "Inspect the referenced source directly and compare its cited passage with the signed reopening requirement.",
            "review_status": "draft_awaiting_meaning_review",
            "claims_allowed": False,
        }],
    }
    evidence_sha = canonical_digest(evidence_bundle)
    plan_input_sha = canonical_digest(request_data)
    mission_id = f"atlas:revised-mission:{plan_input_sha[:20]}"
    plan_id = f"fabric:revised-plan:{plan_input_sha[:20]}"
    mission = {
        "contract_type": "MissionSpec",
        "contract_version": "1.0.0",
        "id": mission_id,
        "created_at": now,
        "producer": {**producer, "system": "signal_desk"},
        "title": "Simulated follow-up plan for an unresolved outcome",
        "outcome": (
            "Prepare candidate simulations that address the reviewed follow-up requirement: "
            + str(opening.payload.get("additional_evidence_required", ""))
        ),
        "decision_owner": review["reviewer_id"],
        "workload": {
            "family": "serving",
            "profile": {
                "profile_version": "rooflineos.serving.v1",
                "modality": "text_generation",
                "hardware_id": "operator-supplied-simulated-memory-cap",
                "model_params_b": 7,
                "num_devices": 1,
                "context_tokens": request.seq_len,
                "target_bits": 16,
            },
            "task_evaluation_ref": f"decision-outcome:{decision.id}:{opening.sample_id}",
        },
        "constraints": [
            {"name": "ttft_ms", "operator": "lte", "value": request.ttft_sla_ms, "unit": "ms"},
            {"name": "tpot_ms", "operator": "lte", "value": request.tpot_sla_ms, "unit": "ms"},
        ],
        "evidence_bundle_refs": [bundle_id],
        "risk_class": "analysis",
    }
    mission_sha = canonical_digest(mission)
    candidates = []
    for index, scenario in enumerate(chosen, 1):
        candidate_token = canonical_digest({
            "mission": mission_id,
            "precision": scenario["precision"],
            "kv_compression": scenario["kv_compression"],
            "disaggregate": scenario["disaggregate"],
            "draft_model": scenario["draft_model"],
            "kl_beta": scenario["kl_beta"],
        })[:16]
        candidates.append({
            "candidate_id": f"fabric:outcome-candidate:{candidate_token}",
            "components": [{
                "kind": "simulated_roofline_scenario",
                "precision": scenario["precision"],
                "kv_compression": scenario["kv_compression"],
                "disaggregate": scenario["disaggregate"],
                "draft_model": scenario["draft_model"],
                "kl_beta": scenario["kl_beta"],
                "simulated_feasible": True,
                "feasibility_basis": "kv_gb_per_step <= operator_supplied_device_memory_gb",
                "device_memory_gb": request.device_memory_gb,
                "sla_met": scenario["sla_met"],
            }],
            "assumptions": [
                "All performance values are deterministic simulations, not measured service or hardware results.",
                "The memory ceiling is supplied by the operator and does not verify a physical device.",
                "The accepted follow-up pin permits planning only and does not establish the reported KPI.",
            ],
            "metrics": [
                {"metric": "ttft_ms", "unit": "ms", "availability": "available", "value": scenario["ttft_ms"], "lower_bound": None, "upper_bound": None, "evidence_class": "simulated", "evidence_refs": [], "unavailable_reason": None},
                {"metric": "tpot_ms", "unit": "ms", "availability": "available", "value": scenario["tpot_ms"], "lower_bound": None, "upper_bound": None, "evidence_class": "simulated", "evidence_refs": [], "unavailable_reason": None},
                {"metric": "tokens_per_sec", "unit": "tokens/second", "availability": "available", "value": scenario["tokens_per_sec"], "lower_bound": None, "upper_bound": None, "evidence_class": "simulated", "evidence_refs": [], "unavailable_reason": None},
                {"metric": "kv_gb_per_step", "unit": "GB/step", "availability": "available", "value": scenario["kv_gb_per_step"], "lower_bound": None, "upper_bound": None, "evidence_class": "simulated", "evidence_refs": [], "unavailable_reason": None},
            ],
            "verification_plan": [
                "A human meaning reviewer must inspect the exact follow-up source and determine whether it addresses the reopening.",
                "Replace simulated estimates with a named benchmark on a verified environment before any performance conclusion.",
            ],
            "deployment_ref": None,
        })
    plan = {
        "contract_type": "PlanBundle",
        "contract_version": "1.0.0",
        "id": plan_id,
        "created_at": now,
        "producer": producer,
        "mission_ref": mission_id,
        "mission_sha256": mission_sha,
        "candidates": candidates,
        "selected_candidate_id": None,
        "approval_required": True,
        "extensions": {"rooflineos": {
            "telemetry_mode": "simulated_physics_kernel",
            "claims_allowed": False,
            "evidence_bundle_sha256": {bundle_id: evidence_sha},
            "outcome_evidence_pin_id": pin["id"],
            "outcome_evidence_pin_sha256": canonical_digest(pin),
            "meaning_review_id": review["id"],
            "meaning_review_sha256": canonical_digest(review),
            "simulation_request": request_data,
        }},
    }
    return {"mission_spec": mission, "evidence_bundles": [evidence_bundle], "plan_bundle": plan}
