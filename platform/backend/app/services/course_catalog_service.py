"""Course deliverables catalog service with filesystem scan and studio-knowledge.json fallback."""

from __future__ import annotations

import json
import re
from pathlib import Path

from ..schemas.atlas import CourseDeliverableSummary

DEFAULT_STUDIO_KNOWLEDGE_PATH = (
    Path(__file__).resolve().parents[3] / "frontend/src/data/studio-knowledge.json"
)
_REPO_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_SPECIAL_COURSE_REPOS = frozenset(
    {"rl-first-principles", "ammi-geometric-deep-learning-2022", "world-models-os"}
)
_GITHUB_OWNER = "mehtama1234"


def is_valid_repo_id(repo_id: str) -> bool:
    return bool(_REPO_ID_RE.fullmatch(repo_id)) and ".." not in repo_id


def _load_studio_knowledge(path: Path | None = None) -> dict[str, dict]:
    target = path or DEFAULT_STUDIO_KNOWLEDGE_PATH
    if not target.is_file():
        return {}
    try:
        payload = json.loads(target.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {}
    courses = payload.get("courses") if isinstance(payload, dict) else None
    if not isinstance(courses, list):
        return {}
    return {
        str(e["repo"]): e
        for e in courses
        if isinstance(e, dict) and isinstance(e.get("repo"), str)
    }


def _is_course_repo(repo_dir: Path, sk_repos: dict[str, dict]) -> bool:
    name = repo_dir.name
    if not repo_dir.is_dir() or name.startswith(".") or name == "frontier-signal-atlas":
        return False
    return (
        name.endswith("-concepts-research")
        or name in _SPECIAL_COURSE_REPOS
        or name in sk_repos
        or (repo_dir / "analysis/survey/taxonomy.json").is_file()
        or (repo_dir / "mml").is_dir()
        or (repo_dir / "research/deep-surveys").is_dir()
    )


def _resolve_title(repo_dir: Path, sk_entry: dict | None) -> str:
    if sk_entry and isinstance(sk_entry.get("title"), str) and sk_entry["title"].strip():
        return sk_entry["title"].strip()
    tax_path = repo_dir / "analysis/survey/taxonomy.json"
    if tax_path.is_file():
        try:
            tax = json.loads(tax_path.read_text(encoding="utf-8-sig"))
            title = tax.get("course_title") or tax.get("title")
            if isinstance(title, str) and title.strip():
                return title.strip()
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            pass
    readme = repo_dir / "README.md"
    if readme.is_file():
        try:
            for line in readme.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.strip().startswith("# "):
                    return line.strip()[2:].strip()
        except OSError:
            pass
    return repo_dir.name


def _scan_html_flags(repo_dir: Path) -> tuple[bool, bool]:
    has_outlook = has_commercial = False
    for rel in ("site/index.html", "index.html", "site/whitepaper.html", "site/deck.html"):
        html_file = repo_dir / rel
        if not html_file.is_file():
            continue
        try:
            txt = html_file.read_text(encoding="utf-8", errors="ignore").lower()
        except OSError:
            continue
        has_outlook = has_outlook or ("outlook" in txt and any(t in txt for t in ("3-5", "3–5", "3 to 5", "3-to-5", "2027")))
        has_commercial = has_commercial or ("commercial" in txt and "opportunit" in txt)
        if has_outlook and has_commercial:
            break
    return has_outlook, has_commercial


def _inspect_repo_dir(repo_dir: Path, sk_entry: dict | None) -> CourseDeliverableSummary:
    repo_id = repo_dir.name
    surveys_dir, mml_dir, labs_dir = (
        repo_dir / "research/deep-surveys",
        repo_dir / "mml",
        repo_dir / "labs",
    )
    has_index = (repo_dir / "site/index.html").is_file() or (repo_dir / "index.html").is_file()
    has_wp_html = (repo_dir / "site/whitepaper.html").is_file()
    has_wp = has_wp_html or (repo_dir / "analysis/whitepaper").is_dir()
    has_deck = (repo_dir / "site/deck.html").is_file()
    has_learn = (repo_dir / "site/learn.html").is_file()
    has_studio = (repo_dir / "site/studio.html").is_file()
    has_outlook, has_commercial = _scan_html_flags(repo_dir)

    pages_base = f"https://{_GITHUB_OWNER}.github.io/{repo_id}"
    repo_base = f"https://github.com/{_GITHUB_OWNER}/{repo_id}"
    urls: dict[str, str] = {"github_repo": repo_base}
    if has_index:
        urls.update({"github_pages": f"{pages_base}/", "index": f"{pages_base}/index.html"})
    if has_wp_html:
        urls["whitepaper"] = f"{pages_base}/whitepaper.html"
    elif has_wp:
        urls["whitepaper"] = f"{repo_base}/tree/HEAD/analysis/whitepaper"
    for name, present in (("deck", has_deck), ("learn", has_learn), ("studio", has_studio)):
        if present:
            urls[name] = f"{pages_base}/{name}.html"

    return CourseDeliverableSummary(
        repo_id=repo_id,
        title=_resolve_title(repo_dir, sk_entry),
        deep_surveys_count=len(list(surveys_dir.glob("*.md"))) if surveys_dir.is_dir() else 0,
        mml_count=len(list(mml_dir.glob("*.json"))) if mml_dir.is_dir() else 0,
        labs_count=len(list(labs_dir.glob("lab*.py"))) if labs_dir.is_dir() else 0,
        has_index=has_index,
        has_whitepaper=has_wp,
        has_deck=has_deck,
        has_learn=has_learn,
        has_studio=has_studio,
        has_3_to_5_year_outlook=has_outlook,
        has_commercial_opportunities=has_commercial,
        deliverable_urls=urls,
        source="filesystem",
    )


def _from_studio_knowledge(repo_id: str, entry: dict) -> CourseDeliverableSummary:
    packets = entry.get("packets") if isinstance(entry.get("packets"), list) else []
    labs = entry.get("verified_labs") if isinstance(entry.get("verified_labs"), list) else []
    urls: dict[str, str] = {
        "github_repo": str(entry.get("repo_url") or f"https://github.com/{_GITHUB_OWNER}/{repo_id}")
    }
    if isinstance(entry.get("drive_folder_url"), str) and entry["drive_folder_url"]:
        urls["drive_folder"] = entry["drive_folder_url"]
    return CourseDeliverableSummary(
        repo_id=repo_id,
        title=str(entry.get("title") or repo_id),
        deep_surveys_count=len(packets),
        mml_count=len(packets),
        labs_count=len(labs),
        has_index=False,
        has_whitepaper=False,
        has_deck=False,
        has_learn=False,
        has_studio=False,
        has_3_to_5_year_outlook=False,
        has_commercial_opportunities=False,
        deliverable_urls=urls,
        source="studio_knowledge_fallback",
    )


def list_course_deliverables(
    repos_root: Path, studio_knowledge_path: Path | None = None
) -> list[CourseDeliverableSummary]:
    sk_repos = _load_studio_knowledge(studio_knowledge_path)
    results: list[CourseDeliverableSummary] = []
    if repos_root.is_dir():
        resolved_root = repos_root.resolve()
        for candidate in sorted(repos_root.iterdir(), key=lambda p: p.name):
            if is_valid_repo_id(candidate.name) and candidate.resolve().is_relative_to(resolved_root) and _is_course_repo(candidate, sk_repos):
                results.append(_inspect_repo_dir(candidate, sk_repos.get(candidate.name)))
    if not results and sk_repos:
        results = [_from_studio_knowledge(rid, sk_repos[rid]) for rid in sorted(sk_repos) if is_valid_repo_id(rid)]
    return results


def get_course_deliverable(
    repo_id: str, repos_root: Path, studio_knowledge_path: Path | None = None
) -> CourseDeliverableSummary | None:
    if not is_valid_repo_id(repo_id):
        return None
    sk_repos = _load_studio_knowledge(studio_knowledge_path)
    if repos_root.is_dir():
        resolved_root = repos_root.resolve()
        candidate = (repos_root / repo_id).resolve()
        if candidate.is_relative_to(resolved_root) and _is_course_repo(candidate, sk_repos):
            return _inspect_repo_dir(candidate, sk_repos.get(repo_id))
    return _from_studio_knowledge(repo_id, sk_repos[repo_id]) if repo_id in sk_repos else None
