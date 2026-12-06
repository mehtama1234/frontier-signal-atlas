#!/usr/bin/env python3
"""Create ignored, random credentials for a single-tenant local Compose demo."""

from __future__ import annotations

import argparse
import json
import os
import secrets
from pathlib import Path


CAPABILITIES = [
    "api.mutate",
    "evidence.read",
    "evidence.submit",
    "evidence.review",
    "candidate.read",
    "candidate.author",
    "candidate.publish",
    "candidate.status.review",
    "agent.read",
    "agent.run",
    "agent.approve",
    "agent.cancel",
    "operations.read",
]


def _principal(token: str) -> dict:
    return {"token": token, "tenant_id": "local-dev", "capabilities": CAPABILITIES}


def _create_private_file(path: Path, contents: str) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            fd = -1
            stream.write(contents)
            stream.flush()
            os.fsync(stream.fileno())
    except Exception:
        path.unlink(missing_ok=True)
        raise
    finally:
        if fd >= 0:
            os.close(fd)


def bootstrap(output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    env_path = output_dir / ".env"
    credentials_path = output_dir / ".local-credentials"
    if any(path.exists() or path.is_symlink() for path in (env_path, credentials_path)):
        raise FileExistsError(
            f"Refusing to overwrite {env_path} or {credentials_path}; move existing local config first"
        )

    tokens = {name: secrets.token_urlsafe(32) for name in ("local.admin", "local.reviewer")}
    policy = {
        "version": 2,
        "principals": {name: _principal(token) for name, token in tokens.items()},
    }
    env_contents = "\n".join(
        [
            f"POSTGRES_PASSWORD={secrets.token_urlsafe(32)}",
            f"ATLAS_ACCESS_POLICY_JSON='{json.dumps(policy, separators=(',', ':'))}'",
            f"FABRIC_AGENT_BUDGET_HMAC_SECRET={secrets.token_urlsafe(48)}",
            f"SIGNAL_DESK_BACKUP_KEYRING_JSON='{{\"local-v1\":\"{secrets.token_hex(32)}\"}}'",
            "SIGNAL_DESK_BACKUP_ACTIVE_KEY_ID=local-v1",
            f"GITHUB_WEBHOOK_SECRET={secrets.token_urlsafe(48)}",
            f"LAB_WORKER_TOKEN={secrets.token_urlsafe(48)}",
            "GITHUB_WEBHOOK_REPOSITORY=mehtama1234/frontier-signal-atlas",
            "AGENTOS_GLOBAL_CONCURRENCY_LIMIT=1",
            "",
        ]
    )
    credentials = [
        "Local development credentials only. Do not reuse in a shared or production deployment.",
        "API base URL: http://localhost:8000/api/v1",
        "Tenant: local-dev",
        "",
    ]
    for name, token in tokens.items():
        credentials.extend([f"Principal: {name}", f"Bearer token: {token}", ""])
    env_created = False
    try:
        _create_private_file(env_path, env_contents)
        env_created = True
        _create_private_file(credentials_path, "\n".join(credentials))
    except Exception:
        if env_created:
            env_path.unlink(missing_ok=True)
        raise
    return env_path, credentials_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="directory for ignored .env and .local-credentials files (default: platform/)",
    )
    args = parser.parse_args()
    try:
        env_path, credentials_path = bootstrap(args.output_dir.resolve())
    except FileExistsError as exc:
        parser.error(str(exc))
    print(f"Created private local Compose config: {env_path}")
    print(f"Created private local bearer tokens: {credentials_path}")
    print("These random credentials use one local-dev tenant and are not production identity.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
