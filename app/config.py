from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://cdms:cdms@localhost:5432/cdms"
    source_base_url: str = "http://127.0.0.1:8000/emulator"
    polling_enabled: bool = True
    poll_interval_seconds: int = Field(default=30, ge=5)


settings = Settings()