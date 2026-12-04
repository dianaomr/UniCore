
from pydantic import Field

from app.models.enums import CourseType
from app.schemas.base import BaseSchema


class ProgramCourseCreate(BaseSchema):
    program_id: int = Field(gt=0)
    course_id: int = Field(gt=0)
    course_type: CourseType
    recommended_term: int | None = Field(default=None, ge=1, le=20)


class ProgramCourseResponse(BaseSchema):
    program_id: int
    course_id: int
    course_type: CourseType
    recommended_term: int | None
