"""Bounded local measurements for deterministic Fabric plan evaluation.

These timings measure this process's planning computation only. They do not
measure target-model, provider, accelerator, or live KPI performance.
"""
from __future__ import annotations

import platform
import statistics
import time
import hashlib
import json
import math
from collections.abc import Callable


WARMUP_ITERATIONS = 1
MEASURED_ITERATIONS = 5
MAX_WALL_TIME_SECONDS = 2.0


def benchmark_plan_evaluation(evaluate: Callable[[], object]) -> dict:
    """Run one warmup and five timed evaluations, enforcing a two-second cap."""
    started = time.perf_counter()
    evaluate()
    samples_ms = []
    for _ in range(MEASURED_ITERATIONS):
        if time.perf_counter() - started >= MAX_WALL_TIME_SECONDS:
            raise TimeoutError("Local plan benchmark exceeded its two-second wall-time cap")
        sample_started = time.perf_counter_ns()
        evaluate()
        samples_ms.append((time.perf_counter_ns() - sample_started) / 1_000_000)
    elapsed = time.perf_counter() - started
    if elapsed > MAX_WALL_TIME_SECONDS or len(samples_ms) != MEASURED_ITERATIONS:
        raise TimeoutError("Local plan benchmark exceeded its two-second wall-time cap")
    ordered = sorted(samples_ms)
    return {
        "benchmark_scope": "fabric_plan_candidate_enumeration",
        "metric": "plan_evaluation_latency",
        "unit": "ms",
        "warmup_iterations": WARMUP_ITERATIONS,
        "measured_iterations": MEASURED_ITERATIONS,
        "samples_ms": samples_ms,
        "minimum_ms": min(samples_ms),
        "median_ms": statistics.median(samples_ms),
        "maximum_ms": max(samples_ms),
        "total_wall_time_seconds": elapsed,
        "wall_time_cap_seconds": MAX_WALL_TIME_SECONDS,
        "runtime": {
            "python_implementation": platform.python_implementation(),
            "python_version": platform.python_version(),
            "system": platform.system(),
            "machine": platform.machine() or "unknown",
        },
        "measurement_class": "local_measured_unattested",
        "hardware_evidence": "unknown",
        "model_kpi_evidence": "unknown",
        "claims_allowed": False,
        "note": "Measures this process's Fabric plan calculation only; not model inference, provider service, accelerator behavior, or a live product KPI.",
        "sample_range_ms": [ordered[0], ordered[-1]],
    }


def verify_local_benchmark_contract(contract: dict) -> bool:
    """Verify raw sample summaries, digest linkage, and non-promoting limits."""
    try:
        benchmark = contract["benchmark"]
        samples = benchmark["samples_ms"]
        finite_samples = all(isinstance(sample, (int, float)) and not isinstance(sample, bool) and math.isfinite(sample) and sample > 0 for sample in samples)
        if (
            contract.get("contract_type") != "LocalBenchmarkRun"
            or len(samples) != MEASURED_ITERATIONS
            or not finite_samples
            or benchmark.get("minimum_ms") != min(samples)
            or benchmark.get("median_ms") != statistics.median(samples)
            or benchmark.get("maximum_ms") != max(samples)
            or not 0 < benchmark.get("total_wall_time_seconds", 0) <= MAX_WALL_TIME_SECONDS
            or benchmark.get("wall_time_cap_seconds") != MAX_WALL_TIME_SECONDS
            or benchmark.get("measurement_class") != "local_measured_unattested"
            or benchmark.get("hardware_evidence") != "unknown"
            or benchmark.get("model_kpi_evidence") != "unknown"
            or benchmark.get("claims_allowed") is not False
            or contract.get("execution_authorized") is not False
            or contract.get("deployment_authorized") is not False
            or contract.get("claims_allowed") is not False
            or contract.get("provider_calls") != 0
            or contract.get("external_writes") != 0
        ):
            return False
        artifact = {
            "plan_sha256": contract["plan_sha256"],
            "decision_ref": contract["decision_ref"],
            "selected_candidate_id": contract["selected_candidate_id"],
            "benchmark": benchmark,
        }
        actual = hashlib.sha256(json.dumps(artifact, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
        return actual == contract.get("artifact_sha256")
    except (KeyError, TypeError, ValueError, OverflowError):
        return False
