from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import (
    get_current_user,
    get_department_service,
    get_instructor_service,
)
from app.services.department import DepartmentService
from app.services.instructor import InstructorService


router = APIRouter(
    prefix="/instructors",
    tags=["Instructors"],
)


def get_manager_department_id(
    current_user: dict,
    department_service: DepartmentService,
) -> int:
    try:
        department = department_service.get_department_by_manager_user_id(
            current_user["id"]
        )
        return department["id"]
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Department manager has no assigned department",
        )


@router.get("")
def get_instructors(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    instructor_service: InstructorService = Depends(get_instructor_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    roles = current_user.get("roles", [])

    if "admin" in roles:
        return instructor_service.get_all_instructors(
            limit=limit,
            offset=offset,
        )

    if "department_manager" in roles:
        department_id = get_manager_department_id(
            current_user,
            department_service,
        )

        return instructor_service.get_instructors_by_department(
            department_id=department_id,
            limit=limit,
            offset=offset,
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to view instructors",
    )