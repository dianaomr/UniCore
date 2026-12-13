
import sqlite3

from fastapi import Depends

from app.database.connection import get_db

from app.repositories.assessment import AssessmentRepository
from app.repositories.attendance import AttendanceRepository
from app.repositories.audit_log import AuditLogRepository
from app.repositories.course import CourseRepository
from app.repositories.course_section import CourseSectionRepository
from app.repositories.enrollment import EnrollmentRepository
from app.repositories.enrollment_request import EnrollmentRequestRepository
from app.repositories.grade import GradeRepository
from app.repositories.student import StudentRepository
from app.repositories.user import UserRepository

from app.services.assessment import AssessmentService
from app.services.attendance import AttendanceService
from app.services.audit_log import AuditLogService
from app.services.course import CourseService
from app.services.course_section import CourseSectionService
from app.services.enrollment import EnrollmentService
from app.services.enrollment_request import EnrollmentRequestService
from app.services.grade import GradeService
from app.services.student import StudentService
from app.services.user import UserService


# ==========================================
# Repository Dependencies
# ==========================================

def get_user_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> UserRepository:
    return UserRepository(db)


def get_student_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> StudentRepository:
    return StudentRepository(db)


def get_course_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> CourseRepository:
    return CourseRepository(db)


def get_course_section_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> CourseSectionRepository:
    return CourseSectionRepository(db)


def get_enrollment_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> EnrollmentRepository:
    return EnrollmentRepository(db)


def get_enrollment_request_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> EnrollmentRequestRepository:
    return EnrollmentRequestRepository(db)


def get_assessment_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> AssessmentRepository:
    return AssessmentRepository(db)


def get_grade_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> GradeRepository:
    return GradeRepository(db)


def get_attendance_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> AttendanceRepository:
    return AttendanceRepository(db)


def get_audit_log_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> AuditLogRepository:
    return AuditLogRepository(db)


# ==========================================
# Service Dependencies
# ==========================================

def get_user_service(
    repository: UserRepository = Depends(get_user_repository),
) -> UserService:
    return UserService(repository)


def get_student_service(
    repository: StudentRepository = Depends(get_student_repository),
) -> StudentService:
    return StudentService(repository)


def get_course_service(
    repository: CourseRepository = Depends(get_course_repository),
) -> CourseService:
    return CourseService(repository)


def get_course_section_service(
    repository: CourseSectionRepository = Depends(
        get_course_section_repository
    ),
    enrollment_repository: EnrollmentRepository = Depends(
        get_enrollment_repository
    ),
) -> CourseSectionService:
    return CourseSectionService(
        repository=repository,
        enrollment_repository=enrollment_repository,
    )


def get_enrollment_service(
    repository: EnrollmentRepository = Depends(
        get_enrollment_repository
    ),
) -> EnrollmentService:
    return EnrollmentService(repository)


def get_enrollment_request_service(
    repository: EnrollmentRequestRepository = Depends(
        get_enrollment_request_repository
    ),
) -> EnrollmentRequestService:
    return EnrollmentRequestService(repository)


def get_assessment_service(
    repository: AssessmentRepository = Depends(
        get_assessment_repository
    ),
) -> AssessmentService:
    return AssessmentService(repository)


def get_grade_service(
    repository: GradeRepository = Depends(get_grade_repository),
) -> GradeService:
    return GradeService(repository)


def get_attendance_service(
    repository: AttendanceRepository = Depends(
        get_attendance_repository
    ),
) -> AttendanceService:
    return AttendanceService(repository)


def get_audit_log_service(
    repository: AuditLogRepository = Depends(
        get_audit_log_repository
    ),
) -> AuditLogService:
    return AuditLogService(repository)
