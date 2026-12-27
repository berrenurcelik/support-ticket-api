from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Body, Depends
from sqlalchemy.orm import Session

from app.database import get_db_session
from app.embeddings import embed_text
from app.retrieval import find_best_chunk

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


def get_embedder() -> Callable[[str], list[float]]:
    return embed_text


@router.post("/search")
def search_knowledge(
    question: Annotated[str, Body(embed=True, min_length=1)],
    session: Annotated[Session, Depends(get_db_session)],
    embed: Annotated[Callable[[str], list[float]], Depends(get_embedder)],
) -> dict[str, str] | None:
    hit = find_best_chunk(session, embed(question))
    if hit is None:
        return None

    text, source = hit
    return {"text": text, "source": source}
