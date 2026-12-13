from abc import ABC, abstractmethod
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import TicketORM
from app.schemas import Status, Ticket, TicketCreate


class TicketStore(ABC):
    @abstractmethod
    def create_ticket(self, data: TicketCreate) -> Ticket: ...

    @abstractmethod
    def list_tickets(self, status: Status | None = None) -> list[Ticket]: ...

    @abstractmethod
    def get_ticket(self, ticket_id: int) -> Ticket | None: ...

    @abstractmethod
    def update_ticket(self, ticket: Ticket) -> Ticket: ...


class InMemoryTicketStore(TicketStore):
    def __init__(self) -> None:
        self._tickets: dict[int, Ticket] = {}
        self._next_id = 1

    def create_ticket(self, data: TicketCreate) -> Ticket:
        ticket = Ticket(
            id=self._next_id,
            title=data.title,
            description=data.description,
            priority=data.priority,
            status=Status.open,
            created_at=datetime.now(),
        )
        self._tickets[self._next_id] = ticket
        self._next_id += 1
        return ticket

    def list_tickets(self, status: Status | None = None) -> list[Ticket]:
        tickets = list(self._tickets.values())
        if status is not None:
            tickets = [t for t in tickets if t.status == status]
        return tickets

    def get_ticket(self, ticket_id: int) -> Ticket | None:
        return self._tickets.get(ticket_id)

    def update_ticket(self, ticket: Ticket) -> Ticket:
        self._tickets[ticket.id] = ticket
        return ticket


class PostgresTicketStore(TicketStore):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create_ticket(self, data: TicketCreate) -> Ticket:
        row = TicketORM(
            title=data.title,
            description=data.description,
            priority=data.priority.value,
            status=Status.open.value,
            created_at=datetime.now(),
        )

        self._session.add(row)
        self._session.flush()
        ticket = Ticket.model_validate(row, from_attributes=True)
        self._session.commit()
        return ticket

    def get_ticket(self, ticket_id: int) -> Ticket | None:
        row = self._session.get(TicketORM, ticket_id)
        if row is None:
            return None
        return Ticket.model_validate(row, from_attributes=True)

    def list_tickets(self, status: Status | None = None) -> list[Ticket]:
        statement = select(TicketORM).order_by(TicketORM.id)
        if status is not None:
            statement = statement.where(TicketORM.status == status.value)

        rows = self._session.scalars(statement)
        return [Ticket.model_validate(row, from_attributes=True) for row in rows]

    def update_ticket(self, ticket: Ticket) -> Ticket:
        row = self._session.get_one(TicketORM, ticket.id)
        row.title = ticket.title
        row.description = ticket.description
        row.priority = ticket.priority.value
        row.status = ticket.status.value
        row.created_at = ticket.created_at
        row.category = ticket.category.value if ticket.category is not None else None
        row.summary = ticket.summary

        self._session.commit()
        return ticket
