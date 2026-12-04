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
from app.routers.outcomes import Outcome, observe, outcomes


def test_review_bundle_replays_and_rejects_changed_acceptance(tmp_path, monkeypatch):
    monkeypatch.setenv("PLATFORM_ENVIRONMENT", "local")
    monkeypatch.setenv("PLATFORM_AUTH_LOCAL_FIXTURE", "true")
    results = abstention_fixture()
    raw = json.dumps(results).encode("utf8")
    payload = export(results, hashlib.sha256(raw).hexdigest())
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as db:
        from app.services.identity import Principal
        principal = Principal("local-creator", "local-fixture", "local-only", "agentos-local",
                              ("operator", "reviewer"), ("decision:run", "decision:review"))
        run = store_replay(Replay(**payload), db, "synthetic-run", principal)
        view = start(run["id"], Start(reviewer="Fixture timer"), authorization=None, db=db)
        sid = view["session_id"]
        while view.get("item"):
            view = record(sid, Judgment(item=view["item"], final_selection=view["selection"],
                                        resolution="accept", verify_seconds=2,
                                        correct_seconds=0, escalate_seconds=0), authorization=None, db=db)
        sign = Review(action="reject", reviewer="Fixture signer", rationale="Failed routine case gate.",
                      reopen_when="A new run clears the gates.", cost_review=dict(
                          session_id=sid, hourly_wage_usd=30, cpu_hour_usd=2, rate_source="Test fixture"))
        reviewer = Principal("local-reviewer", "local-fixture", "local-only", "agentos-local",
                             ("reviewer",), ("decision:review",))
        import app.routers.decisions as decision_routes
        monkeypatch.setattr(decision_routes, "decision_principal", lambda *_args, **_kwargs: reviewer)
        review(run["id"], sign, authorization=None, db=db)
        bundle = review_receipt(run["id"], authorization=None, db=db)
    engine.dispose()
    restored = tmp_path / "historical.db"
    verify_signed(raw, bundle, restored)
    historical = create_engine("sqlite:///" + str(restored))
    with Session(historical) as db:
        assert review_receipt(run["id"], authorization=None, db=db) == bundle
        shadow = Outcome(sample_id="645b88a9-97c8-42c1-a8da-5a35dfcd6693", source="Test packet",
                         observer="Fixture observer", environment="shadow", audited=1, unsupported=1,
                         condition_observed=True, note="Synthetic reopening check")
        assert observe(run["id"], shadow, authorization=None, db=db)["reopen"]
    with Session(historical) as db:
        assert outcomes(run["id"], authorization=None, db=db)["needs_review"]
        assert review_receipt(run["id"], authorization=None, db=db) == bundle
    historical.dispose()
    with pytest.raises(FileExistsError):
        verify_signed(raw, bundle, restored)
    bundle["blinded_review"]["judgments"][0]["accepted_answerable"] = True
    with pytest.raises(ValueError, match="do not reproduce"):
        verify_signed(raw, bundle)
