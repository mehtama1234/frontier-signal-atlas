import math

from ..schemas.fabric import KL, Workload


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
