
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import (
    get_accessible_enrollment,
    get_course_service,
    get_course_section_service,
    get_current_user,
    get_department_service,
    get_enrollment_service,
    get_grade_service,
    get_instructor_service,
    get_student_service,
)
from app.schemas.grade import GradeCreate, GradeUpdate
from app.services.course import CourseService
from app.services.grade import GradeService
from app.services.student import StudentService
from app.services.instructor import InstructorService
from app.services.course_section import CourseSectionService
from app.services.enrollment import EnrollmentService
from app.services.department import DepartmentService


router = APIRouter(
    prefix="/grades",
    tags=["Grades"],
)


def ensure_grade_write_access(
    section_id: int,
    current_user: dict,
    instructor_service: InstructorService,
    section_service: CourseSectionService,
    course_service: CourseService,
    department_service: DepartmentService,
):
    roles = set(current_user.get("roles", []))

    try:
        section = section_service.get_section_by_id(section_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course section not found",
        )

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
                detail="You can only manage grades in your department",
            )

        return

    if "instructor" in roles:
        try:
            instructor = instructor_service.get_instructor_by_user_id(
                current_user["id"]
            )

            if instructor is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Instructor profile not found",
                )

            section_service.ensure_section_belongs_to_instructor(
                section_id=section_id,
                instructor_id=instructor["id"],
            )

        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Instructor or course section not found",
            )
        except PermissionError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only manage grades for your own sections",
            )

        return

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to manage grades",
    )


@router.get("/")
def get_student_grades(
    student_id: int,
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    grade_service: GradeService = Depends(get_grade_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return grade_service.get_student_grades(
            student_id=student_id,
            limit=limit,
            offset=offset,
        )

    if "department_manager" in roles:
        try:
            department = department_service.get_department_by_manager_user_id(
                current_user["id"]
            )
            student = student_service.get_student_by_id(student_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student or department not found",
            )

        if student["department_id"] != department["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access students in your department",
            )

        return grade_service.get_student_grades_by_department(
            student_id=student_id,
            department_id=department["id"],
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
                detail="You can only access your own grades",
            )

        return grade_service.get_student_grades(
            student_id=student_id,
            limit=limit,
            offset=offset,
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access these grades",
    )


@router.get("/section/{section_id}")
def get_section_grades(
    section_id: int,
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(
        get_course_section_service
    ),
    grade_service: GradeService = Depends(get_grade_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return grade_service.get_section_grades(
            section_id=section_id,
            limit=limit,
            offset=offset,
        )

    if "department_manager" in roles:
        try:
            department = department_service.get_department_by_manager_user_id(
                current_user["id"]
            )
            section = section_service.get_section_by_id(section_id)
            course = course_service.get_course_by_id(section["course_id"])
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course section or course not found",
            )

        if course["department_id"] != department["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access sections in your department",
            )

        return grade_service.get_section_grades(
            section_id=section_id,
            limit=limit,
            offset=offset,
        )

    if "instructor" in roles:
        try:
            instructor = instructor_service.get_instructor_by_user_id(
                current_user["id"]
            )

            if instructor is None:
                raise ValueError("Instructor profile not found")

            section_service.ensure_section_belongs_to_instructor(
                section_id=section_id,
                instructor_id=instructor["id"],
            )
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course section not found",
            )
        except PermissionError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access grades for your own sections",
            )

        return grade_service.get_section_grades(
            section_id=section_id,
            limit=limit,
            offset=offset,
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access section grades",
    )


@router.get("/enrollment/{enrollment_id}")
def get_enrollment_grades(
    enrollment: dict = Depends(get_accessible_enrollment),
    grade_service: GradeService = Depends(get_grade_service),
):
    return grade_service.get_enrollment_grades(enrollment["id"])


@router.get("/{grade_id}")
def get_grade(
    grade_id: int,
    current_user: dict = Depends(get_current_user),
    grade_service: GradeService = Depends(get_grade_service),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(
        get_course_section_service
    ),
    enrollment_service: EnrollmentService = Depends(
        get_enrollment_service
    ),
    department_service: DepartmentService = Depends(get_department_service),
    course_service: CourseService = Depends(get_course_service),
):
    try:
        grade = grade_service.get_grade_by_id(grade_id)
        enrollment = enrollment_service.get_enrollment_by_id(
            grade["enrollment_id"]
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grade or enrollment not found",
        )

    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return grade

    if "department_manager" in roles:
        try:
            department = department_service.get_department_by_manager_user_id(
                current_user["id"]
            )
            student = student_service.get_student_by_id(
                enrollment["student_id"]
            )
            section = section_service.get_section_by_id(
                enrollment["section_id"]
            )
            course = course_service.get_course_by_id(section["course_id"])
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Related record not found",
            )

        if (
            student["department_id"] == department["id"]
            and course["department_id"] == department["id"]
        ):
            return grade

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access grades in your department",
        )

    if "student" in roles:
        try:
            student = student_service.get_student_by_user_id(
                current_user["id"]
            )
            if enrollment["student_id"] == student["id"]:
                return grade
        except ValueError:
            pass

    if "instructor" in roles:
        try:
            instructor = instructor_service.get_instructor_by_user_id(
                current_user["id"]
            )
            section = section_service.get_section_by_id(
                enrollment["section_id"]
            )

            if (
                instructor is not None
                and section["instructor_id"] == instructor["id"]
            ):
                return grade
        except ValueError:
            pass

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access this grade",
    )


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_grade(
    payload: GradeCreate,
    current_user: dict = Depends(get_current_user),
    grade_service: GradeService = Depends(get_grade_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(
        get_course_section_service
    ),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    ensure_grade_write_access(
        section_id=payload.section_id,
        current_user=current_user,
        instructor_service=instructor_service,
        section_service=section_service,
        course_service=course_service,
        department_service=department_service,
    )

    try:
        return grade_service.create_grade(
            enrollment_id=payload.enrollment_id,
            assessment_id=payload.assessment_id,
            section_id=payload.section_id,
            score=payload.score,
            feedback=payload.feedback,
            actor_user_id=current_user["id"],
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.patch("/{grade_id}")
def update_grade(
    grade_id: int,
    payload: GradeUpdate,
    current_user: dict = Depends(get_current_user),
    grade_service: GradeService = Depends(get_grade_service),
    enrollment_service: EnrollmentService = Depends(
        get_enrollment_service
    ),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(
        get_course_section_service
    ),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        grade = grade_service.get_grade_by_id(grade_id)
        enrollment = enrollment_service.get_enrollment_by_id(
            grade["enrollment_id"]
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grade or enrollment not found",
        )

    ensure_grade_write_access(
        section_id=enrollment["section_id"],
        current_user=current_user,
        instructor_service=instructor_service,
        section_service=section_service,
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
        return grade_service.update_grade(
            grade_id=grade_id,
            data=data,
            actor_user_id=current_user["id"],
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
