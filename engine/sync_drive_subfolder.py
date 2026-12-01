#!/usr/bin/env python3
"""Canonical Target-Aware Google Drive NotebookLM Subfolder Sync.

Run against ANY repository without copying scripts:
    python3 /path/to/frontier-signal-atlas/engine/sync_drive_subfolder.py --target .
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT_FOLDER_NAME = "Signal-Desk-NotebookLM"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path, default: Any = None) -> Any:
    if not path.is_file():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def gdrive_ready() -> bool:
    if not shutil.which("gdrive"):
        return False
    res = subprocess.run(["gdrive", "auth", "status", "--json"], capture_output=True, text=True)
    if res.returncode != 0:
        return False
    try:
        return bool(json.loads(res.stdout).get("authenticated"))
    except json.JSONDecodeError:
        return False


def run_gdrive(args: list[str]) -> Any:
    proc = subprocess.run(["gdrive", *args, "--json"], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"gdrive {' '.join(args)} failed: {proc.stderr.strip()}")
    out = proc.stdout.strip()
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return out


def extract_id(res: Any) -> str:
    if isinstance(res, dict) and res.get("id"):
        return str(res["id"])
    if isinstance(res, str):
        m = re.search(r"ID:\s*([A-Za-z0-9_-]+)", res)
        if m:
            return m.group(1)
    return ""


def find_folder(name: str) -> str:
    found = run_gdrive(["readonly", "search", "--name-contains", name, "--type", "folder"])
    items = found if isinstance(found, list) else (found.get("files", []) if isinstance(found, dict) else [])
    for item in items:
        if isinstance(item, dict) and item.get("name") == name and item.get("id"):
            return str(item["id"])
    return ""


def ensure_folder(name: str, parent_id: str = "") -> str:
    existing = find_folder(name)
    if existing:
        return existing
    cmd = ["mutate", "mkdir", name]
    if parent_id:
        cmd.extend(["--parent", parent_id])
    cid = extract_id(run_gdrive(cmd))
    if cid:
        return cid
    raise RuntimeError(f"Could not create Drive folder {name}")


def upsert_file(local_path: Path, folder_id: str, state: dict[str, Any], as_gdoc: bool) -> dict[str, Any]:
    files_map = state.setdefault("files", {})
    key = local_path.name
    existing_id = (files_map.get(key) or {}).get("id")
    if existing_id:
        try:
            run_gdrive(["mutate", "update", existing_id, str(local_path)])
            files_map[key]["updated_at"] = utc_now_iso()
            return {"name": key, "id": existing_id, "action": "updated"}
        except RuntimeError:
            pass
    cmd = ["mutate", "upload", str(local_path), "--parent", folder_id]
    if as_gdoc:
        cmd.extend(["--mime-type", "application/vnd.google-apps.document"])
    fid = extract_id(run_gdrive(cmd))
    files_map[key] = {"id": fid, "as_gdoc": as_gdoc, "updated_at": utc_now_iso()}
    return {"name": key, "id": fid, "action": "uploaded"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync a repo's NotebookLM packs to Signal-Desk-NotebookLM/<subfolder>.")
    parser.add_argument("--target", default=".", help="Target repository directory")
    parser.add_argument("--subfolder", default="", help="Override Drive subfolder name")
    parser.add_argument("--source-dir", default="", help="Override source directory")
    args = parser.parse_args()

    if not gdrive_ready():
        print(json.dumps({"skipped": True, "reason": "gdrive CLI not authenticated"}, indent=2))
        return

    root = Path(args.target).resolve()
    manifest = load_json(root / "signal-desk.json", default={})
    subfolder = args.subfolder or manifest.get("drive_subfolder") or root.name
    src_dir = Path(args.source_dir).resolve() if args.source_dir else (root / "data" / "exports" / "notebooklm")

    state_path = root / "data" / "state" / "gdrive_sync_state.json"
    state = load_json(state_path, default={"root_folder_id": "", "subfolder_id": "", "files": {}})

    root_id = state.get("root_folder_id") or ensure_folder(ROOT_FOLDER_NAME)
    sub_id = state.get("subfolder_id") or ensure_folder(subfolder, parent_id=root_id)
    state["root_folder_id"] = root_id
    state["subfolder_id"] = sub_id
    state["subfolder_url"] = f"https://drive.google.com/drive/folders/{sub_id}"

    results = []
    if src_dir.exists():
        for p in sorted(src_dir.rglob("*.md")):
            if p.name == "INDEX.md":
                continue
            results.append(upsert_file(p, sub_id, state, as_gdoc=True))
        for p in sorted(src_dir.rglob("*.txt")):
            results.append(upsert_file(p, sub_id, state, as_gdoc=False))

    state["updated_at"] = utc_now_iso()
    save_json(state_path, state)
    print(json.dumps({
        "folder": f"{ROOT_FOLDER_NAME}/{subfolder}",
        "folder_url": state["subfolder_url"],
        "files_synced": len(results),
        "details": results,
    }, indent=2))


if __name__ == "__main__":
    main()
