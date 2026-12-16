
from datetime import datetime

from pydantic import EmailStr, Field, SecretStr

from app.models.enums import UserLocale
from app.schemas.base import BaseSchema


class UserCreate(BaseSchema):
    email: EmailStr
    password: SecretStr = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    preferred_locale: UserLocale = UserLocale.FA


class UserUpdate(BaseSchema):
    email: EmailStr | None = None
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    preferred_locale: UserLocale | None = None


class UserResponse(BaseSchema):
    id: int
    email: EmailStr
    full_name: str
    phone: str | None
    preferred_locale: UserLocale
    is_active: bool
    created_at: datetime
    updated_at: datetime
    roles: list[str] = Field(default_factory=list)