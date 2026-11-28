import httpx
import pytest
from pydantic import ValidationError

from app.llm import FakeLLMClient, LLMUnavailableError, OllamaLLMClient
from app.schemas import Category, Classification, Priority


def test_classification_rejects_empty_summary():
    with pytest.raises(ValidationError):
        Classification(category="other", priority="medium", summary="")


def test_fake_client_returns_expected_classification():
    client = FakeLLMClient()

    result = client.classify(
        title="Login geht nicht",
        description="Die Seite lädt endlos.",
    )

    assert result.category == Category.other
    assert result.priority == Priority.medium
    assert result.summary == "Login geht nicht"


def test_ollama_connection_error_becomes_unavailable(monkeypatch):
    def failing_post(*args, **kwargs):
        raise httpx.ConnectError("Connection refused")

    monkeypatch.setattr("app.llm.httpx.post", failing_post)

    client = OllamaLLMClient(
        base_url="http://localhost:11434",
        model="test-model",
        timeout=1.0,
    )

    with pytest.raises(LLMUnavailableError):
        client.classify(
            title="Rechnung fehlt",
            description="Keine Rechnung erhalten.",
        )
