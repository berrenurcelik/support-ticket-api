import httpx

from app.config import settings


def ollama_embed(text: str) -> list[float]:
    base_url = settings.embedding_base_url
    model = settings.embedding_model

    if not base_url or not model:
        raise RuntimeError("Set EMBEDDING_BASE_URL and EMBEDDING_MODEL")

    response = httpx.post(
        f"{base_url.rstrip('/')}/api/embed",
        json={"model": model, "input": text},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["embeddings"][0]
