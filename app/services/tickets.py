import logging
from time import perf_counter
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db_session
from app.llm import LLMClient, LLMError, get_llm_client
from app.schemas import Status, Ticket, TicketCreate
from app.store import PostgresTicketStore, TicketStore

logger = logging.getLogger("uvicorn.error")


class TicketNotFoundError(Exception):
    pass


class TicketService:
    def __init__(self, ticket_store: TicketStore, llm_client: LLMClient) -> None:
        self._store = ticket_store
        self._llm_client = llm_client

    def create_ticket(self, data: TicketCreate) -> Ticket:
        return self._store.create_ticket(data)

    def list_tickets(self, status: Status | None = None) -> list[Ticket]:
        return self._store.list_tickets(status)

    def get_ticket(self, ticket_id: int) -> Ticket:
        ticket = self._store.get_ticket(ticket_id)
        if ticket is None:
            raise TicketNotFoundError(ticket_id)
        return ticket

    def classify_ticket(self, ticket_id: int) -> Ticket:
        started_at = perf_counter()
        ticket = self.get_ticket(ticket_id)

        try:
            result = self._llm_client.classify(
                title=ticket.title,
                description=ticket.description,
            )
        except LLMError as error:
            duration_ms = (perf_counter() - started_at) * 1000
            logger.warning(
                "ticket_classification outcome=error model=%s "
                "duration_ms=%.1f error=%s",
                self._llm_client.model,
                duration_ms,
                type(error).__name__,
            )
            raise

        updated_ticket = ticket.model_copy(
            update={
                "category": result.category,
                "summary": result.summary,
                "priority": result.priority,
            }
        )

        saved_ticket = self._store.update_ticket(updated_ticket)
        duration_ms = (perf_counter() - started_at) * 1000
        logger.info(
            "ticket_classification outcome=success model=%s duration_ms=%.1f",
            self._llm_client.model,
            duration_ms,
        )
        return saved_ticket


def get_ticket_service(
    session: Annotated[Session, Depends(get_db_session)],
) -> TicketService:
    return TicketService(PostgresTicketStore(session), get_llm_client())
