"""Re-grade the published outputs against the frozen questions and compare every summary."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from score import ARMS, HERE, PLAN_HASH, grade, score_rows


def verify(result):
    plan_bytes = (HERE / "preregistration.json").read_bytes()
    if hashlib.sha256(plan_bytes).hexdigest() != PLAN_HASH:
        raise ValueError("Preregistration digest mismatch")
    plan = json.loads(plan_bytes)
    rows = result["rows"]
    expected = {}
    for brief in plan["corpus"]:
        labels = [span["label"] for span in brief["packet"]]
        for q in brief["questions"]:
            for size in plan["models"]:
                for prompt, mode in (ARMS if size != "7B" else [("P0", "free")]):
                    expected[q["id"], size, prompt, mode] = (q, labels)
    models = {}
    for size in plan["models"]:
        directory = HERE if size == "7B" else HERE.parent / "extraction-span-v1"
        models[size] = json.loads((directory / (size + ".json")).read_bytes())
    for row in rows:
        key = tuple(row[field] for field in ("case", "size", "prompt_id", "mode"))
        if key not in expected:
            raise ValueError(f"Unexpected or duplicate trial {key}")
        q, labels = expected.pop(key)
        if row["kind"] != q["kind"] or row["outcome"] != grade(row["output"], labels, q["sufficient_labels"]):
            raise ValueError(f"Incorrect grade or slice for {key}")
        for field in ("cpu_s", "elapsed_s", "prompt_tokens", "output_tokens", "provider_charge_usd"):
            if not math.isfinite(row[field]) or row[field] < 0:
                raise ValueError(f"Invalid {field} for {key}")
        digest = row["trial_sha256"]
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"Malformed raw trial digest for {key}")
    if expected or score_rows(plan, rows, models) != result:
        raise ValueError("Incomplete trials or inconsistent published results")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    verify(json.loads(args.results.read_bytes()))
    print("Verified all 540 published outputs, paired contrasts, metrics and quality gates.")
