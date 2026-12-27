from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", hide_input_in_errors=True
    )

    llm_provider: str = "fake"
    llm_model: str = ""
    llm_api_key: SecretStr | None = None
    llm_base_url: str = "http://localhost:11434"
    llm_timeout_seconds: float = 60
    embedding_base_url: str | None = None
    embedding_model: str | None = None
    embedding_api_key: SecretStr | None = None


settings = Settings()


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        hide_input_in_errors=True,
    )

    postgres_host: str = "127.0.0.1"
    postgres_port: int
    postgres_user: str
    postgres_db: str
    postgres_password: SecretStr
