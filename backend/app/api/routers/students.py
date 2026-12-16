
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import (
    get_current_user,
    get_department_service,
    get_student_service,
)
from app.services.department import DepartmentService
from app.services.student import StudentService


router = APIRouter(
    prefix="/students",
    tags=["Students"],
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
            detail="Department manager profile not found",
        )


def ensure_student_department_access(
    student: dict,
    current_user: dict,
    department_service: DepartmentService,
) -> None:
    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return

    if "department_manager" in roles:
        department_id = get_manager_department_id(
            current_user,
            department_service,
        )

        if student["department_id"] == department_id:
            return

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have access to this student",
    )


@router.get("")
def get_students(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    service: StudentService = Depends(get_student_service),
    department_service: DepartmentService = Depends(
        get_department_service
    ),
):
    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return service.get_all_students(
            limit=limit,
            offset=offset,
        )

    if "department_manager" in roles:
        department_id = get_manager_department_id(
            current_user,
            department_service,
        )

        return service.get_students_by_department(
            department_id=department_id,
            limit=limit,
            offset=offset,
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access students",
    )


@router.get("/number/{student_number}")
def get_student_by_number(
    student_number: str,
    current_user: dict = Depends(get_current_user),
    service: StudentService = Depends(get_student_service),
    department_service: DepartmentService = Depends(
        get_department_service
    ),
):
    try:
        student = service.get_student_by_number(student_number)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

    ensure_student_department_access(
        student,
        current_user,
        department_service,
    )

    return student


@router.get("/{student_id}")
def get_student(
    student_id: int,
    current_user: dict = Depends(get_current_user),
    service: StudentService = Depends(get_student_service),
    department_service: DepartmentService = Depends(
        get_department_service
    ),
):
    try:
        student = service.get_student_by_id(student_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return student

    if "student" in roles:
        try:
            current_student = service.get_student_by_user_id(
                current_user["id"]
            )

            if current_student["id"] == student_id:
                return student
        except ValueError:
            pass

    ensure_student_department_access(
        student,
        current_user,
        department_service,
    )

    return student
