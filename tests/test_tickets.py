from app.llm import FakeLLMClient, LLMUnavailableError


def test_create_ticket(client):
    response = client.post(
        "/tickets",
        json={"title": "Login geht nicht", "description": "Seite lädt endlos"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Login geht nicht"
    assert data["status"] == "open"
    assert "id" in data


def test_get_created_ticket(client):
    post_response = client.post(
        "/tickets",
        json={"title": "Rechnung fehlt", "description": "Keine Mail erhalten"},
    )
    assert post_response.status_code == 201
    created = post_response.json()

    response = client.get(f"/tickets/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_missing_ticket_returns_404(client):
    response = client.get("/tickets/99999")
    assert response.status_code == 404


def test_create_ticket_keeps_priority(client):
    response = client.post(
        "/tickets",
        json={"title": "Server down", "description": "Alles tot", "priority": "high"},
    )
    assert response.status_code == 201
    assert response.json()["priority"] == "high"


def test_create_ticket_rejects_blank_description(client):
    response = client.post(
        "/tickets",
        json={"title": "Login geht nicht", "description": "   "},
    )
    assert response.status_code == 422


def test_filter_by_status_open(client):
    client.post("/tickets", json={"title": "Filter Test", "description": "x"})
    response = client.get("/tickets", params={"status": "open"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert all(t["status"] == "open" for t in data)


def test_create_ticket_rejects_invalid_priority(client):
    response = client.post(
        "/tickets",
        json={"title": "Login geht nicht", "description": "x", "priority": "urgent"},
    )
    assert response.status_code == 422


def test_create_ticket_rejects_too_long_description(client):
    response = client.post(
        "/tickets",
        json={"title": "Login geht nicht", "description": "a" * 5001},
    )
    assert response.status_code == 422


def test_filter_by_status_closed_returns_empty_list(client):
    response = client.get("/tickets", params={"status": "closed"})
    assert response.status_code == 200
    assert response.json() == []


def test_filter_by_invalid_status_returns_422(client):
    response = client.get("/tickets", params={"status": "foo"})
    assert response.status_code == 422


def test_classify_ticket_updates_and_saves_result(client):
    created = client.post(
        "/tickets",
        json={
            "title": "Rechnung fehlt",
            "description": "Ich habe keine Rechnung erhalten.",
            "priority": "high",
        },
    )
    assert created.status_code == 201
    original = created.json()
    ticket_id = original["id"]

    response = client.post(f"/tickets/{ticket_id}/classify")

    assert response.status_code == 200
    classified = response.json()
    assert classified["id"] == ticket_id
    assert classified["category"] == "other"
    assert classified["priority"] == "medium"
    assert classified["summary"] == original["title"]

    saved = client.get(f"/tickets/{ticket_id}")

    assert saved.status_code == 200
    assert saved.json() == classified


def test_classify_missing_ticket_returns_404(client):
    response = client.post("/tickets/99999/classify")

    assert response.status_code == 404


def test_classify_returns_503_when_llm_is_unavailable(client, monkeypatch):
    created = client.post(
        "/tickets",
        json={
            "title": "Rechnung fehlt",
            "description": "Ich habe keine Rechnung erhalten.",
            "priority": "high",
        },
    )
    assert created.status_code == 201
    original_ticket = created.json()
    ticket_id = original_ticket["id"]

    def failing_classify(self, title, description):
        raise LLMUnavailableError("Simulierter Modellausfall")

    monkeypatch.setattr(FakeLLMClient, "classify", failing_classify)

    response = client.post(f"/tickets/{ticket_id}/classify")

    assert response.status_code == 503
    assert response.json() == {"detail": "Model service unavailable"}

    saved = client.get(f"/tickets/{ticket_id}")

    assert saved.status_code == 200
    assert saved.json() == original_ticket
