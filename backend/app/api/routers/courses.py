
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import (
    get_course_service,
    get_current_user,
    get_department_service,
    get_student_service,
)
from app.schemas.course import CourseResponse
from app.services.course import CourseService
from app.services.department import DepartmentService
from app.services.student import StudentService


router = APIRouter(prefix="/courses", tags=["Courses"])


def ensure_course_department_access(
    course: dict,
    current_user: dict,
    department_service: DepartmentService,
) -> None:
    roles = set(current_user.get("roles", []))

    if "admin" in roles or "department_manager" not in roles:
        return

    try:
        department = department_service.get_department_by_manager_user_id(
            current_user["id"]
        )
    except ValueError:
        raise HTTPException(
            status_code=403,
            detail="Department manager profile not found",
        )

    if course["department_id"] != department["id"]:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this department's courses",
        )


def ensure_prerequisite_management_access(
    course: dict,
    prerequisite_course: dict,
    current_user: dict,
    department_service: DepartmentService,
) -> None:
    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return

    if "department_manager" not in roles:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to manage prerequisites",
        )

    try:
        department = department_service.get_department_by_manager_user_id(
            current_user["id"]
        )
    except ValueError:
        raise HTTPException(
            status_code=403,
            detail="Department manager profile not found",
        )

    if (
        course["department_id"] != department["id"]
        or prerequisite_course["department_id"] != department["id"]
    ):
        raise HTTPException(
            status_code=403,
            detail="Both courses must belong to your department",
        )


@router.get("", response_model=list[CourseResponse])
def get_courses(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    roles = set(current_user.get("roles", []))

    if "department_manager" in roles and "admin" not in roles:
        department = department_service.get_department_by_manager_user_id(
            current_user["id"]
        )
        return course_service.get_courses_by_department(
            department_id=department["id"],
            limit=limit,
            offset=offset,
        )

    return course_service.get_all_courses(limit=limit, offset=offset)


@router.get("/code/{course_code}", response_model=CourseResponse)
def get_course_by_code(
    course_code: str,
    current_user: dict = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        course = course_service.get_course_by_code(course_code)
        ensure_course_department_access(
            course, current_user, department_service
        )
        return course
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/department/{department_id}", response_model=list[CourseResponse])
def get_courses_by_department(
    department_id: int,
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    roles = set(current_user.get("roles", []))

    if "department_manager" in roles and "admin" not in roles:
        department = department_service.get_department_by_manager_user_id(
            current_user["id"]
        )
        if department_id != department["id"]:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this department",
            )

    try:
        return course_service.get_courses_by_department(
            department_id=department_id,
            limit=limit,
            offset=offset,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/{course_id}/prerequisites")
def get_course_prerequisites(
    course_id: int,
    current_user: dict = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        course = course_service.get_course_by_id(course_id)
        ensure_course_department_access(
            course, current_user, department_service
        )
        return course_service.get_course_prerequisites(course_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/{course_id}/eligibility")
def check_course_eligibility(
    course_id: int,
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    course_service: CourseService = Depends(get_course_service),
):
    if "student" not in current_user.get("roles", []):
        raise HTTPException(
            status_code=403,
            detail="Only students can check their enrollment eligibility",
        )

    try:
        student = student_service.get_student_by_user_id(
            current_user["id"]
        )
        return course_service.get_prerequisite_eligibility(
            course_id=course_id,
            student_id=student["id"],
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/{course_id}/prerequisites/{prerequisite_course_id}",
             status_code=status.HTTP_201_CREATED)
def add_course_prerequisite(
    course_id: int,
    prerequisite_course_id: int,
    current_user: dict = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        course = course_service.get_course_by_id(course_id)
        prerequisite_course = course_service.get_course_by_id(
            prerequisite_course_id
        )

        ensure_prerequisite_management_access(
            course,
            prerequisite_course,
            current_user,
            department_service,
        )

        course_service.add_prerequisite(
            course_id=course_id,
            prerequisite_course_id=prerequisite_course_id,
            actor_user_id=current_user["id"],
        )
        return {"message": "Course prerequisite added successfully"}

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.delete("/{course_id}/prerequisites/{prerequisite_course_id}")
def remove_course_prerequisite(
    course_id: int,
    prerequisite_course_id: int,
    current_user: dict = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        course = course_service.get_course_by_id(course_id)
        prerequisite_course = course_service.get_course_by_id(
            prerequisite_course_id
        )

        ensure_prerequisite_management_access(
            course,
            prerequisite_course,
            current_user,
            department_service,
        )

        course_service.remove_prerequisite(
            course_id=course_id,
            prerequisite_course_id=prerequisite_course_id,
            actor_user_id=current_user["id"],
        )
        return {"message": "Course prerequisite removed successfully"}

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/{course_id}", response_model=CourseResponse)
def get_course(
    course_id: int,
    current_user: dict = Depends(get_current_user),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        course = course_service.get_course_by_id(course_id)
        ensure_course_department_access(
            course, current_user, department_service
        )
        return course
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
