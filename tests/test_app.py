"""Basic smoke tests for the demo Flask application."""
import os

import pytest

os.environ.setdefault("DD_AGENT_HOST", "localhost")
os.environ.setdefault("DD_TRACE_AGENT_PORT", "8126")
os.environ.setdefault("DD_DOGSTATSD_PORT", "8125")


@pytest.fixture()
def client():
    from app import app as flask_app

    flask_app.config["TESTING"] = True
    with flask_app.test_client() as c:
        yield c


def test_index(client):
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "demo-app"


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "healthy"


def test_list_users(client):
    resp = client.get("/users")
    assert resp.status_code == 200
    users = resp.get_json()["users"]
    assert len(users) == 3


def test_get_user_found(client):
    resp = client.get("/users/1")
    assert resp.status_code == 200
    assert resp.get_json()["user"]["name"] == "Alice"


def test_get_user_not_found(client):
    resp = client.get("/users/999")
    assert resp.status_code == 404
    assert "error" in resp.get_json()


def test_process(client):
    resp = client.get("/process")
    assert resp.status_code == 200
    assert "duration_seconds" in resp.get_json()


def test_error_endpoint(client):
    resp = client.get("/error")
    assert resp.status_code == 500
    assert "error" in resp.get_json()
