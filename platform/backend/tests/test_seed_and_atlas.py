from app.db.seed_from_repos import seed_all
from app.db.session import ROOT


def test_atlas_and_reseed(client):
    url = "/api/v1/atlas"
    counts = client.get(url + "/overview").json()
    assert counts["themes_count"] > 0 and counts["labs_count"] > 0
    t = client.get(url + "/themes").json()[0]
    assert client.get(url + "/themes/" + t["id"]).json()["id"] == t["id"]
    assert all(
        row["repo_id"] == t["repo_id"]
        for row in client.get(
            url + "/themes", params={"repo_id": t["repo_id"], "q": t["title"][:5]}
        ).json()
    )
    for paper in client.get(url + "/papers").json():
        assert len(paper["source_sha256"]) == 64
    signals = client.get(url + "/watchlist").json()
    if signals:
        assert len(signals) == 8 and counts["claims_count"] == 10
        path = url + "/watchlist/" + signals[0]["id"]
        assert client.patch(path, json={"status": "on_track"}).status_code == 200
        assert client.patch(path, json={"status": "invalid"}).status_code == 422
    with client.sessions() as db:
        seed_all(db, ROOT)
    assert counts == client.get(url + "/overview").json()
    if signals:
        assert client.get(url + "/watchlist").json()[0]["status"] == "on_track"


def test_evidence_bundle_is_source_pinned_and_unreviewed_by_default(client):
    url = "/api/v1/atlas"
    theme = client.get(url + "/themes").json()[0]
    response = client.get(url + "/contracts/evidence-bundles/" + theme["id"])
    assert response.status_code == 200, response.text
    bundle = response.json()
    assert bundle["contract_type"] == "EvidenceBundle"
    assert bundle["sources"][0]["inspection_scope"] == "complete_source_read"
    assert len(bundle["sources"][0]["sha256"]) == 64
    source = ROOT / theme["repo_id"] / "mml" / f"{theme['slug']}.json"
    source_bytes = source.read_bytes()
    assert bundle["sources"][0]["sha256"] == __import__("hashlib").sha256(source_bytes).hexdigest()
    assert bundle["sources"][0]["revision_kind"] in {"git_commit", "worktree", "unknown"}
    if bundle["sources"][0]["revision_kind"] == "worktree":
        assert bundle["sources"][0]["revision"] == "worktree:" + __import__("hashlib").sha256(source_bytes).hexdigest()
    if bundle["sources"][0]["revision_kind"] == "git_commit":
        assert len(bundle["sources"][0]["revision"]) in {40, 64}
    assert bundle["producer"]["revision"] != "unknown"
    assert bundle["claims"][0]["claims_allowed"] is False
    assert bundle["claims"][0]["review_status"] == "draft_awaiting_meaning_review"


def test_file_revision_pins_commit_worktree_and_unknown(tmp_path):
    import hashlib
    import subprocess

    from app.routers.atlas import _file_revision

    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
    path = repo / "packet.json"
    committed_bytes = b'{"claim":"pinned"}\n'
    path.write_bytes(committed_bytes)
    subprocess.run(["git", "add", "packet.json"], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-qm", "Add packet"], cwd=repo, check=True)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()
    assert _file_revision(path, committed_bytes, repo) == (commit, "git_commit")

    changed_bytes = b'{"claim":"changed"}\n'
    assert _file_revision(path, changed_bytes, repo) == (
        f"worktree:{hashlib.sha256(changed_bytes).hexdigest()}", "worktree"
    )
    no_git = tmp_path / "no-git"
    no_git.mkdir()
    unknown_path = no_git / "packet.json"
    unknown_path.write_bytes(committed_bytes)
    assert _file_revision(unknown_path, committed_bytes, no_git) == ("unknown", "unknown")


def test_evidence_bundle_refuses_missing_source(client, monkeypatch):
    from app.routers import atlas

    theme = client.get("/api/v1/atlas/themes").json()[0]
    monkeypatch.setattr(atlas, "ROOT", ROOT / "missing-evidence-root")
    response = client.get("/api/v1/atlas/contracts/evidence-bundles/" + theme["id"])
    assert response.status_code == 409


def test_only_explicit_human_acceptance_changes_evidence_bundle_review_state(client):
    url = "/api/v1/atlas"
    theme = client.get(url + "/themes").json()[0]
    review = client.post(url + "/reviews", json={
        "theme_id": theme["id"], "decision": "accept", "reviewer": "test-reviewer",
        "rationale": "Accepted for adapter contract test.", "disproof_verified": True,
    })
    assert review.status_code == 200, review.text
    bundle = client.get(url + "/contracts/evidence-bundles/" + theme["id"]).json()
    assert bundle["claims"][0]["review_status"] == "accepted"
    assert bundle["claims"][0]["claims_allowed"] is True
    assert bundle["claims"][0]["review_ref"] == review.json()["id"]


def test_source_changed_after_review_stays_draft(client, tmp_path, monkeypatch):
    import json
    from app.routers import atlas

    url = "/api/v1/atlas"
    theme = client.get(url + "/themes").json()[0]
    review = client.post(url + "/reviews", json={
        "theme_id": theme["id"], "decision": "accept", "reviewer": "test-reviewer",
        "rationale": "Accept original source only.", "disproof_verified": True,
    })
    assert review.status_code == 200
    source = ROOT / theme["repo_id"] / "mml" / f"{theme['slug']}.json"
    changed_root = tmp_path / "changed-root"
    changed_source = changed_root / theme["repo_id"] / "mml" / f"{theme['slug']}.json"
    changed_source.parent.mkdir(parents=True)
    changed_packet = json.loads(source.read_text())
    changed_packet["layer_1_plain_answer"] += " Changed after review."
    changed_source.write_text(json.dumps(changed_packet))
    monkeypatch.setattr(atlas, "ROOT", changed_root)

    bundle = client.get(url + "/contracts/evidence-bundles/" + theme["id"]).json()
    assert bundle["claims"][0]["claims_allowed"] is False
    assert bundle["claims"][0]["review_status"] == "draft_awaiting_meaning_review"
    assert bundle["claims"][0]["review_ref"] is None
