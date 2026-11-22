import pytest
from fastapi.testclient import TestClient

from app.llm import FakeLLMClient
from app.main import app
from app.services.tickets import TicketService, get_ticket_service
from app.store import InMemoryTicketStore


@pytest.fixture
def client():
    test_service = TicketService(
        InMemoryTicketStore(),
        FakeLLMClient(),
    )

    def override_service():
        return test_service

    app.dependency_overrides[get_ticket_service] = override_service

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_ticket_service, None)
