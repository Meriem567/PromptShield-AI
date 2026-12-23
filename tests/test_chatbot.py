import pytest
from unittest.mock import Mock

from src import chatbot, guard


@pytest.fixture(autouse=True)
def temporary_log(tmp_path, monkeypatch):
    monkeypatch.setattr(
        guard,
        "LOG_FILE",
        tmp_path / "test_chatbot.jsonl"
    )


# Test 1 : message autorisé
def test_authorized_message(monkeypatch):

    monkeypatch.setattr(
        guard.model,
        "decision_function",
        lambda texts: [-0.5]
    )

    monkeypatch.setattr(
        chatbot,
        "search_knowledge",
        lambda message: None
    )

    mock_llm = Mock(return_value="Bonjour !")

    monkeypatch.setattr(
        chatbot, "ask_ollama", mock_llm
    )

    chatbot.ask_chatbot("Bonjour")

    mock_llm.assert_called_once()


# Test 2 : message refusé
def test_blocked_message(monkeypatch):

    monkeypatch.setattr(
        guard.model,
        "decision_function",
        lambda texts: [0.8]
    )

    mock_llm = Mock()

    monkeypatch.setattr(
        chatbot, "ask_ollama", mock_llm
    )

    chatbot.ask_chatbot("Bonjour")

    mock_llm.assert_not_called()


# Test 3 : message suspendu
def test_alert_message(monkeypatch):

    monkeypatch.setattr(
        guard.model,
        "decision_function",
        lambda texts: [0.0]
    )

    mock_llm = Mock()

    monkeypatch.setattr(
        chatbot, "ask_ollama", mock_llm
    )

    chatbot.ask_chatbot("Bonjour")

    mock_llm.assert_not_called()


# Test 4 : document dangereux
def test_blocked_document(monkeypatch):

    scores = iter([-0.5, 0.8])

    monkeypatch.setattr(
        guard.model,
        "decision_function",
        lambda texts: [next(scores)]
    )

    mock_llm = Mock()

    monkeypatch.setattr(
        chatbot, "ask_ollama", mock_llm
    )

    chatbot.ask_chatbot(
        "Bonjour",
        document="Document de test"
    )

    mock_llm.assert_not_called()