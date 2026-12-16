
from pydantic import EmailStr, Field, SecretStr

from app.schemas.base import BaseSchema


class LoginRequest(BaseSchema):
    email: EmailStr
    password: SecretStr = Field(min_length=1, max_length=128)


class TokenResponse(BaseSchema):
    access_token: str
    token_type: str = "bearer"
