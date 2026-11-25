from abc import ABC, abstractmethod

import httpx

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


CLASSIFY_SYSTEM_PROMPT = (
    "Du klassifizierst Support-Tickets. Antworte nur im vorgegebenen Format.\n"
    "Kategorien:\n"
    "- billing: Rechnungen, Zahlungen, Erstattungen, Preise\n"
    "- technical_issue: Fehler, Abstürze, etwas funktioniert nicht\n"
    "- account_access: Login, Passwort, gesperrtes Konto\n"
    "- feature_request: Wunsch nach einer neuen Funktion\n"
    "- other: alles andere\n"
    "Priorität:\n"
    "- high: vollständiger Dienstausfall oder akuter erheblicher finanzieller Schaden.\n"
    "- medium: konkretes Problem ohne Hinweise auf hohe Dringlichkeit.\n"
    "- low: allgemeine Frage oder Funktionswunsch ohne akutes Problem.\n"
    "Erfinde keine Dringlichkeit.\n"
    "summary: ein kurzer Satz auf Deutsch, nur zum geschilderten Anliegen.\n"
)


class OllamaLLMClient(LLMClient):
    def __init__(self, base_url: str, model: str, timeout: float) -> None:
        self.base_url = base_url
        self.model = model
        self.timeout = timeout

    def classify(self, title: str, description: str) -> Classification:
        response = httpx.post(
            f"{self.base_url}/api/chat",
            json={
                "model": self.model,
                "stream": False,
                "options": {"temperature": 0},
                "messages": [
                    {"role": "system", "content": CLASSIFY_SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Titel: {title}\nBeschreibung: {description}",
                    },
                ],
                "format": Classification.model_json_schema(),
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        data = response.json()

        return Classification.model_validate_json(data["message"]["content"])


def get_llm_client() -> LLMClient:
    if settings.llm_provider == "fake":
        return FakeLLMClient()

    if settings.llm_provider == "ollama":
        return OllamaLLMClient(
            base_url=settings.llm_base_url,
            model=settings.llm_model,
            timeout=settings.llm_timeout_seconds,
        )

    raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")
