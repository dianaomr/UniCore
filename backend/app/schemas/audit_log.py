
from datetime import datetime
from typing import Any

from app.schemas.base import BaseSchema


class AuditLogResponse(BaseSchema):
    id: int
    actor_user_id: int | None
    action: str
    entity_type: str
    entity_id: int | None
    details: dict[str, Any] | None
    created_at: datetime
