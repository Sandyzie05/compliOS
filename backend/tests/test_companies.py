import uuid


def test_create_company(client):
    payload = {"cin": "U12345MH2020PTC123456", "name": "Acme Pvt Ltd", "reg_date": "2020-06-15"}
    response = client.post("/api/companies", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["cin"] == "U12345MH2020PTC123456"
    assert data["name"] == "Acme Pvt Ltd"
    assert data["reg_date"] == "2020-06-15"
    assert data["risk_level"] == "low"
    assert "id" in data
    assert "created_at" in data


def test_create_company_with_risk_level(client):
    payload = {"cin": "CIN001", "name": "High Risk Corp", "reg_date": "2020-01-01", "risk_level": "high"}
    response = client.post("/api/companies", json=payload)

    assert response.status_code == 201
    assert response.json()["risk_level"] == "high"


def test_create_company_invalid_risk_level(client):
    payload = {"cin": "CIN001", "name": "Corp", "reg_date": "2020-01-01", "risk_level": "invalid"}
    response = client.post("/api/companies", json=payload)

    assert response.status_code == 422


def test_create_company_duplicate_cin(client):
    payload = {"cin": "U12345MH2020PTC123456", "name": "Acme Pvt Ltd", "reg_date": "2020-06-15"}
    client.post("/api/companies", json=payload)
    response = client.post("/api/companies", json=payload)

    assert response.status_code == 409
    assert "CIN already exists" in response.json()["detail"]


def test_create_company_missing_fields(client):
    response = client.post("/api/companies", json={"cin": "CIN001"})
    assert response.status_code == 422


def test_get_company(client):
    create_resp = client.post(
        "/api/companies",
        json={"cin": "U12345MH2020PTC123456", "name": "Acme Pvt Ltd", "reg_date": "2020-06-15"},
    )
    company_id = create_resp.json()["id"]

    response = client.get(f"/api/companies/{company_id}")
    assert response.status_code == 200
    assert response.json()["cin"] == "U12345MH2020PTC123456"
    assert response.json()["id"] == company_id


def test_get_company_not_found(client):
    response = client.get(f"/api/companies/{uuid.uuid4()}")
    assert response.status_code == 404


def test_list_companies(client):
    client.post("/api/companies", json={"cin": "CIN001", "name": "Corp A", "reg_date": "2020-01-01"})
    client.post("/api/companies", json={"cin": "CIN002", "name": "Corp B", "reg_date": "2021-01-01"})

    response = client.get("/api/companies")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_list_companies_filter_by_risk(client):
    client.post(
        "/api/companies", json={"cin": "CIN001", "name": "Corp A", "reg_date": "2020-01-01", "risk_level": "high"}
    )
    client.post(
        "/api/companies", json={"cin": "CIN002", "name": "Corp B", "reg_date": "2020-01-01", "risk_level": "low"}
    )

    response = client.get("/api/companies?risk=high")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["risk_level"] == "high"


def test_list_companies_filter_by_due_before(client):
    # Create company with a filing
    create_resp = client.post("/api/companies", json={"cin": "CIN001", "name": "Corp A", "reg_date": "2020-01-01"})
    company_id = create_resp.json()["id"]
    client.post(
        f"/api/companies/{company_id}/workflows/event",
        json={"type": "AOC-4", "triggered_by": "annual", "due_date": "2026-06-30"},
    )

    # Create another company without filings
    client.post("/api/companies", json={"cin": "CIN002", "name": "Corp B", "reg_date": "2020-01-01"})

    # Only companies with filings due before 2026-12-31 should be returned
    response = client.get("/api/companies?due_before=2026-12-31")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["cin"] == "CIN001"


def test_list_companies_pagination(client):
    for i in range(5):
        client.post("/api/companies", json={"cin": f"CIN{i:03d}", "name": f"Corp {i}", "reg_date": "2020-01-01"})

    response = client.get("/api/companies?skip=2&limit=2")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 5
    assert len(data["items"]) == 2
