import pytest


@pytest.mark.parametrize(
    "model,x,y,expected",
    [
        ("rsi", 0.5, 1.75, 1 / (0.5 / 50 + 0.5 / 1.75)),
        ("hpma", 25, 0.95, (1 - 0.06 * (0.05 + 0.95 * 0.06)) ** 25),
        ("spot_compute", 5, 5, 2.5),
        ("kelly_survival", 0, 0.65, 100),
    ],
)
def test_reference_cell(client, model, x, y, expected):
    result = client.post(
        "/api/v1/labs/phase-sweep", json=dict(model=model, x_values=[x], y_values=[y])
    ).json()
    assert result["matrix"][0][0] == pytest.approx(expected)


def test_live_lab(client):
    lab = next(
        l
        for l in client.get("/api/v1/labs").json()
        if l["repo_id"] == "frontier-signal-atlas"
    )
    response = client.post("/api/v1/labs/{repo_id}/{lab_id}/run".format(**lab))
    assert response.status_code == 200, response.text
    actual = response.json()
    assert actual["metrics"] == lab["last_metrics_json"]
    assert client.post("/api/v1/labs/no/missing/run").status_code == 404
