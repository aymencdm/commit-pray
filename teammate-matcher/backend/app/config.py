"""Application settings loaded from environment variables / .env."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

# Prototype-only demo secret. It is intentionally shared in .env.example and
# docker-compose.yml so the hackathon demo runs with one command.
DEMO_JWT_SECRET = "otc-ideaspring-demo-secret-2026"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: str = "development"
    database_url: str = "sqlite:///./app.db"
    jwt_secret: str = DEMO_JWT_SECRET
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60
    allowed_origins: str = "http://localhost:8080,http://localhost:5173"
    rate_limit_enabled: bool = True
    rate_limit_per_minute: int = 10
    bcrypt_rounds: int = 12

    @property
    def origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
