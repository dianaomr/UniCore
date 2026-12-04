
from datetime import datetime

from pydantic import Field

from app.models.enums import AssessmentType
from app.schemas.base import BaseSchema


class AssessmentCreate(BaseSchema):
    section_id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=200)
    assessment_type: AssessmentType
    weight_percent: float = Field(gt=0, le=100)
    max_score: float = Field(default=100, gt=0)
    due_at: datetime | None = None


class AssessmentUpdate(BaseSchema):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    assessment_type: AssessmentType | None = None
    weight_percent: float | None = Field(default=None, gt=0, le=100)
    max_score: float | None = Field(default=None, gt=0)
    due_at: datetime | None = None


class AssessmentResponse(BaseSchema):
    id: int
    section_id: int
    title: str
    assessment_type: AssessmentType
    weight_percent: float
    max_score: float
    due_at: datetime | None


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
