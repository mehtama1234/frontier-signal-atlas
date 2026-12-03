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
