"""Score the frozen comparison and export a replay suitable for the decision desk."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse

from run import PLAN, PINS

DIGEST = "c97fdbc7cf98b1aebb493b82fabfd3b041b22b55aacfd502e35b804f31386432"


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def verify_sources(repositories):
    plan = json.loads(PLAN.read_bytes())
    for case in plan["cases"]:
        _, _, repository, _, _, *relative = urlparse(case["source"]).path.split("/")
        source = repositories.joinpath(repository, *relative).read_bytes()
        if hashlib.sha256(source).hexdigest() != case["sha256"]:
            raise ValueError(f"Changed source for {case['id']}")
        lines = source.decode("utf-8").splitlines()
        for span in case["spans"]:
            if lines[span["line"] - 1] != span["text"]:
                raise ValueError(f"Changed numbered line for {case['id']}")


def score(trials, output):
    assert hashlib.sha256(PLAN.read_bytes()).hexdigest() == DIGEST
    plan = json.loads(PLAN.read_bytes())
    output.mkdir(parents=True, exist_ok=True)
    bundled = None
    if trials.is_file():
        records = json.loads(trials.read_bytes())
        bundled = {(r["model"]["sha256"], r["case"], r["arm"]): r for r in records}
        if len(records) != 24 or len(bundled) != 24:
            raise ValueError("Expected 24 unique paired calls")
    rows, cases, raw = [], [], []
    for case in plan["cases"]:
        lines = {f"L{s['line']}": s["text"] for s in case["spans"]}
        expected = (
            f"L{case['gold_line']}" if case["gold_line"] is not None else "ABSENT"
        )
        passage = "\n".join(f"{key} {value}" for key, value in lines.items())
        item = {
            k: case[k] for k in ("id", "question", "source", "kind", "required_terms")
        }
        item.update(
            passage=passage,
            span_key=dict(
                lines=lines, sufficient_line=None if expected == "ABSENT" else expected
            ),
        )
        for size in plan["models"]:
            for arm in plan["arms"]:
                rec = (
                    bundled[(PINS[size], case["id"], arm)]
                    if bundled is not None
                    else json.loads(
                        (trials / f"{size}-{case['id']}-{arm}.json").read_bytes()
                    )
                )
                assert (
                    rec["case"],
                    rec["arm"],
                    rec["model"]["sha256"],
                    rec["plan_sha256"],
                ) == (case["id"], arm, PINS[size], DIGEST)
                system = plan["baseline_prompt" if arm == "legacy" else "span_prompt"]
                prompt = f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\nSource [{case['id']}]\n{passage}\n\nQuestion: {case['question']}<|im_end|>\n<|im_start|>assistant\n"
                assert rec["request"]["prompt"] == prompt
                raw.append(rec)
                resp = rec["response"]
                answer = resp["content"].strip()
                passed = (
                    answer == expected
                    if arm == "span"
                    else (
                        all(
                            t.casefold() in answer.casefold()
                            for t in case["required_terms"]
                        )
                        and answer.endswith(f"[{case['id']}]")
                    )
                )
                rows.append(
                    dict(
                        case=case["id"],
                        kind=case["kind"],
                        arm=arm,
                        model=size,
                        answer=answer,
                        expected=expected,
                        passed=passed,
                        selected_line=lines.get(answer) if arm == "span" else None,
                        cpu_s=rec["cpu_s"],
                        elapsed_s=rec["elapsed_s"],
                        prompt_tokens=resp["tokens_evaluated"],
                        output_tokens=resp["tokens_predicted"],
                        provider_usd=rec["provider_charge_usd"],
                    )
                )
                if arm == "span":
                    item["deep" if size == "1.5B" else "cheap"] = dict(
                        text=answer,
                        citation=case["source"],
                        charge_usd=rec["provider_charge_usd"],
                        attempts=1,
                        review_minutes=0,
                        cpu_seconds=rec["cpu_s"],
                        elapsed_seconds=rec["elapsed_s"],
                    )
        cases.append(item)
    totals = []
    for arm in plan["arms"]:
        for policy in ("baseline", "routine", "all-cheap"):
            selected = [
                r
                for r in rows
                if r["arm"] == arm
                and r["model"]
                == (
                    "0.5B"
                    if policy == "all-cheap"
                    or (policy == "routine" and r["kind"] == "single_source")
                    else "1.5B"
                )
            ]
            totals.append(
                dict(
                    arm=arm,
                    policy=policy,
                    passed=sum(r["passed"] for r in selected),
                    by_slice={
                        k: sum(r["passed"] for r in selected if r["kind"] == k)
                        for k in sorted({r["kind"] for r in selected})
                    },
                    **{
                        k: sum(r[k] for r in selected)
                        for k in (
                            "cpu_s",
                            "elapsed_s",
                            "prompt_tokens",
                            "output_tokens",
                            "provider_usd",
                        )
                    },
                )
            )
    models = {r["model"]["sha256"]: r["model"] for r in raw}

    def label(size):
        m = models[PINS[size]]
        return f"{m['repo']} @ {m['revision']} · Q4_K_M"

    write(
        output / "desk-replay.json",
        dict(
            origin="team",
            scope="routine",
            cost_scope="provider_fees_only",
            reviewer_hourly_usd=0,
            baseline_model=label("1.5B"),
            cheaper_model=label("0.5B"),
            dataset="Held-out repository spans · preregistration " + DIGEST,
            cases=cases,
        ),
    )
    write(output / "raw-trials.json", raw)
    write(
        output / "results.json",
        dict(preregistration_sha256=DIGEST, measurements=rows, totals=totals),
    )
    print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("trials", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--repositories", type=Path, help="Directory of original repository checkouts")
    args = cli.parse_args()
    if args.repositories:
        verify_sources(args.repositories)
    score(args.trials, args.output)
