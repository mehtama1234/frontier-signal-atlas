import importlib.util
import json
import re
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "bootstrap_local_compose.py"
SPEC = importlib.util.spec_from_file_location("bootstrap_local_compose", SCRIPT)
assert SPEC and SPEC.loader
bootstrap_module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bootstrap_module)


def test_local_compose_bootstrap_creates_private_backup_key(tmp_path):
    env_path, credentials_path = bootstrap_module.bootstrap(tmp_path)
    values = dict(
        line.split("=", 1)
        for line in env_path.read_text(encoding="utf-8").splitlines()
        if "=" in line
    )
    keyring = json.loads(values["SIGNAL_DESK_BACKUP_KEYRING_JSON"].strip("'"))
    assert set(keyring) == {"local-v1"}
    assert re.fullmatch(r"[0-9a-f]{64}", keyring["local-v1"])
    assert values["SIGNAL_DESK_BACKUP_ACTIVE_KEY_ID"] == "local-v1"
    assert len(values["LAB_WORKER_TOKEN"]) >= 32
    assert values["LAB_WORKER_TOKEN"] not in credentials_path.read_text(encoding="utf-8")
    policy = json.loads(values["ATLAS_ACCESS_POLICY_JSON"].strip("'"))
    assert set(policy["principals"]) == {"local.admin", "local.reviewer"}
    assert {path.name for path in tmp_path.iterdir()} == {".env", ".local-credentials"}
    assert env_path.stat().st_mode & 0o777 == 0o600
    assert credentials_path.stat().st_mode & 0o777 == 0o600
    assert keyring["local-v1"] not in credentials_path.read_text(encoding="utf-8")
