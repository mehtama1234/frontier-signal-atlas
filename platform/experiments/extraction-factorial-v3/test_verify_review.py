import hashlib
import json

import pytest

from test_score import abstention_fixture
from verify_review import verify_signed
from export_replay import export
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.db.session import Base
from app.routers.blind_review import Judgment, Start, record, start
from app.routers.decisions import Replay, Review, review, review_receipt, store_replay


def test_review_bundle_replays_and_rejects_changed_acceptance():
    results = abstention_fixture()
    raw = json.dumps(results).encode("utf8")
    payload = export(results, hashlib.sha256(raw).hexdigest())
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as db:
        run = store_replay(Replay(**payload), db, "synthetic-run")
        view = start(run["id"], Start(reviewer="Fixture timer"), db)
        sid = view["session_id"]
        while view.get("item"):
            view = record(sid, Judgment(item=view["item"], final_selection=view["selection"],
                                        resolution="accept", verify_seconds=2,
                                        correct_seconds=0, escalate_seconds=0), db)
        sign = Review(action="reject", reviewer="Fixture signer", rationale="Failed routine case gate.",
                      reopen_when="A new run clears the gates.", cost_review=dict(
                          session_id=sid, hourly_wage_usd=30, cpu_hour_usd=2, rate_source="Test fixture"))
        review(run["id"], sign, db)
        bundle = review_receipt(run["id"], db)
    engine.dispose()
    verify_signed(raw, bundle)
    bundle["blinded_review"]["judgments"][0]["accepted_answerable"] = True
    with pytest.raises(ValueError, match="do not reproduce"):
        verify_signed(raw, bundle)
