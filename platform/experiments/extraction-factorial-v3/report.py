"""Render a decision memo from a verified, complete factorial run."""
import argparse
import json
from pathlib import Path

from score import HERE
from verify_results import verify


def render(result):
    verify(result)
    plan = json.loads((HERE / "preregistration.json").read_bytes())
    policies = result["policies"]
    candidate = policies["P1/grammar/routine"]["overall"]
    baseline = policies["P1/grammar/1.5B"]["overall"]
    machine = result["recommendation"]
    lines = [
        "# Should routine research extraction use the smaller model?",
        "",
        f"**Machine recommendation: {machine}.** Human review and pricing are pending.",
        "",
        f"The candidate passed {candidate['passed']}/60 questions and used {candidate['cpu_s']:.1f} CPU seconds. "
        f"The 1.5B baseline passed {baseline['passed']}/60 and used {baseline['cpu_s']:.1f} CPU seconds.",
        "",
        "Each of 20 commit-pinned briefs contributed one routine, one qualified and one missing-answer question. "
        "The routed policy selected 0.5B on routine questions and 1.5B otherwise. "
        "Its totals reuse those measured calls. Elapsed time reflects a shared local machine.",
        "",
        "## Frozen quality gates",
        "",
        "| Gate | Result |",
        "| --- | --- |",
    ]
    for gate, passed in result["quality_gates"].items():
        lines.append(f"| {gate} | {'Pass' if passed else 'Fail'} |")
    lines.extend(["", "## Model and policy results", "",
        "| Prompt / decoding / model or route | Sufficient / 40 answerable | False abstentions / 40 | Correct abstentions / 20 missing | CPU seconds | Elapsed seconds |",
        "| --- | ---: | ---: | ---: | ---: | ---: |"])
    for name, policy in policies.items():
        m = policy["overall"]
        counts = m["counts"]
        lines.append(f"| {name} | {counts.get('sufficient', 0)} | {counts.get('false_abstention', 0)} | "
                     f"{counts.get('correct_abstention', 0)} | {m['cpu_s']:.1f} | {m['elapsed_s']:.1f} |")
    lines.extend(["", "## What changed on routine questions?", "",
        "All four rows use the same 20 routine questions and the same smaller model. "
        "P1 changes both the wording and the example. The experiment estimates their combined effect.",
        "",
        "| Instruction | Decoding | Sufficient / 20 | False abstentions / 20 | Insufficient selections / 20 | Invalid outputs / 20 |",
        "| --- | --- | ---: | ---: | ---: | ---: |"])
    for prompt in ("P0", "P1"):
        for mode in ("free", "grammar"):
            counts = policies[f"{prompt}/{mode}/0.5B"]["slices"]["routine"]["counts"]
            lines.append(f"| {prompt} | {mode} | {counts.get('sufficient', 0)} | "
                         f"{counts.get('false_abstention', 0)} | {counts.get('insufficient_citation', 0)} | "
                         f"{counts.get('invalid_output', 0)} |")
    lines.extend(["", "## Paired effects on the routed policy", "",
        "| Change | Failed to passed | Passed to failed | Briefs with any changed result / 20 |",
        "| --- | ---: | ---: | ---: |"])
    for name, contrast in result["paired_contrasts"].items():
        if name.startswith("routine/"):
            changed = sum(bool(c["gains"] or c["losses"]) for c in contrast["by_brief"])
            lines.append(f"| {name.split('/')[1]} | {contrast['gains']} | {contrast['losses']} | {changed} |")
    cells = {(r["case"], r["size"], r["prompt_id"], r["mode"]): r for r in result["rows"]}
    failures = []
    for brief in plan["corpus"]:
        for q in brief["questions"]:
            size = "0.5B" if q["kind"] == "routine" else "1.5B"
            selected = cells[q["id"], size, "P1", "grammar"]
            if selected["outcome"] in {"sufficient", "correct_abstention"}:
                continue
            deep = cells[q["id"], "1.5B", "P1", "grammar"]
            ref = cells[q["id"], "7B", "P0", "free"]
            failures.append((deep["outcome"] == "sufficient", ref["outcome"] == "sufficient",
                             brief, q, selected, deep, ref))
    lines.extend(["", "## Failure cases", ""])
    failures.sort(key=lambda f: (not f[0], not f[1], f[3]["id"]))
    if not failures:
        lines.append("No routed failures occurred on the frozen questions.")
    for _, _, brief, q, selected, deep, ref in failures:
        lines.extend([f"### {q['id']} · {q['kind']}", "", q["question"], "",
                      f"Routed selection {selected['output']!r} ({selected['outcome']}). "
                      f"Baseline {deep['output']!r} ({deep['outcome']}). "
                      f"7B control {ref['output']!r} ({ref['outcome']}).", ""])
        gold = [s for s in brief["packet"] if s["label"] in q["sufficient_labels"]]
        for span in gold:
            lines.extend([f"> {span['text']}", "", f"[Source line {span['line']}]({brief['source']}#L{span['line']})", ""])
        if not gold:
            lines.extend([f"The frozen packet contains no sufficient span. [Pinned brief]({brief['source']})", ""])
    lines.extend(["## Human review and cost", "",
                  "The recorded provider charge was zero for local inference. CPU use, reviewer time, "
                  "correction and escalation belong in the priced review receipt. "
                  "Cost per human-accepted answerable question remains unknown until that review.", ""])
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(render(json.loads(args.results.read_bytes())), encoding="utf8")
