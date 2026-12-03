from score import grade, summarize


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
