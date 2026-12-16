
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import (
    get_assessment_service,
    get_course_section_service,
    get_course_service,
    get_current_user,
    get_department_service,
    get_enrollment_service,
    get_instructor_service,
    get_student_service,
)
from app.schemas.assessment import AssessmentCreate, AssessmentUpdate
from app.services.assessment import AssessmentService
from app.services.course_section import CourseSectionService
from app.services.course import CourseService
from app.services.department import DepartmentService
from app.services.enrollment import EnrollmentService
from app.services.instructor import InstructorService
from app.services.student import StudentService


router = APIRouter(
    prefix="/assessments",
    tags=["Assessments"],
)


def ensure_section_access(
    section_id: int,
    current_user: dict,
    student_service: StudentService,
    instructor_service: InstructorService,
    section_service: CourseSectionService,
    enrollment_service: EnrollmentService,
    course_service: CourseService,
    department_service: DepartmentService,
):
    try:
        section = section_service.get_section_by_id(section_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course section not found",
        )

    roles = current_user.get("roles", [])

    if "admin" in roles:
        return

    if "department_manager" in roles:
        try:
            department = department_service.get_department_by_manager_user_id(
                current_user["id"]
            )
            course = course_service.get_course_by_id(section["course_id"])
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Department access not available",
            )

        if course["department_id"] != department["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access assessments in your department",
            )

        return

    if "instructor" in roles:
        instructor = instructor_service.get_instructor_by_user_id(
            current_user["id"]
        )

        if (
            instructor is None
            or section["instructor_id"] != instructor["id"]
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access assessments for your own sections",
            )

        return

    if "student" in roles:
        student = student_service.get_student_by_user_id(
            current_user["id"]
        )

        if student is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Student profile not found",
            )

        enrollment = enrollment_service.get_student_section_enrollment(
            student["id"],
            section_id,
        )

        if enrollment is None or enrollment["status"] != "enrolled":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this section",
            )

        return

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Access denied",
    )


def ensure_assessment_write_access(
    section_id: int,
    current_user: dict,
    student_service: StudentService,
    instructor_service: InstructorService,
    section_service: CourseSectionService,
    enrollment_service: EnrollmentService,
    course_service: CourseService,
    department_service: DepartmentService,
):
    roles = current_user.get("roles", [])

    if not any(
        role in roles
        for role in ("admin", "department_manager", "instructor")
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify assessments",
        )

    ensure_section_access(
        section_id=section_id,
        current_user=current_user,
        student_service=student_service,
        instructor_service=instructor_service,
        section_service=section_service,
        enrollment_service=enrollment_service,
        course_service=course_service,
        department_service=department_service,
    )


@router.get("/")
def get_assessments(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    assessment_service: AssessmentService = Depends(get_assessment_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    roles = current_user.get("roles", [])

    if "admin" in roles:
        return assessment_service.get_all_assessments(
            limit=limit,
            offset=offset,
        )

    if "department_manager" in roles:
        try:
            department = department_service.get_department_by_manager_user_id(
                current_user["id"]
            )
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Department access not available",
            )

        return assessment_service.get_department_assessments(
            department_id=department["id"],
            limit=limit,
            offset=offset,
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Access denied",
    )


@router.get("/section/{section_id}")
def get_section_assessments(
    section_id: int,
    current_user: dict = Depends(get_current_user),
    assessment_service: AssessmentService = Depends(get_assessment_service),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    ensure_section_access(
        section_id=section_id,
        current_user=current_user,
        student_service=student_service,
        instructor_service=instructor_service,
        section_service=section_service,
        enrollment_service=enrollment_service,
        course_service=course_service,
        department_service=department_service,
    )

    return assessment_service.get_section_assessments(section_id)


@router.get("/{assessment_id}")
def get_assessment(
    assessment_id: int,
    current_user: dict = Depends(get_current_user),
    assessment_service: AssessmentService = Depends(get_assessment_service),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        assessment = assessment_service.get_assessment_by_id(assessment_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found",
        )

    ensure_section_access(
        section_id=assessment["section_id"],
        current_user=current_user,
        student_service=student_service,
        instructor_service=instructor_service,
        section_service=section_service,
        enrollment_service=enrollment_service,
        course_service=course_service,
        department_service=department_service,
    )

    return assessment


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_assessment(
    payload: AssessmentCreate,
    current_user: dict = Depends(get_current_user),
    assessment_service: AssessmentService = Depends(get_assessment_service),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    ensure_assessment_write_access(
        section_id=payload.section_id,
        current_user=current_user,
        student_service=student_service,
        instructor_service=instructor_service,
        section_service=section_service,
        enrollment_service=enrollment_service,
        course_service=course_service,
        department_service=department_service,
    )

    try:
        return assessment_service.create_assessment(
            data=payload.model_dump(),
            actor_user_id=current_user["id"],
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.patch("/{assessment_id}")
def update_assessment(
    assessment_id: int,
    payload: AssessmentUpdate,
    current_user: dict = Depends(get_current_user),
    assessment_service: AssessmentService = Depends(get_assessment_service),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        assessment = assessment_service.get_assessment_by_id(assessment_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found",
        )

    ensure_assessment_write_access(
        section_id=assessment["section_id"],
        current_user=current_user,
        student_service=student_service,
        instructor_service=instructor_service,
        section_service=section_service,
        enrollment_service=enrollment_service,
        course_service=course_service,
        department_service=department_service,
    )

    data = payload.model_dump(exclude_unset=True)

    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update",
        )

    try:
        return assessment_service.update_assessment(
            assessment_id=assessment_id,
            data=data,
            actor_user_id=current_user["id"],
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.delete("/{assessment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_assessment(
    assessment_id: int,
    current_user: dict = Depends(get_current_user),
    assessment_service: AssessmentService = Depends(get_assessment_service),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        assessment = assessment_service.get_assessment_by_id(assessment_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment not found",
        )

    ensure_assessment_write_access(
        section_id=assessment["section_id"],
        current_user=current_user,
        student_service=student_service,
        instructor_service=instructor_service,
        section_service=section_service,
        enrollment_service=enrollment_service,
        course_service=course_service,
        department_service=department_service,
    )

    try:
        assessment_service.delete_assessment(
            assessment_id=assessment_id,
            actor_user_id=current_user["id"],
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

