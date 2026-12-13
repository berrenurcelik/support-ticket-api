import os

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.database import create_database_engine
from app.models import TicketORM
from app.schemas import TicketCreate
from app.store import PostgresTicketStore


def test_ticket_survives_new_session():
    if os.getenv("POSTGRES_DB") != "support_ticket_test":
        pytest.skip("Set POSTGRES_DB=support_ticket_test to run this test")

    engine = create_database_engine()
    try:
        assert engine.url.database == "support_ticket_test"

        with Session(engine) as session:
            created = PostgresTicketStore(session).create_ticket(
                TicketCreate(
                    title="Login defekt",
                    description="Die Anmeldung lädt endlos.",
                )
            )

        try:
            with Session(engine) as session:
                loaded = PostgresTicketStore(session).get_ticket(created.id)
                assert loaded == created
        finally:
            with engine.begin() as connection:
                connection.execute(delete(TicketORM).where(TicketORM.id == created.id))
    finally:
        engine.dispose()
