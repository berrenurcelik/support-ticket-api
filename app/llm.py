from abc import ABC, abstractmethod

from app.config import settings
from app.schemas import Category, Classification, Priority


class LLMClient(ABC):
    @abstractmethod
    def classify(self, title: str, description: str) -> Classification: ...


class FakeLLMClient(LLMClient):
    def classify(self, title: str, description: str) -> Classification:
        return Classification(
            category=Category.other,
            priority=Priority.medium,
            summary=title,
        )


def get_llm_client() -> LLMClient:
    if settings.llm_provider == "fake":
        return FakeLLMClient()

    raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")
