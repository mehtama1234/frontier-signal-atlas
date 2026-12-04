"""Prove plan-review recovery across a real AgentOS server process restart.

This local-only check kills the first server process after a verifier checkpoint
is committed, restarts against the same SQLite file, and observes the recovery
scanner complete the run with its normal non-authorizing receipt.
"""

from __future__ import annotations

import json
import hashlib
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "platform" / "backend"

SERVER = r'''
import os
import uvicorn
if os.environ.get("CRASH_AFTER_CHECKPOINT") == "1":
    from app.db.models import DepartmentRun
    from app.db.session import Session
    from app.services import agent_dag
    def crash_after_checkpoint(run_id, **_kwargs):
        with Session() as db:
            run = db.get(DepartmentRun, run_id)
            first = agent_dag.nodes(db, run_id)[0]
            first.output_json = agent_dag.produce(
                db, first.role, {"_platform_input": run.recovery_input_json}
            )
            agent_dag.event(db, run, first, "passed", "Committed before process termination")
            db.commit()
        os._exit(73)
    agent_dag._advance_body = crash_after_checkpoint
uvicorn.run("app.main:app", host="127.0.0.1", port=int(os.environ["PORT"]))
'''


def roofline_plan_input(evidence_bundle: dict | None = None) -> dict:
    contracts = ROOT / "contracts" / "platform" / "v1"
    mission = json.loads((contracts / "examples/mission-spec.json").read_text())
    evidence = evidence_bundle or json.loads((contracts / "examples/evidence-bundle.json").read_text())
    mission["evidence_bundle_refs"] = [evidence["id"]]
    mission["workload"] = {
        "family": "serving",
        "profile": {
            "profile_version": "rooflineos.serving.v1", "modality": "llm",
            "hardware_id": "h100_sxm_80gb", "model_params_b": 70, "num_devices": 8,
            "task_evaluation_sha256": "a" * 64, "task_evaluation_case_count": 10,
        },
        "task_evaluation_ref": "eval-suite:agent-task-v1",
    }
    mission["constraints"] = [
        {"name": "task_quality", "operator": "gte", "value": 0.8, "unit": "ratio"},
        {"name": "ttft_ms", "operator": "lte", "value": 500, "unit": "ms"},
        {"name": "tpot_ms", "operator": "lte", "value": 35, "unit": "ms"},
    ]

    def digest(value: dict) -> str:
        raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    plan = json.loads((contracts / "examples/plan-bundle.json").read_text())
    plan["mission_sha256"] = digest(mission)
    plan["candidates"] = [
        {
            "candidate_id": f"candidate-{hardware_id}",
            "components": [{"kind": "simulated_serving_plan", "hardware_id": hardware_id, "simulated_feasible": True}],
            "assumptions": ["Synthetic workflow test; no hardware was run."],
            "metrics": [{
                "metric": "hourly_fleet_cost", "unit": "USD/hour", "value": 10.0,
                "availability": "available", "evidence_class": "simulated", "unavailable_reason": None,
            }],
            "verification_plan": ["Run the declared task evaluation on an explicitly supported target."],
            "deployment_ref": None,
        }
        for hardware_id in ("h100_sxm_80gb", "b200_192gb")
    ]
    plan["extensions"] = {
        "rooflineos": {
            "telemetry_mode": "simulated_physics_kernel", "claims_allowed": False,
            "evidence_bundle_sha256": {evidence["id"]: digest(evidence)},
        }
    }
    return {"mission_spec": mission, "evidence_bundles": [evidence], "plan_bundle": plan}


def request(url: str, *, method: str = "GET", payload: dict | None = None) -> dict:
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        url, data=data, method=method,
        headers={"Authorization": "Bearer local-fixture", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=5) as response:
        return json.loads(response.read())


def wait_for_server(base: str, process: subprocess.Popen, log: Path) -> None:
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"AgentOS exited ({process.returncode}): {log.read_text()[-4000:]}")
        try:
            request(f"{base}/api/v1/health")
            return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.1)
    raise TimeoutError(f"AgentOS did not start: {log.read_text()[-4000:]}")


def start_server(db_path: Path, port: int, log_path: Path, *, crash: bool) -> subprocess.Popen:
    env = os.environ.copy()
    env.update({
        "DATABASE_URL": f"sqlite:///{db_path}",
        "PLATFORM_ENVIRONMENT": "local",
        "PLATFORM_AUTH_LOCAL_FIXTURE": "true",
        "AGENTOS_PLAN_REVIEW_RECOVERY_INTERVAL_SECONDS": "1",
        "PORT": str(port),
    })
    if crash:
        env["CRASH_AFTER_CHECKPOINT"] = "1"
    else:
        env.pop("CRASH_AFTER_CHECKPOINT", None)
    return subprocess.Popen(
        [sys.executable, "-c", SERVER], cwd=BACKEND, env=env,
        stdout=log_path.open("w"), stderr=subprocess.STDOUT,
    )


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="agentos-process-recovery-") as tmp:
        folder = Path(tmp)
        db_path = folder / "agentos.db"
        port = free_port()
        base = f"http://127.0.0.1:{port}/api/v1"
        first_log, second_log = folder / "first.log", folder / "second.log"
        first = start_server(db_path, port, first_log, crash=True)
        second = None
        try:
            wait_for_server(f"http://127.0.0.1:{port}", first, first_log)
            created = request(
                f"{base}/departments/runs", method="POST",
                payload={"blueprint_id": "roofline-plan-review", "input_contract": roofline_plan_input()},
            )
            run_id = created["id"]
            try:
                first.wait(timeout=15)
            except subprocess.TimeoutExpired as exc:
                raise AssertionError("the injected process crash did not occur") from exc
            assert first.returncode == 73, f"expected injected crash, got {first.returncode}"

            # Keep the stored worker lease intact and wait for its real expiry.
            with sqlite3.connect(db_path) as db:
                row = db.execute(
                    "SELECT status, events, worker_lease_expires_at_epoch FROM department_runs WHERE id=?",
                    (run_id,),
                ).fetchone()
                assert row and row[0] == "running"
                events = json.loads(row[1])
                assert any(e.get("status") == "passed" for e in events)
                lease_expires_at = row[2]
                assert isinstance(lease_expires_at, (int, float))
            natural_expiry_wait = max(0, lease_expires_at - time.time()) + 0.1
            print(f"Waiting {natural_expiry_wait:.1f}s for the persisted worker lease to expire...")
            time.sleep(natural_expiry_wait)

            second = start_server(db_path, port, second_log, crash=False)
            wait_for_server(f"http://127.0.0.1:{port}", second, second_log)
            deadline = time.monotonic() + 15
            detail = None
            while time.monotonic() < deadline:
                detail = request(f"{base}/departments/runs/{run_id}")
                if detail["status"] != "running":
                    break
                time.sleep(0.1)
            assert detail and detail["status"] == "completed", (detail or {}).get("status")
            recovery = next(e for e in detail["events"] if e.get("event_type") == "automatic_recovery_started")
            assert recovery["origin"] == "startup_scanner"
            assert recovery["provider_calls"] == recovery["external_writes"] == 0
            contracts = {item["contract_type"]: item["contract"] for item in detail["platform_contracts"]}
            receipt = contracts["DecisionReceipt"]
            assert receipt["decision"] == "hold" and receipt["claims_allowed"] is False
            final_output = detail["nodes"][-1]["output_json"]
            assert final_output["execution_authorized"] is False
            print(json.dumps({
                "result": "passed",
                "restart_boundary": "separate server OS processes",
                "first_process_exit": first.returncode,
                "recovered_run_id": run_id,
                "recovery_origin": recovery["origin"],
                "provider_calls": recovery["provider_calls"],
                "external_writes": recovery["external_writes"],
                "receipt": receipt["decision"],
                "claims_allowed": receipt["claims_allowed"],
                "execution_authorized": final_output["execution_authorized"],
                "lease_expiry": "natural persisted 30-second lease expiry",
            }, indent=2))
            return 0
        finally:
            for proc in (first, second):
                if proc is not None and proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
