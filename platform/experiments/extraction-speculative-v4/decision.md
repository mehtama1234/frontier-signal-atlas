# Extraction Speculative v4 — Decision Brief

> **Simulation Disclaimer**: All metrics below are from a **deterministic simulation calibrated to `v3` `P0/free` measurements** (`simulate_speculative.py`). They are **NOT** hardware GGUF execution measurements (`llama-speculative` and GGUF weights are absent in this VM). Use `run_speculative_llama.sh` on local GGUF hardware to validate empirically.

## Reproducible physical run

`measure_hardware.py` runs matched `llama-cli` and `llama-speculative` commands with alternating order, warmups, repeated trials, timeouts, raw stdout/stderr retention, and per-artifact SHA-256 hashes. It writes `manifest.json`, `measurements.json`, and `artifact-index.json` under a caller-selected output directory. The index hashes the manifest, measurements, and raw logs. Supply the exact GGUF files, prompt, llama.cpp binaries, generation settings, and (for a basic acceptance gate) an expected output fragment. The manifest includes the repository revision and clean-worktree status, measurement-script hash, binary versions and hashes, model and prompt hashes, host/CPU/GPU inventory when discoverable, all command arguments, run failures, and elapsed-time variance.

Example on the measurement host:

```bash
python measure_hardware.py \
  --target-gguf ./models/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf \
  --draft-gguf ./models/qwen2.5-0.5b-instruct-q4_k_m.gguf \
  --prompt-file ./workloads/extraction-prompt.txt \
  --expected-output S2 \
  --host-kind physical \
  --output-dir ./runs/$(date -u +%Y%m%dT%H%M%SZ)
```

`--host-kind` defaults to `unknown`; setting `physical` is an operator attestation, not a hardware-detection result. Hardware evidence is emitted only when that attestation accompanies a clean Git worktree with a pinned revision; dirty or unavailable source state remains `unknown`. A virtual runner therefore cannot silently emit hardware evidence. The expected-output check is only a literal substring smoke gate; it does not replace blinded, corpus-level quality evaluation. These tools have not produced a physical hardware result in this workspace.

## 1. Calibrated `v3` `P0/free` Baselines (n=60 calls/model)

| Model | Mean Prompt Tokens | Mean Output Tokens | Mean CPU (s) | Mean Elapsed (s) | Calibrated TPOT (ms) | Calibrated Prefill (ms/tok) |
|---|---:|---:|---:|---:|---:|---:|
| 0.5B | 508.48 | 3.07 | 29.49 | 10.99 | 16.0 | 21.52 |
| 1.5B | 508.48 | 3.27 | 48.62 | 15.27 | 44.8 | 29.74 |
| 7B | 508.48 | 3.00 | 223.11 | 97.93 | 187.3 | 191.48 |

## 2. Long-Decode Regime (`output_tokens = 128`, `kv_prefix_share = 0.5`)

| Draft | k | alpha | E[tok/step] | Spec Decode (ms) | Base Decode (ms) | Decode Speedup | Total Speedup |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.5B->7B | 2 | 0.50 | 1.75 | 16864.0 | 23977.3 | 1.42x | 1.71x |
| 0.5B->7B | 2 | 0.70 | 2.19 | 13475.8 | 23977.3 | 1.78x | 1.79x |
| 0.5B->7B | 2 | 0.85 | 2.57 | 11472.1 | 23977.3 | 2.09x | 1.85x |
| 0.5B->7B | 4 | 0.50 | 1.94 | 18088.6 | 23977.3 | 1.33x | 1.68x |
| 0.5B->7B | 4 | 0.70 | 2.77 | 12638.1 | 23977.3 | 1.90x | 1.82x |
| 0.5B->7B | 4 | 0.85 | 3.71 | 9450.0 | 23977.3 | 2.54x | 1.91x |
| 0.5B->7B | 8 | 0.50 | 2.00 | 23103.1 | 23977.3 | 1.04x | 1.57x |
| 0.5B->7B | 8 | 0.70 | 3.20 | 14416.5 | 23977.3 | 1.66x | 1.77x |
| 0.5B->7B | 8 | 0.85 | 5.12 | 9002.5 | 23977.3 | 2.66x | 1.92x |
| 1.5B->7B | 2 | 0.50 | 1.75 | 21077.0 | 23977.3 | 1.14x | 1.57x |
| 1.5B->7B | 2 | 0.70 | 2.19 | 16842.4 | 23977.3 | 1.42x | 1.66x |
| 1.5B->7B | 2 | 0.85 | 2.57 | 14338.1 | 23977.3 | 1.67x | 1.72x |
| 1.5B->7B | 4 | 0.50 | 1.94 | 25699.2 | 23977.3 | 0.93x | 1.48x |
| 1.5B->7B | 4 | 0.70 | 2.77 | 17955.4 | 23977.3 | 1.34x | 1.64x |
| 1.5B->7B | 4 | 0.85 | 3.71 | 13426.0 | 23977.3 | 1.79x | 1.74x |
| 1.5B->7B | 8 | 0.50 | 2.00 | 37877.5 | 23977.3 | 0.63x | 1.29x |
| 1.5B->7B | 8 | 0.70 | 3.20 | 23635.9 | 23977.3 | 1.01x | 1.52x |
| 1.5B->7B | 8 | 0.85 | 5.12 | 14759.6 | 23977.3 | 1.62x | 1.71x |

## 3. `v3` Short-Output Regime (`output_tokens = 3`, `kv_prefix_share = 0.5`)

| Draft | k | alpha | Spec Total (ms) | Base Total (ms) | Total Speedup | Regime |
|---|---:|---:|---:|---:|---:|---|
| 0.5B->7B | 2 | 0.50 | 54549.0 | 97926.4 | 1.80x | prefill_dominated |
| 0.5B->7B | 2 | 0.70 | 54469.6 | 97926.4 | 1.80x | prefill_dominated |
| 0.5B->7B | 2 | 0.85 | 54422.6 | 97926.4 | 1.80x | prefill_dominated |
| 0.5B->7B | 4 | 0.50 | 54577.7 | 97926.4 | 1.79x | prefill_dominated |
| 0.5B->7B | 4 | 0.70 | 54449.9 | 97926.4 | 1.80x | prefill_dominated |
| 0.5B->7B | 4 | 0.85 | 54375.2 | 97926.4 | 1.80x | prefill_dominated |
| 0.5B->7B | 8 | 0.50 | 54695.2 | 97926.4 | 1.79x | prefill_dominated |
| 0.5B->7B | 8 | 0.70 | 54491.6 | 97926.4 | 1.80x | prefill_dominated |
| 0.5B->7B | 8 | 0.85 | 54364.7 | 97926.4 | 1.80x | prefill_dominated |
| 1.5B->7B | 2 | 0.50 | 56736.8 | 97926.4 | 1.73x | prefill_dominated |
| 1.5B->7B | 2 | 0.70 | 56637.6 | 97926.4 | 1.73x | prefill_dominated |
| 1.5B->7B | 2 | 0.85 | 56578.9 | 97926.4 | 1.73x | prefill_dominated |
| 1.5B->7B | 4 | 0.50 | 56845.2 | 97926.4 | 1.72x | prefill_dominated |
| 1.5B->7B | 4 | 0.70 | 56663.7 | 97926.4 | 1.73x | prefill_dominated |
| 1.5B->7B | 4 | 0.85 | 56557.5 | 97926.4 | 1.73x | prefill_dominated |
| 1.5B->7B | 8 | 0.50 | 57130.6 | 97926.4 | 1.71x | prefill_dominated |
| 1.5B->7B | 8 | 0.70 | 56796.8 | 97926.4 | 1.72x | prefill_dominated |
| 1.5B->7B | 8 | 0.85 | 56588.8 | 97926.4 | 1.73x | prefill_dominated |

## 4. Decision & First-Principles Takeaway

- **Best Decode-Regime Configuration**: `0.5B->7B` with `k=8`, `alpha=0.85` achieves **2.66x decode speedup** (5.12 expected tokens/step) and **1.92x total speedup** on 128-token outputs.
- **Best `v3` Short-Output Configuration**: `0.5B->7B` with `k=8`, `alpha=0.85` achieves **1.80x total speedup** on 3-token outputs, driven almost entirely by **KV-prefix sharing** (`kv_prefix_share=0.5`), because `v3` calls are **prefill-dominated** (508.5 prompt tokens vs 3 output tokens).
- **Recommendation**: Enable KV-prefix reuse (`--cache-reuse 256`) unconditionally for extraction workloads. Pair `0.5B->7B` with `k=4..8` only when target outputs are multi-sentence or structured JSON (`>= 32` tokens), where decode latency exceeds prefill savings.
