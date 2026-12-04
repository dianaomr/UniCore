
from pydantic import Field

from app.models.enums import DeliveryMode, SectionStatus
from app.schemas.base import BaseSchema


class CourseSectionCreate(BaseSchema):
    course_id: int = Field(gt=0)
    term_id: int = Field(gt=0)
    instructor_id: int = Field(gt=0)
    section_code: str = Field(min_length=1, max_length=30)
    capacity: int = Field(gt=0)
    delivery_mode: DeliveryMode
    location: str | None = Field(default=None, max_length=200)


class CourseSectionUpdate(BaseSchema):
    instructor_id: int | None = Field(default=None, gt=0)
    section_code: str | None = Field(
        default=None,
        min_length=1,
        max_length=30,
    )
    capacity: int | None = Field(default=None, gt=0)
    delivery_mode: DeliveryMode | None = None
    location: str | None = Field(default=None, max_length=200)
    status: SectionStatus | None = None


class CourseSectionResponse(BaseSchema):
    id: int
    course_id: int
    term_id: int
    instructor_id: int
    section_code: str
    capacity: int
    delivery_mode: DeliveryMode
    location: str | None
    status: SectionStatus
