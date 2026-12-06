import pytest

from app.compose_security import validate_backend_mounts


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
