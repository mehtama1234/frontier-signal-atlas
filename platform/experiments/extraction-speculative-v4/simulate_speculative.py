#!/usr/bin/env python3
"""Deterministic roofline + KV-prefix-sharing + token-acceptance simulator for
FabricOS Speculative Decoding (extraction-speculative-v4).

IMPORTANT: All outputs are deterministic simulation results calibrated to
measured v3 P0/free token, CPU, and elapsed-time baselines. They are NOT
hardware GGUF execution measurements (llama-speculative and GGUF weights are
not present in this VM).
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any

EXPERIMENT_DIR = Path(__file__).resolve().parent
V3_DIR = EXPERIMENT_DIR.parent / "extraction-factorial-v3"
DEPLOYMENT_CALLS_PATH = V3_DIR / "deployment-calls.jsonl"
V3_RESULTS_PATH = V3_DIR / "results.json"

# Q4_K_M weight footprints (GB); 7B exact from v3/7B.json (3993201344 + 689872288 bytes)
MODEL_WEIGHTS_GB = {
    "0.5B": 0.40,
    "1.5B": 1.12,
    "7B": 4.683073632,
}

# Effective CPU memory bandwidth (GB/s) for GGUF Q4_K_M token decode
EFFECTIVE_CPU_BW_GB_S = 25.0

DRAFT_MODELS = ["0.5B", "1.5B"]
TARGET_MODEL = "7B"
DRAFT_KS = [2, 4, 8]
ALPHAS = [0.5, 0.7, 0.85]


def load_v3_p0_free_baselines() -> dict[str, dict[str, float]]:
    """Load exact measured P0/free metrics for 0.5B, 1.5B (deployment-calls.jsonl)
    and 7B (results.json)."""
    by_size: dict[str, list[dict[str, Any]]] = {"0.5B": [], "1.5B": [], "7B": []}

    with DEPLOYMENT_CALLS_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("prompt_id") == "P0" and row.get("mode") == "free":
                size = row.get("size")
                if size in ("0.5B", "1.5B"):
                    by_size[size].append(row)

    v3_results = json.loads(V3_RESULTS_PATH.read_text(encoding="utf-8"))
    for row in v3_results.get("rows", []):
        if row.get("size") == "7B" and row.get("prompt_id") == "P0" and row.get("mode") == "free":
            by_size["7B"].append(row)

    summary: dict[str, dict[str, float]] = {}
    for size, rows in by_size.items():
        if not rows:
            raise RuntimeError(f"Missing P0/free baseline rows for {size}")
        mean_prompt = statistics.mean(r["prompt_tokens"] for r in rows)
        mean_out = statistics.mean(r["output_tokens"] for r in rows)
        mean_cpu = statistics.mean(r["cpu_s"] for r in rows)
        mean_elapsed = statistics.mean(r["elapsed_s"] for r in rows)

        tpot_s = min(
            MODEL_WEIGHTS_GB[size] / EFFECTIVE_CPU_BW_GB_S,
            0.4 * mean_elapsed / max(mean_out, 1.0),
        )
        prefill_tok_s = max(1e-6, (mean_elapsed - mean_out * tpot_s) / max(mean_prompt, 1.0))
        cpu_ratio = mean_cpu / max(mean_elapsed, 1e-9)

        summary[size] = {
            "n_calls": float(len(rows)),
            "mean_prompt_tokens": round(mean_prompt, 4),
            "mean_output_tokens": round(mean_out, 4),
            "mean_cpu_s": round(mean_cpu, 4),
            "mean_elapsed_s": round(mean_elapsed, 4),
            "weights_gb": MODEL_WEIGHTS_GB[size],
            "calibrated_tpot_s": round(tpot_s, 6),
            "calibrated_prefill_tok_s": round(prefill_tok_s, 6),
            "cpu_per_elapsed_ratio": round(cpu_ratio, 4),
        }
    return summary


def expected_accepted_tokens(k: int, alpha: float) -> float:
    """Leviathan et al. (2023) expected tokens per speculative step: (1 - alpha^(k+1)) / (1 - alpha)."""
    if alpha >= 1.0:
        return float(k + 1)
    if alpha <= 0.0:
        return 1.0
    return (1.0 - (alpha ** (k + 1))) / (1.0 - alpha)


def simulate_config(
    baselines: dict[str, dict[str, float]],
    draft_model: str,
    k: int,
    alpha: float,
    prompt_tokens: float,
    output_tokens: float,
    kv_prefix_share: float = 0.5,
) -> dict[str, Any]:
    """Simulate one speculative decoding configuration against 7B baseline."""
    draft = baselines[draft_model]
    target = baselines[TARGET_MODEL]

    # Baseline 7B (no speculation, no KV prefix sharing)
    base_prefill_s = prompt_tokens * target["calibrated_prefill_tok_s"]
    base_decode_s = output_tokens * target["calibrated_tpot_s"]
    base_total_s = base_prefill_s + base_decode_s
    base_cpu_s = base_total_s * target["cpu_per_elapsed_ratio"]

    # Speculative + KV-prefix-sharing
    unshared_prompt = (1.0 - kv_prefix_share) * prompt_tokens
    spec_prefill_target_s = unshared_prompt * target["calibrated_prefill_tok_s"]
    spec_prefill_draft_s = unshared_prompt * draft["calibrated_prefill_tok_s"]
    spec_prefill_s = spec_prefill_target_s + spec_prefill_draft_s

    e_tokens = expected_accepted_tokens(k, alpha)
    rounds = output_tokens / e_tokens
    draft_step_s = k * draft["calibrated_tpot_s"]
    # Roofline memory-bound target verification of (k+1) tokens shares one weight read
    verify_step_s = target["calibrated_tpot_s"] * (1.0 + 0.03 * k)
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

    total_speedup = base_total_s / max(spec_total_s, 1e-9)
    decode_speedup = base_decode_s / max(spec_decode_s, 1e-9)
    regime = "prefill_dominated" if spec_prefill_s > spec_decode_s else "decode_dominated"

    return {
        "draft_model": draft_model,
        "target_model": TARGET_MODEL,
        "draft_k": k,
        "acceptance_alpha": alpha,
        "prompt_tokens": round(prompt_tokens, 4),
        "output_tokens": round(output_tokens, 4),
        "kv_prefix_share": kv_prefix_share,
        "expected_tokens_per_step": round(e_tokens, 4),
        "speculative_rounds": round(rounds, 4),
        "baseline_prefill_ms": round(base_prefill_s * 1000.0, 2),
        "baseline_decode_ms": round(base_decode_s * 1000.0, 2),
        "baseline_total_ms": round(base_total_s * 1000.0, 2),
        "baseline_cpu_s": round(base_cpu_s, 4),
        "speculative_prefill_ms": round(spec_prefill_s * 1000.0, 2),
        "speculative_decode_ms": round(spec_decode_s * 1000.0, 2),
        "speculative_total_ms": round(spec_total_s * 1000.0, 2),
        "speculative_cpu_s": round(spec_cpu_s, 4),
        "total_speedup": round(total_speedup, 4),
        "decode_speedup": round(decode_speedup, 4),
        "effective_tokens_per_sec": round(output_tokens / max(spec_total_s, 1e-9), 4),
        "regime": regime,
    }


def run_sweep() -> dict[str, Any]:
    baselines = load_v3_p0_free_baselines()
    mean_prompt = baselines["7B"]["mean_prompt_tokens"]

    v3_short_sweep = []
    long_decode_sweep = []

    for draft_model in DRAFT_MODELS:
        for k in DRAFT_KS:
            for alpha in ALPHAS:
                v3_short_sweep.append(
                    simulate_config(
                        baselines=baselines,
                        draft_model=draft_model,
                        k=k,
                        alpha=alpha,
                        prompt_tokens=mean_prompt,
                        output_tokens=3.0,
                        kv_prefix_share=0.5,
                    )
                )
                long_decode_sweep.append(
                    simulate_config(
                        baselines=baselines,
                        draft_model=draft_model,
                        k=k,
                        alpha=alpha,
                        prompt_tokens=mean_prompt,
                        output_tokens=128.0,
                        kv_prefix_share=0.5,
                    )
                )

    best_long = max(long_decode_sweep, key=lambda r: r["decode_speedup"])
    best_v3 = max(v3_short_sweep, key=lambda r: r["total_speedup"])

    return {
        "simulation_mode": "deterministic_v3_calibrated",
        "hardware_execution": False,
        "disclaimer": (
            "Deterministic roofline + KV-prefix-sharing + token-acceptance simulation "
            "calibrated to v3 P0/free measurements (NOT hardware GGUF execution; "
            "llama-speculative and GGUF weights are absent in this VM)."
        ),
        "calibration_sources": {
            "0.5B_and_1.5B": str(DEPLOYMENT_CALLS_PATH.relative_to(EXPERIMENT_DIR.parent.parent)),
            "7B": str(V3_RESULTS_PATH.relative_to(EXPERIMENT_DIR.parent.parent)),
        },
        "v3_p0_free_baselines": baselines,
        "sweep_parameters": {
            "draft_models": DRAFT_MODELS,
            "target_model": TARGET_MODEL,
            "draft_k": DRAFT_KS,
            "acceptance_alpha": ALPHAS,
            "kv_prefix_share": 0.5,
        },
        "best_decode_regime_config": best_long,
        "best_v3_short_regime_config": best_v3,
        "v3_short_output_sweep": v3_short_sweep,
        "long_decode_output_sweep": long_decode_sweep,
    }


def render_decision_md(results: dict[str, Any]) -> str:
    b = results["v3_p0_free_baselines"]
    best_long = results["best_decode_regime_config"]
    best_v3 = results["best_v3_short_regime_config"]

    lines = [
        "# Extraction Speculative v4 — Decision Brief",
        "",
        "> **Simulation Disclaimer**: All metrics below are from a **deterministic simulation calibrated to `v3` `P0/free` measurements** (`simulate_speculative.py`). They are **NOT** hardware GGUF execution measurements (`llama-speculative` and GGUF weights are absent in this VM). Use `run_speculative_llama.sh` on local GGUF hardware to validate empirically.",
        "",
        "## 1. Calibrated `v3` `P0/free` Baselines (n=60 calls/model)",
        "",
        "| Model | Mean Prompt Tokens | Mean Output Tokens | Mean CPU (s) | Mean Elapsed (s) | Calibrated TPOT (ms) | Calibrated Prefill (ms/tok) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for size in ("0.5B", "1.5B", "7B"):
        m = b[size]
        lines.append(
            f"| {size} | {m['mean_prompt_tokens']:.2f} | {m['mean_output_tokens']:.2f} | "
            f"{m['mean_cpu_s']:.2f} | {m['mean_elapsed_s']:.2f} | "
            f"{m['calibrated_tpot_s'] * 1000:.1f} | {m['calibrated_prefill_tok_s'] * 1000:.2f} |"
        )

    lines.extend(
        [
            "",
            "## 2. Long-Decode Regime (`output_tokens = 128`, `kv_prefix_share = 0.5`)",
            "",
            "| Draft | k | alpha | E[tok/step] | Spec Decode (ms) | Base Decode (ms) | Decode Speedup | Total Speedup |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for r in results["long_decode_output_sweep"]:
        lines.append(
            f"| {r['draft_model']}->7B | {r['draft_k']} | {r['acceptance_alpha']:.2f} | "
            f"{r['expected_tokens_per_step']:.2f} | {r['speculative_decode_ms']:.1f} | "
            f"{r['baseline_decode_ms']:.1f} | {r['decode_speedup']:.2f}x | {r['total_speedup']:.2f}x |"
        )

    lines.extend(
        [
            "",
            "## 3. `v3` Short-Output Regime (`output_tokens = 3`, `kv_prefix_share = 0.5`)",
            "",
            "| Draft | k | alpha | Spec Total (ms) | Base Total (ms) | Total Speedup | Regime |",
            "|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    for r in results["v3_short_output_sweep"]:
        lines.append(
            f"| {r['draft_model']}->7B | {r['draft_k']} | {r['acceptance_alpha']:.2f} | "
            f"{r['speculative_total_ms']:.1f} | {r['baseline_total_ms']:.1f} | "
            f"{r['total_speedup']:.2f}x | {r['regime']} |"
        )

    lines.extend(
        [
            "",
            "## 4. Decision & First-Principles Takeaway",
            "",
            f"- **Best Decode-Regime Configuration**: `{best_long['draft_model']}->7B` with `k={best_long['draft_k']}`, `alpha={best_long['acceptance_alpha']}` achieves **{best_long['decode_speedup']:.2f}x decode speedup** ({best_long['expected_tokens_per_step']:.2f} expected tokens/step) and **{best_long['total_speedup']:.2f}x total speedup** on 128-token outputs.",
            f"- **Best `v3` Short-Output Configuration**: `{best_v3['draft_model']}->7B` with `k={best_v3['draft_k']}`, `alpha={best_v3['acceptance_alpha']}` achieves **{best_v3['total_speedup']:.2f}x total speedup** on 3-token outputs, driven almost entirely by **KV-prefix sharing** (`kv_prefix_share=0.5`), because `v3` calls are **prefill-dominated** (508.5 prompt tokens vs 3 output tokens).",
            "- **Recommendation**: Enable KV-prefix reuse (`--cache-reuse 256`) unconditionally for extraction workloads. Pair `0.5B->7B` with `k=4..8` only when target outputs are multi-sentence or structured JSON (`>= 32` tokens), where decode latency exceeds prefill savings.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    results = run_sweep()
    (EXPERIMENT_DIR / "results.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8"
    )
    (EXPERIMENT_DIR / "decision.md").write_text(
        render_decision_md(results), encoding="utf-8"
    )
    print(
        f"[{results['simulation_mode']}] Wrote results.json ({len(results['long_decode_output_sweep'])} configs) "
        f"and decision.md. Best decode speedup: {results['best_decode_regime_config']['decode_speedup']:.2f}x"
    )


if __name__ == "__main__":
    main()
