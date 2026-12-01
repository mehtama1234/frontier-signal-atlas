#!/usr/bin/env python3
"""Lab 02: Roofline Decode Bandwidth Wall vs. Batched / Disaggregated Serving."""
from __future__ import annotations

def simulate() -> dict:
    # 70B FP16 weights = 140 GB; HBM bandwidth = 3.35 TB/s; Peak compute = 989 TFLOP/s
    bytes_weights = 140e9
    hbm_bw = 3.35e12
    peak_flops = 989e12
    flops_per_tok = 2 * 70e9  # 140 GFLOP/tok

    def step_ms(batch: int, bits: int = 16) -> float:
        mem_t = (bytes_weights * (bits / 16.0)) / hbm_bw
        comp_t = (flops_per_tok * batch) / peak_flops
        return round(max(mem_t, comp_t) * 1000.0, 2)

    b1_fp16 = step_ms(1, 16)
    b1_int4 = step_ms(1, 4)
    b32_fp16 = step_ms(32, 16)
    return {
        "lab_id": "lab02_memory_bandwidth_roofline",
        "topic": "memory-bandwidth-serving-and-hardware-codesign",
        "fundamental_limit": "waiting_or_movement",
        "metrics": {
            "batch1_fp16_ms": b1_fp16,
            "batch1_int4_ms": b1_int4,
            "batch32_fp16_ms": b32_fp16,
            "int4_decode_speedup": round(b1_fp16 / b1_int4, 2),
            "batch32_throughput_gain": round((32 / b32_fp16) / (1 / b1_fp16), 2),
        },
        "takeaway": "Single-user decode is strictly memory-bound: INT4 compression cuts latency ~4x and batching 32 users multiplies throughput ~32x before hitting compute saturation.",
    }

if __name__ == "__main__":
    import json
    print(json.dumps(simulate(), indent=2))
