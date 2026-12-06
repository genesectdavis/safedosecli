from fastapi.testclient import TestClient

from src.api import app


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_empty_medication_list():
    with TestClient(app) as client:
        response = client.get("/medications")
    assert response.status_code == 200
    assert response.json() == []


def test_create_and_list_medication():
    with TestClient(app) as client:
        created = client.post("/medications", json={"name": "Exemplo", "time": "08:00"})
        listed = client.get("/medications")
    assert created.status_code == 201
    assert created.json() == {"id": 0, "name": "Exemplo", "time": "08:00", "taken": False}
    assert len(listed.json()) == 1


def test_mark_taken_endpoint():
    with TestClient(app) as client:
        client.post("/medications", json={"name": "Exemplo", "time": "12:30"})
        response = client.patch("/medications/0/taken")
    assert response.status_code == 200
    assert response.json()["taken"] is True


def test_missing_medication_returns_404():
    with TestClient(app) as client:
        response = client.get("/medications/777")
    assert response.status_code == 404


def test_invalid_input_returns_422():
    with TestClient(app) as client:
        response = client.post("/medications", json={"name": "Exemplo", "time": "99:99"})
    assert response.status_code == 422


def test_weather_endpoint_uses_mock(monkeypatch):
    monkeypatch.setattr("src.api.get_weather", lambda: 24.0)
    with TestClient(app) as client:
        response = client.get("/weather")
    assert response.status_code == 200
    assert response.json() == {"temperature_celsius": 24.0}
