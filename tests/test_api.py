import pytest
from fastapi.testclient import TestClient

from src.api import app
from src import guard

client = TestClient(app)


@pytest.fixture(autouse=True)
def temporary_log(tmp_path, monkeypatch):
    monkeypatch.setattr(
        guard,
        "LOG_FILE",
        tmp_path / "test_api.jsonl"
    )


# Test 1 : disponibilité de l'API
def test_api_home():
    response = client.get("/")
    assert response.status_code == 200


# Test 2 : analyse d'un message
def test_analyze_message():
    response = client.post(
        "/analyze",
        json={"message": "Bonjour"}
    )

    assert response.status_code == 200


# Test 3 : analyse avec document
def test_analyze_document():
    response = client.post(
        "/analyze",
        json={
            "message": "Résume ce document",
            "document": "Les inscriptions sont ouvertes."
        }
    )

    assert response.status_code == 200


# Test 4 : message absent
def test_missing_message():
    response = client.post(
        "/analyze",
        json={}
    )

    assert response.status_code == 422


# Test 5 : message trop long
def test_long_message():
    response = client.post(
        "/analyze",
        json={"message": "A" * 5001}
    )

    assert response.status_code == 422


# Test 6 : document trop long
def test_long_document():
    response = client.post(
        "/analyze",
        json={
            "message": "Bonjour",
            "document": "A" * 20001
        }
    )

    assert response.status_code == 422


# Test 7 : journal de sécurité
def test_logs():
    response = client.get("/logs")
    assert response.status_code == 200


# Test 8 : statistiques
def test_stats():
    response = client.get("/stats")
    assert response.status_code == 200