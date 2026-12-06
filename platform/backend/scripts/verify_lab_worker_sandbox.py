"""Verify the Compose lab worker enforces its configured local sandbox."""
from __future__ import annotations

import os
from pathlib import Path

import httpx


repos_root = Path(os.environ["REPOS_ROOT"]).resolve()
source = repos_root / "frontier-signal-atlas/platform/backend/tests/fixtures/labs/worker_boundary_probe.py"
token = os.environ["LAB_WORKER_TOKEN"]
response = httpx.post(
    "http://lab-worker:8001/internal/run",
    json={"source_path": str(source), "max_wall_time_s": 5},
    headers={"Authorization": f"Bearer {token}"},
    timeout=10,
    trust_env=False,
)
if response.status_code >= 400:
    raise RuntimeError(f"Compose lab worker rejected the sandbox probe ({response.status_code}): {response.text[:240]}")
metrics = response.json()["metrics"]
expected = {
    "provider_secret": None,
    "worker_uid": 65534,
    "capability_effective_set": "0000000000000000",
    "capability_permitted_set": "0000000000000000",
    "capability_inheritable_set": "0000000000000000",
    "no_new_privs": "1",
    "capability_bounding_set": "0000000000000000",
    "proc_hidden": True,
    "process_limit_enforced": True,
    "host_configuration_hidden": True,
    "host_state_hidden": True,
    "network_isolated": True,
    "filesystem_read_only": True,
    "only_scratch_writable": True,
    "process_limit": [32, 32],
    "cpu_limit": [5, 6],
    "memory_limit": [512 * 1024 * 1024] * 2,
    "file_limit": [16 * 1024 * 1024] * 2,
    "descriptor_limit": [64, 64],
    "core_limit": [0, 0],
    "repo_mount_hidden": True,
    "home_hidden": True,
}
assert {key: metrics.get(key) for key in expected} == expected, metrics
assert isinstance(metrics.get("worker_groups"), list) and all(
    group == 65534 for group in metrics["worker_groups"]
), metrics
print("Compose lab worker sandbox boundary probe passed")
