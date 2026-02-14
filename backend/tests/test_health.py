def test_healthz_returns_ok(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"


def test_healthz_response_structure(client):
    response = client.get("/healthz")
    data = response.json()
    assert "status" in data
    assert "database" in data
