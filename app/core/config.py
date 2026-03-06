from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    app_name: str = "US Electricity Provider Finder API"
    environment: str = "development"

    db_host: str = "db"
    db_port: int = 5432
    db_name: str = "electricity_providers"
    db_user: str = "postgres"
    db_password: str = "postgres"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_prefix = "EPF_"

    @property
    def async_database_url(self) -> str:
        """Build SQLAlchemy async connection URL."""
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""

    return Settings()

