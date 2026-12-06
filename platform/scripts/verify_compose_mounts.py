#!/usr/bin/env python3
"""Validate the live Compose backend mounts against its declared source binds."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.compose_security import validate_backend_mounts, validate_service_resources  # noqa: E402


def _run(*command: str) -> str:
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()


def main() -> int:
    compose = json.loads(_run("docker", "compose", "config", "--format", "json"))
    container_ids = _run("docker", "compose", "ps", "-q", "backend").splitlines()
    if len(container_ids) != 1:
        raise RuntimeError("Expected exactly one running Compose backend container.")
    inspected = json.loads(_run("docker", "inspect", container_ids[0]))[0]
    result = validate_backend_mounts(compose["services"]["backend"].get("volumes", []), inspected)
    for service_name in ("postgres", "redis", "backend", "frontend"):
        ids = _run("docker", "compose", "ps", "-q", service_name).splitlines()
        if len(ids) != 1:
            raise RuntimeError(f"Expected exactly one running Compose {service_name} container.")
        container = json.loads(_run("docker", "inspect", ids[0]))[0]
        validate_service_resources(service_name, compose["services"][service_name], container)
    print(
        f"verified {result['read_only_bind_count']} read-only backend source mounts, "
        "no additional mounts or privileged mode, and CPU/memory/swap limits on all four services"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
