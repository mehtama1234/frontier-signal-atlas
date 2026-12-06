import os

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError


@pytest.mark.parametrize(
    "model,x,y,expected",
    [
        ("rsi", 0.5, 1.75, 1 / (0.5 / 50 + 0.5 / 1.75)),
        ("hpma", 25, 0.95, (1 - 0.06 * (0.05 + 0.95 * 0.06)) ** 25),
        ("spot_compute", 5, 5, 2.5),
        ("kelly_survival", 0, 0.65, 100),
    ],
)
def test_reference_cell(client, model, x, y, expected):
    result = client.post(
        "/api/v1/labs/phase-sweep", json=dict(model=model, x_values=[x], y_values=[y])
    ).json()
    assert result["matrix"][0][0] == pytest.approx(expected)


def test_live_lab(client):
    lab = next(
        l
        for l in client.get("/api/v1/labs").json()
        if l["repo_id"] == "frontier-signal-atlas"
    )
    response = client.post("/api/v1/labs/{repo_id}/{lab_id}/run".format(**lab))
    assert response.status_code == 200, response.text
    actual = response.json()
    assert actual["metrics"]
    assert actual["execution_id"]
    latest = next(l for l in client.get("/api/v1/labs").json() if l["id"] == lab["id"])
    assert latest["last_metrics_json"] == actual["metrics"]
    assert latest["last_execution_by"] == "ci-reviewer"
    history = client.get("/api/v1/labs/runs").json()
    saved_run = next(item for item in history if item["execution_id"] == actual["execution_id"])
    assert saved_run["status"] == "completed"
    assert [event["status"] for event in saved_run["events"]] == ["running", "completed"]
    assert client.post("/api/v1/labs/no/missing/run").status_code == 404


def test_lab_execution_results_are_private_to_authenticated_tenant(client, monkeypatch):
    from app.config import settings
    from app.services import reviewer_auth
    from app.routers import labs as labs_router

    principals = {
        "team-a-operator": {"tenant_id": "team-a", "token": "a" * 40, "capabilities": ["api.mutate"]},
        "team-b-operator": {"tenant_id": "team-b", "token": "b" * 40, "capabilities": ["api.mutate"]},
    }
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(reviewer_auth, "_access_policy", lambda: (2, principals))
    client.app.dependency_overrides.pop(reviewer_auth.authenticated_reviewer, None)
    monkeypatch.setattr(labs_router, "execute", lambda _path: {"metrics": {"score": 17}, "takeaway": "fixture"})
    header_a = {"Authorization": "Bearer " + "a" * 40}
    header_b = {"Authorization": "Bearer " + "b" * 40}
    lab = client.get("/api/v1/labs", headers=header_a).json()[0]
    assert lab["last_metrics_json"] is None
    run = client.post(f"/api/v1/labs/{lab['repo_id']}/{lab['lab_id']}/run", headers=header_a)
    assert run.status_code == 200, run.text
    assert run.json()["created_by"] == "team-a-operator"
    own = next(item for item in client.get("/api/v1/labs", headers=header_a).json() if item["id"] == lab["id"])
    other = next(item for item in client.get("/api/v1/labs", headers=header_b).json() if item["id"] == lab["id"])
    assert own["last_metrics_json"] == {"score": 17}
    assert own["last_execution_by"] == "team-a-operator"
    assert other["last_metrics_json"] is None
    assert other["last_execution_by"] is None
    own_history = client.get("/api/v1/labs/runs", headers=header_a).json()
    other_history = client.get("/api/v1/labs/runs", headers=header_b).json()
    assert any(item["execution_id"] == run.json()["execution_id"] for item in own_history)
    assert not other_history


def test_lab_worker_rejection_is_persisted_as_tenant_private_event(client, monkeypatch):
    from fastapi import HTTPException
    from app.config import settings
    from app.services import reviewer_auth
    from app.routers import labs as labs_router

    principals = {
        "team-a-operator": {"tenant_id": "team-a", "token": "a" * 40, "capabilities": ["api.mutate"]},
        "team-b-operator": {"tenant_id": "team-b", "token": "b" * 40, "capabilities": ["api.mutate"]},
    }
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(reviewer_auth, "_access_policy", lambda: (2, principals))
    client.app.dependency_overrides.pop(reviewer_auth.authenticated_reviewer, None)
    def busy(_path):
        raise HTTPException(429, "Isolated lab execution failed", headers={"Retry-After": "1"})
    monkeypatch.setattr(labs_router, "execute", busy)
    header_a = {"Authorization": "Bearer " + "a" * 40}
    header_b = {"Authorization": "Bearer " + "b" * 40}
    lab = client.get("/api/v1/labs", headers=header_a).json()[0]
    rejected = client.post(f"/api/v1/labs/{lab['repo_id']}/{lab['lab_id']}/run", headers=header_a)
    assert rejected.status_code == 429
    own = client.get("/api/v1/labs/runs", headers=header_a).json()
    other = client.get("/api/v1/labs/runs", headers=header_b).json()
    assert len(own) == 1
    assert own[0]["status"] == "rejected"
    assert own[0]["reason"] == "Lab worker is at its local execution limit"
    assert [event["status"] for event in own[0]["events"]] == ["running", "rejected"]
    assert not other
    rejected_id = own[0]["execution_id"]

    from app.db.models import LabExecutionEvent
    stale_id = "stale-running-attempt"
    with client.sessions() as db:
        db.add(LabExecutionEvent(
            id="stale-running-event", execution_id=stale_id, lab_id=lab["id"],
            tenant_id="team-a", created_by="team-a-operator", created_at="2000-01-01T00:00:00+00:00",
            status="running", reason=None,
        ))
        db.commit()
    own = client.get("/api/v1/labs/runs", headers=header_a).json()
    stale = next(item for item in own if item["execution_id"] == stale_id)
    assert stale["status"] == "interrupted"
    assert "stopped before recording" in stale["reason"]
    with client.sessions() as db:
        with pytest.raises(IntegrityError, match="append-only"):
            db.execute(
                text("UPDATE lab_execution_events SET status = 'completed' WHERE execution_id = :id"),
                {"id": rejected_id},
            )
            db.commit()


def test_lab_worker_has_resource_limits_and_no_provider_secret(tmp_path, monkeypatch):
    from app.services import lab_runner

    source = tmp_path / "safe_fixture.py"
    source.write_text(
        f"host_network_namespace = {os.stat('/proc/self/ns/net').st_ino}\n"
        f"host_mount_namespace = {os.stat('/proc/self/ns/mnt').st_ino}\n"
        "def simulate():\n"
        "    import errno\n"
        "    import os\n"
        "    import resource\n"
        "    import re\n"
        "    import socket\n"
        "    from pathlib import Path\n"
        "    children = []\n"
        "    process_limit_enforced = False\n"
        "    for _ in range(40):\n"
        "        try:\n"
        "            child = os.fork()\n"
        "        except OSError as exc:\n"
        "            process_limit_enforced = exc.errno == errno.EAGAIN\n"
        "            break\n"
        "        if child == 0:\n"
        "            os._exit(0)\n"
        "        children.append(child)\n"
        "    for child in children:\n"
        "        os.waitpid(child, 0)\n"
        "    probe = socket.socket()\n"
        "    probe.settimeout(0.25)\n"
        "    try:\n"
        "        probe.connect(('1.1.1.1', 53))\n"
        "        network_isolated = False\n"
        "    except OSError:\n"
        "        network_isolated = True\n"
        "    finally:\n"
        "        probe.close()\n"
        "    status = Path('/proc/self/status').read_text()\n"
        "    capability_bounding_set = re.search(r'^CapBnd:\\s+([0-9a-f]+)$', status, re.M).group(1)\n"
        "    capability_effective_set = re.search(r'^CapEff:\\s+([0-9a-f]+)$', status, re.M).group(1)\n"
        "    try:\n"
        "        Path('/usr/sandbox-write-probe').write_text('bad')\n"
        "        filesystem_read_only = False\n"
        "    except OSError:\n"
        "        filesystem_read_only = True\n"
        "    Path('scratch-write-probe').write_text('ok')\n"
        "    try:\n"
        "        Path('/tmp/outside-scratch-probe').write_text('bad')\n"
        "        only_scratch_writable = False\n"
        "    except OSError:\n"
        "        only_scratch_writable = True\n"
        "    return {'metrics': {'provider_secret': os.getenv('OPENAI_COMPAT_API_KEY'),\n"
        "        'worker_uid': os.getuid(),\n"
        "        'capability_bounding_set': capability_bounding_set,\n"
        "        'capability_effective_set': capability_effective_set,\n"
        "        'process_limit_enforced': process_limit_enforced,\n"
        "        'host_configuration_hidden': not Path('/etc/passwd').exists(),\n"
        "        'host_state_hidden': not Path('/var/lib').exists(),\n"
        "        'network_isolated': network_isolated,\n"
        "        'network_namespace_isolated': os.stat('/proc/self/ns/net').st_ino != host_network_namespace,\n"
        "        'mount_namespace_isolated': os.stat('/proc/self/ns/mnt').st_ino != host_mount_namespace,\n"
        "        'filesystem_read_only': filesystem_read_only and bool(os.statvfs('/usr').f_flag & os.ST_RDONLY),\n"
        "        'only_scratch_writable': only_scratch_writable,\n"
        "        'process_limit': resource.getrlimit(resource.RLIMIT_NPROC),\n"
        "        'cpu_limit': resource.getrlimit(resource.RLIMIT_CPU),\n"
        "        'memory_limit': resource.getrlimit(resource.RLIMIT_AS),\n"
        "        'file_limit': resource.getrlimit(resource.RLIMIT_FSIZE),\n"
        "        'descriptor_limit': resource.getrlimit(resource.RLIMIT_NOFILE),\n"
        "        'core_limit': resource.getrlimit(resource.RLIMIT_CORE),\n"
        "        'workspace_source_hidden': not Path('/workspace/frontier-signal-atlas').exists(),\n"
        "        'home_hidden': not Path('/home/agent').exists()}}\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("OPENAI_COMPAT_API_KEY", "fixture-secret-must-not-cross")
    result = lab_runner.execute(source)
    assert result["metrics"]["provider_secret"] is None
    assert result["metrics"]["worker_uid"] == 65534
    assert result["metrics"]["capability_bounding_set"] == "0000000000000000"
    assert result["metrics"]["capability_effective_set"] == "0000000000000000"
    assert result["metrics"]["process_limit_enforced"] is True
    assert result["metrics"]["host_configuration_hidden"] is True
    assert result["metrics"]["host_state_hidden"] is True
    assert result["metrics"]["network_isolated"] is True
    assert result["metrics"]["network_namespace_isolated"] is True
    assert result["metrics"]["mount_namespace_isolated"] is True
    assert result["metrics"]["filesystem_read_only"] is True
    assert result["metrics"]["only_scratch_writable"] is True
    assert result["metrics"]["process_limit"] == [lab_runner.MAX_LAB_PROCESSES] * 2
    assert result["metrics"]["cpu_limit"] == [5, 6]
    assert result["metrics"]["memory_limit"] == [512 * 1024 * 1024] * 2
    assert result["metrics"]["file_limit"] == [16 * 1024 * 1024] * 2
    assert result["metrics"]["descriptor_limit"] == [64, 64]
    assert result["metrics"]["core_limit"] == [0, 0]
    assert result["metrics"]["workspace_source_hidden"] is True
    assert result["metrics"]["home_hidden"] is True


def test_lab_worker_fails_closed_without_bubblewrap(tmp_path, monkeypatch):
    from fastapi import HTTPException
    from app.services import lab_runner

    source = tmp_path / "fixture.py"
    source.write_text("def simulate(): return {'metrics': {}}\n", encoding="utf-8")
    monkeypatch.setattr(lab_runner.shutil, "which", lambda _: None)
    with pytest.raises(HTTPException) as error:
        lab_runner.execute(source)
    assert error.value.status_code == 503


def test_lab_worker_reports_unavailable_sandbox_namespaces(tmp_path, monkeypatch):
    from fastapi import HTTPException
    from app.services import lab_runner

    source = tmp_path / "fixture.py"
    source.write_text("def simulate(): return {'metrics': {}}\n", encoding="utf-8")
    fake_bwrap = tmp_path / "bwrap"
    fake_bwrap.write_text("#!/bin/sh\necho 'namespace unavailable' >&2\nexit 1\n", encoding="utf-8")
    fake_bwrap.chmod(0o755)
    original_which = lab_runner.shutil.which
    monkeypatch.setattr(
        lab_runner.shutil,
        "which",
        lambda name: str(fake_bwrap) if name == "bwrap" else original_which(name),
    )
    with pytest.raises(HTTPException) as error:
        lab_runner.execute(source)
    assert error.value.status_code == 503
