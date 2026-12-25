"""Tests for the Atlas course deliverables catalog API."""

from pathlib import Path


REQUIRED_FIELDS = {
    "repo_id",
    "title",
    "deep_surveys_count",
    "mml_count",
    "labs_count",
    "has_index",
    "has_whitepaper",
    "has_deck",
    "has_learn",
    "has_studio",
    "has_3_to_5_year_outlook",
    "has_commercial_opportunities",
    "deliverable_urls",
    "source",
}


def test_list_courses_catalog(client):
    response = client.get("/api/v1/atlas/courses")
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["total_courses"] == len(payload["courses"])
    assert payload["total_courses"] >= 40

    for course in payload["courses"]:
        assert REQUIRED_FIELDS.issubset(course.keys())
        assert course["deep_surveys_count"] >= 0
        assert course["mml_count"] >= 0
        assert course["labs_count"] >= 0
        assert isinstance(course["deliverable_urls"], dict)
        assert "github_repo" in course["deliverable_urls"]
        for url in course["deliverable_urls"].values():
            assert not url.startswith("/"), f"Leaked local path in deliverable_urls: {url}"


def test_get_single_course_and_safety(client):
    from app.routers import atlas

    repo_id = "princeton-warren-powell-sda-concepts-research"
    res = client.get(f"/api/v1/atlas/courses/{repo_id}")
    assert res.status_code == 200, res.text
    course = res.json()
    assert course["repo_id"] == repo_id
    assert REQUIRED_FIELDS.issubset(course.keys())
    assert course["source"] in {"filesystem", "studio_knowledge_fallback"}
    if (atlas.ROOT.parent / repo_id / "site" / "index.html").is_file():
        assert course["has_index"] is True
        assert course["has_whitepaper"] is True
        assert course["has_deck"] is True
        assert course["has_learn"] is True
        assert course["has_studio"] is True
        assert course["has_3_to_5_year_outlook"] is True
        assert course["has_commercial_opportunities"] is True

    assert client.get("/api/v1/atlas/courses/nonexistent-course-repo").status_code == 404
    assert client.get("/api/v1/atlas/courses/..invalid").status_code == 422


def test_courses_fallback_to_studio_knowledge_when_siblings_missing(client, monkeypatch, tmp_path: Path):
    from app.routers import atlas

    empty_root = tmp_path / "empty-repos-root"
    empty_root.mkdir()
    monkeypatch.setattr(atlas, "ROOT", empty_root)

    res = client.get("/api/v1/atlas/courses")
    assert res.status_code == 200, res.text
    payload = res.json()
    assert payload["total_courses"] > 0
    assert all(c["source"] == "studio_knowledge_fallback" for c in payload["courses"])

    single = client.get("/api/v1/atlas/courses/mit-game-theory-concepts-research")
    assert single.status_code == 200, single.text
    assert single.json()["source"] == "studio_knowledge_fallback"
