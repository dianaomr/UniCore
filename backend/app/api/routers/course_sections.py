
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import (
    get_course_section_service,
    get_course_service,
    get_current_user,
    get_department_service,
    get_instructor_service,
)
from app.services.course_section import CourseSectionService
from app.services.course import CourseService
from app.services.department import DepartmentService


router = APIRouter(
    prefix="/course-sections",
    tags=["Course Sections"],
)


def ensure_section_department_access(
    section: dict,
    current_user: dict,
    course_service: CourseService,
    department_service: DepartmentService,
) -> None:
    roles = set(current_user.get("roles", []))

    if "admin" in roles or "department_manager" not in roles:
        return

    try:
        department = department_service.get_department_by_manager_user_id(
            current_user["id"]
        )
        course = course_service.get_course_by_id(section["course_id"])

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Department manager profile not found",
        )

    if course["department_id"] != department["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this course section",
        )


@router.get("")
def get_course_sections(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    service: CourseSectionService = Depends(
        get_course_section_service
    ),
    department_service: DepartmentService = Depends(
        get_department_service
    ),
):
    roles = set(current_user.get("roles", []))

    if "department_manager" in roles and "admin" not in roles:
        try:
            department = department_service.get_department_by_manager_user_id(
                current_user["id"]
            )
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Department manager profile not found",
            )

        return service.get_sections_by_department(
            department_id=department["id"],
            limit=limit,
            offset=offset,
        )

    return service.get_all_sections(
        limit=limit,
        offset=offset,
    )


@router.get("/me")
def get_my_course_sections(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    instructor_service=Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(
        get_course_section_service
    ),
):
    if "instructor" not in current_user.get("roles", []):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only instructors can access their course sections",
        )

    instructor = instructor_service.get_instructor_by_user_id(
        current_user["id"]
    )

    if not instructor:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Instructor profile not found",
        )

    return section_service.get_sections_by_instructor(
        instructor_id=instructor["id"],
        limit=limit,
        offset=offset,
    )


@router.get("/course/{course_id}/term/{term_id}")
def get_sections_by_course_and_term(
    course_id: int,
    term_id: int,
    current_user: dict = Depends(get_current_user),
    service: CourseSectionService = Depends(
        get_course_section_service
    ),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(
        get_department_service
    ),
):
    roles = set(current_user.get("roles", []))

    if "department_manager" in roles and "admin" not in roles:
        try:
            department = department_service.get_department_by_manager_user_id(
                current_user["id"]
            )
            course = course_service.get_course_by_id(course_id)

            if course["department_id"] != department["id"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You do not have access to this course",
                )

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            )

    try:
        return service.get_sections_by_course_and_term(
            course_id=course_id,
            term_id=term_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.get("/{section_id}")
def get_course_section(
    section_id: int,
    current_user: dict = Depends(get_current_user),
    service: CourseSectionService = Depends(
        get_course_section_service
    ),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(
        get_department_service
    ),
):
    try:
        section = service.get_section_by_id(section_id)

        ensure_section_department_access(
            section,
            current_user,
            course_service,
            department_service,
        )

        return section

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
