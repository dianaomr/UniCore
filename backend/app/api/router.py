from fastapi import APIRouter

from app.api.health import router as health_router
from app.api.routers.auth import router as auth_router
from app.api.routers.courses import router as courses_router
from app.api.routers.course_sections import router as course_sections_router
from app.api.routers.students import router as students_router
from app.api.routers.enrollments import router as enrollments_router
from app.api.routers.enrollment_requests import (
    router as enrollment_requests_router,
)
from app.api.routers.assessments import router as assessments_router
from app.api.routers.grades import router as grades_router
from app.api.routers.attendance import router as attendance_router
from app.api.routers.audit_logs import router as audit_logs_router
from app.api.routers.users import router as users_router
from app.api.routers.dashboard import router as dashboard_router
from app.api.routers.instructors import router as instructors_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(courses_router)
api_router.include_router(course_sections_router)
api_router.include_router(students_router)
api_router.include_router(enrollments_router)
api_router.include_router(enrollment_requests_router)
api_router.include_router(assessments_router)
api_router.include_router(grades_router)
api_router.include_router(attendance_router)
api_router.include_router(audit_logs_router)
api_router.include_router(users_router)
api_router.include_router(dashboard_router)
api_router.include_router(instructors_router)