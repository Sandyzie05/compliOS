import uuid


def _create_company(client) -> str:
    resp = client.post(
        "/api/companies",
        json={"cin": f"CIN{uuid.uuid4().hex[:8].upper()}", "name": "Test Corp", "reg_date": "2020-01-01"},
    )
    return resp.json()["id"]


def _create_workflow(client, company_id: str, filing_type: str = "AOC-4", due_date: str = "2026-10-30"):
    return client.post(
        f"/api/companies/{company_id}/workflows/event",
        json={"type": filing_type, "triggered_by": "test", "due_date": due_date},
    )


def test_list_filings(client):
    company_id = _create_company(client)
    _create_workflow(client, company_id, "AOC-4")
    _create_workflow(client, company_id, "MGT-7", "2026-11-30")

    response = client.get(f"/api/companies/{company_id}/filings")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_list_filings_ordered_by_due_date(client):
    company_id = _create_company(client)
    _create_workflow(client, company_id, "MGT-7", "2026-12-31")
    _create_workflow(client, company_id, "AOC-4", "2026-06-30")

    response = client.get(f"/api/companies/{company_id}/filings")
    data = response.json()
    dates = [item["due_date"] for item in data["items"]]
    assert dates == sorted(dates)


def test_list_filings_filter_by_status(client):
    company_id = _create_company(client)
    _create_workflow(client, company_id, "AOC-4")  # status = "pending" by default

    response = client.get(f"/api/companies/{company_id}/filings?status=pending")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["status"] == "pending"


def test_list_filings_filter_no_match(client):
    company_id = _create_company(client)
    _create_workflow(client, company_id, "AOC-4")

    response = client.get(f"/api/companies/{company_id}/filings?status=filed")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0


def test_list_filings_empty(client):
    company_id = _create_company(client)
    response = client.get(f"/api/companies/{company_id}/filings")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["items"] == []


def test_list_filings_company_not_found(client):
    response = client.get(f"/api/companies/{uuid.uuid4()}/filings")
    assert response.status_code == 404
