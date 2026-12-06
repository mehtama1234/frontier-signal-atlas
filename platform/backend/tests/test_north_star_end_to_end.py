"""Clean-checkout synthetic walk through the Atlas/Fabric/AgentOS proposal loop."""

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

from app.db.models import ThemeRecord, WatchlistSignal
from app.db.seed_from_repos import seed_all


REPO_ROOT = Path(__file__).resolve().parents[3]
CONTRACTS = REPO_ROOT / "contracts/platform/v1"


def _canonical_sha256(value: dict) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _write_source_fixture(repos_root: Path) -> str:
    """Create explicitly synthetic source bytes, independent of private/sibling repos."""
    repo = repos_root / "north-star-synthetic-fixture"
    (repo / "analysis/survey").mkdir(parents=True)
    (repo / "mml").mkdir()
    (repo / "analysis/survey/taxonomy.json").write_text(json.dumps({
        "course_title": "North Star Synthetic Fixture",
        "source_type": "synthetic_test_fixture",
        "themes": [{"slug": "sample-support-demo", "title": "Synthetic sample support demo"}],
    }), encoding="utf-8")
    packet = {
        "id": "course_concept:sample-support-demo",
        "title": "Synthetic sample support demo",
        "layer_1_plain_answer": "This synthetic packet demonstrates how a claim can be checked against a pinned source.",
        "why_ladder": {
            "fundamental_limit": "sample_support",
            "disproof_test": "Replace the packet bytes and verify that the recorded source SHA-256 changes.",
        },
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
    }
    (repo / "mml/sample-support-demo.json").write_text(
        json.dumps(packet, indent=2) + "\n", encoding="utf-8"
    )
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "add", "analysis/survey/taxonomy.json", "mml/sample-support-demo.json"], cwd=repo, check=True)
    subprocess.run([
        "git", "-c", "user.name=North Star Fixture", "-c",
        "user.email=north-star-fixture@example.test", "commit", "-qm",
        "Add synthetic source fixture",
    ], cwd=repo, check=True)
    return "north-star-synthetic-fixture:sample-support-demo"


def _plan_review_input(evidence: dict, fabric_plans: list[dict]) -> dict:
    mission = json.loads((CONTRACTS / "examples/mission-spec.json").read_text())
    mission["id"] = "mission:north-star-synthetic-demo"
    mission["title"] = "Synthetic Atlas-to-Fabric plan review"
    mission["outcome"] = "Verify a source-pinned, simulated plan; do not execute a workload."
    mission["decision_owner"] = "synthetic-ci-reviewer"
    mission["workload"] = {
        "family": "serving",
        "profile": {
            "profile_version": "north-star.synthetic.v1",
            "modality": "llm",
            "scenarios": [plan["request"] for plan in fabric_plans],
            "synthetic": True,
        },
        "task_evaluation_ref": "synthetic-eval:plan-contract-only",
    }
    mission["constraints"] = [{"name": "external_provider_calls", "operator": "eq", "value": 0, "unit": "calls", "hard_limit": True}]
    mission["evidence_bundle_refs"] = [evidence["id"]]

    recommendations = [plan["recommended"] for plan in fabric_plans]
    assert len(recommendations) >= 2
    plan = json.loads((CONTRACTS / "examples/plan-bundle.json").read_text())
    plan["id"] = "plan:north-star-synthetic-demo"
    plan["mission_ref"] = mission["id"]
    plan["mission_sha256"] = _canonical_sha256(mission)
    plan["candidates"] = []
    for index, (recommendation, fabric_plan) in enumerate(zip(recommendations, fabric_plans, strict=True)):
        plan["candidates"].append({
            "candidate_id": f"candidate:fabric-option-{index + 1}",
            "components": [{
                "kind": "fabric_cluster_plan_recommendation",
                "configuration": recommendation,
                "simulated_feasible": True,
                "telemetry_mode": fabric_plan["telemetry_mode"],
                "claims_allowed": fabric_plan["claims_allowed"],
            }],
            "assumptions": [
                "Synthetic integration fixture; Fabric outputs are deterministic simulation, not hardware measurements.",
                f"Fabric request: {json.dumps(fabric_plan['request'], sort_keys=True)}",
            ],
            "metrics": [{
                "metric": "total_latency",
                "unit": "ms",
                "availability": "available",
                "value": recommendation["total_ms"],
                "lower_bound": None,
                "upper_bound": None,
                "evidence_class": "simulated",
                "evidence_refs": [],
                "unavailable_reason": None,
            }],
            "verification_plan": ["Review the pinned inputs and run on named hardware before making a performance claim."],
            "deployment_ref": None,
        })
    plan["selected_candidate_id"] = None
    plan["extensions"] = {"rooflineos": {
        "telemetry_mode": "simulated_physics_kernel",
        "claims_allowed": False,
        "evidence_bundle_sha256": {evidence["id"]: _canonical_sha256(evidence)},
    }}
    return {"mission_spec": mission, "evidence_bundles": [evidence], "plan_bundle": plan}


def _validate_proposal_in_disposable_worktree(proposal: dict, tmp_path: Path) -> dict:
    proposal_path = tmp_path / f"{proposal['id']}.json"
    proposal_path.write_text(json.dumps(proposal), encoding="utf-8")
    completed = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts/publish_review_ledger_proposal.py"),
         str(proposal_path), "--repo-root", str(REPO_ROOT)],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    summary_start = completed.stdout.rfind("{\n  \"proposal_id\"")
    assert summary_start >= 0, completed.stdout
    summary = json.loads(completed.stdout[summary_start:])
    assert summary["published"] is False
    assert summary["commit"]
    assert summary["delivery_event"]["artifact_sha256"]
    assert any(path.startswith("site/") for path in summary["changed_paths"])
    return summary


def test_source_review_fabric_agent_feedback_and_site_proposal(client, monkeypatch, tmp_path):
    """No sibling or private repo is needed; every fixture and side effect is bounded."""
    from app.routers import atlas as atlas_router

    repos_root = tmp_path / "repos"
    repos_root.mkdir()
    theme_id = _write_source_fixture(repos_root)
    monkeypatch.setattr(atlas_router, "ROOT", repos_root)
    with client.sessions() as db:
        seed_all(db, repos_root)
        db.add(WatchlistSignal(
            id="NORTH-STAR-SYNTHETIC-SIGNAL",
            theme_slug="sample-support-demo",
            kpi="synthetic evidence pin check",
            baseline_dec_2026="unchanged source bytes",
            bull_confirmation_2027="source digest changes when bytes change",
            bear_disproof_2027="source digest stays identical after bytes change",
            cadence="on each fixture update",
            status="watch",
        ))
        db.commit()

    packet_path = "/api/v1/atlas/contracts/evidence-bundles/" + theme_id
    draft_bundle = client.get(packet_path).json()
    claim = draft_bundle["claims"][0]
    assert claim["review_status"] == "draft_awaiting_meaning_review"
    assert claim["claims_allowed"] is False
    source = draft_bundle["sources"][0]
    assert source["revision_kind"] == "git_commit"
    assert source["access_class"] == "synthetic"
    assert len(source["sha256"]) == 64

    review = client.post("/api/v1/atlas/reviews", json={
        "theme_id": theme_id,
        "decision": "accept",
        "reviewer": "ignored-client-label",
        "rationale": "Synthetic CI reviewer checked the packet bytes and falsifiable test.",
        "disproof_verified": True,
    })
    assert review.status_code == 200, review.text
    assert review.json()["reviewer"] == "ci-reviewer"
    accepted_bundle = client.get(packet_path).json()
    assert accepted_bundle["claims"][0]["claims_allowed"] is True
    assert accepted_bundle["claims"][0]["review_ref"] == review.json()["id"]
    assert accepted_bundle["sources"][0]["sha256"] == source["sha256"]
    with client.sessions() as db:
        theme_row = db.get(ThemeRecord, theme_id)
        theme_row.mml_json = {
            **theme_row.mml_json,
            "claims_allowed": False,
            "review_status": "draft_awaiting_meaning_review",
        }
        db.commit()
    projected_theme = client.get(f"/api/v1/atlas/themes/{theme_id}").json()
    assert projected_theme["mml_json"]["claims_allowed"] is True
    assert projected_theme["mml_json"]["review_status"] == "accepted_after_meaning_review"
    assert client.get(packet_path).json()["claims"][0]["claims_allowed"] is True

    review_proposal_response = client.post("/api/v1/atlas/reviews/proposals", json={
        "idempotency_key": "north-star-synthetic-review-publication",
    })
    assert review_proposal_response.status_code == 200, review_proposal_response.text
    review_proposal = review_proposal_response.json()
    assert review_proposal["source_review_ids"] == [review.json()["id"]]
    review_publication = _validate_proposal_in_disposable_worktree(review_proposal, tmp_path)
    assert "data/review-ledger.json" in review_publication["changed_paths"]
    review_delivery = client.post(
        f"/api/v1/atlas/publication/review_ledger/{review_proposal['id']}/events",
        json=review_publication["delivery_event"],
    )
    assert review_delivery.status_code == 200, review_delivery.text
    assert review_delivery.json()["event"]["snapshot_sha256"] == review_proposal["snapshot_sha256"]

    fabric_plans = []
    for seq_len in (512, 4096):
        fabric_response = client.post("/api/v1/fabric/plan", json={
            "seq_len": seq_len, "batch_size": 1, "output_tokens": 8,
            "ttft_sla_ms": 5000, "tpot_sla_ms": 100,
        })
        assert fabric_response.status_code == 200
        fabric_plans.append(fabric_response.json())
    assert all(plan["telemetry_mode"] == "simulated_physics_kernel" for plan in fabric_plans)
    assert all(plan["claims_allowed"] is False for plan in fabric_plans)
    agent_response = client.post("/api/v1/departments/runs", json={
        "blueprint_id": "roofline-plan-review",
        "input_contract": _plan_review_input(accepted_bundle, fabric_plans),
    })
    assert agent_response.status_code == 201, agent_response.text
    run = client.get(f"/api/v1/departments/runs/{agent_response.json()['id']}").json()
    assert run["status"] == "completed", [item.get("reason") for item in run.get("flywheel_alerts", [])]
    result = run["nodes"][-1]["output_json"]
    assert result["plan_review_state"] == "verifiers_passed_pending_human_decision"
    assert result["claims_allowed"] is False and result["execution_authorized"] is False
    assert run["events"][0]["budget"]["provider_calls"] == 0
    assert run["events"][0]["budget"]["external_writes"] == 0
    assert all(len(item["sha256"]) == 64 for item in run["platform_contracts"])

    replay = client.post(f"/api/v1/departments/runs/{run['id']}/replay")
    assert replay.status_code == 201, replay.text
    replay_state = client.get(f"/api/v1/departments/runs/{replay.json()['id']}").json()
    comparison = next(event for event in replay_state["events"] if event.get("event_type") == "replay_comparison")
    assert comparison["gate_results_match"]
    assert comparison["input_sha256"] == replay.json()["input_sha256"]

    observation_input = {
        "signal_id": "NORTH-STAR-SYNTHETIC-SIGNAL",
        "status": "confirmed",
        "observed_value": 1,
        "unit": "sha256-change-check",
        "evidence": "Synthetic fixture evidence only; not a real-world KPI observation.",
        "evaluator": "ignored-client-label",
        "source_url": "https://example.test/north-star-synthetic",
        "agent_run_id": run["id"],
        "agent_replay_run_id": replay_state["id"],
        "meaning_review_id": review.json()["id"],
    }
    bad_link_response = client.post("/api/v1/atlas/watchlist/evaluate", json={
        **observation_input,
        "agent_replay_run_id": "unknown-replay-run",
    })
    assert bad_link_response.status_code == 422
    fixture_path = repos_root / "north-star-synthetic-fixture" / "mml" / "sample-support-demo.json"
    original_fixture = fixture_path.read_bytes()
    fixture_path.write_bytes(original_fixture + b"\n")
    stale_review_response = client.post("/api/v1/atlas/watchlist/evaluate", json=observation_input)
    fixture_path.write_bytes(original_fixture)
    assert stale_review_response.status_code == 409
    observation_response = client.post("/api/v1/atlas/watchlist/evaluate", json=observation_input)
    assert observation_response.status_code == 200, observation_response.text
    observation = observation_response.json()["evaluation"]
    assert observation["review_status"] == "candidate_unverified"
    assert observation["evidence_class"] == "synthetic"
    assert observation_response.json()["status"] == "watch"
    meaning_review_link = observation["meaning_review_link"]
    assert meaning_review_link["review_id"] == review.json()["id"]
    assert meaning_review_link["theme_id"] == theme_id
    assert meaning_review_link["reviewer_id"] == review.json()["reviewer"]
    assert meaning_review_link["source_sha256"] == source["sha256"]
    assert meaning_review_link["decision"] == "accept" and meaning_review_link["claims_allowed"] is True
    run_link = observation["agentos_run_link"]
    assert run_link["agent_run_id"] == run["id"]
    assert run_link["agent_replay_run_id"] == replay_state["id"]
    assert len(run_link["execution_plan_sha256"]) == 64
    assert len(run_link["decision_receipt_sha256"]) == 64
    assert run_link["replay_comparison_sha256"] == hashlib.sha256(
        json.dumps(comparison, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()

    decision_response = client.post("/api/v1/decisions/extraction/runs", json={})
    assert decision_response.status_code == 201, decision_response.text
    decision_id = decision_response.json()["id"]
    signed_review = client.post(
        f"/api/v1/decisions/extraction/runs/{decision_id}/review",
        json={
            "action": "hold",
            "reviewer": "synthetic-ci-reviewer",
            "rationale": "Synthetic end-to-end reopening check.",
            "reopen_when": "The linked Atlas observation meets the recorded condition.",
            "vetoes": [],
            "inspected_cases": [],
        },
    )
    assert signed_review.status_code == 200, signed_review.text
    reopening_response = client.post(
        f"/api/v1/decisions/extraction/runs/{decision_id}/outcomes",
        json={
            "sample_id": "d731fe87-61c9-4983-a12e-a2c843e7d2bd",
            "source": "Synthetic linked Atlas observation",
            "observer": "synthetic-ci-reviewer",
            "environment": "shadow",
            "audited": 1,
            "unsupported": 1,
            "condition_observed": True,
            "origin_observation": {
                "kind": "watchlist_observation",
                "id": observation["id"],
            },
            "additional_evidence_required": "Compare the KPI against another pinned source.",
            "note": "Synthetic reopening fixture; not a measured production result.",
        },
    )
    assert reopening_response.status_code == 200, reopening_response.text
    assert reopening_response.json()["reopen"] is True
    assert reopening_response.json()["origin_observation"]["id"] == observation["id"]
    assert len(reopening_response.json()["origin_observation"]["sha256"]) == 64
    outcome_state = client.get(
        f"/api/v1/decisions/extraction/runs/{decision_id}/outcomes"
    ).json()
    assert outcome_state["needs_review"] is True
    assert outcome_state["observations"][0]["additional_evidence_required"] == (
        "Compare the KPI against another pinned source."
    )
    resolution_response = client.post(
        f"/api/v1/decisions/extraction/runs/{decision_id}/outcomes",
        json={
            "sample_id": "1c9ac344-d7f4-495e-aab7-7c3487da53ef",
            "source": "Synthetic independent source comparison",
            "observer": "synthetic-ci-reviewer",
            "environment": "shadow",
            "audited": 1,
            "unsupported": 0,
            "condition_observed": False,
            "origin_observation": {
                "kind": "watchlist_observation",
                "id": observation["id"],
            },
            "resolves_sample_id": "d731fe87-61c9-4983-a12e-a2c843e7d2bd",
            "resolution_evidence": "A second pinned source independently confirms the recorded KPI.",
            "note": "Synthetic resolution fixture; not a measured production result.",
        },
    )
    assert resolution_response.status_code == 200, resolution_response.text
    resolved_state = client.get(
        f"/api/v1/decisions/extraction/runs/{decision_id}/outcomes"
    ).json()
    assert resolved_state["needs_review"] is False
    assert resolved_state["unresolved_sample_ids"] == []
    assert len(resolved_state["observations"]) == 2

    watchlist_proposal_response = client.post("/api/v1/atlas/watchlist/observations/proposals", json={
        "observation_ids": [observation["id"]],
        "idempotency_key": "north-star-synthetic-watchlist-publication",
    })
    assert watchlist_proposal_response.status_code == 200, watchlist_proposal_response.text
    watchlist_proposal = watchlist_proposal_response.json()
    assert watchlist_proposal["payload"]["version"] == "1.1"
    proposal_export_path = os.environ.get("NORTH_STAR_E2E_WATCHLIST_PROPOSAL_OUT")
    if proposal_export_path:
        export_path = Path(proposal_export_path).expanduser().resolve()
        export_path.parent.mkdir(parents=True, exist_ok=True)
        export_path.write_text(json.dumps(watchlist_proposal, indent=2) + "\n", encoding="utf-8")
    assert watchlist_proposal["source_observation_ids"] == [observation["id"]]
    assert watchlist_proposal["payload"]["entries"][0]["review_status"] == "candidate_for_human_review"
    proposal_run_link = watchlist_proposal["payload"]["entries"][0]["agentos_run_link"]
    proposal_review_link = watchlist_proposal["payload"]["entries"][0]["meaning_review_link"]
    assert proposal_run_link["agent_run_id"] == run["id"]
    assert proposal_run_link["agent_replay_run_id"] == replay_state["id"]
    # The API adds the theme ID only for authenticated UI navigation; the
    # frozen public proposal retains its existing versioned review-link shape.
    assert proposal_review_link == {
        key: value for key, value in meaning_review_link.items() if key != "theme_id"
    }
    assert proposal_review_link["reviewer_id"] == review.json()["reviewer"]
    legacy_proposal = json.loads(json.dumps(watchlist_proposal))
    legacy_proposal["payload"]["version"] = "1.0"
    for entry in legacy_proposal["payload"]["entries"]:
        if entry["meaning_review_link"]:
            entry["meaning_review_link"].pop("reviewer_id")
    legacy_proposal["payload_sha256"] = _canonical_sha256(legacy_proposal["payload"])
    legacy_snapshot = {
        "base_revision": legacy_proposal["base_revision"],
        "observation_ids": legacy_proposal["source_observation_ids"],
        "payload": legacy_proposal["payload"],
    }
    legacy_proposal["snapshot_sha256"] = _canonical_sha256(legacy_snapshot)
    legacy_record = {
        "id": legacy_proposal["id"],
        "request_key": legacy_proposal["request_key"],
        "snapshot_sha256": legacy_proposal["snapshot_sha256"],
        "payload_sha256": legacy_proposal["payload_sha256"],
        "base_revision": legacy_proposal["base_revision"],
        "observation_ids": legacy_proposal["source_observation_ids"],
        "payload": legacy_proposal["payload"],
        "status": legacy_proposal["status"],
        "created_at": legacy_proposal["created_at"],
    }
    if legacy_proposal.get("tenant_id") is not None:
        legacy_record["tenant_id"] = legacy_proposal["tenant_id"]
    if legacy_proposal.get("created_by") is not None:
        legacy_record["created_by"] = legacy_proposal["created_by"]
    legacy_proposal["record_sha256"] = _canonical_sha256(legacy_record)
    publisher_path = REPO_ROOT / "scripts/publish_review_ledger_proposal.py"
    publisher_spec = importlib.util.spec_from_file_location(
        "north_star_publisher_compat", publisher_path
    )
    assert publisher_spec and publisher_spec.loader
    publisher_module = importlib.util.module_from_spec(publisher_spec)
    publisher_spec.loader.exec_module(publisher_module)
    publisher_module.verify_proposal(legacy_proposal)
    publication = _validate_proposal_in_disposable_worktree(watchlist_proposal, tmp_path)
    assert "data/watchlist-observation-candidates.json" in publication["changed_paths"]
    delivery_event = client.post(
        f"/api/v1/atlas/publication/watchlist_observation_candidates/{watchlist_proposal['id']}/events",
        json=publication["delivery_event"],
    )
    assert delivery_event.status_code == 200, delivery_event.text
    assert delivery_event.json()["event"]["status"] == "validated"
    assert delivery_event.json()["event"]["observation"] == "operator_reported_publisher_result"
    assert client.get(
        f"/api/v1/atlas/publication/watchlist_observation_candidates/{watchlist_proposal['id']}/events"
    ).json()[0]["event_sha256"] == delivery_event.json()["event_sha256"]
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    from build_site import build_watchlist

    rendered_site = build_watchlist(
        {"themes": []}, {}, {"signals": []}, {}, watchlist_proposal["payload"]
    )
    assert run["id"] in rendered_site and replay_state["id"] in rendered_site
    assert proposal_run_link["decision_receipt_sha256"] in rendered_site
    assert review.json()["id"] in rendered_site and source["sha256"] in rendered_site
    assert "claims_allowed: true" in rendered_site
    assert "evidence class <code>synthetic</code>" in rendered_site

    # Candidate status stays separate from the review ledger and successful bounded run.
    final_signals = {item["id"]: item for item in client.get("/api/v1/atlas/watchlist").json()}
    assert final_signals["NORTH-STAR-SYNTHETIC-SIGNAL"]["status"] == "watch"
    assert client.get("/api/v1/atlas/watchlist/observations?signal_id=NORTH-STAR-SYNTHETIC-SIGNAL").json()[0]["id"] == observation["id"]
