import uuid


def _create_company(client) -> str:
    resp = client.post(
        "/api/companies",
        json={"cin": f"CIN{uuid.uuid4().hex[:8].upper()}", "name": "Test Corp", "reg_date": "2020-01-01"},
    )
    return resp.json()["id"]


def test_create_event_workflow(client):
    company_id = _create_company(client)
    payload = {"type": "AOC-4", "triggered_by": "annual_event", "due_date": "2026-10-30"}

    response = client.post(f"/api/companies/{company_id}/workflows/event", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert "filing" in data
    assert "workflow_event" in data
    assert data["filing"]["filing_type"] == "AOC-4"
    assert data["filing"]["due_date"] == "2026-10-30"
    assert data["filing"]["status"] == "pending"
    assert data["filing"]["company_id"] == company_id
    assert data["workflow_event"]["workflow_type"] == "event_based"
    assert data["workflow_event"]["triggered_by"] == "annual_event"
    assert data["workflow_event"]["status"] == "pending"


def test_create_event_workflow_links_filing(client):
    """Workflow event should be linked to the filing it created."""
    company_id = _create_company(client)
    payload = {"type": "MGT-7", "triggered_by": "board_resolution", "due_date": "2026-11-30"}

    response = client.post(f"/api/companies/{company_id}/workflows/event", json=payload)
    data = response.json()

    filing_id = data["filing"]["id"]
    assert data["workflow_event"]["filing_id"] == filing_id


def test_create_event_workflow_company_not_found(client):
    payload = {"type": "AOC-4", "triggered_by": "annual_event", "due_date": "2026-10-30"}
    response = client.post(f"/api/companies/{uuid.uuid4()}/workflows/event", json=payload)

    assert response.status_code == 404


def test_create_event_workflow_missing_fields(client):
    company_id = _create_company(client)
    response = client.post(f"/api/companies/{company_id}/workflows/event", json={"type": "AOC-4"})

    assert response.status_code == 422
