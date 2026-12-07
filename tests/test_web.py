"""Verifica que o site é entregue pela API sem prejudicar as rotas REST."""

from fastapi.testclient import TestClient

from src.api import app


def test_homepage_is_served():
    with TestClient(app) as client:
        response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "SafeDose" in response.text
    assert "medication-form" in response.text


def test_web_assets_are_served():
    with TestClient(app) as client:
        css = client.get("/style.css")
        js = client.get("/app.js")
    assert css.status_code == 200
    assert "text/css" in css.headers["content-type"]
    assert js.status_code == 200
    assert "javascript" in js.headers["content-type"]
    assert 'request("/medications"' in js.text


def test_rest_endpoints_still_work():
    with TestClient(app) as client:
        health = client.get("/health")
        medications = client.get("/medications")
        docs = client.get("/docs")
    assert health.status_code == 200
    assert health.json()["version"] == "1.3.0"
    assert medications.status_code == 200
    assert docs.status_code == 200
