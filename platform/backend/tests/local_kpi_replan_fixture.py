"""Shared deterministic, explicitly unattested benchmark adapter for local tests."""

from __future__ import annotations


def deterministic_local_benchmark(median_ms: float, *, fallback=None):
    """Return a benchmark function with stable samples and no hardware claims."""
    if median_ms <= 0:
        raise ValueError("fixture median must be positive")

    def benchmark_plan_evaluation(_evaluate):
        if fallback is not None and getattr(_evaluate, "__name__", "") == "evaluate_selected_scenario":
            return fallback(_evaluate)
        samples = [median_ms] * 5
        return {
            "benchmark_scope": "fabric_plan_candidate_enumeration",
            "metric": "plan_evaluation_latency",
            "unit": "ms",
            "warmup_iterations": 1,
            "measured_iterations": len(samples),
            "samples_ms": samples,
            "minimum_ms": median_ms,
            "median_ms": median_ms,
            "maximum_ms": median_ms,
            "total_wall_time_seconds": 0.001,
            "wall_time_cap_seconds": 2.0,
            "runtime": {
                "python_implementation": "CPython",
                "python_version": "test-fixture",
                "system": "test-fixture",
                "machine": "test-fixture",
            },
            "measurement_class": "local_measured_unattested",
            "hardware_evidence": "unknown",
            "model_kpi_evidence": "unknown",
            "claims_allowed": False,
            "note": "Deterministic test adapter; not a physical or product KPI measurement.",
            "sample_range_ms": [median_ms, median_ms],
        }

    return benchmark_plan_evaluation
