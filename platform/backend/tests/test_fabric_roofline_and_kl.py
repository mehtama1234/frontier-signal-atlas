import pytest


def test_roofline(client):
    path = "/api/v1/fabric/roofline/simulate"
    low = client.post(path, json={}).json()
    high = client.post(path, json={"seq_len": 1, "batch_size": 2048}).json()
    assert low["regime"] == "memory_bound" and low["eagle3_active"]
    assert high["regime"] == "compute_bound" and not high["eagle3_active"]
    assert (
        client.post(path, json={"kv_compression": "mla"}).json()["kv_gb_per_step"]
        < low["kv_gb_per_step"]
    )
    assert client.post(path, json={"batch_size": 0}).status_code == 422


def test_kl(client):
    url = "/api/v1/fabric/rl/kl-guard"
    curve = client.post(url, json={"kl_steps": [1, 2, 15]}).json()
    assert curve["points"][1]["gold"] == pytest.approx(0.792, abs=0.001)
    assert curve["points"][-1]["gold"] < 0 and curve["status"] == "kl_brake_triggered"
    assert client.post(url, json={"kl_steps": [0.1]}).json()["status"] == "safe"
