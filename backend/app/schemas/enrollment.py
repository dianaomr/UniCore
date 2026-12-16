
from pydantic import Field

from app.models.enums import EnrollmentStatus
from app.schemas.base import BaseSchema


class EnrollmentCreate(BaseSchema):
    student_id: int = Field(gt=0)
    section_id: int = Field(gt=0)


class EnrollmentUpdate(BaseSchema):
    status: EnrollmentStatus | None = None
    final_score: float | None = Field(default=None, ge=0, le=100)
    letter_grade: str | None = None


class EnrollmentResponse(BaseSchema):
    id: int
    student_id: int
    section_id: int
    status: EnrollmentStatus
    final_score: float | None
    letter_grade: str | None
