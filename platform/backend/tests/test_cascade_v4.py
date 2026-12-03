import importlib.util
import json
from pathlib import Path

import pytest

from app.routers.decisions import Replay


CASCADE_DIR = (
    Path(__file__).resolve().parents[2] / "experiments" / "extraction-cascade-v4"
)


def _load_run_cascade():
    spec = importlib.util.spec_from_file_location(
        "run_cascade_v4", CASCADE_DIR / "run_cascade.py"
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_run_cascade_determinism_and_committed_artifacts():
    mod = _load_run_cascade()
    res1, replay1, md1 = mod.run_cascade()
    res2, replay2, md2 = mod.run_cascade()
    assert res1 == res2
    assert replay1 == replay2
    assert md1 == md2

    committed_res = json.loads((CASCADE_DIR / "results.json").read_text(encoding="utf8"))
    committed_replay = json.loads(
        (CASCADE_DIR / "desk-replay.json").read_text(encoding="utf8")
    )
    committed_md = (CASCADE_DIR / "decision.md").read_text(encoding="utf8")
    assert res1 == committed_res
    assert replay1 == committed_replay
    assert md1 == committed_md


def test_verifier_gate_zero_gold_label_rules():
    mod = _load_run_cascade()
    gate = mod.VerifierGate
    packet = {
        "S1": "GPU kernel fusion merges elementwise chains into single SRAM passes.",
        "S2": "A warehouse picker walks back to the loading dock with one box.",
    }

    esc, reason, _ = gate.evaluate("What does GPU kernel fusion merge?", "CuTe-DSL", packet)
    assert esc is True and reason == "invalid_format"

    esc, reason, _ = gate.evaluate("What does GPU kernel fusion merge?", "S2", packet)
    assert esc is True and reason == "zero_lexical_support"

    esc, reason, _ = gate.evaluate("What does GPU kernel fusion merge?", "S1", packet)
    assert esc is False and reason == "supported_citation"

    esc, reason, _ = gate.evaluate(
        "How many engineers worked on the team?", "ABSENT", packet
    )
    assert esc is False and reason == "abstention_plausible"

    esc, reason, _ = gate.evaluate(
        "Does GPU kernel fusion merge elementwise chains into single SRAM passes?",
        "ABSENT",
        packet,
    )
    assert esc is True and reason == "implausible_abstention"


def test_results_json_consistency():
    res = json.loads((CASCADE_DIR / "results.json").read_text(encoding="utf8"))
    assert res["v3_deployment_calls_count"] == 480
    assert res["all_gates_passed"] is True

    p7 = res["policies"]["P0/free/7B"]["overall"]
    p15 = res["policies"]["P0/free/1.5B"]["overall"]
    pc = res["policies"]["verified_cascade_v4"]["overall"]
    po = res["policies"]["oracle_cascade_upper_bound"]["overall"]

    assert p7["n"] == 60
    assert p7["cpu_s"] == pytest.approx(13386.765625)
    assert p7["answerable_sufficiency_rate"] == pytest.approx(38 / 40)
    assert p7["unanswerable_abstention_accuracy"] == pytest.approx(19 / 20)

    assert p15["cpu_s"] == pytest.approx(2916.9375)
    assert p15["answerable_sufficiency_rate"] == pytest.approx(31 / 40)
    assert p15["unanswerable_abstention_accuracy"] == pytest.approx(19 / 20)

    assert pc["escalated"] == 10
    assert pc["escalation_rate"] == pytest.approx(10 / 60)
    assert pc["answerable_sufficiency_rate"] == pytest.approx(1.0)
    assert pc["unanswerable_abstention_accuracy"] == pytest.approx(19 / 20)
    assert pc["passed"] == 59
    assert pc["cpu_s"] == pytest.approx(5042.84375)
    assert pc["cpu_savings_vs_7b_pct"] == pytest.approx(
        (13386.765625 - 5042.84375) / 13386.765625 * 100.0
    )

    assert po["passed"] == pc["passed"]
    assert po["cpu_s"] == pytest.approx(pc["cpu_s"])

    # Verify per-row cpu_s sums exactly to overall cpu_s
    assert sum(r["cpu_s"] for r in res["rows"]) == pytest.approx(pc["cpu_s"])
    assert sum(1 for r in res["rows"] if r["escalated"]) == 10


def test_desk_replay_validates_and_replays(client):
    raw = (CASCADE_DIR / "desk-replay.json").read_bytes()
    parsed = Replay.model_validate_json(raw)
    assert len(parsed.cases) == 60

    resp = client.post(
        "/api/v1/decisions/extraction/runs", json=json.loads(raw)
    )
    assert resp.status_code == 201
    evidence = resp.json()["evidence"]
    policies = evidence["summary"]["policies"]
    assert policies["baseline"]["accepted"] == 57
    assert policies["candidate"]["accepted"] == 59
    assert policies["candidate"]["by_slice"] == {
        "single_source": 20,
        "contested": 20,
        "insufficient": 19,
    }
    assert evidence["assessment"]["case_id"] == "F16-3"
