
from pydantic import Field

from app.models.enums import StudentStatus
from app.schemas.base import BaseSchema


class StudentCreate(BaseSchema):
    user_id: int = Field(gt=0)
    program_id: int = Field(gt=0)
    student_number: str = Field(min_length=3, max_length=30)
    entry_year: int = Field(ge=1900, le=2200)


class StudentUpdate(BaseSchema):
    program_id: int | None = Field(default=None, gt=0)
    student_number: str | None = Field(
        default=None,
        min_length=3,
        max_length=30,
    )
    entry_year: int | None = Field(default=None, ge=1900, le=2200)
    status: StudentStatus | None = None


class StudentResponse(BaseSchema):
    id: int
    user_id: int
    program_id: int
    student_number: str
    entry_year: int
    status: StudentStatus
