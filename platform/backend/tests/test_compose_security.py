import pytest

from app.compose_security import (
    EXPECTED_SERVICE_RESOURCES,
    validate_backend_mounts,
    validate_lab_worker_isolation,
    validate_service_resources,
)


@pytest.fixture
def compose_volumes(tmp_path):
    return [
        {"type": "bind", "source": str(tmp_path / "repos"), "target": "/repos", "read_only": True},
        {"type": "bind", "source": str(tmp_path / "experiments"), "target": "/experiments", "read_only": True},
    ]


@pytest.fixture
def container_mounts(compose_volumes):
    return {
        "HostConfig": {"Privileged": False},
        "Mounts": [
            {"Type": "bind", "Source": item["source"], "Destination": item["target"], "RW": False}
            for item in compose_volumes
        ],
    }


def test_matching_compose_source_mounts_are_accepted(compose_volumes, container_mounts):
    assert validate_backend_mounts(compose_volumes, container_mounts) == {
        "status": "passed", "read_only_bind_count": 2,
    }


def test_writable_compose_mount_is_rejected(compose_volumes, container_mounts):
    compose_volumes[0]["read_only"] = False
    with pytest.raises(ValueError, match="must be read-only"):
        validate_backend_mounts(compose_volumes, container_mounts)


def test_runtime_writable_mount_is_rejected(compose_volumes, container_mounts):
    container_mounts["Mounts"][0]["RW"] = True
    with pytest.raises(ValueError, match="is writable"):
        validate_backend_mounts(compose_volumes, container_mounts)


def test_unexpected_runtime_mount_is_rejected(compose_volumes, container_mounts):
    container_mounts["Mounts"].append(
        {"Type": "bind", "Source": "/host/app", "Destination": "/app", "RW": False}
    )
    with pytest.raises(ValueError, match="unexpected filesystem mount"):
        validate_backend_mounts(compose_volumes, container_mounts)


def test_privileged_backend_is_rejected(compose_volumes, container_mounts):
    container_mounts["HostConfig"]["Privileged"] = True
    with pytest.raises(ValueError, match="privileged mode"):
        validate_backend_mounts(compose_volumes, container_mounts)


@pytest.mark.parametrize("service_name", EXPECTED_SERVICE_RESOURCES)
def test_service_resource_limits_must_be_active(service_name):
    expected = EXPECTED_SERVICE_RESOURCES[service_name]
    service = {
        "cpus": expected["cpus"],
        "mem_limit": expected["memory_bytes"],
        "memswap_limit": expected["memory_bytes"],
    }
    container = {"HostConfig": {
        "NanoCpus": int(expected["cpus"] * 1_000_000_000),
        "Memory": expected["memory_bytes"],
        "MemorySwap": expected["memory_bytes"],
    }}
    assert validate_service_resources(service_name, service, container)["status"] == "passed"


def test_service_cpu_limit_must_be_enforced_by_docker():
    expected = EXPECTED_SERVICE_RESOURCES["backend"]
    service = {
        "cpus": expected["cpus"],
        "mem_limit": expected["memory_bytes"],
        "memswap_limit": expected["memory_bytes"],
    }
    container = {"HostConfig": {
        "NanoCpus": 0,
        "Memory": expected["memory_bytes"],
        "MemorySwap": expected["memory_bytes"],
    }}
    with pytest.raises(ValueError, match="CPU quota"):
        validate_service_resources("backend", service, container)


def _worker_container():
    return {
        "HostConfig": {
            "Privileged": False,
            "CapAdd": ["SYS_ADMIN", "SETUID", "SETGID", "SETFCAP", "DAC_READ_SEARCH", "NET_ADMIN", "SETPCAP"],
            "CapDrop": ["ALL"],
            "SecurityOpt": ["seccomp=unconfined", "apparmor=unconfined"],
            "ReadonlyRootfs": True,
            "Tmpfs": {"/tmp": "rw,noexec,nosuid,nodev,size=64m"},
        },
        "Mounts": [
            {"Type": "bind", "Destination": "/repos", "RW": False},
        ],
        "NetworkSettings": {"Networks": {"frontier_lab_rpc": {}}, "Ports": {}},
        "Config": {"Env": ["LAB_WORKER_TOKEN=hidden", "REPOS_ROOT=/repos"]},
    }


def test_isolated_lab_worker_profile_is_accepted():
    assert validate_lab_worker_isolation(_worker_container())["status"] == "passed"


def test_lab_worker_must_allow_bubblewrap_namespace_setup():
    worker = _worker_container()
    worker["HostConfig"]["SecurityOpt"].remove("apparmor=unconfined")
    with pytest.raises(ValueError, match="namespace profile"):
        validate_lab_worker_isolation(worker)


def test_lab_worker_with_database_credentials_is_rejected():
    worker = _worker_container()
    worker["Config"]["Env"].append("DATABASE_URL=hidden")
    with pytest.raises(ValueError, match="backend credentials"):
        validate_lab_worker_isolation(worker)


def test_lab_worker_with_extra_capability_is_rejected():
    worker = _worker_container()
    worker["HostConfig"]["CapAdd"].append("SYS_PTRACE")
    with pytest.raises(ValueError, match="capabilities"):
        validate_lab_worker_isolation(worker)
