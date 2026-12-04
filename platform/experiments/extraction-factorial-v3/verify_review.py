"""Recompute a factorial decision receipt in a fresh in-memory studio database."""
import argparse
import hashlib
import json
import os
import sqlite3
import tempfile
from contextlib import closing
import sys
from pathlib import Path

from export_replay import export
from verify_results import verify

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.session import Base
from app.services.identity import Principal
from app.routers.blind_review import BlindSession, Judgment, record
from app.routers.decisions import DecisionRun, Replay, Review, review, review_receipt, store_replay


def verify_signed(results_bytes, bundle, restore_new=None):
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
            principal = Principal("local-fixture", "local-fixture", "local-only", "agentos-local",
                                  ("operator", "reviewer"), ("decision:run", "decision:review"))
            rebuilt = store_replay(Replay.model_validate(body), db, saved["id"], principal)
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
                                owner_tenant_id=principal.tenant_id,
                                created_by_subject=principal.subject,
                                items=assignments, answers=[], cursor=0))
            db.commit()
            for i, j in enumerate(judgments):
                fields = {k: v for k, v in j.items() if k in Judgment.model_fields}
                record(timing["session_id"], Judgment(item=str(i), **fields), authorization=None, db=db)
            fields = {k: v for k, v in signed.items() if k in Review.model_fields}
            review(saved["id"], Review.model_validate(fields), authorization=None, db=db)
            # Event times come from the historical receipt. Keep the recalculated
            # judgments and costs, including the original human attribution.
            stored = db.get(DecisionRun, saved["id"])
            stored.created_at = saved["created_at"]
            stored.review = {**stored.review, "at": signed["at"]}
            session = db.get(BlindSession, timing["session_id"])
            session.answers = [{**answer, "at": original["at"]} for answer, original
                               in zip(session.answers, judgments, strict=True)]
            db.commit()
            if review_receipt(saved["id"], authorization=None, db=db) != bundle:
                raise ValueError("Judgments, costs or signed disposition do not reproduce")
        if restore_new is not None:
            # Publish the verified database only after a complete backup. A hard
            # link fails atomically if another process has created the destination.
            with tempfile.TemporaryDirectory(dir=restore_new.parent) as directory:
                staged = Path(directory) / "verified.db"
                with engine.connect() as src, closing(sqlite3.connect(staged)) as dst:
                    src.connection.driver_connection.backup(dst)
                os.link(staged, restore_new)
    finally:
        engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--restore-new", type=Path, metavar="NEW_SQLITE_FILE",
                        help="Save the verified original review in a new studio database.")
    args = parser.parse_args()
    verify_signed(args.results.read_bytes(), json.loads(args.receipt.read_bytes()), args.restore_new)
    print("Verified model evidence, judgments, cost accounting and recorded disposition.")
