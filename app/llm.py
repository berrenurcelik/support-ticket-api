from abc import ABC, abstractmethod

import httpx

from app.config import settings
from app.schemas import Category, Classification, Priority


class LLMError(Exception):
    """Base class for all errors when calling the model."""


class LLMUnavailableError(LLMError):
    """The model service is unreachable or too slow (maps to 503)."""


class LLMResponseError(LLMError):
    """The model service returned an unusable response (maps to 502)."""


class LLMClient(ABC):
    model: str

    @abstractmethod
    def classify(self, title: str, description: str) -> Classification: ...


class FakeLLMClient(LLMClient):
    model = "fake"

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
    "Priorität: Prüfe high, medium und low in dieser Reihenfolge. "
    "Wähle die erste Stufe, deren Kriterien erfüllt sind.\n"
    "- high: vollständiger Dienstausfall oder akuter erheblicher finanzieller Schaden.\n"
    "- medium: ein bestehender Vorgang oder eine vorhandene Funktion ist konkret beeinträchtigt.\n"
    "- low: Informationsfrage, Funktionswunsch oder sonstiges Anliegen ohne konkretes aktuelles Problem.\n"
    "Wähle die Kategorie, die das Hauptanliegen am genauesten beschreibt. "
    "Wenn mehrere Kategorien passen, orientiere dich am betroffenen Vorgang.\n"
    "Bestimme die Priorität anhand des beschriebenen Problems und seiner konkreten Auswirkungen. "
    "Wende darauf die Regeln für low, medium und high an.\n"
    "summary: ein kurzer Satz auf Deutsch, nur zum geschilderten Anliegen.\n"
)


class OllamaLLMClient(LLMClient):
    def __init__(self, base_url: str, model: str, timeout: float) -> None:
        self.base_url = base_url
        self.model = model
        self.timeout = timeout

    def classify(self, title: str, description: str) -> Classification:
        try:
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
        except httpx.TimeoutException as exc:
            raise LLMUnavailableError("Model service timed out") from exc
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code

            if status_code in (429, 503):
                raise LLMUnavailableError(
                    "Model service temporarily unavailable"
                ) from exc

            raise LLMResponseError(
                f"Model service returned HTTP {status_code}"
            ) from exc
        except httpx.HTTPError as exc:
            raise LLMUnavailableError("Model service unreachable") from exc

        try:
            data = response.json()
            return Classification.model_validate_json(data["message"]["content"])
        except (ValueError, KeyError, TypeError) as exc:
            raise LLMResponseError("Model returned an invalid response") from exc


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
