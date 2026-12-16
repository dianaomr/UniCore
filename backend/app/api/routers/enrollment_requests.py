

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import (
    get_accessible_enrollment_request,
    get_current_user,
    get_department_service,
    get_enrollment_request_service,
    get_student_service,
)
from app.services.department import DepartmentService
from app.services.enrollment_request import EnrollmentRequestService
from app.services.student import StudentService


router = APIRouter(
    prefix="/enrollment-requests",
    tags=["Enrollment Requests"],
)


@router.get("/")
def get_pending_requests(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    request_service: EnrollmentRequestService = Depends(
        get_enrollment_request_service
    ),
    department_service: DepartmentService = Depends(
        get_department_service
    ),
):
    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return request_service.get_pending_requests(
            limit=limit,
            offset=offset,
        )

    if "department_manager" in roles:
        try:
            department = (
                department_service.get_department_by_manager_user_id(
                    current_user["id"]
                )
            )
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Department manager profile not found",
            )

        return request_service.get_pending_requests_by_department(
            department_id=department["id"],
            limit=limit,
            offset=offset,
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access enrollment requests",
    )


@router.get("/student/{student_id}")
def get_student_requests(
    student_id: int,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    request_service: EnrollmentRequestService = Depends(
        get_enrollment_request_service
    ),
    department_service: DepartmentService = Depends(
        get_department_service
    ),
):
    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return request_service.get_student_requests(
            student_id=student_id,
            limit=limit,
            offset=offset,
        )

    if "student" in roles:
        try:
            student = student_service.get_student_by_user_id(
                current_user["id"]
            )
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Student profile not found",
            )

        if student["id"] != student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access your own enrollment requests",
            )

        return request_service.get_student_requests(
            student_id=student_id,
            limit=limit,
            offset=offset,
        )

    if "department_manager" in roles:
        try:
            department = (
                department_service.get_department_by_manager_user_id(
                    current_user["id"]
                )
            )
            student = student_service.get_student_by_id(student_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found in your department",
            )

        if student["department_id"] != department["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Student does not belong to your department",
            )

        return request_service.get_student_requests_by_department(
            student_id=student_id,
            department_id=department["id"],
            limit=limit,
            offset=offset,
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access these requests",
    )


@router.get("/{request_id}")
def get_enrollment_request(
    enrollment_request: dict = Depends(get_accessible_enrollment_request),
):
    return enrollment_request
