
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import (
    get_accessible_enrollment,
    get_course_service,
    get_current_user,
    get_department_service,
    get_student_service,
    get_instructor_service,
    get_course_section_service,
    get_enrollment_service,
)
from app.services.student import StudentService
from app.services.instructor import InstructorService
from app.services.course import CourseService
from app.services.department import DepartmentService
from app.services.course_section import CourseSectionService
from app.services.enrollment import EnrollmentService


router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


def get_manager_department(
    current_user: dict,
    department_service: DepartmentService,
) -> dict:
    try:
        return department_service.get_department_by_manager_user_id(
            current_user["id"]
        )
    except ValueError:
        raise HTTPException(
            status_code=403,
            detail="Department manager profile not found",
        )


@router.post("/", status_code=status.HTTP_201_CREATED)
def register_for_section(
    section_id: int,
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
):
    if "student" not in current_user.get("roles", []):
        raise HTTPException(
            status_code=403,
            detail="Only students can register for courses",
        )

    try:
        student = student_service.get_student_by_user_id(
            current_user["id"]
        )
        return enrollment_service.register_student(
            student_id=student["id"],
            actor_user_id=current_user["id"],
            section_id=section_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/")
def get_enrollments_by_student(
    student_id: int,
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    department_service: DepartmentService = Depends(get_department_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
):
    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        pass

    elif "department_manager" in roles:
        department = get_manager_department(current_user, department_service)

        try:
            student = student_service.get_student_by_id(student_id)
        except ValueError:
            raise HTTPException(status_code=404, detail="Student not found")

        if student["department_id"] != department["id"]:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this student's enrollments",
            )

        return enrollment_service.get_student_enrollments_by_department(
            student_id=student_id,
            department_id=department["id"],
            limit=limit,
            offset=offset,
        )

    elif "student" in roles:
        try:
            student = student_service.get_student_by_user_id(
                current_user["id"]
            )
        except ValueError:
            raise HTTPException(
                status_code=403,
                detail="Student profile not found",
            )

        if student["id"] != student_id:
            raise HTTPException(
                status_code=403,
                detail="You can only access your own enrollments",
            )

    else:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to access enrollments",
        )

    try:
        return enrollment_service.get_student_enrollments(
            student_id=student_id,
            limit=limit,
            offset=offset,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/me")
def get_my_enrollments(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
):
    if "student" not in current_user.get("roles", []):
        raise HTTPException(
            status_code=403,
            detail="Only students can access their enrollments",
        )

    try:
        student = student_service.get_student_by_user_id(
            current_user["id"]
        )
        return enrollment_service.get_student_enrollments(
            student_id=student["id"],
            limit=limit,
            offset=offset,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/me/schedule")
def get_my_schedule(
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
):
    if "student" not in current_user.get("roles", []):
        raise HTTPException(
            status_code=403,
            detail="Only students can access their schedule",
        )

    try:
        student = student_service.get_student_by_user_id(
            current_user["id"]
        )
        return enrollment_service.get_student_schedule(
            student["id"]
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )


@router.get("/section/{section_id}")
def get_section_enrollments(
    section_id: int,
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
):
    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return enrollment_service.get_section_enrollments(
            section_id=section_id, limit=limit, offset=offset
        )

    if "department_manager" in roles:
        department = get_manager_department(current_user, department_service)

        try:
            section = section_service.get_section_by_id(section_id)
            course = course_service.get_course_by_id(section["course_id"])
        except ValueError:
            raise HTTPException(
                status_code=404, detail="Course section not found"
            )

        if course["department_id"] != department["id"]:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this course section",
            )

        return enrollment_service.get_section_enrollments_by_department(
            section_id=section_id,
            department_id=department["id"],
            limit=limit,
            offset=offset,
        )

    if "instructor" in roles:
        try:
            instructor = instructor_service.get_instructor_by_user_id(
                current_user["id"]
            )
            section_service.ensure_section_belongs_to_instructor(
                section_id=section_id,
                instructor_id=instructor["id"],
            )
        except ValueError:
            raise HTTPException(
                status_code=404, detail="Course section not found"
            )
        except PermissionError:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this course section",
            )

        return enrollment_service.get_section_enrollments(
            section_id=section_id, limit=limit, offset=offset
        )

    raise HTTPException(
        status_code=403,
        detail="You do not have permission to access section enrollments",
    )


@router.get("/student/{student_id}/section/{section_id}")
def get_student_section_enrollment(
    student_id: int,
    section_id: int,
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    department_service: DepartmentService = Depends(get_department_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
):
    roles = set(current_user.get("roles", []))
    is_authorized = "admin" in roles

    if not is_authorized and "department_manager" in roles:
        department = get_manager_department(current_user, department_service)

        enrollment = enrollment_service.get_student_section_enrollment(
            student_id=student_id,
            section_id=section_id,
        )

        if enrollment is None:
            raise HTTPException(status_code=404, detail="Enrollment not found")

        if (
            enrollment["student_department_id"] != department["id"]
            or enrollment["course_department_id"] != department["id"]
        ):
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this enrollment",
            )

        return enrollment

    if not is_authorized and "student" in roles:
        try:
            student = student_service.get_student_by_user_id(
                current_user["id"]
            )
            is_authorized = student["id"] == student_id
        except ValueError:
            pass

    if not is_authorized and "instructor" in roles:
        try:
            instructor = instructor_service.get_instructor_by_user_id(
                current_user["id"]
            )
            section_service.ensure_section_belongs_to_instructor(
                section_id=section_id,
                instructor_id=instructor["id"],
            )
            is_authorized = True
        except (ValueError, PermissionError):
            pass

    if not is_authorized:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to access this enrollment",
        )

    enrollment = enrollment_service.get_student_section_enrollment(
        student_id=student_id,
        section_id=section_id,
    )

    if enrollment is None:
        raise HTTPException(status_code=404, detail="Enrollment not found")

    return enrollment

@router.post("/me/{enrollment_id}/drop")
def drop_my_enrollment(
    enrollment_id: int,
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
):
    if "student" not in current_user.get("roles", []):
        raise HTTPException(
            status_code=403,
            detail="Only students can drop their own enrollments",
        )

    try:
        student = student_service.get_student_by_user_id(current_user["id"])

        return enrollment_service.drop_student_enrollment(
            enrollment_id=enrollment_id,
            student_id=student["id"],
            actor_user_id=current_user["id"],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.get("/{enrollment_id}")
def get_enrollment(
    enrollment: dict = Depends(get_accessible_enrollment),
):
    return enrollment
