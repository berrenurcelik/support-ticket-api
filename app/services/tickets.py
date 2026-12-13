from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db_session
from app.llm import LLMClient, get_llm_client
from app.schemas import Status, Ticket, TicketCreate
from app.store import PostgresTicketStore, TicketStore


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
        ticket = self.get_ticket(ticket_id)

        result = self._llm_client.classify(
            title=ticket.title,
            description=ticket.description,
        )

        updated_ticket = ticket.model_copy(
            update={
                "category": result.category,
                "summary": result.summary,
                "priority": result.priority,
            }
        )

        return self._store.update_ticket(updated_ticket)


def get_ticket_service(
    session: Annotated[Session, Depends(get_db_session)],
) -> TicketService:
    return TicketService(PostgresTicketStore(session), get_llm_client())
