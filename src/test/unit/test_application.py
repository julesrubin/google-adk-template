"""Tests for the FastAPI application factory."""

from fastapi.testclient import TestClient

from app.application import create_app


def should_expose_adks_health_endpoint():
    # /health is provided by ADK itself; this fails if ADK ever drops it.
    with TestClient(create_app()) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def should_list_the_template_agent():
    with TestClient(create_app()) as client:
        assert client.get("/list-apps").json() == ["template_agent"]
