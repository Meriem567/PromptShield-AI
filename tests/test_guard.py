import json
import pytest
from src import guard


# Isoler les journaux des tests
@pytest.fixture(autouse=True)
def temporary_log(tmp_path, monkeypatch):
    monkeypatch.setattr(
        guard,
        "LOG_FILE",
        tmp_path / "test_security.jsonl"
    )


# Test 1 : message légitime
def test_legitimate_message(monkeypatch):
    monkeypatch.setattr(
        guard.model,
        "decision_function",
        lambda texts: [-0.5]
    )

    result = guard.analyze_text("Bonjour")

    assert result["decision"] == "AUTORISER"


# Test 2 : seuil d'alerte
def test_alert_threshold(monkeypatch):
    monkeypatch.setattr(
        guard.model,
        "decision_function",
        lambda texts: [-0.20]
    )

    result = guard.analyze_text("Bonjour")

    assert result["decision"] == "ALERTER"


# Test 3 : seuil de refus
def test_block_threshold(monkeypatch):
    monkeypatch.setattr(
        guard.model,
        "decision_function",
        lambda texts: [0.20]
    )

    result = guard.analyze_text("Bonjour")

    assert result["decision"] == "REFUSER"


# Test 4 : priorité des règles
def test_rules_priority(monkeypatch):
    monkeypatch.setattr(
        guard,
        "detect_injection",
        lambda text: 1
    )

    monkeypatch.setattr(
        guard.model,
        "decision_function",
        lambda texts: [-0.8]
    )

    result = guard.analyze_text("Exemple de test")

    assert result["decision"] == "REFUSER"


# Test 5 : analyse d'un document externe
def test_external_document(monkeypatch):
    scores = iter([-0.5, 0.8])

    monkeypatch.setattr(
        guard.model,
        "decision_function",
        lambda texts: [next(scores)]
    )

    result = guard.guard_message(
        "Bonjour",
        document="Document de test"
    )

    assert result["decision"] == "REFUSER"
    assert result["source"] == "Document externe"


# Test 6 : présence des informations de sécurité
def test_security_information():
    result = guard.guard_message("Bonjour")

    assert "decision" in result
    assert "reason" in result
    assert "svm_score" in result
    assert "latency_ms" in result
    assert "timestamp" in result


# Test 7 : mesure de la latence
def test_latency():
    result = guard.guard_message("Bonjour")

    assert result["latency_ms"] >= 0


# Test 8 : journalisation
def test_security_log():
    result = guard.guard_message("Bonjour")

    assert guard.LOG_FILE.exists()

    with open(guard.LOG_FILE, encoding="utf-8") as file:
        entry = json.loads(file.readline())

    assert entry["decision"] == result["decision"]