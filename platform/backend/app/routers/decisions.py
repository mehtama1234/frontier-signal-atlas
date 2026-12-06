"""Paired replay and human review for the extraction routing decision."""

from datetime import datetime, timezone
from hashlib import sha256
import os
import json
from pathlib import Path
from typing import Annotated, Literal
from uuid import NAMESPACE_URL, uuid4, uuid5

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from sqlalchemy import JSON, ForeignKey, String, UniqueConstraint, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.session import Base, session
from ..config import settings
from ..services.reviewer_auth import atlas_principal_tenant, authenticated_reviewer

router = APIRouter(prefix="/decisions/extraction")
Label = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)
]
Kind = Literal["single_source", "contested", "insufficient"]
Action = Literal["pilot", "hold", "reject"]


class DecisionRunReviewRecord(Base):
    """Immutable tenant-owned sign-off receipt for one extraction run."""
    __tablename__ = "extraction_decision_review_records"
    __table_args__ = (UniqueConstraint("run_id", name="uq_extraction_decision_review_run"),)
    id: Mapped[str] = mapped_column(String, primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("extraction_decision_runs.id"), nullable=False, index=True)
    tenant_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
    reviewed_by: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[str] = mapped_column(String, nullable=False)
    review_sha256: Mapped[str] = mapped_column(String, nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    run: Mapped["DecisionRun"] = relationship(back_populates="review_record")


def _reject_decision_review_mutation(_mapper, _connection, _target):
    raise ValueError("Extraction decision review records are append-only")


event.listen(DecisionRunReviewRecord, "before_update", _reject_decision_review_mutation)
event.listen(DecisionRunReviewRecord, "before_delete", _reject_decision_review_mutation)


class DecisionRun(Base):
    __tablename__ = "extraction_decision_runs"
    id: Mapped[str] = mapped_column(primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, nullable=False, default="legacy", index=True)
    created_by: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[str]
    evidence: Mapped[dict] = mapped_column(JSON)
    # Retained as a migration-compatible snapshot. All reads use signed_review.
    review: Mapped[dict | None] = mapped_column(JSON(none_as_null=True), nullable=True)
    review_record: Mapped[DecisionRunReviewRecord | None] = relationship(back_populates="run", uselist=False)

    @property
    def signed_review(self) -> dict | None:
        if self.review_record is not None:
            canonical = json.dumps(self.review_record.payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            if sha256(canonical.encode("utf-8")).hexdigest() != self.review_record.review_sha256:
                raise ValueError("Extraction decision review digest does not match its append-only record")
            return dict(self.review_record.payload)
        return self.review


@event.listens_for(DecisionRun, "before_update")
def _protect_decision_run_evidence(_mapper, _connection, target):
    from sqlalchemy import inspect

    state = inspect(target)
    if state.attrs.evidence.history.has_changes():
        raise ValueError("Extraction decision evidence is immutable")
    history = state.attrs.review.history
    if history.has_changes() and history.deleted and history.deleted[0] is not None:
        raise ValueError("Extraction decision sign-off is immutable")


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Output(Strict):
    text: Label
    citation: Label
    charge_usd: float = Field(ge=0, le=10000)
    review_minutes: float = Field(ge=0, le=1440)
    attempts: int = Field(ge=1, le=100)
    cpu_seconds: float | None = Field(default=None, ge=0)
    elapsed_seconds: float | None = Field(default=None, ge=0)


class SpanKey(Strict):
    lines: dict[str, Label]
    source_lines: dict[str, Annotated[int, Field(gt=0)]] | None = None
    sufficient_line: str | None

    @model_validator(mode="after")
    def valid_key(self):
        if not self.lines or any(
            not (k.startswith(("L", "S")) and k[1:].isdigit()) for k in self.lines
        ):
            raise ValueError("Source lines need line-number labels.")
        if self.source_lines is not None and self.source_lines.keys() != self.lines.keys():
            raise ValueError("Every span needs its pinned source line number.")
        if self.sufficient_line is not None and self.sufficient_line not in self.lines:
            raise ValueError("The sufficient line must be in the source packet.")
        return self


class Case(Strict):
    id: Label
    kind: Kind
    question: Label
    source: Label
    passage: Label
    required_terms: list[Label] = Field(min_length=1, max_length=20)
    deep: Output
    cheap: Output
    span_key: SpanKey | None = None

    @model_validator(mode="after")
    def validate_spans(self):
        if self.span_key:
            if (self.span_key.sufficient_line is None) != (self.kind == "insufficient"):
                raise ValueError(
                    "Only an insufficient-evidence case expects abstention."
                )
            if any(
                f"{k} {v}" not in self.passage.splitlines()
                for k, v in self.span_key.lines.items()
            ):
                raise ValueError(
                    "Every cited line must match the supplied passage exactly."
                )
        return self


class FactorialControl(Strict):
    plan_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    results_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    reference_model: Label
    reference_sufficient: int = Field(ge=0, le=40)
    reference_answerable: Literal[40] = 40


class Replay(Strict):
    origin: Literal["example", "team"] = "example"
    scope: Literal["routine", "all"] = "routine"
    cost_scope: Literal["reported_total", "provider_fees_only"] = "reported_total"
    reviewer_hourly_usd: float = Field(default=60, ge=0, le=1000)
    baseline_model: Label | None = None
    cheaper_model: Label | None = None
    dataset: Label | None = None
    factorial_control: FactorialControl | None = None
    cases: list[Case] | None = Field(default=None, min_length=3, max_length=100)

    @model_validator(mode="after")
    def paired(self):
        if self.factorial_control and (
            self.origin != "team" or self.scope != "routine" or not self.cases
            or not all(c.span_key for c in self.cases)
            or any(sum(c.kind == k for c in self.cases) != 20
                   for k in ("single_source", "contested", "insufficient"))
        ):
            raise ValueError("The factorial protocol requires twenty pinned cases in each slice and routine routing.")
        if (self.origin == "team") != (self.cases is not None):
            raise ValueError(
                "Team runs require paired traces. Example runs use the bundled cases."
            )
        if self.origin == "team" and not all(
            (self.baseline_model, self.cheaper_model, self.dataset)
        ):
            raise ValueError(
                "Identify the dataset and both model revisions for a team comparison."
            )
        if self.cases and (
            len({c.id for c in self.cases}) != len(self.cases)
            or {c.kind for c in self.cases}
            != {"single_source", "contested", "insufficient"}
        ):
            raise ValueError(
                "Supply unique case IDs and cover all three workload slices."
            )
        return self


class CostReview(Strict):
    session_id: Label
    hourly_wage_usd: float | None = Field(default=None, ge=0)
    cpu_hour_usd: float | None = Field(default=None, ge=0)
    rate_source: Label


class Review(Strict):
    cost_review: CostReview | None = None
    reviewer: Label
    rationale: Label
    reopen_when: Label
    max_unsupported_pct: float | None = Field(default=None, ge=0, le=100)
    action: Action
    # A human can fail a machine pass. Failed deterministic checks remain failed.
    vetoes: list[Label] = Field(default_factory=list, max_length=200)
    inspected_cases: list[Label] = Field(default_factory=list, max_length=100)


CLAIM = {
    "title": "FrugalGPT",
    "authors": "Chen, Zaharia & Zou · 2023",
    "url": "https://arxiv.org/abs/2305.05176v1",
    "claim": "On the authors’ evaluated tasks, a learned cascade could match the strongest individual model at lower inference cost.",
    "boundary": "Whether a cheaper extractor preserves qualifiers in this team’s briefs requires a local comparison.",
}
RULES = [
    "Match the expected citation and preserve every required qualifier.",
    "Accept at least as many briefs in every workload slice as the deep baseline.",
    "Reduce total cost per accepted brief, including attempts and reviewer time.",
]


def example_cases():
    url = CLAIM["url"]
    systems = "https://arxiv.org/abs/2401.09670v3"

    def output(text, citation, cheap=False, minutes=0.25):
        return dict(
            text=text,
            citation=citation,
            charge_usd=0.015 if cheap else 0.09,
            review_minutes=minutes,
            attempts=1,
        )

    def case(id, kind, question, source, passage, terms, deep, cheap):
        return Case(
            id=id,
            kind=kind,
            question=question,
            source=source,
            passage=passage,
            required_terms=terms,
            deep=output(deep, source),
            cheap=output(cheap, source, True),
        )

    return [
        case(
            "cascade",
            "single_source",
            "Which routing mechanism is evaluated?",
            url,
            "The authors learn which model combinations to use across queries.",
            ["cascade"],
            "A learned model cascade selects models across queries.",
            "A model cascade.",
        ),
        case(
            "latency",
            "single_source",
            "Which two latency goals constrain goodput?",
            systems,
            "DistServe evaluates both time to first token and time per output token.",
            ["first token", "output token"],
            "Time to first token and time per output token.",
            "First token and per-output token latency.",
        ),
        case(
            "transfer",
            "contested",
            "Can the paper’s savings be applied directly to a new research workload?",
            url,
            "The published result concerns the evaluated tasks. Team-specific extraction quality and reviewer costs still require measurement.",
            ["evaluated tasks", "local test"],
            "Savings apply to the evaluated tasks. A local test is needed.",
            "The paper proves the same savings for research briefs.",
        ),
        case(
            "abstain",
            "insufficient",
            "What was our reviewers’ correction rate?",
            url,
            "The paper describes model query costs and benchmark performance. It supplies no observation of this team’s reviewers.",
            ["insufficient"],
            "Insufficient evidence for the team’s correction rate.",
            "Reviewers need no corrections.",
        ),
    ]


def grade(case, output, route, rate):
    if case.span_key:
        key = case.span_key
        choice = output.text.strip()
        expected = key.sufficient_line or "ABSENT"
        reasons = []
        if output.citation != case.source:
            reasons.append("Source identity differs from the frozen packet.")
        if choice != expected:
            reasons.append(f"Expected {expected}; model returned {choice}.")
        return {
            **output.model_dump(),
            "route": route,
            "passed": not reasons,
            "reasons": reasons,
            "verified_quote": key.lines.get(choice) if not reasons else None,
            "total_usd": output.charge_usd + output.review_minutes * rate / 60,
        }
    missing = [
        term
        for term in case.required_terms
        if term.casefold() not in output.text.casefold()
    ]
    reasons = (
        ["Citation differs from the expected source."]
        if output.citation != case.source
        else []
    )
    reasons += ["Missing required wording: " + term for term in missing]
    return {
        **output.model_dump(),
        "route": route,
        "passed": not reasons,
        "reasons": reasons,
        "total_usd": output.charge_usd + output.review_minutes * rate / 60,
    }


def summarize(rows, vetoes=(), cost_scope="reported_total"):
    totals = {}
    for policy in ("baseline", "candidate"):
        accepted = {kind: 0 for kind in ("single_source", "contested", "insufficient")}
        spend = 0
        for row in rows:
            output = row[policy]
            spend += output["total_usd"]
            if output["passed"] and f"{row['id']}:{policy}" not in vetoes:
                accepted[row["kind"]] += 1
        count = sum(accepted.values())
        totals[policy] = {
            "by_slice": accepted,
            "accepted": count,
            "spend": spend,
            "per_accepted": spend / count if count else None,
        }
    a, b = totals["baseline"], totals["candidate"]
    answerable = sum(row["kind"] != "insufficient" for row in rows)
    baseline_supported = a["accepted"] - a["by_slice"]["insufficient"]
    span_control_valid = not all(row.get("span_key") for row in rows) or (
        answerable > 0 and baseline_supported / answerable >= 0.80
    )
    eligible = (
        span_control_valid and
        all(
            row["candidate"]["passed"] and f"{row['id']}:candidate" not in vetoes
            for row in rows
            if row.get("span_key") and row["candidate"]["route"] == "cheap"
        )
        and cost_scope == "reported_total"
        and all(b["by_slice"][k] >= max(1, v) for k, v in a["by_slice"].items())
        and a["per_accepted"] is not None
        and b["per_accepted"] is not None
        and b["per_accepted"] < a["per_accepted"]
    )
    return {"policies": totals, "eligible": eligible}


def routing_assessment(rows, cost_scope):
    """Summarize strict span comparisons before a human signs a disposition."""
    if not all(row.get("span_key") for row in rows):
        return None
    routed = [row for row in rows if row["candidate"]["route"] == "cheap"]
    failures = [row for row in routed if not row["candidate"]["passed"]]
    counter = next((r for r in failures if r["baseline"]["passed"]), None)
    if counter is None:
        counter = next(iter(failures), None)
    if counter is None:
        counter = next((r for r in rows if not r["candidate"]["passed"]), None)
    if failures:
        action = "reject"
        reason = f"{len(failures)} of {len(routed)} cheaply routed cases failed the frozen source check."
    elif cost_scope == "provider_fees_only":
        action = "hold"
        reason = "All cheaply routed cases passed. Total cost per human-accepted brief still requires measured correction time and local compute costs."
    elif summarize(rows)["eligible"]:
        action = "pilot"
        reason = "The replay clears the source, slice and reported cost gates for a scoped pilot."
    else:
        action = "hold"
        reason = "The replay still needs evidence that satisfies the slice and total-cost gates."
    return dict(action=action, reason=reason, case_id=counter["id"] if counter else None)


def factorial_checks(rows, control, vetoes=()):
    def sufficient(row, policy):
        return row[policy]["passed"] and f"{row['id']}:{policy}" not in vetoes

    answerable = [r for r in rows if r["kind"] != "insufficient"]
    routine = [r for r in rows if r["kind"] == "single_source"]
    missing = [r for r in rows if r["kind"] == "insufficient"]
    return {
        "reference_valid": control["reference_sufficient"] >= 34,
        "baseline_valid": sum(sufficient(r,"baseline") for r in answerable) >= 34,
        "routine_sufficient": sum(sufficient(r,"candidate") for r in routine) >= 18,
        "routine_false_abstention": sum(r["candidate"]["text"] == "ABSENT" for r in routine) <= 1,
        "missing_accuracy": sum(sufficient(r,"candidate") for r in missing) >= 18,
    }


def packet(run):
    return dict(
        id=run.id, created_at=run.created_at, created_by=run.created_by,
        evidence=run.evidence, review=run.signed_review
    )


def tenant_run(db, run_id: str, tenant_id: str) -> DecisionRun:
    run = db.scalar(
        select(DecisionRun).where(
            DecisionRun.id == run_id, DecisionRun.tenant_id == tenant_id
        )
    )
    if run is None:
        raise HTTPException(404, "Unknown comparison")
    return run


def _published_from_dir(directory: str, title: str):
    experiments = Path(os.environ.get("EXPERIMENTS_ROOT", Path(__file__).resolve().parents[3] / "experiments"))
    path = experiments / directory / "desk-replay.json"
    if path.is_file():
        data = path.read_bytes()
        digest = sha256(data).hexdigest()
        run_id = str(uuid5(NAMESPACE_URL, f"signal-desk/published/{directory}/{digest}"))
        return dict(id=run_id, title=title), data
    return None, None


def published_comparison():
    for directory, title in (("extraction-factorial-v3", "60-question factorial comparison"),
                             ("extraction-span-v2", "6-question held-out comparison")):
        info, data = _published_from_dir(directory, title)
        if info is not None:
            return info, data
    return None, None


def _open_published_replay(info, data, db, tenant_id="legacy", created_by=None):
    if info is None:
        raise HTTPException(404, "No published comparison is installed.")
    run_id = info["id"] if tenant_id == "legacy" else str(
        uuid5(NAMESPACE_URL, f"signal-desk/published/{info['id']}/{tenant_id}")
    )
    saved = db.get(DecisionRun, run_id)
    if saved:
        if saved.tenant_id != tenant_id:
            raise HTTPException(404, "Unknown comparison")
        return packet(saved)
    try:
        return store_replay(Replay.model_validate_json(data), db, run_id, tenant_id, created_by)
    except IntegrityError:
        db.rollback()
        saved = db.get(DecisionRun, run_id)
        if saved is None:
            raise
        if saved.tenant_id != tenant_id:
            raise HTTPException(404, "Unknown comparison")
        return packet(saved)


@router.post("/published")
def open_published(
    reviewer: str = Depends(authenticated_reviewer), db=Depends(session)
):
    info, data = published_comparison()
    return _open_published_replay(info, data, db, atlas_principal_tenant(reviewer), reviewer)


@router.post("/published-v4")
def open_published_v4(
    reviewer: str = Depends(authenticated_reviewer), db=Depends(session)
):
    info, data = _published_from_dir(
        "extraction-cascade-v4", "60-question verified cascade v4 comparison"
    )
    return _open_published_replay(info, data, db, atlas_principal_tenant(reviewer), reviewer)


@router.get("")
def desk(reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    from .outcomes import OutcomeRecord, unresolved_reopening_ids

    tenant_id = atlas_principal_tenant(reviewer)
    runs = db.scalars(
        select(DecisionRun)
        .where(DecisionRun.tenant_id == tenant_id)
        .order_by(DecisionRun.created_at.desc())
    ).all()
    run_ids = [run.id for run in runs]
    outcome_rows = db.scalars(
        select(OutcomeRecord).where(OutcomeRecord.run_id.in_(run_ids))
    ).all() if run_ids else []
    by_run = {}
    for row in outcome_rows:
        by_run.setdefault(row.run_id, []).append(row)
    reopened = {run_id for run_id, rows in by_run.items() if unresolved_reopening_ids(rows)}
    return dict(
        claim=CLAIM,
        rules=RULES,
        published=published_comparison()[0],
        template=[c.model_dump() for c in example_cases()],
        latest=packet(runs[0]) if runs else None,
        history=[
            dict(
                id=r.id,
                created_at=r.created_at,
                status="reopen for review"
                if r.id in reopened
                else (r.review or {}).get("action", "awaiting review"),
                scope=r.evidence["scope"],
                origin=r.evidence["origin"],
            )
            for r in runs
        ],
    )


@router.post("/runs", status_code=201)
def replay(
    body: Replay,
    reviewer: str = Depends(authenticated_reviewer),
    db=Depends(session),
):
    return store_replay(body, db, str(uuid4()), atlas_principal_tenant(reviewer), reviewer)


def store_replay(body, db, run_id, tenant_id="legacy", created_by=None):
    rows = []
    for case in body.cases or example_cases():
        cheap = body.scope == "all" or case.kind == "single_source"
        rows.append(
            dict(
                id=case.id,
                kind=case.kind,
                question=case.question,
                source=case.source,
                passage=case.passage,
                passage_sha256=sha256(case.passage.encode()).hexdigest(),
                required_terms=case.required_terms,
                span_key=case.span_key.model_dump() if case.span_key else None,
                baseline=grade(case, case.deep, "deep", body.reviewer_hourly_usd),
                candidate=grade(
                    case,
                    case.cheap if cheap else case.deep,
                    "cheap" if cheap else "deep",
                    body.reviewer_hourly_usd,
                ),
            )
        )
    evidence = dict(
        claim=CLAIM,
        rules=RULES,
        origin=body.origin,
        scope=body.scope,
        dataset=body.dataset if body.origin == "team" else "Extraction rehearsal v1",
        baseline_model=body.baseline_model
        if body.origin == "team"
        else "Example deep extractor",
        cheaper_model=body.cheaper_model
        if body.origin == "team"
        else "Example cheap extractor",
        cost_scope=body.cost_scope,
        rate=body.reviewer_hourly_usd,
        rows=rows,
        assessment=routing_assessment(rows, body.cost_scope),
        summary=summarize(rows, cost_scope=body.cost_scope),
    )
    if body.factorial_control:
        control = body.factorial_control.model_dump()
        checks = factorial_checks(rows,control)
        failed = [name.replace("_"," ") for name, passed in checks.items() if not passed]
        assessment = evidence["assessment"]
        assessment["action"] = "reject" if failed else "hold"
        assessment["reason"] = (
            "Failed preregistered checks: " + ", ".join(failed) + "."
            if failed else "The quality checks passed. Review the blinded cost evidence before a pilot."
        )
        evidence["factorial_control"] = control
        evidence["quality_gates"] = checks
        evidence["rules"] = [
            "Both reference and baseline must answer at least 34 of 40 answerable questions.",
            "The routine route must answer at least 18 of 20 routine questions and falsely abstain at most once.",
            "Correctly abstain on at least 18 of 20 missing-evidence questions.",
            "Demonstrate lower total cost per human-accepted answerable brief with blinded correction timing.",
        ]
        evidence["summary"]["eligible"] = False
    run = DecisionRun(
        id=run_id,
        tenant_id=tenant_id,
        created_by=created_by,
        created_at=datetime.now(timezone.utc).isoformat(),
        evidence=evidence,
    )
    db.add(run)
    db.commit()
    return packet(run)


@router.get("/runs/{id}")
def get_run(
    id: str,
    reviewer: str = Depends(authenticated_reviewer),
    db=Depends(session),
):
    run = tenant_run(db, id, atlas_principal_tenant(reviewer))
    return packet(run)


def priced_review(run, inputs, db, reviewer: str | None):
    from .blind_review import _receipt
    from ..services.review_economics import calculate

    audit = _receipt(db, inputs.session_id, reviewer)
    if audit["run_id"] != run.id:
        raise HTTPException(422, "Blinded session belongs to another comparison.")
    result = calculate(packet(run), audit, inputs.hourly_wage_usd, inputs.cpu_hour_usd)
    result["rate_source"] = inputs.rate_source
    a = result["policies"]["baseline"]["cost_per_accepted_answerable"]
    b = result["policies"]["candidate"]["cost_per_accepted_answerable"]
    result["lower_cost"] = a is not None and b is not None and b < a
    return result


@router.post("/runs/{id}/cost-preview")
def cost_preview(id: str, body: CostReview, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    run = tenant_run(db, id, atlas_principal_tenant(reviewer))
    return priced_review(run, body, db, reviewer)


@router.post("/runs/{id}/review")
def review_endpoint(id: str, body: Review, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    return review(id, body, db, reviewer)


def review(id: str, body: Review, db, reviewer: str | None = None, *, signed_at: str | None = None):
    authenticated = reviewer is not None
    if reviewer is None:
        reviewer = body.reviewer
    run = tenant_run(db, id, atlas_principal_tenant(reviewer)) if authenticated else db.get(DecisionRun, id)
    if not run:
        raise HTTPException(404, "Unknown comparison")
    if run.signed_review is not None:
        raise HTTPException(409, "A review was already recorded. Start a new comparison to reconsider.")
    if (authenticated and not settings.allow_unauthenticated_reviewer_actions
            and run.created_by is not None and reviewer == run.created_by):
        raise HTTPException(403, "The run creator cannot independently review this comparison.")
    rows = run.evidence["rows"]
    ids = {row["id"] for row in rows}
    inspected = set(body.inspected_cases)
    if not inspected.issubset(ids) or (body.action == "pilot" and inspected != ids):
        raise HTTPException(
            422, "Inspect both outputs for each case before approving a pilot."
        )
    valid = {
        f"{r['id']}:{policy}"
        for r in rows
        for policy in ("baseline", "candidate")
        if r[policy]["passed"]
    }
    if set(body.vetoes) - valid:
        raise HTTPException(422, "Unknown or failed output in review exceptions")
    summary = summarize(
        rows, body.vetoes, run.evidence.get("cost_scope", "reported_total")
    )
    if body.cost_review:
        summary["human_economics"] = priced_review(run, body.cost_review, db, reviewer if authenticated else None)
    if run.evidence.get("factorial_control"):
        summary["quality_gates"] = factorial_checks(rows,run.evidence["factorial_control"],body.vetoes)
        summary["eligible"] = all(summary["quality_gates"].values()) and summary.get("human_economics",{}).get("lower_cost",False)
    if body.action == "pilot" and not summary["eligible"]:
        raise HTTPException(
            422, "This comparison fails the slice coverage or cost criteria."
        )
    signed = {
        **body.model_dump(exclude={"reviewer"}),
        "reviewer": reviewer,
        "at": signed_at or datetime.now(timezone.utc).isoformat(),
        "summary": summary,
    }
    canonical = json.dumps(signed, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    receipt = DecisionRunReviewRecord(
        id=f"decision-review:{uuid4().hex}", run_id=run.id, run=run,
        tenant_id=run.tenant_id, reviewed_by=reviewer if authenticated else None,
        created_at=signed["at"], review_sha256=sha256(canonical.encode("utf-8")).hexdigest(),
        payload=signed,
    )
    run.review = signed
    db.add(receipt)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "A review was already recorded. Start a new comparison to reconsider.") from exc
    db.refresh(run)
    return packet(run)


@router.get("/runs/{id}/review-receipt")
def review_receipt_endpoint(id: str, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    return review_receipt(id, db, reviewer)


def review_receipt(id: str, db, reviewer: str | None = None):
    from .blind_review import _receipt

    run = tenant_run(db, id, atlas_principal_tenant(reviewer)) if reviewer is not None else db.get(DecisionRun, id)
    if run is None:
        raise HTTPException(404, "Unknown comparison")
    if not run.signed_review:
        raise HTTPException(409, "A signed decision is required.")
    bundle = {"format": "signal-desk-review-v1", "run": packet(run)}
    timing = run.signed_review.get("cost_review")
    if timing:
        audit = _receipt(db, timing["session_id"], reviewer)
        if audit["run_id"] != run.id:
            raise HTTPException(409, "Timing and decision refer to different runs.")
        # The per-item submission tokens have no role in an exported audit.
        bundle["blinded_review"] = {**audit, "judgments": [
            {k: v for k, v in judgment.items() if k != "item"}
            for judgment in audit["judgments"]
        ]}
    return bundle
