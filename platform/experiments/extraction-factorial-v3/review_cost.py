"""Calculate sample economics using a completed human receipt and documented rates."""
import argparse
import json
import math
from pathlib import Path


def calculate(run, receipt, hourly_wage, cpu_hour_price):
    if run["id"] != receipt["run_id"]:
        raise ValueError("Review receipt and comparison differ")
    rows = {r["id"]:r for r in run["evidence"]["rows"]}
    judgments = receipt["judgments"]
    if len(rows) != len(judgments) or {j["case"] for j in judgments} != set(rows):
        raise ValueError("Receipt must cover each case exactly once")
    if any(rate is not None and (not math.isfinite(rate) or rate < 0)
           for rate in (hourly_wage,cpu_hour_price)):
        raise ValueError("Rates must be finite and nonnegative")
    totals = {}
    for policy in ("baseline","candidate"):
        selected=[j for j in judgments if j["policy"]==policy]
        output=[rows[j["case"]][policy] for j in selected]
        seconds={phase:sum(j[f"{phase}_seconds"] for j in selected)
                 for phase in ("verify","correct","escalate")}
        accepted=sum(j["accepted_answerable"] for j in selected)
        fees=sum(o["charge_usd"] for o in output)
        cpu=sum(o["cpu_seconds"] for o in output)
        labor=sum(seconds.values())*hourly_wage/3600 if hourly_wage is not None else None
        compute=fees + cpu*cpu_hour_price/3600 if cpu_hour_price is not None else None
        # The review UI records human escalation. A separate model fallback has
        # no automatic meter in this protocol; do not assume its cost is zero.
        escalations=[j for j in selected if j["escalate_seconds"]>0]
        fallback_unknown=any(j.get("fallback_cost_usd") is None for j in escalations)
        fallback=None if fallback_unknown else sum(j["fallback_cost_usd"] for j in escalations)
        cost=(labor+compute+fallback if labor is not None and compute is not None and fallback is not None else None)
        totals[policy]=dict(items=len(selected),human_seconds=seconds,
                            human_accepted_answerable=accepted,provider_fees=fees,cpu_seconds=cpu,
                            labor_usd=labor,compute_usd=compute,unmetered_escalation=fallback_unknown,fallback_usd=fallback,
                            total_usd=cost,cost_per_accepted_answerable=cost/accepted if accepted and cost is not None else None)
    return dict(reviewer=receipt["reviewer"],run_id=run["id"],session_id=receipt["session_id"],
                hourly_wage_usd=hourly_wage,cpu_hour_usd=cpu_hour_price,policies=totals)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("run",type=Path)
    cli.add_argument("receipt",type=Path)
    cli.add_argument("--hourly-wage",type=float)
    cli.add_argument("--cpu-hour-price",type=float)
    args=cli.parse_args()
    print(json.dumps(calculate(json.loads(args.run.read_bytes()),json.loads(args.receipt.read_bytes()),
                               args.hourly_wage,args.cpu_hour_price),indent=2))
