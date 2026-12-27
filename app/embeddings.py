import httpx

from app.config import settings


def embed_text(text: str) -> list[float]:
    base_url = settings.embedding_base_url
    model = settings.embedding_model

    if not base_url or not model:
        raise RuntimeError("Set EMBEDDING_BASE_URL and EMBEDDING_MODEL")

    headers = {}
    if settings.embedding_api_key:
        key = settings.embedding_api_key.get_secret_value()
        headers["Authorization"] = f"Bearer {key}"

    response = httpx.post(
        f"{base_url.rstrip('/')}/v1/embeddings",
        json={"model": model, "input": text, "dimensions": 768},
        headers=headers,
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["data"][0]["embedding"]
