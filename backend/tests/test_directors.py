import uuid


def _create_company(client) -> str:
    """Helper to create a company and return its ID."""
    resp = client.post(
        "/api/companies",
        json={"cin": f"CIN{uuid.uuid4().hex[:8].upper()}", "name": "Test Corp", "reg_date": "2020-01-01"},
    )
    return resp.json()["id"]


def test_create_director(client):
    company_id = _create_company(client)
    payload = {
        "din": "00012345",
        "name": "John Doe",
        "email": "john@example.com",
        "appointment_date": "2020-06-15",
    }
    response = client.post(f"/api/companies/{company_id}/directors", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["din"] == "00012345"
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"
    assert data["company_id"] == company_id


def test_create_director_minimal(client):
    company_id = _create_company(client)
    payload = {"din": "00012345", "name": "Jane Doe"}
    response = client.post(f"/api/companies/{company_id}/directors", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["email"] is None
    assert data["appointment_date"] is None


def test_create_director_company_not_found(client):
    payload = {"din": "00012345", "name": "John Doe"}
    response = client.post(f"/api/companies/{uuid.uuid4()}/directors", json=payload)

    assert response.status_code == 404


def test_list_directors(client):
    company_id = _create_company(client)
    client.post(f"/api/companies/{company_id}/directors", json={"din": "DIN001", "name": "Alice"})
    client.post(f"/api/companies/{company_id}/directors", json={"din": "DIN002", "name": "Bob"})

    response = client.get(f"/api/companies/{company_id}/directors")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_list_directors_empty(client):
    company_id = _create_company(client)
    response = client.get(f"/api/companies/{company_id}/directors")

    assert response.status_code == 200
    assert response.json() == []


def test_list_directors_company_not_found(client):
    response = client.get(f"/api/companies/{uuid.uuid4()}/directors")
    assert response.status_code == 404
