
from datetime import datetime
from typing import Literal

from pydantic import Field

from app.models.enums import (
    EnrollmentRequestType,
    EnrollmentRequestStatus,
)
from app.schemas.base import BaseSchema


class EnrollmentRequestCreate(BaseSchema):
    student_id: int = Field(gt=0)
    section_id: int = Field(gt=0)
    request_type: EnrollmentRequestType
    reason: str | None = Field(default=None, max_length=1000)


class EnrollmentRequestReview(BaseSchema):
    status: Literal["approved", "rejected"]


class EnrollmentRequestResponse(BaseSchema):
    id: int
    student_id: int
    section_id: int
    request_type: EnrollmentRequestType
    reason: str | None
    status: EnrollmentRequestStatus
    reviewed_by: int | None
    created_at: datetime
    reviewed_at: datetime | None
