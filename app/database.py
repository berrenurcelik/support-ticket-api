from sqlalchemy import URL, Engine, create_engine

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
