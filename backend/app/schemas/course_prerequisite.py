
from pydantic import Field, model_validator

from app.schemas.base import BaseSchema


class CoursePrerequisiteCreate(BaseSchema):
    course_id: int = Field(gt=0)
    prerequisite_course_id: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_prerequisite(self):
        if self.course_id == self.prerequisite_course_id:
            raise ValueError("A course cannot be its own prerequisite")
        return self


class CoursePrerequisiteResponse(BaseSchema):
    course_id: int
    prerequisite_course_id: int
