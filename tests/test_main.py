import os

from fastapi.testclient import TestClient

os.environ["POSTGRES_DB"] = "test_db"
os.environ["POSTGRES_USER"] = "test_user"
os.environ["POSTGRES_PASSWORD"] = "test_only"

from main import app

client = TestClient(app)


def test_index():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Добро пожаловать в обновлённую гостевую книгу!"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_invalid_message():
    response = client.post("/messages", json={})
    assert response.status_code == 422
