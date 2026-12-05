import json
import re
from pathlib import Path

from .models import (
    ClaimAudit,
    LabDefinition,
    PaperFinding,
    RepoSource,
    ThemeRecord,
    WatchlistSignal,
)
from .session import ROOT, Base, Session, engine


def read(path, default):
    return (
        json.loads(path.read_text(encoding="utf-8-sig")) if path.is_file() else default
    )


def seed_all(db, repos_root: Path):
    for repo in sorted(repos_root.iterdir()):
        taxonomy = read(repo / "analysis/survey/taxonomy.json", {})
        packets = {p.stem: read(p, {}) for p in (repo / "mml").glob("*.json")}
        if not taxonomy and not packets:
            continue
        themes = {(t.get("slug") or t.get("id")): t for t in taxonomy.get("themes", []) if t.get("slug") or t.get("id")}
        labs = sorted((repo / "labs").glob("lab*.py"))
        rid = repo.name
        db.merge(
            RepoSource(
                id=rid,
                title=taxonomy.get("course_title") or rid,
                source_type=taxonomy.get("source_type"),
                repo_url=f"https://github.com/mehtama1234/{rid}",
                theme_count=len(themes.keys() | packets.keys()),
                lab_count=len(labs),
                mml_count=len(packets),
            )
        )
        db.flush()
        for slug in sorted(themes.keys() | packets.keys()):
            t, packet = themes.get(slug, {}), packets.get(slug, {})
            survey = repo / "research/deep-surveys" / (slug + ".md")
            survey_text = (
                survey.read_text(encoding="utf-8") if survey.exists() else None
            )
            lenses = t.get("three_lens") or packet.get("three_lens") or {}
            if not lenses and survey_text:
                for key, label in (
                    ("academia_signal", "Academia"),
                    ("industrial_lab_signal", "Industrial Lab"),
                    ("industry_signal", "Industry"),
                    ("gap_diagnosis", "Gap Diagnosis"),
                ):
                    match = re.search(
                        r"^- \*\*" + label + r":\*\* (.+)$", survey_text, re.MULTILINE
                    )
                    if match:
                        lenses[key] = match[1]
            db.merge(
                ThemeRecord(
                    id=f"{rid}:{slug}",
                    repo_id=rid,
                    slug=slug,
                    title=t.get("title") or packet.get("title") or slug,
                    wave=t.get("wave"),
                    fundamental_limit=t.get("fundamental_limit")
                    or packet.get("why_ladder", {}).get("fundamental_limit"),
                    mml_json=packet or None,
                    deep_survey_md=survey_text,
                    **{
                        k: lenses.get(k)
                        for k in (
                            "academia_signal",
                            "industrial_lab_signal",
                            "industry_signal",
                            "gap_diagnosis",
                        )
                    },
                )
            )
        findings = {}
        index = repo / "papers/INDEX.md"
        if index.is_file():
            for line in index.read_text(encoding="utf-8").splitlines():
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) == 5 and cells[0].startswith("`arXiv:"):
                    tags = re.findall(r"`([^`]+)`", cells[3])
                    if len(tags) == 2:
                        findings[cells[0].strip("`").split(":")[1]] = (*tags, cells[4])
        manifest = read(repo / "raw-material/frontier-sources/manifest.json", [])
        for paper in (
            manifest if isinstance(manifest, list) else manifest.get("sources", [])
        ):
            sha = (
                paper.get("extracted_sha256")
                or paper.get("sha256")
                or paper.get("raw_sha256")
            )
            if not re.fullmatch(r"[0-9a-fA-F]{64}", sha or ""):
                continue
            key = (paper.get("url") or "").split("/")[-1]
            slug, limit, finding = findings.get(
                key,
                (
                    paper.get("theme_slug"),
                    paper.get("fundamental_limit"),
                    paper.get("quantitative_finding"),
                ),
            )
            db.merge(
                PaperFinding(
                    id=f"{rid}:{paper.get('slug') or sha}",
                    repo_id=rid,
                    title=paper["title"],
                    source_sha256=sha,
                    source_url=paper.get("url"),
                    lens=paper.get("lens"),
                    theme_slug=slug,
                    fundamental_limit=limit,
                    quantitative_finding=finding,
                )
            )
        verification = read(repo / "data/exports/lab-verification-results.json", {})
        results = {row["lab_id"]: row for row in verification.get("labs", [])}
        for path in labs:
            r = results.get(path.stem, {})
            db.merge(
                LabDefinition(
                    id=f"{rid}:{path.stem}",
                    repo_id=rid,
                    lab_id=path.stem,
                    file_path=str(path.resolve()),
                    topic=r.get("topic"),
                    fundamental_limit=r.get("fundamental_limit"),
                    last_metrics_json=r.get("metrics"),
                    last_takeaway=r.get("takeaway"),
                )
            )
        audit = repo / "analysis/deep-audit"
        watchlist_candidates = (
            audit / "2027-falsifiable-watchlist.json",
            audit / "watchlist.json",
            repo / "2027-falsifiable-watchlist.json",
            repo / "watchlist.json",
            repo / "data/watchlist.json",
        )
        for wf_path in watchlist_candidates:
            if not wf_path.is_file():
                continue
            raw_wf = read(wf_path, {})
            signals = raw_wf if isinstance(raw_wf, list) else raw_wf.get("signals", [])
            for s in signals:
                sid = s.get("id")
                if not sid:
                    continue
                existing = db.get(WatchlistSignal, sid)
                kwargs = dict(
                    id=sid,
                    theme_slug=s.get("theme_slug") or s.get("theme") or "",
                    kpi=s.get("kpi") or "",
                    baseline_dec_2026=s.get("baseline_dec_2026")
                    or s.get("baseline")
                    or "",
                    bull_confirmation_2027=s.get("bull_confirmation_2027")
                    or s.get("bull_confirmation")
                    or "",
                    bear_disproof_2027=s.get("bear_disproof_2027")
                    or s.get("bear_disproof")
                    or "",
                    cadence=s.get("cadence") or "quarterly",
                )
                if existing is None and s.get("status"):
                    kwargs["status"] = s["status"]
                db.merge(WatchlistSignal(**kwargs))
        table = audit / "claim-by-claim-red-team-audit.md"
        if table.exists():
            for line in table.read_text(encoding="utf-8").splitlines():
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) != 6 or not cells[0].strip("*").isdigit():
                    continue
                anchor = re.search(r"\bpp?\.\s*[\d–-]+", cells[1])
                db.merge(
                    ClaimAudit(
                        id=f"SALP-CLAIM-{int(cells[0].strip('*')):02}",
                        repo_id=rid,
                        claim_text=cells[1],
                        page_anchor=anchor[0] if anchor else None,
                        hidden_assumptions=cells[2],
                        supporting_evidence=cells[3],
                        counter_evidence=cells[4],
                        flip_condition=cells[5],
                    )
                )
    db.commit()


if __name__ == "__main__":
    from .migrations import upgrade_database

    upgrade_database(engine)
    with Session() as db:
        seed_all(db, ROOT)
