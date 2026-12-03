"""Recompute a factorial decision receipt in a fresh in-memory studio database."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from export_replay import export
from verify_results import verify

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.session import Base
from app.routers.blind_review import BlindSession, Judgment, record
from app.routers.decisions import Replay, Review, review, review_receipt, store_replay


def verify_signed(results_bytes, bundle):
    if bundle.get("format") != "signal-desk-review-v1":
        raise ValueError("Unsupported receipt format")
    results = json.loads(results_bytes)
    verify(results)
    body = export(results, hashlib.sha256(results_bytes).hexdigest())
    saved = bundle["run"]
    signed = saved["review"]
    timing = bundle["blinded_review"]
    if timing["run_id"] != saved["id"] or signed["cost_review"]["session_id"] != timing["session_id"]:
        raise ValueError("The signed decision and timed review refer to different runs or sessions")
    engine = create_engine("sqlite://")
    try:
        Base.metadata.create_all(engine)
        with Session(engine, expire_on_commit=False) as db:
            rebuilt = store_replay(Replay.model_validate(body), db, saved["id"])
            if rebuilt["evidence"] != saved["evidence"]:
                raise ValueError("Receipt evidence differs from the frozen model results")
            cases = {r["id"]: i for i, r in enumerate(rebuilt["evidence"]["rows"])}
            judgments = timing["judgments"]
            if len(judgments) != len(cases) or {j["case"] for j in judgments} != set(cases):
                raise ValueError("Incomplete or repeated timed judgments")
            assignments = []
            counts = {}
            for i, j in enumerate(judgments):
                policy = j["policy"]
                if policy not in {"baseline", "candidate"}:
                    raise ValueError("Invalid policy assignment")
                idx = cases[j["case"]]
                kind = rebuilt["evidence"]["rows"][idx]["kind"]
                counts[kind, policy] = counts.get((kind, policy), 0) + 1
                assignments.append(dict(token=str(i), policy=policy, index=idx))
            if any(n != 10 for n in counts.values()) or len(counts) != 6:
                raise ValueError("Timed assignments differ from the balanced protocol")
            db.add(BlindSession(id=timing["session_id"], run_id=saved["id"], reviewer=timing["reviewer"],
                                items=assignments, answers=[], cursor=0))
            db.commit()
            for i, j in enumerate(judgments):
                fields = {k: v for k, v in j.items() if k in Judgment.model_fields}
                record(timing["session_id"], Judgment(item=str(i), **fields), db)
            fields = {k: v for k, v in signed.items() if k in Review.model_fields}
            review(saved["id"], Review.model_validate(fields), db)
            replayed = review_receipt(saved["id"], db)
            replayed["run"]["created_at"] = saved["created_at"]
            replayed["run"]["review"]["at"] = signed["at"]
            for original, generated in zip(judgments, replayed["blinded_review"]["judgments"], strict=True):
                generated["at"] = original["at"]
            if replayed != bundle:
                raise ValueError("Judgments, costs or signed disposition do not reproduce")
    finally:
        engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    verify_signed(args.results.read_bytes(), json.loads(args.receipt.read_bytes()))
    print("Verified model evidence, judgments, cost accounting and recorded disposition.")
