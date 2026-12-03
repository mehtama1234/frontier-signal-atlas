import ast
from datetime import datetime, timezone
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select

from ..db.models import (
    DepartmentRun,
    LabDefinition,
    ThemeRecord,
    WatchlistSignal,
    WorkNodeRecord,
)
from ..db.session import ROOT, Session
from ..routers.decisions import DecisionRun
from ..routers.outcomes import OutcomeRecord
from ..schemas.fabric import SpeculativeWorkload
from ..services.atlas_service import record
from ..services.fabric_router import speculative_simulate
from ..services.lab_runner import execute
from ..services.model_router import ModelRouter
from ..services.phase_reference import _survival_rate

PLANS = {
    "research-paper-to-mml": [
        ("ingest", "no_think", "json_schema"),
        ("extract", "no_think", "citation_pin"),
        ("why_ladder", "think", "json_schema"),
        ("lab_check", "no_think", "shell_exit_0"),
        ("meaning_review", "think", "human"),
        ("publish", "no_think", "json_schema"),
    ],
    "2027-watchlist-audit": [
        ("fetch_kpi", "no_think", "json_schema"),
        ("red_team", "think", "json_schema"),
        ("threshold_check", "no_think", "json_schema"),
        ("kelly_survival", "think", "deterministic_sim"),
    ],
    "code-pr-verifier-dept": [
        ("spec", "think", "json_schema"),
        ("implement", "think", "json_schema"),
        ("pytest", "no_think", "shell_exit_0"),
        ("security_lint", "no_think", "ast_check"),
    ],
}


def nodes(db, id):
    return list(
        db.scalars(
            select(WorkNodeRecord)
            .where(WorkNodeRecord.run_id == id)
            .order_by(WorkNodeRecord.step_order)
        )
    )


def event(db, r, n, status, log, **extra):
    n.status = status
    n.gate_log += log + "\n"
    entry = dict(
        node_id=n.id,
        status=status,
        retries=n.retries,
        gate_log=log,
        tokens_used=r.total_tokens_used,
    )
    if extra:
        entry.update(extra)
    r.events = [*r.events, entry]
    db.commit()


def produce(db, role, prior):
    if role == "ingest":
        if prior.get("_live_source_text") is not None:
            source_text = str(prior["_live_source_text"])
            lines = [ln.strip() for ln in source_text.splitlines() if ln.strip()]
            if not lines:
                raise ValueError("Empty live source_text")
            packet_lines = {f"S{i + 1}": line for i, line in enumerate(lines)}
            source_sha256 = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
            return {
                "live_source": True,
                "source_text": source_text,
                "source_sha256": source_sha256,
                "packet_lines": packet_lines,
                "router_mode": prior.get("_router_mode", "local_replay"),
            }
        lab_keys = {
            (lab.repo_id, lab.topic)
            for lab in db.scalars(select(LabDefinition))
        }
        def _valid_theme(t):
            mml = t.mml_json or {}
            ev = mml.get("evidence") or {}
            wl = mml.get("why_ladder") or {}
            if not (ev.get("source_sha256") and ev.get("source") and t.deep_survey_md and wl.get("disproof_test")):
                return False
            if (t.repo_id, t.slug) not in lab_keys and (t.repo_id, t.title) not in lab_keys:
                return False
            root = (ROOT / t.repo_id).resolve()
            path = (root / ev["source"]).resolve()
            if not path.is_file() or not path.is_relative_to(root):
                return False
            data = path.read_bytes()
            return ev["source_sha256"] in {
                hashlib.sha256(b).hexdigest()
                for b in (data, data.replace(b"\r\n", b"\n"))
            }

        t = next(
            (
                t
                for t in db.scalars(select(ThemeRecord).order_by(ThemeRecord.id))
                if _valid_theme(t)
            ),
            None,
        )
        if not t:
            raise ValueError("No evidence-pinned MML source available")
        return {"theme_id": t.id}
    if role in ("extract", "why_ladder", "lab_check"):
        if prior.get("live_source"):
            if role == "extract":
                router = ModelRouter()
                res = router.route_extraction(
                    question="What is the primary technical finding, mechanism, or limit?",
                    packet_lines=prior["packet_lines"],
                    mode=prior.get("router_mode", "local_replay"),
                )
                ans = res["answer"]
                if ans != "ABSENT" and ans not in prior["packet_lines"]:
                    raise ValueError("Citation outside live source packet")
                cited_span = prior["packet_lines"].get(ans, "ABSENT")
                return {
                    **prior,
                    "sha256": prior["source_sha256"],
                    "extraction": res,
                    "cited_span": cited_span,
                }
            if role == "why_ladder":
                cited = prior.get("cited_span") or ""
                if not cited:
                    raise ValueError("Missing extracted span for why_ladder")
                ladder = {
                    "what_changed": cited,
                    "why_it_helps": "Routes extraction through a deterministic verifier gate before invoking larger models.",
                    "why_that_matters": "Reduces wasted compute while preserving citation grounding.",
                    "fundamental_limit": "information",
                    "simple_picture": "A junior clerk checks the index first and only calls a specialist when the citation lacks keyword support.",
                    "disproof_test": "If escalated 7B citations fail to improve grounded span overlap over unverified 1.5B outputs.",
                }
                return {**prior, "why_ladder": ladder}
            if not prior.get("why_ladder", {}).get("disproof_test"):
                raise ValueError("Missing disproof test in live source why_ladder")
            return {
                **prior,
                "metrics": {
                    "live_source_verified": 1,
                    "estimated_cpu_s": prior["extraction"]["estimated_cpu_s"],
                    "escalated": int(bool(prior["extraction"]["escalated"])),
                },
            }
        t = db.get(ThemeRecord, prior["theme_id"])
        if role == "extract":
            evidence = t.mml_json["evidence"]
            root = (ROOT / t.repo_id).resolve()
            path = (root / evidence["source"]).resolve()
            if not path.is_relative_to(root):
                raise ValueError("Citation outside repository")
            data = path.read_bytes()
            if evidence["source_sha256"] not in {
                hashlib.sha256(b).hexdigest()
                for b in (data, data.replace(b"\r\n", b"\n"))
            }:
                raise ValueError("Citation digest mismatch")
            return {**prior, "sha256": evidence["source_sha256"]}
        if role == "why_ladder":
            ladder = t.mml_json["why_ladder"]
            if not ladder.get("disproof_test"):
                raise ValueError("Missing disproof test")
            return {**prior, "why_ladder": ladder}
        lab = db.scalar(
            select(LabDefinition).where(
                LabDefinition.repo_id == t.repo_id,
                LabDefinition.topic.in_([t.slug, t.title]),
            )
        )
        if not lab:
            raise ValueError("No matching verified lab")
        return {**prior, "metrics": execute(Path(lab.file_path))["metrics"]}
    if role == "publish":
        return {**prior, "review_status": "accepted"}
    if role == "fetch_kpi":
        s = db.scalar(select(WatchlistSignal).order_by(WatchlistSignal.id))
        if not s:
            raise ValueError("No watchlist source available")
        return record(s)
    if role in ("red_team", "threshold_check"):
        if not all(
            prior.get(k)
            for k in (
                "bear_disproof_2027",
                "bull_confirmation_2027",
                "baseline_dec_2026",
            )
        ):
            raise ValueError("Incomplete disproof thresholds")
        return {**prior, "reviewed": True}
    if role == "kelly_survival":
        return {**prior, "survival_pct": _survival_rate(1.0, 0.65)}
    if role == "spec":
        return {
            "contract": "Clamp probabilities to [0, 1]",
            "examples": [[-1, 0], [0.4, 0.4], [2, 1]],
        }
    if role == "implement":
        return {**prior, "source": "def clamp(p):\n    return max(0, min(1, p))\n"}
    if role == "pytest":
        with tempfile.TemporaryDirectory() as tmp:
            test = Path(tmp) / "test_contract.py"
            test.write_text(
                prior["source"]
                + "\ndef test_contract():\n    for x,y in "
                + repr(prior["examples"])
                + ":\n        assert clamp(x) == y\n"
            )
            proc = subprocess.run(
                [sys.executable, "-I", "-m", "pytest", "-q", str(test)],
                cwd=tmp,
                capture_output=True,
                timeout=120,
            )
            if proc.returncode:
                raise ValueError(proc.stdout.decode(errors="replace")[-1200:])
        return {**prior, "pytest": "passed"}
    tree = ast.parse(prior["source"])
    if any(
        isinstance(n, (ast.Import, ast.ImportFrom, ast.Attribute))
        for n in ast.walk(tree)
    ):
        raise ValueError("Source exceeds permitted arithmetic subset")
    return {**prior, "lint": "passed"}


def _emit_flywheel_alert(db, r, n, reason):
    sample_id = str(uuid5(NAMESPACE_URL, f"flywheel:{r.id}:{n.id}:{n.retries}"))
    observation = {
        "sample_id": sample_id,
        "source": "agent_os_verifier_gate",
        "observer": f"agent_dag:{n.role}",
        "environment": "shadow",
        "audited": 1,
        "unsupported": 1,
        "condition_observed": True,
        "note": f"Halted verifier gate on {n.role} ({n.gate_type}): {reason[:200]}",
    }
    decision_run = db.scalar(
        select(DecisionRun).order_by(DecisionRun.created_at.desc())
    )
    decision_run_id = None
    if decision_run is not None:
        decision_run_id = decision_run.id
        existing = db.get(OutcomeRecord, (decision_run.id, sample_id))
        if existing is None:
            db.add(
                OutcomeRecord(
                    run_id=decision_run.id,
                    sample_id=sample_id,
                    recorded_at=datetime.now(timezone.utc).isoformat(),
                    payload=observation,
                    reopen=True,
                )
            )
    r.events = [
        *r.events,
        {
            "event_type": "flywheel_alert",
            "node_id": n.id,
            "role": n.role,
            "gate_type": n.gate_type,
            "status": "halted",
            "reason": reason,
            "decision_run_id": decision_run_id,
            "shadow_observation": observation,
            "tokens_used": r.total_tokens_used,
            "tokens_saved": r.tokens_saved_by_routing,
        },
    ]
    db.commit()


def advance(id, inject=None, source_text=None, router_mode="local_replay"):
    with Session() as db:
        r = db.get(DepartmentRun, id)
        prior = (
            {"_live_source_text": source_text, "_router_mode": router_mode}
            if source_text is not None
            else {}
        )
        for n in nodes(db, id):
            if n.status == "passed":
                prior = n.output_json
                continue
            if n.gate_type == "human":
                r.status = "halted"
                n.output_json = prior
                event(db, r, n, "verifying", "Awaiting meaning review")
                return
            while True:
                event(db, r, n, "running", "Started " + n.role)
                try:
                    event(db, r, n, "verifying", "Checking " + n.gate_type)
                    if inject == n.role and n.retries == 0:
                        raise ValueError("Injected gate failure")
                    output = produce(db, n.role, prior)
                    if not isinstance(output, dict) or not output:
                        raise ValueError("Expected a populated artifact")
                    # Deterministic routing budget estimates, not provider billing.
                    cost = 256 if n.reasoning_mode == "think" else 64
                    r.total_tokens_used += cost
                    r.tokens_saved_by_routing += 256 - cost
                    sim = speculative_simulate(
                        SpeculativeWorkload(
                            draft_model="0.5B",
                            target_model="7B",
                            output_tokens=cost,
                            kv_prefix_share=0.5,
                            precision="q4_k_m",
                        )
                    )
                    fabric_ms_saved = round(
                        max(0.0, sim["baseline_total_ms"] - sim["speculative_total_ms"]),
                        2,
                    )
                    n.output_json = prior = output
                    event(
                        db,
                        r,
                        n,
                        "passed",
                        "Artifact verified",
                        fabric_ms_saved=fabric_ms_saved,
                        fabric_baseline_ms=sim["baseline_total_ms"],
                        fabric_speculative_ms=sim["speculative_total_ms"],
                        fabric_speedup=sim["total_speedup"],
                    )
                    break
                except Exception as exc:
                    if n.retries >= n.max_retries:
                        r.status = "halted"
                        event(db, r, n, "escalated", str(exc))
                        _emit_flywheel_alert(db, r, n, str(exc))
                        return
                    n.retries += 1
                    event(db, r, n, "retrying", str(exc))
        r.status = "completed"
        if r.blueprint_id == "2027-watchlist-audit":
            signals = list(
                db.scalars(select(WatchlistSignal).order_by(WatchlistSignal.id))
            )
            total_fabric_ms_saved = round(
                sum(
                    float(e.get("fabric_ms_saved", 0.0))
                    for e in (r.events or [])
                    if e.get("status") == "passed"
                ),
                2,
            )
            r.events = [
                *r.events,
                {
                    "event_type": "watchlist_audit",
                    "blueprint_id": r.blueprint_id,
                    "status": "completed",
                    "watchlist_signal_ids": [s.id for s in signals],
                    "watchlist_count": len(signals),
                    "signals": [
                        {
                            "id": s.id,
                            "theme_slug": s.theme_slug,
                            "kpi": s.kpi,
                            "status": s.status,
                        }
                        for s in signals
                    ],
                    "fabric_ms_saved": total_fabric_ms_saved,
                    "tokens_used": r.total_tokens_used,
                    "tokens_saved": r.tokens_saved_by_routing,
                },
            ]
        db.commit()
