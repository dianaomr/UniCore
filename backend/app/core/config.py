
from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "UniCore API"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = False

    cors_origins: list[str] = ["http://localhost:3000"]

    database_path: str = str(
        BACKEND_DIR.parent / "database" / "UniCore.db"
    )

    secret_key: SecretStr
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("access_token_expire_minutes")
    @classmethod
    def validate_token_expiration(cls, value: int) -> int:
        if value <= 0:
            raise ValueError(
                "Access token expiration must be positive."
            )
        return value

    @field_validator("algorithm")
    @classmethod
    def validate_algorithm(cls, value: str) -> str:
        if value != "HS256":
            raise ValueError("Only HS256 algorithm is supported.")
        return value

    @model_validator(mode="after")
    def validate_production_settings(self):
        if self.environment.lower() == "production":
            secret = self.secret_key.get_secret_value()

            if (
                len(secret) < 32
                or secret == "replace-with-a-long-random-secret"
            ):
                raise ValueError(
                    "A strong SECRET_KEY is required in production."
                )

            if self.debug:
                raise ValueError(
                    "Debug mode must be disabled in production."
                )

        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
