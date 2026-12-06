"""Runtime checks for the supported Compose backend's filesystem boundary."""
from __future__ import annotations

import os


EXPECTED_BACKEND_MOUNTS = {"/repos", "/experiments"}


def validate_backend_mounts(compose_volumes: list[dict], container: dict) -> dict:
    """Require exactly the declared read-only source binds and no privileged mode."""
    host_config = container.get("HostConfig") or {}
    if host_config.get("Privileged") is True:
        raise ValueError("Compose backend must not run in privileged mode.")

    expected: dict[str, str] = {}
    for volume in compose_volumes:
        target = volume.get("target")
        if volume.get("type") != "bind" or target not in EXPECTED_BACKEND_MOUNTS:
            raise ValueError("Compose backend contains an unexpected non-source mount.")
        if volume.get("read_only") is not True:
            raise ValueError(f"Compose backend mount {target} must be read-only.")
        if target in expected:
            raise ValueError(f"Compose backend mount {target} is duplicated.")
        expected[target] = os.path.realpath(volume["source"])
    if set(expected) != EXPECTED_BACKEND_MOUNTS:
        raise ValueError("Compose backend must declare read-only /repos and /experiments mounts.")

    actual: dict[str, str] = {}
    for mount in container.get("Mounts") or []:
        target = mount.get("Destination")
        if mount.get("Type") != "bind" or target not in EXPECTED_BACKEND_MOUNTS:
            raise ValueError("Running backend has an unexpected filesystem mount.")
        if mount.get("RW") is not False:
            raise ValueError(f"Running backend mount {target} is writable.")
        if target in actual:
            raise ValueError(f"Running backend mount {target} is duplicated.")
        actual[target] = os.path.realpath(mount["Source"])
    if actual != expected:
        raise ValueError("Running backend mounts do not match the declared Compose source binds.")
    return {"status": "passed", "read_only_bind_count": len(actual)}
