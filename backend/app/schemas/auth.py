
from pydantic import Field, SecretStr, field_validator

from app.schemas.base import BaseSchema


class LoginRequest(BaseSchema):
    email: str = Field(min_length=3, max_length=254)
    password: SecretStr = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()

        if (
            value.count("@") != 1
            or not value.split("@")[0]
            or "." not in value.split("@")[1]
            or value.split("@")[1].startswith(".")
            or value.split("@")[1].endswith(".")
            or " " in value
        ):
            raise ValueError("Invalid email address")

        return value


class TokenResponse(BaseSchema):
    access_token: str
    token_type: str = "bearer"
