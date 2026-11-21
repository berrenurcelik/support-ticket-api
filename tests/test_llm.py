import pytest
from pydantic import ValidationError

from app.llm import FakeLLMClient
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
