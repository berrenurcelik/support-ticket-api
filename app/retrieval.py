from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ChunkORM, DocumentORM


def find_best_chunk(
    session: Session, question_embedding: list[float]
) -> tuple[str, str] | None:
    statement = (
        select(ChunkORM.text, DocumentORM.source)
        .join(DocumentORM, ChunkORM.document_id == DocumentORM.id)
        .order_by(ChunkORM.embedding.cosine_distance(question_embedding))
        .limit(1)
    )

    row = session.execute(statement).one_or_none()
    if row is None:
        return None

    text, source = row
    return text, source
