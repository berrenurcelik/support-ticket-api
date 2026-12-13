from collections.abc import Iterator
from functools import cache

from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import DatabaseSettings


def create_database_engine() -> Engine:
    config = DatabaseSettings()
    url = URL.create(
        "postgresql+psycopg",
        host=config.postgres_host,
        port=config.postgres_port,
        username=config.postgres_user,
        password=config.postgres_password.get_secret_value(),
        database=config.postgres_db,
    )
    return create_engine(url)


@cache
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=create_database_engine())


def get_db_session() -> Iterator[Session]:
    session_factory = get_session_factory()
    with session_factory() as session:
        yield session
