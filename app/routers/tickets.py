from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.llm import LLMResponseError, LLMUnavailableError
from app.schemas import Status, Ticket, TicketCreate
from app.services.tickets import (
    TicketNotFoundError,
    TicketService,
    get_ticket_service,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])

ServiceDependency = Annotated[
    TicketService,
    Depends(get_ticket_service),
]


@router.post("", response_model=Ticket, status_code=201)
def post_ticket(data: TicketCreate, service: ServiceDependency):
    return service.create_ticket(data)


@router.get("", response_model=list[Ticket])
def get_tickets(service: ServiceDependency, status: Status | None = None):
    return service.list_tickets(status)


@router.get("/{ticket_id}", response_model=Ticket)
def get_ticket_by_id(ticket_id: int, service: ServiceDependency):
    try:
        return service.get_ticket(ticket_id)
    except TicketNotFoundError:
        raise HTTPException(status_code=404, detail="Ticket not found")


@router.post("/{ticket_id}/classify", response_model=Ticket)
def classify_ticket(ticket_id: int, service: ServiceDependency):
    try:
        return service.classify_ticket(ticket_id)
    except TicketNotFoundError:
        raise HTTPException(status_code=404, detail="Ticket not found")
    except LLMUnavailableError:
        raise HTTPException(status_code=503, detail="Model service unavailable")
    except LLMResponseError:
        raise HTTPException(
            status_code=502, detail="Model returned an invalid response"
        )
