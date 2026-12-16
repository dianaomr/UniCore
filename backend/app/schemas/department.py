
from pydantic import Field

from app.schemas.base import BaseSchema


class DepartmentCreate(BaseSchema):
    parent_department_id: int | None = Field(default=None, gt=0)
    code: str = Field(min_length=2, max_length=30)
    name_fa: str = Field(min_length=2, max_length=150)
    name_en: str = Field(min_length=2, max_length=150)
    manager_user_id: int | None = Field(default=None, gt=0)


class DepartmentUpdate(BaseSchema):
    parent_department_id: int | None = Field(default=None, gt=0)
    code: str | None = Field(default=None, min_length=2, max_length=30)
    name_fa: str | None = Field(default=None, min_length=2, max_length=150)
    name_en: str | None = Field(default=None, min_length=2, max_length=150)
    manager_user_id: int | None = Field(default=None, gt=0)


class DepartmentResponse(BaseSchema):
    id: int
    parent_department_id: int | None
    manager_user_id: int | None
    code: str
    name_fa: str
    name_en: str
