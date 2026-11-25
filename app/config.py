from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    llm_provider: str = "fake"
    llm_model: str = ""
    llm_api_key: SecretStr | None = None
    llm_base_url: str = "http://localhost:11434"
    llm_timeout_seconds: float = 60


settings = Settings()
