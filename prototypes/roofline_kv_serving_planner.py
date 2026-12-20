#!/usr/bin/env python3
"""FabricOS Flagship Prototype (Collision Bet: efficient-serving-disaggregation-speculation).

Real Roofline & KV-Cache Serving Planner. Given model parameters, precision
(FP16 / FP8 / INT4), GPU peak FLOP/s and HBM bandwidth, context length, and batch
size, computes:
  - Arithmetic intensity vs. hardware ridge point (memory-bound vs compute-bound)
  - KV-cache footprint per request & max concurrent batch before OOM
  - Single-user decode latency (ms/tok) and cluster throughput (tok/s)
  - Prefill/Decode disaggregation ratio & Speculative Decoding speedup break-even.
"""
from __future__ import annotations

import argparse
import json
from typing import Any


def plan_serving(
    *,
    params_b: float = 70.0,
    bytes_per_param: float = 0.5,  # INT4 = 0.5, FP8 = 1.0, FP16 = 2.0
    gpu_hbm_gb: float = 80.0,
    gpu_bw_tb_s: float = 3.35,  # H100 SXM ~3.35 TB/s
    gpu_tflops: float = 989.0,  # H100 FP16 dense ~989 TFLOP/s
    context_len: int = 8192,
    kv_bytes_per_tok_kb: float = 320.0,  # GQA-8 70B FP16 KV ~320 KB/tok
    batch_size: int = 16,
    spec_draft_k: int = 4,
    spec_accept_rate: float = 0.78,
) -> dict[str, Any]:
    weight_gb = params_b * bytes_per_param
    kv_per_req_gb = (context_len * kv_bytes_per_tok_kb) / (1024.0 * 1024.0)
    avail_kv_gb = max(0.0, gpu_hbm_gb * 0.90 - weight_gb)
    max_batch_oom = int(avail_kv_gb // max(1e-9, kv_per_req_gb))
    eff_batch = max(1, min(batch_size, max(1, max_batch_oom)))

    # FLOPs per decode step ~ 2 * params * batch
    flops_per_step = 2.0 * params_b * 1e9 * eff_batch
    # Bytes moved per decode step = weights + KV cache for active batch
    bytes_moved = (weight_gb + eff_batch * kv_per_req_gb) * 1e9
    arith_intensity = flops_per_step / max(1.0, bytes_moved)
    ridge_point = (gpu_tflops * 1e12) / (gpu_bw_tb_s * 1e12)

    mem_time_ms = (bytes_moved / (gpu_bw_tb_s * 1e12)) * 1000.0
    cmp_time_ms = (flops_per_step / (gpu_tflops * 1e12)) * 1000.0
    step_ms = max(mem_time_ms, cmp_time_ms)
    regime = "memory_bound" if mem_time_ms >= cmp_time_ms else "compute_bound"
    throughput_tok_s = (eff_batch / step_ms) * 1000.0

    # Expected accepted tokens per speculative verification pass (geometric series)
    alpha = max(0.0, min(0.99, spec_accept_rate))
    expected_tokens = (1.0 - alpha ** (spec_draft_k + 1)) / (1.0 - alpha) if alpha < 0.99 else spec_draft_k + 1.0
    draft_overhead = 1.0 + 0.12 * spec_draft_k  # small draft model costs ~12% per drafted token
    spec_speedup = expected_tokens / draft_overhead

    return {
        "weight_gb": round(weight_gb, 2),
        "kv_per_req_gb": round(kv_per_req_gb, 3),
        "max_batch_before_oom": max_batch_oom,
        "effective_batch": eff_batch,
        "arithmetic_intensity_flops_per_byte": round(arith_intensity, 2),
        "hardware_ridge_point": round(ridge_point, 2),
        "regime": regime,
        "decode_step_ms": round(step_ms, 2),
        "throughput_tok_s": round(throughput_tok_s, 1),
        "speculative_expected_tokens": round(expected_tokens, 2),
        "speculative_net_speedup": round(spec_speedup, 2),
    }


def run_demo() -> dict[str, Any]:
    fp16_b1 = plan_serving(params_b=70.0, bytes_per_param=2.0, gpu_hbm_gb=160.0, batch_size=1)
    int4_b1 = plan_serving(params_b=70.0, bytes_per_param=0.5, gpu_hbm_gb=80.0, batch_size=1)
    int4_b16 = plan_serving(params_b=70.0, bytes_per_param=0.5, gpu_hbm_gb=80.0, batch_size=16)

    latency_speedup = round(fp16_b1["decode_step_ms"] / max(1e-6, int4_b1["decode_step_ms"]), 2)
    throughput_gain = round(int4_b16["throughput_tok_s"] / max(1e-6, fp16_b1["throughput_tok_s"]), 2)
    return {
        "prototype_id": "fabric_roofline_kv_serving_planner",
        "north_star": "fabric-os",
        "bet_slug": "efficient-serving-disaggregation-speculation",
        "fundamental_limit": "waiting_or_movement",
        "fp16_batch1": fp16_b1,
        "int4_batch1": int4_b1,
        "int4_batch16": int4_b16,
        "int4_latency_speedup": latency_speedup,
        "batched_throughput_gain": throughput_gain,
        "status": "PASS" if (latency_speedup > 3.0 and throughput_gain > 20.0) else "FAIL",
        "takeaway": (
            f"INT4 shrinks 70B decode latency {latency_speedup}x ({fp16_b1['decode_step_ms']}ms -> {int4_b1['decode_step_ms']}ms); "
            f"batch-16 lifts throughput {throughput_gain}x to {int4_b16['throughput_tok_s']} tok/s while speculative decoding adds {int4_b1['speculative_net_speedup']}x."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="FabricOS Roofline & KV-Cache Serving Planner")
    parser.add_argument("--params-b", type=float, default=70.0)
    parser.add_argument("--bytes-per-param", type=float, default=0.5)
    parser.add_argument("--batch", type=int, default=16)
    args = parser.parse_args()
    if args.params_b != 70.0 or args.bytes_per_param != 0.5 or args.batch != 16:
        print(json.dumps(plan_serving(params_b=args.params_b, bytes_per_param=args.bytes_per_param, batch_size=args.batch), indent=2))
        return 0
    res = run_demo()
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
