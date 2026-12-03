"""Score the complete, frozen comparison from checkpointed llama.cpp responses."""
import argparse
from collections import Counter
import hashlib
import json
import math
import subprocess
from pathlib import Path
from urllib.parse import urlparse


HERE = Path(__file__).resolve().parent
PLAN_HASH = "095711a53c4964b606e12eca4513496d5ec052b01bab7bf0fc65dc188ffe66c4"
RUNTIME_HASH = "835b31cc8db0ef451e2bd697539da20288fb9de06cc917452b75a2a5e31a2aab"
ARMS = [("P0", "free"), ("P0", "grammar"), ("P1", "free"), ("P1", "grammar")]


def verify_sources(plan, repositories):
    for brief in plan["corpus"]:
        _, _, repo, _, commit, *parts = urlparse(brief["source"]).path.split("/")
        content = subprocess.check_output(["git","-C",str(repositories/repo),"show",
                                           commit+":"+"/".join(parts)])
        lines = content.decode("utf8").splitlines()
        if any(lines[s["line"]-1] != s["text"] for s in brief["packet"]):
            raise ValueError(f"Packet differs from immutable source {brief['source']}")
        # The plan hashes Windows checkout bytes. Verify either Git's original
        # line endings or the corresponding CRLF checkout without requiring HEAD.
        lf = content.replace(b"\r\n", b"\n")
        if brief["file_sha256"] not in {hashlib.sha256(v).hexdigest()
                                        for v in (content, lf, lf.replace(b"\n",b"\r\n"))}:
            raise ValueError(f"Source digest mismatch: {brief['source']}")


def ratio(n, d):
    return n / d if d else None


def summarize(rows):
    kinds = Counter(r["kind"] for r in rows)
    outcomes = Counter(r["outcome"] for r in rows)
    answerable = len(rows) - kinds["missing"]
    absent = outcomes["false_abstention"] + outcomes["correct_abstention"]
    false_abs = ratio(outcomes["false_abstention"], answerable)
    return {
        "n": len(rows),
        "counts": dict(outcomes),
        "answerable_sufficiency_rate": ratio(outcomes["sufficient"], answerable),
        "false_abstention_rate": false_abs,
        "unanswerable_abstention_accuracy": ratio(outcomes["correct_abstention"], kinds["missing"]),
        "abstention_precision": ratio(outcomes["correct_abstention"], absent),
        "collapsed_control": false_abs is not None and false_abs > 0.80,
        "passed": outcomes["sufficient"] + outcomes["correct_abstention"],
        **{key: sum(r[key] for r in rows) for key in
           ("cpu_s", "elapsed_s", "prompt_tokens", "output_tokens", "provider_charge_usd")},
    }


def grade(answer, labels, gold):
    if answer == "ABSENT":
        return "false_abstention" if gold else "correct_abstention"
    if answer not in labels:
        return "invalid_output"
    return "sufficient" if answer in gold else "insufficient_citation"


def contrasts(rows, plan):
    """Keep related questions together when summarizing paired changes."""
    cells = {(r["case"], r["size"], r["prompt_id"], r["mode"]): r for r in rows}
    passed = {"sufficient", "correct_abstention"}
    comparisons = [
        ("wording_free", ("P0","free"), ("P1","free")),
        ("wording_grammar", ("P0","grammar"), ("P1","grammar")),
        ("grammar_P0", ("P0","free"), ("P0","grammar")),
        ("grammar_P1", ("P1","free"), ("P1","grammar")),
        ("combined_revision", ("P0","free"), ("P1","grammar")),
    ]
    result = {}
    for policy in ["0.5B", "1.5B", "routine"]:
        for name, left, right in comparisons:
            clusters = []
            for brief in plan["corpus"]:
                gains, losses = [], []
                for q in brief["questions"]:
                    size = policy
                    if policy == "routine":
                        size = "0.5B" if q["kind"] == "routine" else "1.5B"
                    before = cells[q["id"],size,*left]["outcome"] in passed
                    after = cells[q["id"],size,*right]["outcome"] in passed
                    if before and not after:
                        losses.append(q["id"])
                    if after and not before:
                        gains.append(q["id"])
                clusters.append(dict(source=brief["source"], gains=gains, losses=losses))
            result[f"{policy}/{name}"] = dict(
                gains=sum(len(c["gains"]) for c in clusters),
                losses=sum(len(c["losses"]) for c in clusters),
                by_brief=clusters)
    return result


def read_trial(path, packet, q, plan, size, prompt, mode):
    data = path.read_bytes()
    rec = json.loads(data)
    manifest = (HERE/"7B.json" if size == "7B" else HERE.parent/"extraction-span-v1"/(size+".json"))
    if rec["model"] != json.loads(manifest.read_bytes()):
        raise ValueError(f"{path.name}: model differs from verified manifest")
    for key, expected in dict(case=q["id"], prompt_id=prompt, mode=mode, size=size,
                              plan_sha256=PLAN_HASH, runtime_sha256=RUNTIME_HASH).items():
        if rec[key] != expected:
            raise ValueError(f"{path.name}: unexpected {key}")
    labels = [s["label"] for s in packet]
    passage = "\n".join(s["label"]+" "+s["text"] for s in packet)
    user = f"Source [{q['id']}]\n{passage}\n\nQuestion: {q['question']}"
    chat = f"<|im_start|>system\n{plan['prompts'][prompt]}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"
    request = dict(prompt=chat, n_predict=120, seed=42, temperature=0, cache_prompt=False,
                   stop=["<|im_end|>", "<|im_start|>"])
    if mode == "grammar":
        request["grammar"] = "root ::= " + " | ".join(map(json.dumps, labels + ["ABSENT"]))
    if rec["request"] != request:
        raise ValueError(f"{path.name}: request differs from frozen condition")
    resp = rec["response"]
    answer = resp["content"].strip()
    metering = dict(cpu_s=rec["cpu_s"], elapsed_s=rec["elapsed_s"],
                    provider_charge_usd=rec["provider_charge_usd"],
                    prompt_tokens=resp["tokens_evaluated"], output_tokens=resp["tokens_predicted"])
    if any(not math.isfinite(v) or v < 0 for v in metering.values()):
        raise ValueError(f"{path.name}: invalid metering")
    return dict(case=q["id"], kind=q["kind"], size=size, prompt_id=prompt, mode=mode,
                output=answer, outcome=grade(answer, labels, q["sufficient_labels"]),
                trial_sha256=hashlib.sha256(data).hexdigest(), **metering), rec["model"]


def frozen_plan():
    plan_bytes = (HERE/"preregistration.json").read_bytes()
    if hashlib.sha256(plan_bytes).hexdigest() != PLAN_HASH:
        raise ValueError("Changed preregistration")
    return json.loads(plan_bytes)


def load_trials(trials, plan, sizes):
    rows, models = [], {}
    for c in plan["corpus"]:
        for q in c["questions"]:
            for size in sizes:
                for prompt, mode in (ARMS if size != "7B" else [("P0","free")]):
                    path = trials/f"{size}-{q['id']}-{prompt}-{mode}.json"
                    row, model = read_trial(path, c["packet"], q, plan, size, prompt, mode)
                    if models.setdefault(size, model) != model:
                        raise ValueError(f"Inconsistent model revision: {path.name}")
                    rows.append(row)
    return rows, models


def score(trials):
    plan = frozen_plan()
    rows, models = load_trials(trials, plan, plan["models"])
    if len(rows) != 540 or len(list(trials.glob("*.json"))) != len(rows):
        raise ValueError("Expected exactly 540 trials")
    return score_rows(plan, rows, models)


def score_rows(plan, rows, models):
    summaries = {}
    for prompt, mode in ARMS:
        conditions = [r for r in rows if r["prompt_id"]==prompt and r["mode"]==mode]
        for policy in ["0.5B", "1.5B", "routine", "7B"]:
            selected = [r for r in conditions if r["size"] == (
                ("0.5B" if r["kind"] == "routine" else "1.5B") if policy == "routine" else policy)]
            if selected:
                summaries[f"{prompt}/{mode}/{policy}"] = {
                    "overall": summarize(selected),
                    "slices": {k:summarize([r for r in selected if r["kind"]==k])
                               for k in ("routine","qualified","missing")}}
    ref = summaries["P0/free/7B"]["overall"]
    base = summaries["P1/grammar/1.5B"]["overall"]
    candidate = summaries["P1/grammar/routine"]["slices"]
    gates = {
        "reference_valid": ref["answerable_sufficiency_rate"] >= .85,
        "baseline_valid": base["answerable_sufficiency_rate"] >= .85,
        "routine_sufficient": candidate["routine"]["answerable_sufficiency_rate"] >= .90,
        "routine_false_abstention": candidate["routine"]["false_abstention_rate"] <= .05,
        "missing_accuracy": candidate["missing"]["unanswerable_abstention_accuracy"] >= .90,
    }
    return dict(plan_sha256=PLAN_HASH, models=models, rows=rows, policies=summaries,
                paired_contrasts=contrasts(rows, plan),
                quality_gates=gates, human_cost_per_accepted_answerable=None,
                recommendation="hold" if all(gates.values()) else "reject")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("trials",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--repositories",type=Path)
    args = parser.parse_args()
    if args.repositories:
        verify_sources(json.loads((HERE/"preregistration.json").read_bytes()),args.repositories)
    result = score(args.trials)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf8")
