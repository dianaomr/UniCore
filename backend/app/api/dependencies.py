
import jwt

from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_access_token
from app.services.auth import AuthService

import sqlite3

from fastapi import Depends, HTTPException, status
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
from app.repositories.instructor import InstructorRepository
from app.repositories.department import DepartmentRepository
from app.repositories.dashboard import DashboardRepository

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
from app.services.instructor import InstructorService
from app.services.department import DepartmentService
from app.services.dashboard import DashboardService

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

def get_instructor_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> InstructorRepository:
    return InstructorRepository(db)

def get_department_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> DepartmentRepository:
    return DepartmentRepository(db)

def get_dashboard_repository(
    db: sqlite3.Connection = Depends(get_db),
) -> DashboardRepository:
    return DashboardRepository(db)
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
    audit_repository: AuditLogRepository = Depends(
        get_audit_log_repository
    ),
) -> CourseService:
    return CourseService(
        repository=repository,
        audit_repository=audit_repository,
    )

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
    section_repository: CourseSectionRepository = Depends(
        get_course_section_repository
    ),
    course_repository: CourseRepository = Depends(
        get_course_repository
    ),
    audit_repository: AuditLogRepository = Depends(
        get_audit_log_repository
    ),
) -> EnrollmentService:
    return EnrollmentService(
        repository=repository,
        section_repository=section_repository,
        course_repository=course_repository,
        audit_repository=audit_repository,
    )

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
    audit_repository: AuditLogRepository = Depends(
        get_audit_log_repository
    ),
) -> AssessmentService:
    return AssessmentService(
        repository,
        audit_repository,
    )


def get_grade_service(
    repository: GradeRepository = Depends(get_grade_repository),
    audit_repository: AuditLogRepository = Depends(
        get_audit_log_repository
    ),
) -> GradeService:
    return GradeService(
        repository,
        audit_repository,
    )



def get_attendance_service(
    repository: AttendanceRepository = Depends(
        get_attendance_repository
    ),
    audit_repository: AuditLogRepository = Depends(
        get_audit_log_repository
    ),
) -> AttendanceService:
    return AttendanceService(
        repository,
        audit_repository,
    )

def get_audit_log_service(
    repository: AuditLogRepository = Depends(
        get_audit_log_repository
    ),
) -> AuditLogService:
    return AuditLogService(repository)

def get_instructor_service(
    repository: InstructorRepository = Depends(
        get_instructor_repository
    ),
) -> InstructorService:
    return InstructorService(repository)

def get_department_service(
    repository: DepartmentRepository = Depends(get_department_repository),
) -> DepartmentService:
    return DepartmentService(repository)

def get_dashboard_service(
    repository: DashboardRepository = Depends(get_dashboard_repository),
    department_service: DepartmentService = Depends(get_department_service),
    instructor_service: InstructorService = Depends(get_instructor_service),
    student_service: StudentService = Depends(get_student_service),
) -> DashboardService:
    return DashboardService(
        repository=repository,
        department_service=department_service,
        instructor_service=instructor_service,
        student_service=student_service,
    )
# ==========================================
# Authentication Dependencies
# ==========================================

security_scheme = HTTPBearer(auto_error=False)


def get_auth_service(
    repository: UserRepository = Depends(get_user_repository),
) -> AuthService:
    return AuthService(repository)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        security_scheme
    ),
    user_service: UserService = Depends(get_user_service),
) -> dict:

    unauthorized_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized_exception

    try:
        payload = decode_access_token(credentials.credentials)
        subject = payload.get("sub")

        if not isinstance(subject, str):
            raise unauthorized_exception

        user_id = int(subject)

        if user_id <= 0:
            raise unauthorized_exception

        user = user_service.ensure_user_is_active(user_id)
        user["roles"] = user_service.get_user_roles(user_id)

        return user

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized_exception

def require_roles(*allowed_roles: str):
    def role_checker(
        current_user: dict = Depends(get_current_user),
    ) -> dict:

        user_roles = set(current_user.get("roles", []))

        if not user_roles.intersection(allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )

        return current_user

    return role_checker

def get_current_student(
    current_user: dict = Depends(
        require_roles("student")
    ),
    student_service: StudentService = Depends(
        get_student_service
    ),
) -> dict:

    try:
        return student_service.get_student_by_user_id(
            current_user["id"]
        )

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student profile not found",
        )
    

def get_current_instructor(
    current_user: dict = Depends(
        require_roles("instructor")
    ),
    instructor_service: InstructorService = Depends(
        get_instructor_service
    ),
) -> dict:

    try:
        return instructor_service.get_instructor_by_user_id(
            current_user["id"]
        )

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Instructor profile not found",
        )    
    
def get_current_department_manager(
    current_user: dict = Depends(require_roles("department_manager")),
    department_service: DepartmentService = Depends(get_department_service),
) -> dict:
    try:
        return department_service.get_department_by_manager_user_id(
            current_user["id"]
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Department manager profile not found",
        )
    
def get_instructor_course_section(
    section_id: int,
    current_instructor: dict = Depends(
        get_current_instructor
    ),
    section_service: CourseSectionService = Depends(
        get_course_section_service
    ),
) -> dict:

    try:
        return section_service.ensure_section_belongs_to_instructor(
            section_id=section_id,
            instructor_id=current_instructor["id"],
        )

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course section not found",
        )

    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this course section",
        )



def get_accessible_enrollment(
    enrollment_id: int,
    current_user: dict = Depends(get_current_user),
    enrollment_service: EnrollmentService = Depends(
        get_enrollment_service
    ),
    student_service: StudentService = Depends(
        get_student_service
    ),
    instructor_service: InstructorService = Depends(
        get_instructor_service
    ),
    section_service: CourseSectionService = Depends(
        get_course_section_service
    ),
    department_service: DepartmentService = Depends(
        get_department_service
    ),
) -> dict:

    try:
        enrollment = enrollment_service.get_enrollment_by_id(
            enrollment_id
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found",
        )

    roles = set(current_user.get("roles", []))

    # Administrators can access all enrollments.
    if "admin" in roles:
        return enrollment

    # Department managers can access enrollments
    # only when both student and course belong to their department.
    if "department_manager" in roles:
        try:
            department = department_service.get_department_by_manager_user_id(
                current_user["id"]
            )
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Department manager profile not found",
            )

        if (
            enrollment["student_department_id"] == department["id"]
            and enrollment["course_department_id"] == department["id"]
        ):
            return enrollment

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this enrollment",
        )

    # Students can access only their own enrollments.
    if "student" in roles:
        try:
            student = student_service.get_student_by_user_id(
                current_user["id"]
            )

            if enrollment["student_id"] == student["id"]:
                return enrollment

        except ValueError:
            pass

    # Instructors can access enrollments in their own sections.
    if "instructor" in roles:
        try:
            instructor = instructor_service.get_instructor_by_user_id(
                current_user["id"]
            )

            section = section_service.get_section_by_id(
                enrollment["section_id"]
            )

            if section["instructor_id"] == instructor["id"]:
                return enrollment

        except ValueError:
            pass

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access this enrollment",
    )



def get_accessible_enrollment_request(
    request_id: int,
    current_user: dict = Depends(get_current_user),
    request_service: EnrollmentRequestService = Depends(
        get_enrollment_request_service
    ),
    student_service: StudentService = Depends(get_student_service),
    instructor_service: InstructorService = Depends(
        get_instructor_service
    ),
    section_service: CourseSectionService = Depends(
        get_course_section_service
    ),
    department_service: DepartmentService = Depends(
        get_department_service
    ),
) -> dict:

    try:
        enrollment_request = request_service.get_request_by_id(
            request_id
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment request not found",
        )

    roles = set(current_user.get("roles", []))

    if "admin" in roles:
        return enrollment_request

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

        if (
            enrollment_request["student_department_id"]
            == department["id"]
            and enrollment_request["course_department_id"]
            == department["id"]
        ):
            return enrollment_request

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access requests within your department",
        )

    if "student" in roles:
        try:
            student = student_service.get_student_by_user_id(
                current_user["id"]
            )

            if enrollment_request["student_id"] == student["id"]:
                return enrollment_request

        except ValueError:
            pass

    if "instructor" in roles:
        try:
            instructor = instructor_service.get_instructor_by_user_id(
                current_user["id"]
            )

            section = section_service.get_section_by_id(
                enrollment_request["section_id"]
            )

            if section["instructor_id"] == instructor["id"]:
                return enrollment_request

        except ValueError:
            pass

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access this enrollment request",
    )
