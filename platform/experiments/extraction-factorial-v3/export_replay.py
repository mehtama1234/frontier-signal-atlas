"""Build the primary release-comparison input from the validated factorial results."""
import argparse
import hashlib
import json
from pathlib import Path

from score import HERE, PLAN_HASH


def export(results, results_sha256):
    plan = json.loads((HERE/"preregistration.json").read_bytes())
    if results["plan_sha256"] != PLAN_HASH or len(results["rows"]) != 540:
        raise ValueError("Score the complete frozen factorial first")
    measurements = {(r["case"],r["size"]):r for r in results["rows"]
                    if (r["prompt_id"],r["mode"]) == ("P1","grammar")}
    cases = []
    for brief in plan["corpus"]:
        lines = {s["label"]:s["text"] for s in brief["packet"]}
        for q in brief["questions"]:
            gold = q["sufficient_labels"]
            if len(gold)>1:
                raise ValueError("This replay format takes one sufficient selection per case")
            case = dict(id=q["id"],kind={"routine":"single_source","qualified":"contested",
                        "missing":"insufficient"}[q["kind"]],question=q["question"],
                        source=brief["source"],passage="\n".join(k+" "+v for k,v in lines.items()),
                        span_key=dict(lines=lines, source_lines={s["label"]:s["line"] for s in brief["packet"]},
                                      sufficient_line=gold[0] if gold else None),
                        required_terms=gold or ["ABSENT"])
            for size, key in [("0.5B","cheap"),("1.5B","deep")]:
                r=measurements[q["id"],size]
                case[key]=dict(text=r["output"],citation=brief["source"],
                               charge_usd=r["provider_charge_usd"],review_minutes=0,attempts=1,
                               cpu_seconds=r["cpu_s"],elapsed_seconds=r["elapsed_s"])
            cases.append(case)
    def model(size):
        m=results["models"][size]
        return f"{m['repo']} @ {m['revision']} / Q4_K_M"
    ref=results["policies"]["P0/free/7B"]["overall"]
    control=dict(plan_sha256=PLAN_HASH,results_sha256=results_sha256,
                 reference_model=model("7B"),reference_sufficient=ref["counts"].get("sufficient",0))
    return dict(origin="team",scope="routine",dataset="Factorial v3 P1/grammar · "+PLAN_HASH,
                factorial_control=control,
                cost_scope="provider_fees_only",reviewer_hourly_usd=0,
                baseline_model=model("1.5B"), cheaper_model=model("0.5B"), cases=cases)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("results",type=Path)
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    data=args.results.read_bytes()
    args.output.write_text(json.dumps(export(json.loads(data),hashlib.sha256(data).hexdigest()),
                                     indent=2,ensure_ascii=False),encoding="utf8")
