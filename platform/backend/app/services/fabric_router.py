import hashlib
import json
import math
from datetime import datetime, timezone
from uuid import uuid4

from ..schemas.fabric import (
    KL,
    ClusterPlanRequest,
    PlanReviewContractRequest,
    SpeculativeWorkload,
    Workload,
)
from .fabric_budget_signing import sign_budget_digest
from ..services.provenance import producer_revision


def roofline(w: Workload):
    # Analytic scenario, based on Atlas lab02. Fixed 80-layer, 8192-wide cache.
    width = 2 if w.precision == "bf16" else 1
    peak, bw = 989e12, 3.35e12
    flops = 140e9 * w.batch_size
    kv = (
        2
        * 80
        * 8192
        * width
        * w.seq_len
        * w.batch_size
        / {"mha": 1, "gqa": 8, "mla": 28}[w.kv_compression]
    )
    traffic = 70e9 * width + kv
    intensity, ridge = flops / traffic, peak / bw
    memory = intensity < ridge
    active = w.eagle3_enabled and memory
    # Idealized verification of three accepted tokens shares one weight read.
    accepted = 3 if active else 1
    decode = max(traffic / bw, flops * accepted / peak)
    tpot = decode / accepted
    prefill = max(70e9 * width / bw, flops * w.seq_len / peak)
    ttft = prefill + (0 if w.disaggregate else decode)
    return dict(
        arithmetic_intensity=intensity,
        ridge_point=ridge,
        regime="memory_bound" if memory else "compute_bound",
        ttft_ms=ttft * 1000,
        tpot_ms=tpot * 1000,
        tokens_per_sec=w.batch_size / tpot,
        kv_gb_per_step=kv / 1e9,
        eagle3_active=active,
        peak_tflops=peak / 1e12,
        bandwidth_tb_s=bw / 1e12,
    )


def guard(w: KL):
    from fastapi import HTTPException

    if any(not math.isfinite(d) or d < 0 or d > 1000 for d in w.kl_steps):
        raise HTTPException(422, "Use nonnegative finite KL distances up to 1000")
    points = []
    # Noise models an additional linear loss of gold utility per unit distance.
    a = 1 - w.reward_noise
    for d in sorted(set(w.kl_steps)):
        points.append(dict(d=d, proxy=d, gold=d * (a - w.beta * math.log1p(d))))
    low, high = 0.0, math.expm1(a / w.beta)
    for _ in range(64):
        d = (low + high) / 2
        if a > w.beta * (math.log1p(d) + d / (1 + d)):
            low = d
        else:
            high = d
    peak = (high + low) / 2
    trigger = next((p["d"] for p in points if p["d"] >= peak), None)
    return dict(
        points=points,
        peak_d=peak,
        trigger_stop_d=trigger,
        status="safe" if trigger is None else "kl_brake_triggered",
    )


# Calibrated to v3 P0/free measurements (n=60 calls/model):
# 0.5B & 1.5B from deployment-calls.jsonl; 7B from results.json.
_V3_P0_FREE_BASELINES = {
    "0.5B": {
        "mean_prompt_tokens": 508.4833,
        "mean_output_tokens": 3.0667,
        "mean_cpu_s": 29.4906,
        "mean_elapsed_s": 10.9920,
        "calibrated_tpot_s": 0.016,
        "calibrated_prefill_tok_s": 0.021521,
        "cpu_per_elapsed_ratio": 2.6829,
    },
    "1.5B": {
        "mean_prompt_tokens": 508.4833,
        "mean_output_tokens": 3.2667,
        "mean_cpu_s": 48.6156,
        "mean_elapsed_s": 15.2675,
        "calibrated_tpot_s": 0.0448,
        "calibrated_prefill_tok_s": 0.029738,
        "cpu_per_elapsed_ratio": 3.1843,
    },
    "7B": {
        "mean_prompt_tokens": 508.4833,
        "mean_output_tokens": 3.0,
        "mean_cpu_s": 223.1128,
        "mean_elapsed_s": 97.9262,
        "calibrated_tpot_s": 0.187323,
        "calibrated_prefill_tok_s": 0.191479,
        "cpu_per_elapsed_ratio": 2.2784,
    },
}

_PRECISION_SCALE = {"q4_k_m": 1.0, "fp8": 2.0, "bf16": 4.0}


def speculative_simulate(w: SpeculativeWorkload):
    draft = _V3_P0_FREE_BASELINES[w.draft_model]
    target = _V3_P0_FREE_BASELINES[w.target_model]
    scale = _PRECISION_SCALE[w.precision]

    base_prefill_s = w.prompt_tokens * target["calibrated_prefill_tok_s"] * scale
    base_decode_s = w.output_tokens * target["calibrated_tpot_s"] * scale
    base_total_s = base_prefill_s + base_decode_s
    base_cpu_s = base_total_s * target["cpu_per_elapsed_ratio"]

    unshared_prompt = (1.0 - w.kv_prefix_share) * w.prompt_tokens
    spec_prefill_target_s = unshared_prompt * target["calibrated_prefill_tok_s"] * scale
    spec_prefill_draft_s = unshared_prompt * draft["calibrated_prefill_tok_s"] * scale
    spec_prefill_s = spec_prefill_target_s + spec_prefill_draft_s

    k = w.draft_k
    alpha = w.acceptance_alpha
    if alpha <= 0.0:
        e_tokens = 1.0
    else:
        e_tokens = (1.0 - (alpha ** (k + 1))) / (1.0 - alpha)

    rounds = w.output_tokens / e_tokens
    draft_step_s = k * draft["calibrated_tpot_s"] * scale
    verify_step_s = target["calibrated_tpot_s"] * scale * (1.0 + 0.03 * k)
    spec_decode_s = rounds * (draft_step_s + verify_step_s)
    spec_total_s = spec_prefill_s + spec_decode_s

    spec_cpu_s = (
        spec_prefill_target_s * target["cpu_per_elapsed_ratio"]
        + spec_prefill_draft_s * draft["cpu_per_elapsed_ratio"]
        + rounds
        * (
            draft_step_s * draft["cpu_per_elapsed_ratio"]
            + verify_step_s * target["cpu_per_elapsed_ratio"]
        )
    )

    return dict(
        simulation_mode="deterministic_v3_calibrated",
        hardware_execution=False,
        draft_model=w.draft_model,
        target_model=w.target_model,
        draft_k=w.draft_k,
        acceptance_alpha=w.acceptance_alpha,
        prompt_tokens=w.prompt_tokens,
        output_tokens=w.output_tokens,
        kv_prefix_share=w.kv_prefix_share,
        precision=w.precision,
        expected_tokens_per_step=round(e_tokens, 4),
        speculative_rounds=round(rounds, 4),
        baseline_prefill_ms=round(base_prefill_s * 1000.0, 2),
        baseline_decode_ms=round(base_decode_s * 1000.0, 2),
        baseline_total_ms=round(base_total_s * 1000.0, 2),
        baseline_cpu_s=round(base_cpu_s, 4),
        speculative_prefill_ms=round(spec_prefill_s * 1000.0, 2),
        speculative_decode_ms=round(spec_decode_s * 1000.0, 2),
        speculative_total_ms=round(spec_total_s * 1000.0, 2),
        speculative_cpu_s=round(spec_cpu_s, 4),
        total_speedup=round(base_total_s / max(spec_total_s, 1e-9), 4),
        decode_speedup=round(base_decode_s / max(spec_decode_s, 1e-9), 4),
        effective_tokens_per_sec=round(w.output_tokens / max(spec_total_s, 1e-9), 4),
        regime="prefill_dominated" if spec_prefill_s > spec_decode_s else "decode_dominated",
        v3_calibration_anchor=_V3_P0_FREE_BASELINES,
    )


def _dominates(a: dict, b: dict) -> bool:
    no_worse = (
        a["total_ms"] <= b["total_ms"]
        and a["tokens_per_sec"] >= b["tokens_per_sec"]
        and a["kv_gb_per_step"] <= b["kv_gb_per_step"]
    )
    strictly_better = (
        a["total_ms"] < b["total_ms"]
        or a["tokens_per_sec"] > b["tokens_per_sec"]
        or a["kv_gb_per_step"] < b["kv_gb_per_step"]
    )
    return no_worse and strictly_better


def plan_cluster(req: ClusterPlanRequest, include_candidate_scenarios: bool = False):
    kl_by_beta = {
        beta: round(
            guard(KL(beta=beta, kl_steps=[1.0], reward_noise=req.reward_noise))["peak_d"],
            4,
        )
        for beta in (0.02, 0.05)
    }

    candidates = []
    for precision in ("bf16", "fp8"):
        for kv_compression in ("mha", "gqa", "mla"):
            for disaggregate in (False, True):
                roof = roofline(
                    Workload(
                        batch_size=req.batch_size,
                        seq_len=req.seq_len,
                        kv_compression=kv_compression,
                        precision=precision,
                        disaggregate=disaggregate,
                        eagle3_enabled=False,
                    )
                )
                ttft_ms = roof["ttft_ms"]
                kv_gb_per_step = roof["kv_gb_per_step"]
                regime = roof["regime"]

                for draft_model in ("none", "0.5B", "1.5B"):
                    if draft_model == "none":
                        decode_speedup = 1.0
                        expected_tokens_per_step = 1.0
                    else:
                        spec = speculative_simulate(
                            SpeculativeWorkload(
                                draft_model=draft_model,
                                target_model="7B",
                                prompt_tokens=req.seq_len,
                                output_tokens=req.output_tokens,
                                precision=precision,
                            )
                        )
                        if regime == "memory_bound":
                            decode_speedup = max(1.0, spec["decode_speedup"])
                            expected_tokens_per_step = spec["expected_tokens_per_step"]
                        else:
                            decode_speedup = 1.0
                            expected_tokens_per_step = 1.0

                    tpot_ms = roof["tpot_ms"] / decode_speedup
                    tokens_per_sec = req.batch_size / max(tpot_ms / 1000.0, 1e-9)
                    total_ms = ttft_ms + tpot_ms * req.output_tokens
                    sla_met = (
                        ttft_ms <= req.ttft_sla_ms and tpot_ms <= req.tpot_sla_ms
                    )

                    for kl_beta in (0.02, 0.05):
                        candidates.append(
                            {
                                "precision": precision,
                                "kv_compression": kv_compression,
                                "disaggregate": disaggregate,
                                "draft_model": draft_model,
                                "kl_beta": kl_beta,
                                "kl_safe_max_d": kl_by_beta[kl_beta],
                                "regime": regime,
                                "ttft_ms": round(ttft_ms, 4),
                                "tpot_ms": round(tpot_ms, 4),
                                "total_ms": round(total_ms, 4),
                                "tokens_per_sec": round(tokens_per_sec, 4),
                                "kv_gb_per_step": round(kv_gb_per_step, 4),
                                "decode_speedup": round(decode_speedup, 4),
                                "expected_tokens_per_step": round(
                                    expected_tokens_per_step, 4
                                ),
                                "sla_met": sla_met,
                            }
                        )

    passing = [c for c in candidates if c["sla_met"]]
    if passing:
        recommended = max(
            passing,
            key=lambda c: (
                c["tokens_per_sec"],
                -c["total_ms"],
                -c["kv_gb_per_step"],
                c["kl_safe_max_d"],
            ),
        )
    else:
        recommended = min(
            candidates,
            key=lambda c: (
                c["total_ms"],
                -c["tokens_per_sec"],
                c["kv_gb_per_step"],
                -c["kl_safe_max_d"],
            ),
        )

    non_dominated = [
        c
        for c in candidates
        if not any(_dominates(other, c) for other in candidates)
    ]
    seen_objectives = set()
    pareto_frontier = []
    for c in sorted(
        non_dominated,
        key=lambda x: (x["total_ms"], -x["tokens_per_sec"], x["kv_gb_per_step"], -x["kl_safe_max_d"]),
    ):
        obj_key = (c["total_ms"], c["tokens_per_sec"], c["kv_gb_per_step"])
        if obj_key not in seen_objectives:
            seen_objectives.add(obj_key)
            pareto_frontier.append(c)

    result = {
        "telemetry_mode": "simulated_physics_kernel",
        "claims_allowed": False,
        "request": req.model_dump(),
        "recommended": recommended,
        "sla_met": recommended["sla_met"],
        "pareto_frontier": pareto_frontier,
        "total_candidates_evaluated": len(candidates),
        "sla_passing_count": len(passing),
        "kl_safe_max_d": recommended["kl_safe_max_d"],
        "agent_os_planning_context": {
            "purpose": "rl_rollout_planning_only",
            "enforceable": False,
            "throughput_tokens_per_second_estimate": round(recommended["tokens_per_sec"], 4),
            "rollout_throughput_tokens_per_second_estimate": round(
                recommended["tokens_per_sec"] * req.rl_rollout_fraction, 4
            ),
            "rollout_fraction": req.rl_rollout_fraction,
            "recommended_draft_model": recommended["draft_model"],
            "kl_safe_max_d": recommended["kl_safe_max_d"],
            "ttft_sla_ms": req.ttft_sla_ms,
            "tpot_sla_ms": req.tpot_sla_ms,
            "kv_gb_per_step": recommended["kv_gb_per_step"],
            "not_a_budget_for": ["provider_tokens", "provider_calls", "wall_time", "spend"],
        },
    }
    if include_candidate_scenarios:
        result["candidate_scenarios"] = candidates
    if req.agent_os_budget_policy is not None:
        plan_request = req.model_dump(mode="json", exclude_none=True)
        plan_request_sha256 = hashlib.sha256(
            json.dumps(plan_request, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        policy = req.agent_os_budget_policy
        wall_time_provenance = (
            "operator_supplied_policy"
            if "max_run_wall_time_seconds" in policy.model_fields_set
            else "workflow_policy_default"
        )
        budget_contract = {
            "contract_type": "FabricAgentBudget",
            "contract_version": "1.2.0",
            "id": f"fabric:agent-budget:{uuid4()}",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "producer": {
                "system": "fabric",
                "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
                "revision": producer_revision(),
            },
            "workflow_ref": policy.workflow_ref,
            "router_mode": policy.router_mode,
            "provider_calls": {
                "resource": "provider_calls",
                "value": policy.max_provider_calls_per_run,
                "unit": "calls",
                "scope": "per_run",
                "classification": "hard_ceiling",
                "provenance": "operator_supplied_policy",
                "enforcement_point": "before_provider_call",
            },
            "request_limits": {
                "source_bytes": 16 * 1024,
                "prompt_chars": 32 * 1024,
                "calls_per_extraction_attempt": 2,
                "extraction_attempts_per_run": 2,
                "request_timeout_seconds": policy.provider_request_timeout_seconds,
                "timeout_scope": "per_request",
            },
            "run_wall_time": {
                "resource": "active_wall_time",
                "value": policy.max_run_wall_time_seconds,
                "unit": "seconds",
                "scope": "cumulative_active_per_run",
                "classification": "hard_ceiling",
                "provenance": wall_time_provenance,
                "enforcement_point": "before_step_and_provider_attempt",
            },
            "plan_request": plan_request,
            "plan_request_sha256": plan_request_sha256,
            "derived_from_simulation": False,
            "unbounded_resources": ["provider_tokens", "total_run_wall_time", "spend"],
        }
        canonical_budget = json.dumps(budget_contract, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        budget_sha256 = hashlib.sha256(canonical_budget.encode("utf-8")).hexdigest()
        result["agent_os_budget"] = {
            "contract": budget_contract,
            "sha256": budget_sha256,
            "signature": sign_budget_digest(budget_sha256),
        }
    return result


def _json_num(value: float | int) -> int | float:
    f = float(value)
    return int(f) if f.is_integer() else f


def _canonical_digest(value: dict) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build_plan_review_contract(req: PlanReviewContractRequest, db) -> dict:
    from ..routers.atlas import evidence_bundle

    bundle = evidence_bundle(req.theme_id, db)
    now = datetime.now(timezone.utc).isoformat()
    rev = producer_revision()
    roof = roofline(
        Workload(
            batch_size=req.batch_size,
            seq_len=req.seq_len,
            kv_compression=req.kv_compression,
            precision=req.precision,
            disaggregate=req.disaggregate,
            eagle3_enabled=req.eagle3_enabled,
        )
    )
    cluster = plan_cluster(
        ClusterPlanRequest(
            seq_len=req.seq_len,
            batch_size=req.batch_size,
            output_tokens=req.output_tokens,
            ttft_sla_ms=req.ttft_sla_ms,
            tpot_sla_ms=req.tpot_sla_ms,
            rl_rollout_fraction=req.rl_rollout_fraction,
            reward_noise=req.reward_noise,
        )
    )
    mission = {
        "contract_type": "MissionSpec",
        "contract_version": "1.0.0",
        "id": f"fabric:mission:{uuid4()}",
        "created_at": now,
        "producer": {
            "system": "signal_desk",
            "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
            "revision": rev,
        },
        "title": f"Fabric serving plan review for {req.theme_id}",
        "outcome": "Review simulated FabricOS serving policy and Pareto candidates before any human-authorized local simulation or benchmark.",
        "decision_owner": "independent-plan-reviewer",
        "workload": {
            "family": "serving",
            "profile": {
                "profile_version": "rooflineos.serving.v1",
                "modality": "llm",
                "batch_size": req.batch_size,
                "seq_len": req.seq_len,
                "kv_compression": req.kv_compression,
                "precision": req.precision,
                "disaggregate": req.disaggregate,
                "eagle3_enabled": req.eagle3_enabled,
                "output_tokens": req.output_tokens,
            },
            "task_evaluation_ref": "eval-suite:agent-task-v1",
        },
        "constraints": [
            {
                "name": "ttft_ms",
                "operator": "lte",
                "value": _json_num(req.ttft_sla_ms),
                "unit": "ms",
                "hard_limit": True,
            },
            {
                "name": "tpot_ms",
                "operator": "lte",
                "value": _json_num(req.tpot_sla_ms),
                "unit": "ms",
                "hard_limit": True,
            },
        ],
        "evidence_bundle_refs": [bundle["id"]],
        "risk_class": "analysis",
    }

    candidates = []
    seen_ids: set[str] = set()
    raw_candidates = [
        {
            "candidate_id": f"fabric-policy-{req.precision}-{req.kv_compression}-{'disagg' if req.disaggregate else 'colocated'}",
            "precision": req.precision,
            "kv_compression": req.kv_compression,
            "disaggregate": req.disaggregate,
            "eagle3_enabled": req.eagle3_enabled,
            "ttft_ms": round(roof["ttft_ms"], 4),
            "tpot_ms": round(roof["tpot_ms"], 4),
            "tokens_per_sec": round(roof["tokens_per_sec"], 4),
            "sla_met": roof["ttft_ms"] <= req.ttft_sla_ms and roof["tpot_ms"] <= req.tpot_sla_ms,
        }
    ]
    for p in cluster["pareto_frontier"][:4]:
        cid = f"pareto-{p['precision']}-{p['kv_compression']}-{'disagg' if p['disaggregate'] else 'colocated'}-{p['draft_model']}"
        raw_candidates.append(
            {
                "candidate_id": cid,
                "precision": p["precision"],
                "kv_compression": p["kv_compression"],
                "disaggregate": p["disaggregate"],
                "eagle3_enabled": p["draft_model"] != "none",
                "ttft_ms": p["ttft_ms"],
                "tpot_ms": p["tpot_ms"],
                "tokens_per_sec": p["tokens_per_sec"],
                "sla_met": p["sla_met"],
            }
        )

    for c in raw_candidates:
        if c["candidate_id"] in seen_ids or len(candidates) >= 5:
            continue
        seen_ids.add(c["candidate_id"])
        candidates.append(
            {
                "candidate_id": c["candidate_id"],
                "components": [
                    {
                        "kind": "simulated_serving_plan",
                        "precision": c["precision"],
                        "kv_compression": c["kv_compression"],
                        "disaggregate": c["disaggregate"],
                        "eagle3_enabled": c["eagle3_enabled"],
                        "simulated_feasible": bool(c["ttft_ms"] > 0 and c["tpot_ms"] > 0),
                    }
                ],
                "assumptions": ["Simulated FabricOS physics kernel; no hardware was run."],
                "metrics": [
                    {
                        "metric": "ttft_ms",
                        "unit": "ms",
                        "availability": "available",
                        "value": c["ttft_ms"],
                        "evidence_class": "simulated",
                        "unavailable_reason": None,
                    },
                    {
                        "metric": "tpot_ms",
                        "unit": "ms",
                        "availability": "available",
                        "value": c["tpot_ms"],
                        "evidence_class": "simulated",
                        "unavailable_reason": None,
                    },
                ],
                "verification_plan": [
                    "Run independent Meaning Review and bounded local planner simulation before any measurement."
                ],
                "deployment_ref": None,
            }
        )

    plan = {
        "contract_type": "PlanBundle",
        "contract_version": "1.0.0",
        "id": f"fabric:plan:{uuid4()}",
        "created_at": now,
        "producer": {
            "system": "rooflineos",
            "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
            "revision": rev,
        },
        "mission_ref": mission["id"],
        "mission_sha256": _canonical_digest(mission),
        "candidates": candidates,
        "selected_candidate_id": None,
        "approval_required": True,
        "extensions": {
            "rooflineos": {
                "telemetry_mode": "simulated_physics_kernel",
                "claims_allowed": False,
                "evidence_bundle_sha256": {bundle["id"]: _canonical_digest(bundle)},
            }
        },
    }
    return {
        "mission_spec": mission,
        "evidence_bundles": [bundle],
        "plan_bundle": plan,
    }

