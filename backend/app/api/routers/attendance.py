from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import (
    get_attendance_service,
    get_course_section_service,
    get_course_service,
    get_current_user,
    get_department_service,
    get_enrollment_service,
    get_instructor_service,
    get_student_service,
)
from app.schemas.attendance import (
    AttendanceSessionCreate,
    AttendanceRecordCreate,
    AttendanceRecordUpdate,
)
from app.services.attendance import AttendanceService
from app.services.course import CourseService
from app.services.department import DepartmentService
from app.services.student import StudentService
from app.services.instructor import InstructorService
from app.services.course_section import CourseSectionService
from app.services.enrollment import EnrollmentService


router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"],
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
) -> dict:
    try:
        section = section_service.get_section_by_id(section_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course section not found",
        )

    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return section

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
                detail="You can only access attendance in your department",
            )

        return section

    if "instructor" in roles:
        try:
            instructor = instructor_service.get_instructor_by_user_id(
                current_user["id"]
            )
            if (
                instructor is not None
                and section["instructor_id"] == instructor["id"]
            ):
                return section
        except ValueError:
            pass

    if "student" in roles:
        try:
            student = student_service.get_student_by_user_id(
                current_user["id"]
            )
            enrollment = enrollment_service.get_student_section_enrollment(
                student_id=student["id"],
                section_id=section_id,
            )

            if enrollment is not None and enrollment["status"] in {
                "enrolled",
                "completed",
            }:
                return section
        except ValueError:
            pass

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access this attendance data",
    )


def ensure_section_write_access(
    section_id: int,
    current_user: dict,
    student_service: StudentService,
    instructor_service: InstructorService,
    section_service: CourseSectionService,
    enrollment_service: EnrollmentService,
    course_service: CourseService,
    department_service: DepartmentService,
) -> dict:
    roles = set(current_user.get("roles", []))

    if not roles.intersection(
        {"admin", "department_manager", "instructor"}
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify attendance",
        )

    return ensure_section_access(
        section_id=section_id,
        current_user=current_user,
        student_service=student_service,
        instructor_service=instructor_service,
        section_service=section_service,
        enrollment_service=enrollment_service,
        course_service=course_service,
        department_service=department_service,
    )


@router.get("/me")
def get_my_attendance(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    attendance_service: AttendanceService = Depends(get_attendance_service),
):
    if "student" not in current_user.get("roles", []):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can access their attendance records",
        )

    try:
        student = student_service.get_student_by_user_id(
            current_user["id"]
        )

        return attendance_service.get_student_attendance(
            student_id=student["id"],
            limit=limit,
            offset=offset,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get("/students/{student_id}")
def get_student_attendance(
    student_id: int,
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    attendance_service: AttendanceService = Depends(get_attendance_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return attendance_service.get_student_attendance(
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

        return attendance_service.get_student_attendance_by_department(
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
                detail="You can only access your own attendance records",
            )

        return attendance_service.get_student_attendance(
            student_id=student_id,
            limit=limit,
            offset=offset,
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access attendance records",
    )


@router.get("/sections/{section_id}/sessions")
def get_section_sessions(
    section_id: int,
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    attendance_service: AttendanceService = Depends(get_attendance_service),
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

    return attendance_service.get_section_sessions(section_id)


@router.post(
    "/sessions",
    status_code=status.HTTP_201_CREATED,
)
def create_attendance_session(
    payload: AttendanceSessionCreate,
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    attendance_service: AttendanceService = Depends(get_attendance_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    ensure_section_write_access(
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
        return attendance_service.create_session(
            section_id=payload.section_id,
            session_date=payload.session_date,
            topic=payload.topic,
            actor_user_id=current_user["id"],
        )
    except ValueError as exc:
        detail = str(exc)
        error_status = (
            status.HTTP_409_CONFLICT
            if "already exists" in detail
            else status.HTTP_400_BAD_REQUEST
        )
        raise HTTPException(
            status_code=error_status,
            detail=detail,
        )


@router.get("/sessions/{session_id}/records")
def get_session_records(
    session_id: int,
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    attendance_service: AttendanceService = Depends(get_attendance_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        session = attendance_service.get_session_by_id(session_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance session not found",
        )

    roles = set(current_user.get("roles", []))

    if not roles.intersection(
        {"admin", "instructor", "department_manager"}
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators, instructors, and department managers can access session records",
        )

    ensure_section_access(
        section_id=session["section_id"],
        current_user=current_user,
        student_service=student_service,
        instructor_service=instructor_service,
        section_service=section_service,
        enrollment_service=enrollment_service,
        course_service=course_service,
        department_service=department_service,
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

        return attendance_service.get_session_records_by_department(
            session_id=session_id,
            department_id=department["id"],
        )

    return attendance_service.get_session_records(session_id)


@router.post(
    "/records",
    status_code=status.HTTP_201_CREATED,
)
def create_attendance_record(
    payload: AttendanceRecordCreate,
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    attendance_service: AttendanceService = Depends(get_attendance_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        session = attendance_service.get_session_by_id(payload.session_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance session not found",
        )

    ensure_section_write_access(
        section_id=session["section_id"],
        current_user=current_user,
        student_service=student_service,
        instructor_service=instructor_service,
        section_service=section_service,
        enrollment_service=enrollment_service,
        course_service=course_service,
        department_service=department_service,
    )

    try:
        return attendance_service.create_attendance_record(
            session_id=payload.session_id,
            student_id=payload.student_id,
            status=payload.status,
            note=payload.note,
            actor_user_id=current_user["id"],
        )
    except ValueError as exc:
        detail = str(exc)
        if "not found" in detail:
            error_status = status.HTTP_404_NOT_FOUND
        elif "already exists" in detail:
            error_status = status.HTTP_409_CONFLICT
        else:
            error_status = status.HTTP_400_BAD_REQUEST

        raise HTTPException(
            status_code=error_status,
            detail=detail,
        )


@router.patch("/records/{record_id}")
def update_attendance_record(
    record_id: int,
    payload: AttendanceRecordUpdate,
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    attendance_service: AttendanceService = Depends(get_attendance_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        record = attendance_service.repository.get_record_by_id(record_id)
        if record is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Attendance record not found",
            )

        ensure_section_write_access(
            section_id=record["section_id"],
            current_user=current_user,
            student_service=student_service,
            instructor_service=instructor_service,
            section_service=section_service,
            enrollment_service=enrollment_service,
            course_service=course_service,
            department_service=department_service,
        )

        updates = payload.model_dump(exclude_unset=True)

        return attendance_service.update_attendance_record(
            record_id=record_id,
            data=updates,
            actor_user_id=current_user["id"],
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.get("/sessions/{session_id}")
def get_attendance_session(
    session_id: int,
    current_user: dict = Depends(get_current_user),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    section_service: CourseSectionService = Depends(get_course_section_service),
    enrollment_service: EnrollmentService = Depends(get_enrollment_service),
    attendance_service: AttendanceService = Depends(get_attendance_service),
    course_service: CourseService = Depends(get_course_service),
    department_service: DepartmentService = Depends(get_department_service),
):
    try:
        session = attendance_service.get_session_by_id(session_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance session not found",
        )

    ensure_section_access(
        section_id=session["section_id"],
        current_user=current_user,
        student_service=student_service,
        instructor_service=instructor_service,
        section_service=section_service,
        enrollment_service=enrollment_service,
        course_service=course_service,
        department_service=department_service,
    )

    return session