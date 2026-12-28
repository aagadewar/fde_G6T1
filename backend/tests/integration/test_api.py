def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_list_breaks(client):
    resp = client.get("/api/breaks")
    assert resp.status_code == 200
    assert {b["break_id"] for b in resp.json()} >= {"B-0001", "B-0002"}


def test_run_lifecycle(client):
    start = client.post("/api/breaks/B-0001/runs")
    assert start.status_code == 201
    run = start.json()
    assert run["status"] == "awaiting_approval"

    done = client.post(
        f"/api/runs/{run['run_id']}/decision", json={"action": "approve", "reviewer": "qa"}
    )
    assert done.status_code == 200
    assert done.json()["status"] == "approved"

    again = client.post(
        f"/api/runs/{run['run_id']}/decision", json={"action": "approve", "reviewer": "qa"}
    )
    assert again.status_code == 409


def test_unknown_break_404(client):
    assert client.post("/api/breaks/NOPE/runs").status_code == 404
    assert client.get("/api/runs/does-not-exist").status_code == 404
