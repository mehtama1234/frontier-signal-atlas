"""Runtime checks for the supported Compose backend's filesystem boundary."""
from __future__ import annotations

import os


EXPECTED_BACKEND_MOUNTS = {"/repos", "/experiments"}
EXPECTED_SERVICE_RESOURCES = {
    "postgres": {"cpus": 1.0, "memory_bytes": 768 * 1024 * 1024},
    "redis": {"cpus": 0.25, "memory_bytes": 128 * 1024 * 1024},
    "backend": {"cpus": 1.5, "memory_bytes": 1536 * 1024 * 1024},
    "frontend": {"cpus": 1.0, "memory_bytes": 768 * 1024 * 1024},
}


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


def _memory_bytes(value: str | int) -> int:
    if isinstance(value, int):
        return value
    text = value.strip().lower()
    units = {"b": 1, "k": 1024, "kb": 1024, "m": 1024**2, "mb": 1024**2,
             "g": 1024**3, "gb": 1024**3}
    for suffix, multiplier in units.items():
        if text.endswith(suffix):
            return int(float(text[:-len(suffix)]) * multiplier)
    return int(text)


def validate_service_resources(service_name: str, compose_service: dict, container: dict) -> dict:
    """Require the supported Compose resource policy to be active in Docker."""
    if service_name not in EXPECTED_SERVICE_RESOURCES:
        raise ValueError(f"No supported local resource policy exists for service {service_name}.")
    expected = EXPECTED_SERVICE_RESOURCES[service_name]
    cpus = float(compose_service.get("cpus", 0))
    memory = _memory_bytes(compose_service.get("mem_limit", 0))
    swap = _memory_bytes(compose_service.get("memswap_limit", 0))
    if cpus != expected["cpus"] or memory != expected["memory_bytes"] or swap != memory:
        raise ValueError(f"Compose resource limits for {service_name} differ from the supported local policy.")
    host_config = container.get("HostConfig") or {}
    actual_cpus = host_config.get("NanoCpus", 0) / 1_000_000_000
    if actual_cpus != expected["cpus"]:
        raise ValueError(f"Running {service_name} container does not enforce its declared CPU quota.")
    if host_config.get("Memory") != memory or host_config.get("MemorySwap") != memory:
        raise ValueError(f"Running {service_name} container does not enforce its declared memory and swap limits.")
    return {"status": "passed", "cpus": cpus, "memory_bytes": memory}
