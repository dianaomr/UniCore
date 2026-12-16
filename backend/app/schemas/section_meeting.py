
from datetime import time

from pydantic import Field, model_validator

from app.schemas.base import BaseSchema


class SectionMeetingCreate(BaseSchema):
    section_id: int = Field(gt=0)
    day_of_week: int = Field(ge=1, le=7)
    starts_at: time
    ends_at: time
    room: str | None = Field(default=None, max_length=100)
    @model_validator(mode="after")
    def validate_meeting_time(self):
        if self.starts_at >= self.ends_at:
            raise ValueError("Meeting end time must be after start time")
        return self


class SectionMeetingUpdate(BaseSchema):
    day_of_week: int | None = Field(default=None, ge=1, le=7)
    starts_at: time | None = None
    ends_at: time | None = None
    room: str | None = Field(default=None, max_length=100)

    @model_validator(mode="after")
    def validate_meeting_time(self):
        if (
            self.starts_at is not None
            and self.ends_at is not None
            and self.starts_at >= self.ends_at
        ):
            raise ValueError("Meeting end time must be after start time")
        return self


class SectionMeetingResponse(BaseSchema):
    id: int
    section_id: int
    day_of_week: int
    starts_at: time
    ends_at: time
    room: str | None
