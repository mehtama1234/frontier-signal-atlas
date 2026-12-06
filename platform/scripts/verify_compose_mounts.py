#!/usr/bin/env python3
"""Validate the live Compose backend mounts against its declared source binds."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.compose_security import (  # noqa: E402
    EXPECTED_SERVICE_RESOURCES,
    validate_backend_mounts,
    validate_lab_worker_isolation,
    validate_service_resources,
)


def _run(*command: str) -> str:
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()


def main() -> int:
    compose = json.loads(_run("docker", "compose", "config", "--format", "json"))
    if compose.get("networks", {}).get("lab_rpc", {}).get("internal") is not True:
        raise ValueError("Compose lab RPC network must be internal-only.")
    if compose["services"]["lab-worker"].get("ports"):
        raise ValueError("Compose lab worker must not publish a host port.")
    container_ids = _run("docker", "compose", "ps", "-q", "backend").splitlines()
    if len(container_ids) != 1:
        raise RuntimeError("Expected exactly one running Compose backend container.")
    inspected = json.loads(_run("docker", "inspect", container_ids[0]))[0]
    result = validate_backend_mounts(compose["services"]["backend"].get("volumes", []), inspected)
    for service_name in EXPECTED_SERVICE_RESOURCES:
        ids = _run("docker", "compose", "ps", "-q", service_name).splitlines()
        if len(ids) != 1:
            raise RuntimeError(f"Expected exactly one running Compose {service_name} container.")
        container = json.loads(_run("docker", "inspect", ids[0]))[0]
        validate_service_resources(service_name, compose["services"][service_name], container)
        if service_name == "lab-worker":
            validate_lab_worker_isolation(container)
    print(
        f"verified {result['read_only_bind_count']} read-only backend source mounts, "
        "no additional mounts or privileged mode, isolated lab-worker policy, "
        "and CPU/memory/swap limits on all five services"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
