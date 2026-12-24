#!/usr/bin/env python3
"""Phase 1: Harvest MML and Why-Ladder packets across all 10 sibling course repos into data/course-graph.json."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORG_ROOT = ROOT.parent

COURSE_REPOS = [
    "ammi-geometric-deep-learning-2022",
    "cmu-11768-ai-agents-concepts-research",
    "eigensteve-concepts-research",
    "gravity-light-course-concepts-research",
    "lmu-physics-course-concepts-research",
    "mit-65940-efficient-ai-concepts-research",
    "mit-game-theory-concepts-research",
    "mit-mmai-concepts-research",
    "rl-first-principles",
    "stanford-aa203-optimal-learning-control-concepts-research",
    "stanford-course-concepts-research",
    "stanford-cs146s-modern-software-dev-concepts-research",
    "stanford-cs329a-self-improving-ai-agents-concepts-research",
    "topology-geometry-course-concepts-research",
    "upenn-cis6280-world-models-concepts-research",
    # Wave 1
    "stanford-cs336-lm-from-scratch-concepts-research",
    "david-mackay-information-theory-concepts-research",
    "stanford-ee364a-convex-optimization-concepts-research",
    # Wave 2
    "mit-6s184-flow-matching-diffusion-concepts-research",
    "statistical-rethinking-2026-concepts-research",
    "cmu-10714-deep-learning-systems-concepts-research",
    # Wave 3
    "stanford-cs329h-human-preferences-concepts-research",
    "ai-safety-mechanistic-interp-concepts-research",
    "cmu-mlip-ai-engineering-concepts-research",
    # Wave 4
    "mit-65840-distributed-systems-concepts-research",
    "stanford-cs149-parallel-computing-concepts-research",
    "mit-64210-robotic-manipulation-concepts-research",
    "mit-68210-underactuated-robotics-concepts-research",
    # Wave 5
    "berkeley-ee290-scalable-ai-concepts-research",
    "d2l-dive-into-deep-learning-concepts-research",
    "jax-ml-scaling-book-concepts-research",
    # Wave 6 (Late 2026 Signal-Desk OS Course Factory)
    "ai-for-systems-unified-concepts-research",
    "llm-architecture-and-reasoning-concepts-research",
    "agentic-engineering-and-harness-verification-concepts-research",
    "ai-for-biology-virtual-cells-and-drug-discovery-concepts-research",
]


def discover_course_repos() -> list[str]:
    """Combine known COURSE_REPOS with any mounted sibling *-concepts-research or signal-desk.json repo."""
    ordered = list(COURSE_REPOS)
    seen = set(ordered)
    if ORG_ROOT.is_dir():
        for child in sorted(ORG_ROOT.iterdir()):
            if not child.is_dir() or child.name == ROOT.name or child.name.startswith("."):
                continue
            if child.name.endswith("-concepts-research") or (child / "signal-desk.json").is_file():
                if child.name not in seen:
                    seen.add(child.name)
                    ordered.append(child.name)
    return ordered


def extract_limit(data: dict) -> str:
    wl = data.get("why_ladder", {})
    if isinstance(wl, dict) and wl.get("fundamental_limit"):
        return str(wl["fundamental_limit"])
    if data.get("fundamental_limit"):
        return str(data["fundamental_limit"])
    return "unknown"


def extract_plain_question(data: dict) -> str:
    mml = data.get("mml", {})
    if isinstance(mml, dict):
        l1 = mml.get("layer_1", {})
        if isinstance(l1, dict) and l1.get("question_and_purpose"):
            return str(l1["question_and_purpose"])
    l1_top = data.get("layer_1", {})
    if isinstance(l1_top, dict) and l1_top.get("question_and_purpose"):
        return str(l1_top["question_and_purpose"])
    return str(data.get("question_and_purpose", ""))


def main() -> int:
    repos_summary = []
    entries = []
    limit_counts: Counter[str] = Counter()

    for repo_name in discover_course_repos():
        repo_dir = ORG_ROOT / repo_name
        if not repo_dir.exists():
            continue
        packet_files: list[Path] = []
        for pattern in ["analysis/mml/*.json", "mml/*.json", "analysis/why-ladder/**/*.json"]:
            for p in sorted(repo_dir.glob(pattern)):
                if p.name.endswith(".packet.json") or p.name.startswith("_"):
                    continue
                packet_files.append(p)

        seen_ids: set[str] = set()
        repo_count = 0
        for p in packet_files:
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(data, dict) or not data.get("title"):
                continue
            limit = extract_limit(data)
            if limit == "unknown":
                continue
            pid = str(data.get("id", p.stem))
            if pid in seen_ids:
                continue
            seen_ids.add(pid)
            rel_path = str(p.relative_to(repo_dir)).replace("\\", "/")
            entries.append({
                "repo": repo_name,
                "repo_url": f"https://github.com/mehtama1234/{repo_name}",
                "packet_path": rel_path,
                "packet_url": f"https://github.com/mehtama1234/{repo_name}/blob/HEAD/{rel_path}",
                "id": pid,
                "title": str(data["title"]),
                "fundamental_limit": limit,
                "review_status": str(data.get("review_status", "draft_awaiting_meaning_review")),
                "question": extract_plain_question(data),
            })
            limit_counts[limit] += 1
            repo_count += 1

        repos_summary.append({
            "repo": repo_name,
            "repo_url": f"https://github.com/mehtama1234/{repo_name}",
            "packets_harvested": repo_count,
        })

    graph = {
        "repo_count": len(repos_summary),
        "total_packets": len(entries),
        "limit_counts": dict(sorted(limit_counts.items())),
        "repos": repos_summary,
        "entries": entries,
    }
    out = ROOT / "data" / "course-graph.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(graph, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"harvested {len(entries)} packets across {len(repos_summary)} course repos -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
