#!/usr/bin/env python3
"""Universal Signal-Desk Backfill & New-Content Inventory Engine.

Works on ANY GitHub repo, course folder, conference folder, or notes directory:
  1. Reads `signal-desk.json` if present (or uses smart defaults).
  2. Scans existing content files (.md, .txt, .html, .htm, .pdf, .csv, .vtt, .srt) while
     ignoring git/build/state internals.
  3. Computes SHA-256 per file and maintains a Card-Once registry
     (`data/state/backfill_registry.jsonl`) so unchanged files are never re-processed.
  4. Groups files into thematic clusters (by top-level folder or filename prefix) and
     emits a prioritized bounded-wave queue (`data/exports/backfill_queue.json` and
     `data/exports/BACKFILL-QUEUE.md`) ready for MML + Lab + NotebookLM promotion.
  5. Optional `--export-notebooklm-sources` compiles each cluster's text/markdown into
     a clean NotebookLM-ready source packet under `data/exports/notebooklm/collections/`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SUPPORTED_EXTS = {".md", ".txt", ".html", ".htm", ".pdf", ".csv", ".vtt", ".srt"}
DEFAULT_IGNORE_DIRS = {
    ".git", ".github", "node_modules", "__pycache__", ".venv", "venv",
    "mml", "tools", "labs", "data", "site", ".pytest_cache",
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return s[:64] or "general"


def strip_html(raw: str) -> str:
    no_script = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", no_script)
    return re.sub(r"\s+", " ", text).strip()


def load_manifest(target: Path) -> dict[str, Any]:
    manifest_path = target / "signal-desk.json"
    if manifest_path.is_file():
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    return {
        "domain_id": slugify(target.name),
        "source_type": "repo",
        "drive_subfolder": target.name,
        "include_roots": ["."],
        "ignore_dirs": sorted(DEFAULT_IGNORE_DIRS),
        "wave_size": 4,
    }


def load_registry(reg_path: Path) -> dict[str, dict[str, Any]]:
    if not reg_path.is_file():
        return {}
    out: dict[str, dict[str, Any]] = {}
    with reg_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                if rec.get("rel_path"):
                    out[rec["rel_path"]] = rec
            except json.JSONDecodeError:
                continue
    return out


def save_registry(reg_path: Path, records: dict[str, dict[str, Any]]) -> None:
    reg_path.parent.mkdir(parents=True, exist_ok=True)
    with reg_path.open("w", encoding="utf-8") as f:
        for rel in sorted(records):
            line = json.dumps(records[rel], ensure_ascii=False).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
            f.write(line + "\n")


def cluster_key_for(rel_path: Path) -> str:
    parts = rel_path.parts
    if len(parts) >= 2:
        if parts[0] in {"docs", "research", "reports", "dist", "site-full", "intake"} and len(parts) >= 3:
            return slugify(f"{parts[0]}-{parts[1]}")
        return slugify(parts[0])
    return slugify(rel_path.stem.split("_")[0].split("-")[0])


def scan_target(target: Path, manifest: dict[str, Any]) -> list[Path]:
    ignore_dirs = set(manifest.get("ignore_dirs") or DEFAULT_IGNORE_DIRS)
    include_roots = manifest.get("include_roots") or ["."]
    found: list[Path] = []
    seen: set[Path] = set()

    for root_rel in include_roots:
        scan_root = (target / root_rel).resolve()
        if not scan_root.exists():
            continue
        for p in sorted(scan_root.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in SUPPORTED_EXTS:
                continue
            try:
                rel = p.relative_to(target.resolve())
            except ValueError:
                continue
            if any(part in ignore_dirs for part in rel.parts[:-1]):
                continue
            if p.name in {"AGENTS.md", "BACKFILL-QUEUE.md"}:
                continue
            if p not in seen:
                seen.add(p)
                found.append(p)
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan any repo, course, or conference folder into a Card-Once Signal-Desk backfill queue.")
    parser.add_argument("--target", default=".", help="Target repository or content folder path")
    parser.add_argument("--wave-size", type=int, default=0, help="Override bounded wave size (default from manifest or 4)")
    parser.add_argument("--export-notebooklm-sources", action="store_true", help="Compile text/md/html per cluster into NotebookLM source docs")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    manifest = load_manifest(target)
    domain_id = manifest.get("domain_id") or slugify(target.name)
    wave_size = args.wave_size or int(manifest.get("wave_size") or 4)

    reg_path = target / "data" / "state" / "backfill_registry.jsonl"
    existing_reg = load_registry(reg_path)
    files = scan_target(target, manifest)

    mml_dir = target / "mml"
    existing_mml_slugs = {p.stem for p in mml_dir.glob("*.json")} if mml_dir.exists() else set()

    new_count = 0
    changed_count = 0
    unchanged_count = 0
    clusters: dict[str, list[dict[str, Any]]] = defaultdict(list)
    updated_reg = dict(existing_reg)

    for p in files:
        rel = str(p.relative_to(target))
        digest = sha256_file(p)
        size = p.stat().st_size
        prev = existing_reg.get(rel)
        if prev is None:
            status = "new"
            new_count += 1
        elif prev.get("sha256") != digest:
            status = "changed"
            changed_count += 1
        else:
            status = "unchanged"
            unchanged_count += 1

        ckey = cluster_key_for(Path(rel))
        rec = {
            "rel_path": rel,
            "cluster": ckey,
            "ext": p.suffix.lower(),
            "bytes": size,
            "sha256": digest,
            "status": status,
            "last_seen": utc_now_iso(),
        }
        updated_reg[rel] = rec
        clusters[ckey].append(rec)

    save_registry(reg_path, updated_reg)

    ranked = []
    for ckey, items in clusters.items():
        has_mml = ckey in existing_mml_slugs
        delta_items = sum(1 for i in items if i["status"] in {"new", "changed"})
        total_bytes = sum(i["bytes"] for i in items)
        ranked.append({
            "cluster": ckey,
            "file_count": len(items),
            "new_or_changed": delta_items,
            "total_kb": round(total_bytes / 1024.0, 1),
            "has_mml_packet": has_mml,
            "needs_action": (not has_mml) or (delta_items > 0),
            "sample_files": [i["rel_path"] for i in items[:5]],
            "all_files": [i["rel_path"] for i in items],
        })

    ranked.sort(key=lambda c: (not c["needs_action"], c["has_mml_packet"], -c["new_or_changed"], -c["file_count"], c["cluster"]))

    waves = []
    pending = [c for c in ranked if c["needs_action"]]
    for idx in range(0, len(pending), wave_size):
        wave_num = (idx // wave_size) + 1
        waves.append({
            "wave": wave_num,
            "clusters": [c["cluster"] for c in pending[idx: idx + wave_size]],
        })

    exports_dir = target / "data" / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    queue_payload = {
        "generated_at": utc_now_iso(),
        "domain_id": domain_id,
        "source_type": manifest.get("source_type", "repo"),
        "drive_subfolder": manifest.get("drive_subfolder", target.name),
        "files_scanned": len(files),
        "new_files": new_count,
        "changed_files": changed_count,
        "unchanged_files": unchanged_count,
        "existing_mml_packets": len(existing_mml_slugs),
        "cluster_count": len(ranked),
        "wave_size": wave_size,
        "waves": waves,
        "clusters": ranked,
    }
    (exports_dir / "backfill_queue.json").write_text(json.dumps(queue_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md_lines = [
        f"# Signal-Desk Backfill & New-Content Queue — `{domain_id}`",
        "",
        f"Generated: `{utc_now_iso()[:10]}` | Source type: `{queue_payload['source_type']}` | Drive subfolder: `Signal-Desk-NotebookLM/{queue_payload['drive_subfolder']}/`",
        f"Files scanned: **{len(files)}** (`{new_count}` new, `{changed_count}` changed, `{unchanged_count}` unchanged) | Existing MML packets: **{len(existing_mml_slugs)}** | Clusters: **{len(ranked)}**",
        "",
        "## Bounded Promotion Waves (4 Topics per Wave)",
        "",
    ]
    if waves:
        for w in waves[:8]:
            md_lines.append(f"- **Wave {w['wave']}:** " + ", ".join(f"`{c}`" for c in w["clusters"]))
    else:
        md_lines.append("- All clusters are up to date with MML packets.")
    md_lines.extend([
        "",
        "## Cluster Inventory",
        "",
        "| Cluster | Files | New/Changed | Size (KB) | MML Packet? | Sample Files |",
        "| --- | ---: | ---: | ---: | :---: | --- |",
    ])
    for c in ranked[:40]:
        samples = ", ".join(f"`{s}`" for s in c["sample_files"][:2])
        md_lines.append(
            f"| `{c['cluster']}` | {c['file_count']} | {c['new_or_changed']} | {c['total_kb']} | {'yes' if c['has_mml_packet'] else 'pending'} | {samples} |"
        )
    (exports_dir / "BACKFILL-QUEUE.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    exported_docs = 0
    if args.export_notebooklm_sources:
        col_dir = exports_dir / "notebooklm" / "collections"
        col_dir.mkdir(parents=True, exist_ok=True)
        for c in ranked[:12]:
            doc_lines = [
                f"# {domain_id} — Collection: {c['cluster']}",
                "",
                f"> Auto-compiled by Signal-Desk Backfill Engine (`{utc_now_iso()[:10]}`) | Files: {c['file_count']}",
                "",
            ]
            budget = 36000
            for rel in c["all_files"]:
                p = target / rel
                if p.suffix.lower() not in {".md", ".txt", ".html", ".htm", ".vtt", ".srt"}:
                    continue
                try:
                    raw = p.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                body = strip_html(raw) if p.suffix.lower() in {".html", ".htm"} else raw.strip()
                snippet = body[:4500]
                if budget - len(snippet) < 0:
                    break
                doc_lines.extend([f"## Source: `{rel}`", "", snippet, ""])
                budget -= len(snippet)
            (col_dir / f"{domain_id}-{c['cluster']}-notebooklm-source.md").write_text("\n".join(doc_lines), encoding="utf-8")
            exported_docs += 1

    print(json.dumps({
        "domain_id": domain_id,
        "files_scanned": len(files),
        "new": new_count,
        "changed": changed_count,
        "unchanged": unchanged_count,
        "clusters": len(ranked),
        "waves_pending": len(waves),
        "notebooklm_collections_exported": exported_docs,
        "queue_md": str(exports_dir / "BACKFILL-QUEUE.md"),
    }, indent=2))


if __name__ == "__main__":
    main()
