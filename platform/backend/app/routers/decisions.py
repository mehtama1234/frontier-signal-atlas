"""Paired replay and human review for the extraction routing decision."""

from datetime import datetime, timezone
from hashlib import sha256
import os
from pathlib import Path
from typing import Annotated, Literal
from uuid import NAMESPACE_URL, uuid4, uuid5

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from sqlalchemy import JSON, String, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

from ..db.session import Base, session
from ..services.identity import Principal, require_principal

router = APIRouter(prefix="/decisions/extraction")
Label = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)
]
Kind = Literal["single_source", "contested", "insufficient"]
Action = Literal["pilot", "hold", "reject"]


def decision_principal(authorization: str | None, scope: str, roles: tuple[str, ...]):
    return require_principal(authorization, scope, allowed_roles=roles)


def owned_run(db, run_id: str, principal: Principal):
    run = db.scalar(select(DecisionRun).where(
        DecisionRun.id == run_id, DecisionRun.owner_tenant_id == principal.tenant_id,
    ))
    if run is None:
        raise HTTPException(404, "Unknown comparison")
    return run


class DecisionRun(Base):
    __tablename__ = "extraction_decision_runs"
    id: Mapped[str] = mapped_column(primary_key=True)
    created_at: Mapped[str]
    evidence: Mapped[dict] = mapped_column(JSON)
    review: Mapped[dict | None] = mapped_column(JSON(none_as_null=True), nullable=True)
    owner_tenant_id: Mapped[str | None] = mapped_column(String(200), nullable=True, index=True)
    created_by_subject: Mapped[str | None] = mapped_column(String(200), nullable=True)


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
        id=run.id, created_at=run.created_at, evidence=run.evidence, review=run.review
    )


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


def _open_published_replay(info, data, db, principal):
    if info is None:
        raise HTTPException(404, "No published comparison is installed.")
    run_id = str(uuid5(NAMESPACE_URL, f"{info['id']}:{principal.tenant_id}"))
    saved = db.scalar(select(DecisionRun).where(
        DecisionRun.id == run_id, DecisionRun.owner_tenant_id == principal.tenant_id,
    ))
    if saved:
        return packet(saved)
    try:
        return store_replay(Replay.model_validate_json(data), db, run_id, principal)
    except IntegrityError:
        db.rollback()
        saved = db.scalar(select(DecisionRun).where(
            DecisionRun.id == run_id, DecisionRun.owner_tenant_id == principal.tenant_id,
        ))
        if saved is None:
            raise
        return packet(saved)


@router.post("/published")
def open_published(authorization: str | None = Header(default=None), db=Depends(session)):
    principal = decision_principal(authorization, "decision:run", ("operator",))
    info, data = published_comparison()
    return _open_published_replay(info, data, db, principal)


@router.post("/published-v4")
def open_published_v4(authorization: str | None = Header(default=None), db=Depends(session)):
    principal = decision_principal(authorization, "decision:run", ("operator",))
    info, data = _published_from_dir(
        "extraction-cascade-v4", "60-question verified cascade v4 comparison"
    )
    return _open_published_replay(info, data, db, principal)


@router.get("")
def desk(authorization: str | None = Header(default=None), db=Depends(session)):
    principal = decision_principal(authorization, "decision:read", ("operator", "reviewer"))
    from .outcomes import OutcomeRecord

    reopened = set(
        db.scalars(
            select(OutcomeRecord.run_id)
            .where(OutcomeRecord.reopen.is_(True))
            .distinct()
        )
    )
    runs = db.scalars(select(DecisionRun).where(
        DecisionRun.owner_tenant_id == principal.tenant_id,
    ).order_by(DecisionRun.created_at.desc())).all()
    published = published_comparison()[0]
    if published:
        published = {**published, "source_run_id": published["id"],
                     "id": str(uuid5(NAMESPACE_URL, f"{published['id']}:{principal.tenant_id}"))}
    return dict(
        claim=CLAIM,
        rules=RULES,
        published=published,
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
def replay(body: Replay, authorization: str | None = Header(default=None), db=Depends(session)):
    principal = decision_principal(authorization, "decision:run", ("operator",))
    return store_replay(body, db, str(uuid4()), principal)


def store_replay(body, db, run_id, principal):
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
        created_at=datetime.now(timezone.utc).isoformat(),
        evidence=evidence,
        owner_tenant_id=principal.tenant_id,
        created_by_subject=principal.subject,
    )
    db.add(run)
    db.commit()
    return packet(run)


@router.get("/runs/{id}")
def get_run(id: str, authorization: str | None = Header(default=None), db=Depends(session)):
    principal = decision_principal(authorization, "decision:read", ("operator", "reviewer"))
    run = owned_run(db, id, principal)
    return packet(run)


def priced_review(run, inputs, db, authorization):
    from .blind_review import receipt
    from ..services.review_economics import calculate

    audit = receipt(inputs.session_id, authorization=authorization, db=db)
    if audit["run_id"] != run.id:
        raise HTTPException(422, "Blinded session belongs to another comparison.")
    result = calculate(packet(run), audit, inputs.hourly_wage_usd, inputs.cpu_hour_usd)
    result["rate_source"] = inputs.rate_source
    a = result["policies"]["baseline"]["cost_per_accepted_answerable"]
    b = result["policies"]["candidate"]["cost_per_accepted_answerable"]
    result["lower_cost"] = a is not None and b is not None and b < a
    return result


@router.post("/runs/{id}/cost-preview")
def cost_preview(id: str, body: CostReview, authorization: str | None = Header(default=None), db=Depends(session)):
    principal = decision_principal(authorization, "decision:read", ("operator", "reviewer"))
    run = owned_run(db, id, principal)
    return priced_review(run, body, db, authorization)


@router.post("/runs/{id}/review")
def review(id: str, body: Review, authorization: str | None = Header(default=None), db=Depends(session)):
    principal = decision_principal(authorization, "decision:review", ("reviewer",))
    run = owned_run(db, id, principal)
    if run.created_by_subject is None:
        raise HTTPException(
            409,
            "Reviewer separation cannot be verified for this legacy comparison; start a new comparison.",
        )
    if run.created_by_subject == principal.subject:
        raise HTTPException(403, "The comparison creator cannot review their own extraction decision.")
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
        summary["human_economics"] = priced_review(run, body.cost_review, db, authorization)
    if run.evidence.get("factorial_control"):
        summary["quality_gates"] = factorial_checks(rows,run.evidence["factorial_control"],body.vetoes)
        summary["eligible"] = all(summary["quality_gates"].values()) and summary.get("human_economics",{}).get("lower_cost",False)
    if body.action == "pilot" and not summary["eligible"]:
        raise HTTPException(
            422, "This comparison fails the slice coverage or cost criteria."
        )
    signed = {
        **body.model_dump(),
        "at": datetime.now(timezone.utc).isoformat(),
        "authorized_by": principal.subject,
        "authorized_tenant_id": principal.tenant_id,
        "summary": summary,
    }
    result = db.execute(
        update(DecisionRun)
        .where(DecisionRun.id == id, DecisionRun.review.is_(None))
        .values(review=signed)
    )
    if result.rowcount != 1:
        raise HTTPException(
            409, "A review was already recorded. Start a new comparison to reconsider."
        )
    db.commit()
    db.refresh(run)
    return packet(run)


@router.get("/runs/{id}/review-receipt")
def review_receipt(id: str, authorization: str | None = Header(default=None), db=Depends(session)):
    principal = decision_principal(authorization, "decision:read", ("operator", "reviewer"))
    from .blind_review import receipt

    run = owned_run(db, id, principal)
    if not run.review:
        raise HTTPException(409, "A signed decision is required.")
    bundle = {"format": "signal-desk-review-v1", "run": packet(run)}
    timing = run.review.get("cost_review")
    if timing:
        audit = receipt(timing["session_id"], authorization=authorization, db=db)
        if audit["run_id"] != run.id:
            raise HTTPException(409, "Timing and decision refer to different runs.")
        # The per-item submission tokens have no role in an exported audit.
        bundle["blinded_review"] = {**audit, "judgments": [
            {k: v for k, v in judgment.items() if k != "item"}
            for judgment in audit["judgments"]
        ]}
    return bundle
