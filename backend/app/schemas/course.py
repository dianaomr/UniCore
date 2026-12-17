
from pydantic import Field

from app.schemas.base import BaseSchema


class CourseCreate(BaseSchema):
    department_id: int = Field(gt=0)
    course_code: str = Field(min_length=2, max_length=30)
    title_fa: str = Field(min_length=2, max_length=200)
    title_en: str = Field(min_length=2, max_length=200)
    credits: int = Field(ge=1, le=8)
    pass_mark: float = Field(default=50, ge=0, le=100)
    description_fa: str | None = None
    description_en: str | None = None


class CourseUpdate(BaseSchema):
    department_id: int | None = Field(default=None, gt=0)
    course_code: str | None = Field(default=None, min_length=2, max_length=30)
    title_fa: str | None = Field(default=None, min_length=2, max_length=200)
    title_en: str | None = Field(default=None, min_length=2, max_length=200)
    credits: int | None = Field(default=None, ge=1, le=8)
    pass_mark: float | None = Field(default=None, ge=0, le=100)
    description_fa: str | None = None
    description_en: str | None = None
    is_active: bool | None = None


class CourseResponse(BaseSchema):
    id: int
    department_id: int
    department_name: str
    course_code: str
    title_fa: str
    title_en: str
    credits: int
    pass_mark: float
    description_fa: str | None = None
    description_en: str | None = None
    is_active: bool
