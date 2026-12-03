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
