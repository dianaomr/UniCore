
from datetime import datetime

from pydantic import Field

from app.schemas.base import BaseSchema


class GradeCreate(BaseSchema):
    enrollment_id: int = Field(gt=0)
    assessment_id: int = Field(gt=0)
    section_id: int = Field(gt=0)
    score: float = Field(ge=0)
    feedback: str | None = None


class GradeUpdate(BaseSchema):
    score: float | None = Field(default=None, ge=0)
    feedback: str | None = None


class GradeResponse(BaseSchema):
    id: int
    enrollment_id: int
    assessment_id: int
    section_id: int
    score: float
    feedback: str | None
    graded_at: datetime
