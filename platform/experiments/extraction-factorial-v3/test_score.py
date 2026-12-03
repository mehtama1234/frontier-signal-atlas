from score import grade, summarize
from review_cost import calculate


def test_membership_is_insufficient_and_abstention_is_conditional():
    labels = ["S1", "S2"]
    assert grade("S2", labels, ["S1"]) == "insufficient_citation"
    assert grade("ABSENT", labels, ["S1"]) == "false_abstention"
    assert grade("ABSENT", labels, []) == "correct_abstention"
    assert grade("S3", labels, []) == "invalid_output"
    assert grade("S1", labels, ["S1"]) == "sufficient"


def test_a_blanket_abstainer_cannot_pass_the_control_floor():
    def row(kind, outcome):
        return dict(kind=kind, outcome=outcome, cpu_s=1, elapsed_s=1,
                    prompt_tokens=25, output_tokens=1, provider_charge_usd=0)
    summary = summarize([row("routine","false_abstention"),
                         row("qualified","false_abstention"),
                         row("missing","correct_abstention")])
    assert summary["collapsed_control"]
    assert summary["answerable_sufficiency_rate"] == 0
    assert summary["unanswerable_abstention_accuracy"] == 1
    assert summary["abstention_precision"] == 1 / 3
    assert summary["passed"] == 1


def test_total_cost_counts_failed_work_and_requires_measured_fallback():
    outputs = dict(baseline=dict(charge_usd=0,cpu_seconds=2),
                   candidate=dict(charge_usd=0,cpu_seconds=1))
    run = dict(id="r", evidence=dict(rows=[dict(id=k,**outputs) for k in ["a","b","c"]]))
    def judgment(case, policy, accepted):
        return dict(case=case,policy=policy,accepted_answerable=accepted,resolution="accept",
                    verify_seconds=10,correct_seconds=0,escalate_seconds=0)
    receipt = dict(run_id="r",session_id="s",reviewer="fixture",
                   judgments=[judgment("a","candidate",True),judgment("b","candidate",False),
                              judgment("c","baseline",False)])
    receipt["judgments"][1].update(resolution="unresolved",escalate_seconds=4)
    result = calculate(run,receipt,36,3.6)["policies"]
    assert result["candidate"]["cost_per_accepted_answerable"] is None
    receipt["judgments"][1]["fallback_cost_usd"]=0.008
    result = calculate(run,receipt,36,3.6)["policies"]
    assert abs(result["candidate"]["cost_per_accepted_answerable"] - 0.25)<1e-10
    assert result["baseline"]["cost_per_accepted_answerable"] is None


def abstention_fixture():
    import json
    from score import HERE, ARMS, score_rows

    plan = json.loads((HERE / "preregistration.json").read_bytes())
    models = {}
    rows = []
    for size in plan["models"]:
        folder = HERE if size == "7B" else HERE.parent / "extraction-span-v1"
        models[size] = json.loads((folder / (size + ".json")).read_bytes())
        for brief in plan["corpus"]:
            for q in brief["questions"]:
                for prompt, mode in ARMS if size != "7B" else [("P0", "free")]:
                    rows.append(dict(case=q["id"], kind=q["kind"], size=size,
                                     prompt_id=prompt, mode=mode, output="ABSENT",
                                     outcome="false_abstention" if q["sufficient_labels"] else "correct_abstention",
                                     trial_sha256="a"*64, cpu_s=2, elapsed_s=1,
                                     provider_charge_usd=0, prompt_tokens=25, output_tokens=1))
    return score_rows(plan, rows, models)


def test_published_results_are_regraded_and_complete():
    import pytest
    from report import render
    from verify_results import verify

    result = abstention_fixture()
    rows = result["rows"]
    assert "F01-1" in render(result)
    result["quality_gates"]["reference_valid"] = True
    with pytest.raises(ValueError):
        verify(result)
    result["quality_gates"]["reference_valid"] = False
    rows[0]["outcome"] = "sufficient"
    with pytest.raises(ValueError):
        verify(result)
    rows.pop(0)
    with pytest.raises(ValueError):
        verify(result)


def test_runtime_sessions_separate_loads_and_finished_calls():
    from server_starts import summarize_server_log
    log = [
        "0.04.127.406 I srv load_model: loading model 'local'",
        "0.24.825.482 I srv server_on_li: listening on loopback",
        "0.42.500.000 I slot release: id  0 | task 1 | stop processing: n_tokens = 22",
        "0.00.320.725 I srv load_model: loading model 'local'",
        "0.02.493.583 I srv server_on_li: listening on loopback",
    ]
    sessions = summarize_server_log(log)
    assert [s["responses"] for s in sessions] == [1, 0]
    assert [s["load_to_ready_s"] for s in sessions] == [20.698076, 2.172858]
