
from datetime import date

from pydantic import Field, model_validator

from app.models.enums import TermStatus
from app.schemas.base import BaseSchema


class AcademicTermCreate(BaseSchema):
    code: str = Field(min_length=2, max_length=30)
    title_fa: str = Field(min_length=2, max_length=150)
    title_en: str = Field(min_length=2, max_length=150)
    starts_on: date
    ends_on: date

    @model_validator(mode="after")
    def validate_dates(self):
        if self.starts_on > self.ends_on:
            raise ValueError("Term end date must be after start date")
        return self


class AcademicTermUpdate(BaseSchema):
    code: str | None = Field(default=None, min_length=2, max_length=30)
    title_fa: str | None = Field(default=None, min_length=2, max_length=150)
    title_en: str | None = Field(default=None, min_length=2, max_length=150)
    starts_on: date | None = None
    ends_on: date | None = None
    status: TermStatus | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if (
            self.starts_on is not None
            and self.ends_on is not None
            and self.starts_on > self.ends_on
        ):
            raise ValueError("Term end date must be after start date")
        return self


class AcademicTermResponse(BaseSchema):
    id: int
    code: str
    title_fa: str
    title_en: str
    starts_on: date
    ends_on: date
    status: TermStatus
