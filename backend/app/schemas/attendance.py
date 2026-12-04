
from datetime import date

from pydantic import Field

from app.models.enums import AttendanceStatus
from app.schemas.base import BaseSchema


class AttendanceSessionCreate(BaseSchema):
    section_id: int = Field(gt=0)
    session_date: date
    topic: str | None = Field(default=None, max_length=300)


class AttendanceSessionResponse(BaseSchema):
    id: int
    section_id: int
    session_date: date
    topic: str | None


class AttendanceRecordCreate(BaseSchema):
    session_id: int = Field(gt=0)
    student_id: int = Field(gt=0)
    status: AttendanceStatus
    note: str | None = Field(default=None, max_length=1000)


class AttendanceRecordUpdate(BaseSchema):
    status: AttendanceStatus | None = None
    note: str | None = Field(default=None, max_length=1000)


class AttendanceRecordResponse(BaseSchema):
    id: int
    session_id: int
    student_id: int
    status: AttendanceStatus
    note: str | None
