import math

from ..schemas.fabric import KL, SpeculativeWorkload, Workload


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

