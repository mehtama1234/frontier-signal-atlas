#!/usr/bin/env python3
"""Verify generated local principals against an already running Compose API."""

from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


PRINCIPALS = {"local.admin", "local.reviewer"}


def load_credentials(path: Path) -> dict[str, str]:
    credentials: dict[str, str] = {}
    current_principal: str | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("Principal: "):
            current_principal = line.removeprefix("Principal: ").strip()
        elif line.startswith("Bearer token: "):
            if current_principal is None:
                raise ValueError("credential token appears before principal")
            credentials[current_principal] = line.removeprefix("Bearer token: ").strip()
            current_principal = None
    if set(credentials) != PRINCIPALS or len(set(credentials.values())) != len(PRINCIPALS):
        raise ValueError("expected distinct local.admin and local.reviewer credentials")
    return credentials


def load_policy(path: Path) -> dict:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("ATLAS_ACCESS_POLICY_JSON="):
            raw = line.split("=", 1)[1].strip()
            if len(raw) >= 2 and raw[0] == raw[-1] == "'":
                raw = raw[1:-1]
            policy = json.loads(raw)
            if policy.get("version") != 2:
                break
            principals = policy.get("principals", {})
            return principals
    raise ValueError("version-2 Atlas policy is missing from the Compose environment")


def request_json(
    url: str,
    token: str | None,
    *,
    method: str = "GET",
    payload: dict | None = None,
) -> tuple[int, Any]:
    headers = {"Accept": "application/json"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    body = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            body = response.read()
            return response.status, json.loads(body) if body else None
    except urllib.error.HTTPError as response:
        body = response.read()
        try:
            parsed = json.loads(body) if body else None
        except json.JSONDecodeError:
            parsed = None
        return response.code, parsed


def verify(api_url: str, env_file: Path, credentials_file: Path) -> None:
    credentials = load_credentials(credentials_file)
    policy = load_policy(env_file)
    if set(policy) != PRINCIPALS:
        raise ValueError("configured Atlas policy does not contain both local principals")
    if any(policy[name].get("token") != credentials[name] for name in PRINCIPALS):
        raise ValueError("credential handoff does not match the configured Atlas policy")
    tenant_ids = {policy[name].get("tenant_id") for name in PRINCIPALS}
    if tenant_ids != {"local-dev"}:
        raise ValueError("local principals must share the local-dev tenant")

    identity_url = f"{api_url.rstrip('/')}/reviewer/identity"
    summary_url = f"{api_url.rstrip('/')}/operations/summary"
    for principal, token in credentials.items():
        status, identity = request_json(identity_url, token)
        if status != 200 or identity != {"reviewer_id": principal}:
            raise RuntimeError(f"configured API authentication failed for {principal}")
        status, summary = request_json(summary_url, token)
        if status != 200 or summary.get("evidence_class") != "tenant_scoped_operational_snapshot":
            raise RuntimeError(f"tenant-scoped Operations access failed for {principal}")

    status, _ = request_json(identity_url, "invalid-local-compose-token")
    if status != 401:
        raise RuntimeError("the running API did not reject an invalid local bearer token")

    admin_token = credentials["local.admin"]
    status, labs = request_json(f"{api_url.rstrip('/')}/labs", admin_token)
    if status != 200 or not isinstance(labs, list) or not labs:
        raise RuntimeError("the running API did not expose the local lab catalog")
    lab = labs[0]
    lab_url = f"{api_url.rstrip('/')}/labs/{lab['repo_id']}/{lab['lab_id']}/run"
    status, result = request_json(lab_url, admin_token, method="POST", payload={})
    if status != 202 or not isinstance(result, dict) or result.get("status") != "queued" or not result.get("execution_id"):
        raise RuntimeError("the running API did not durably queue the isolated local lab smoke")
    execution_id = result["execution_id"]
    runs_url = f"{api_url.rstrip('/')}/labs/runs"
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        status, runs = request_json(runs_url, admin_token)
        if status != 200 or not isinstance(runs, list):
            raise RuntimeError("tenant-scoped lab history was unavailable after smoke admission")
        run = next((item for item in runs if item.get("execution_id") == execution_id), None)
        if run is not None and run.get("status") == "completed":
            evidence = (run.get("result") or {}).get("evidence_class")
            if evidence == "deterministic_local_lab_simulation":
                return
            raise RuntimeError("the queued lab smoke completed without its deterministic result evidence")
        if run is not None and run.get("status") in {"failed", "timed_out", "interrupted"}:
            raise RuntimeError("the queued isolated local lab smoke did not complete successfully")
        time.sleep(0.5)
    raise RuntimeError("the queued isolated local lab smoke did not finish within 30 seconds")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-url", default="http://127.0.0.1:8000/api/v1")
    parser.add_argument("--env-file", type=Path, default=Path(".env"))
    parser.add_argument("--credentials-file", type=Path, default=Path(".local-credentials"))
    args = parser.parse_args()
    try:
        verify(args.api_url, args.env_file, args.credentials_file)
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError, urllib.error.URLError) as exc:
        parser.error(str(exc))
    print("Both local principals authenticated; invalid credentials were rejected; an allowlisted queued lab completed in the isolated worker.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
