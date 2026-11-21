from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    llm_provider: str = "fake"
    llm_model: str = ""
    llm_api_key: SecretStr | None = None


settings = Settings()
