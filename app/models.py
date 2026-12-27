from datetime import datetime

from pgvector.sqlalchemy import VECTOR
from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TicketORM(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(String(5000))
    priority: Mapped[str]
    status: Mapped[str]
    created_at: Mapped[datetime]
    category: Mapped[str | None]
    summary: Mapped[str | None] = mapped_column(String(500))


class DocumentORM(Base):
    __tablename__ = "documents"
    __table_args__ = (UniqueConstraint("source", name="uq_documents_source"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    source: Mapped[str]


class ChunkORM(Base):
    __tablename__ = "chunks"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id"))
    text: Mapped[str] = mapped_column(Text)
    position: Mapped[int]
    embedding: Mapped[list[float]] = mapped_column(VECTOR(768))
