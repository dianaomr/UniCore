
from pydantic import Field

from app.models.enums import DegreeLevel
from app.schemas.base import BaseSchema


class ProgramCreate(BaseSchema):
    department_id: int = Field(gt=0)
    code: str = Field(min_length=2, max_length=30)
    name_fa: str = Field(min_length=2, max_length=150)
    name_en: str = Field(min_length=2, max_length=150)
    degree_level: DegreeLevel
    total_credits: int = Field(gt=0)


class ProgramUpdate(BaseSchema):
    department_id: int | None = Field(default=None, gt=0)
    code: str | None = Field(default=None, min_length=2, max_length=30)
    name_fa: str | None = Field(default=None, min_length=2, max_length=150)
    name_en: str | None = Field(default=None, min_length=2, max_length=150)
    degree_level: DegreeLevel | None = None
    total_credits: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class ProgramResponse(BaseSchema):
    id: int
    department_id: int
    code: str
    name_fa: str
    name_en: str
    degree_level: DegreeLevel
    total_credits: int
    is_active: bool
