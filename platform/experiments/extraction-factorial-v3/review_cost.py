"""Compute costs from an exported run and a completed blind receipt."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.services.review_economics import calculate


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("run",type=Path)
    cli.add_argument("receipt",type=Path)
    cli.add_argument("--hourly-wage",type=float)
    cli.add_argument("--cpu-hour-price",type=float)
    args=cli.parse_args()
    print(json.dumps(calculate(json.loads(args.run.read_bytes()),json.loads(args.receipt.read_bytes()),
                               args.hourly_wage,args.cpu_hour_price),indent=2))
