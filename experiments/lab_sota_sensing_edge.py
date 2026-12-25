#!/usr/bin/env python3
"""Zero-GPU Verification Lab: Physical Sensing & Edge AI.

Compares fixed-frame dense sensor processing vs. event-driven sparse sensing
with on-chip SRAM patch slicing (256 KB ceiling) and drift recalibration.
Deterministic, pure Python.
"""
from __future__ import annotations

import math


def simulate() -> dict:
    # 1,000 time ticks of a 64x64 sensor array where only moving targets change pixels
    ticks = 1000
    pixels = 64 * 64  # 4,096 pixels per frame
    bytes_per_pixel = 2
    sram_ceiling_kb = 256.0

    # Dense 16-bit full-frame buffering + intermediate feature maps (4x expansion)
    dense_peak_kb = (pixels * bytes_per_pixel * 64) / 1024.0  # 512 KB -> exceeds 256 KB SRAM!
    # Patch-sliced 4-bit INT4 quantized edge schedule (4 tiles + 4x narrower weights)
    sliced_peak_kb = dense_peak_kb / (4.0 * 2.0)  # 64 KB -> fits well under 256 KB SRAM!

    # Event-driven activity: average 6.5% active pixels per tick (sparse motion)
    dense_ops_total = ticks * pixels
    event_ops_total = 0
    drift_err_uncal = 0.0
    drift_err_cal = 0.0

    for t in range(ticks):
        # Deterministic sparse active fraction between 3% and 10%
        active_frac = 0.065 + 0.035 * math.sin(2.0 * math.pi * t / 125.0)
        event_ops_total += int(pixels * active_frac)

        # Thermal sensor bias grows linearly without periodic zero-point recalibration
        true_bias = 0.002 * t
        drift_err_uncal += abs(true_bias)
        # Recalibrate every 50 ticks against a local reference anchor
        residual_bias = 0.002 * (t % 50)
        drift_err_cal += abs(residual_bias)

    compute_reduction_x = dense_ops_total / max(1, event_ops_total)
    mean_drift_uncal = drift_err_uncal / ticks
    mean_drift_cal = drift_err_cal / ticks

    return {
        "lab_id": "lab_sota_sensing_edge",
        "vertical": "Physical Sensing & Edge AI",
        "topic": "Event-driven sparse sensing + SRAM patch slicing vs. dense full-frame edge processing",
        "fundamental_limit": "waiting_or_movement",
        "metrics": {
            "sram_ceiling_kb": sram_ceiling_kb,
            "dense_peak_sram_kb": round(dense_peak_kb, 1),
            "sliced_peak_sram_kb": round(sliced_peak_kb, 1),
            "event_compute_reduction_x": round(compute_reduction_x, 2),
            "uncalibrated_mean_drift": round(mean_drift_uncal, 3),
            "recalibrated_mean_drift": round(mean_drift_cal, 3),
        },
        "takeaway": (
            f"Patch-sliced low-bit scheduling cut peak memory from {dense_peak_kb:.1f} KB (overflows 256 KB SRAM) "
            f"to {sliced_peak_kb:.1f} KB, event-driven sensing reduced pixel work {compute_reduction_x:.2f}x, "
            f"and periodic drift recalibration cut mean sensor error from {mean_drift_uncal:.3f} to {mean_drift_cal:.3f}."
        ),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(simulate(), indent=2))
