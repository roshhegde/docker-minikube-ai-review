from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthz_is_ok():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_version_reports_fields():
    response = client.get("/version")
    assert response.status_code == 200
    body = response.json()
    assert "version" in body
    assert "environment" in body


def test_echo_returns_payload():
    response = client.post("/echo", json={"hello": "world"})
    assert response.status_code == 200
    assert response.json() == {"received": {"hello": "world"}}
