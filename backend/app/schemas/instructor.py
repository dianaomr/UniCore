
from datetime import date

from pydantic import Field

from app.schemas.base import BaseSchema


class InstructorCreate(BaseSchema):
    user_id: int = Field(gt=0)
    department_id: int = Field(gt=0)
    employee_number: str = Field(min_length=2, max_length=30)
    academic_rank: str | None = Field(default=None, max_length=100)
    hired_at: date | None = None


class InstructorUpdate(BaseSchema):
    department_id: int | None = Field(default=None, gt=0)
    employee_number: str | None = Field(
        default=None,
        min_length=2,
        max_length=30,
    )
    academic_rank: str | None = Field(default=None, max_length=100)
    hired_at: date | None = None


class InstructorResponse(BaseSchema):
    id: int
    user_id: int
    department_id: int
    employee_number: str
    academic_rank: str | None
    hired_at: date | None
