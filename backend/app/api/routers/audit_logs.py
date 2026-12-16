
from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import (
    get_audit_log_service,
    require_roles,
)
from app.services.audit_log import AuditLogService


router = APIRouter(
    prefix="/audit-logs",
    tags=["Audit Logs"],
)


@router.get("/")
def get_all_audit_logs(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(require_roles("admin")),
    audit_log_service: AuditLogService = Depends(
        get_audit_log_service
    ),
):
    return audit_log_service.get_all_logs(
        limit=limit,
        offset=offset,
    )


@router.get("/entity/{entity_type}/{entity_id}")
def get_entity_audit_logs(
    entity_type: str,
    entity_id: int,
    current_user: dict = Depends(require_roles("admin")),
    audit_log_service: AuditLogService = Depends(
        get_audit_log_service
    ),
):
    try:
        return audit_log_service.get_logs_by_entity(
            entity_type=entity_type,
            entity_id=entity_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/actor/{actor_user_id}")
def get_actor_audit_logs(
    actor_user_id: int,
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(require_roles("admin")),
    audit_log_service: AuditLogService = Depends(
        get_audit_log_service
    ),
):
    try:
        return audit_log_service.get_logs_by_actor(
            actor_user_id=actor_user_id,
            limit=limit,
            offset=offset,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/{log_id}")
def get_audit_log(
    log_id: int,
    current_user: dict = Depends(require_roles("admin")),
    audit_log_service: AuditLogService = Depends(
        get_audit_log_service
    ),
):
    try:
        return audit_log_service.get_log_by_id(log_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

