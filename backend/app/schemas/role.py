 
from pydantic import Field

from app.schemas.base import BaseSchema

class RoleResponse(BaseSchema):
    id: int
    code: str
    title_fa: str
    title_en: str


class UserRoleCreate(BaseSchema):
    user_id: int = Field(gt=0)
    role_id: int = Field(gt=0)

class UserRoleResponse(BaseSchema):
    user_id: int
    role_id: int
