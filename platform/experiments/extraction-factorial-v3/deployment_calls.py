"""Capture or check the two deployment models independently of the slower reference."""
import argparse
import json
from pathlib import Path

from score import frozen_plan, load_trials, summarize
from verify_results import verify, verify_rows

MODELS = ("0.5B", "1.5B")


def check(rows, final_results=None):
    verify_rows(frozen_plan(), MODELS, rows)
    if final_results is not None:
        verify(final_results)
        final = [r for r in final_results["rows"] if r["size"] in MODELS]
        if rows != final:
            raise ValueError("Deployment measurements changed between publications")
    primary = [r for r in rows if r["prompt_id"] == "P1" and r["mode"] == "grammar"]
    return {
        "baseline": summarize([r for r in primary if r["size"] == "1.5B"]),
        "candidate": summarize([r for r in primary
                                if r["size"] == ("0.5B" if r["kind"] == "routine" else "1.5B")]),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("measurements", type=Path, help="One normalized trial per JSON line")
    cli.add_argument("--capture-from", type=Path, metavar="TRIAL_DIRECTORY")
    cli.add_argument("--compare-with", type=Path, metavar="FINAL_RESULTS")
    args = cli.parse_args()
    if args.capture_from:
        rows, _ = load_trials(args.capture_from, frozen_plan(), MODELS)
    else:
        rows = [json.loads(line) for line in args.measurements.read_bytes().splitlines()]
    final = json.loads(args.compare_with.read_bytes()) if args.compare_with else None
    summary = check(rows, final)
    if args.capture_from:
        data = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows).encode()
        if args.measurements.exists() and args.measurements.read_bytes() != data:
            raise ValueError("Existing published measurements differ")
        if not args.measurements.exists():
            args.measurements.write_bytes(data)
    print(json.dumps(summary, indent=2))
