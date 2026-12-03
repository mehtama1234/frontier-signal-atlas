import importlib.util
import json
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = REPO_ROOT / "experiments" / "extraction-speculative-v4"


def _load_simulator():
    spec = importlib.util.spec_from_file_location(
        "simulate_speculative", EXP_DIR / "simulate_speculative.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_simulator_sweep_and_artifacts():
    sim = _load_simulator()
    res = sim.run_sweep()

    assert res["simulation_mode"] == "deterministic_v3_calibrated"
    assert res["hardware_execution"] is False
    assert "NOT hardware GGUF execution" in res["disclaimer"]

    baselines = res["v3_p0_free_baselines"]
    assert set(baselines.keys()) == {"0.5B", "1.5B", "7B"}
    assert baselines["0.5B"]["mean_prompt_tokens"] == pytest.approx(508.4833, abs=0.01)
    assert baselines["7B"]["mean_elapsed_s"] == pytest.approx(97.9262, abs=0.01)

    assert len(res["long_decode_output_sweep"]) == 18
    assert len(res["v3_short_output_sweep"]) == 18
    assert all(r["regime"] == "prefill_dominated" for r in res["v3_short_output_sweep"])

    # Determinism check
    assert res == sim.run_sweep()

    results_json = json.loads((EXP_DIR / "results.json").read_text(encoding="utf-8"))
    assert results_json["best_decode_regime_config"]["draft_model"] == "0.5B"
    assert results_json["best_decode_regime_config"]["decode_speedup"] > 2.0

    decision_md = (EXP_DIR / "decision.md").read_text(encoding="utf-8")
    assert "deterministic simulation calibrated to `v3` `P0/free` measurements" in decision_md
    assert "run_speculative_llama.sh" in decision_md


def test_speculative_endpoint(client):
    url = "/api/v1/fabric/speculative/simulate"

    base = client.post(url, json={}).json()
    assert base["simulation_mode"] == "deterministic_v3_calibrated"
    assert base["hardware_execution"] is False
    assert base["draft_model"] == "0.5B"
    assert base["target_model"] == "7B"
    assert base["expected_tokens_per_step"] == pytest.approx(2.7737, abs=0.01)
    assert base["decode_speedup"] > 1.5

    # Higher acceptance rate increases expected tokens/step and decode speedup
    high_alpha = client.post(url, json={"acceptance_alpha": 0.85, "draft_k": 8}).json()
    assert high_alpha["expected_tokens_per_step"] > base["expected_tokens_per_step"]
    assert high_alpha["decode_speedup"] > base["decode_speedup"]

    # Higher KV prefix share reduces speculative prefill latency
    high_kv = client.post(url, json={"kv_prefix_share": 0.8}).json()
    assert high_kv["speculative_prefill_ms"] < base["speculative_prefill_ms"]

    # 1.5B draft model is supported and slower per draft step than 0.5B
    draft_15b = client.post(url, json={"draft_model": "1.5B"}).json()
    assert draft_15b["decode_speedup"] < base["decode_speedup"]

    # Short v3-like output is prefill-dominated
    short_v3 = client.post(url, json={"prompt_tokens": 508, "output_tokens": 3}).json()
    assert short_v3["regime"] == "prefill_dominated"

    # Validation checks
    assert client.post(url, json={"draft_k": 0}).status_code == 422
    assert client.post(url, json={"acceptance_alpha": 1.2}).status_code == 422
    assert client.post(url, json={"draft_model": "99B"}).status_code == 422
