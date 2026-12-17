
from typing import Any

from app.repositories.dashboard import DashboardRepository
from app.services.department import DepartmentService
from app.services.instructor import InstructorService
from app.services.student import StudentService


class DashboardService:

    def __init__(
        self,
        repository: DashboardRepository,
        department_service: DepartmentService,
        instructor_service: InstructorService,
        student_service: StudentService,
    ):
        self.repository = repository
        self.department_service = department_service
        self.instructor_service = instructor_service
        self.student_service = student_service

    def get_stats(self, current_user: dict[str, Any]) -> dict[str, Any]:
        roles = current_user.get("roles", [])
        user_id = current_user.get("id")

        if "admin" in roles:
            return {
                "role": "admin",
                "stats": self.repository.get_admin_stats(),
            }

        if "department_manager" in roles:
            department = (
                self.department_service.get_department_by_manager_user_id(
                    user_id
                )
            )
            return {
                "role": "department_manager",
                "stats": self.repository.get_department_stats(
                    department["id"]
                ),
            }

        if "instructor" in roles:
            instructor = self.instructor_service.get_instructor_by_user_id(
                user_id
            )
            return {
                "role": "instructor",
                "stats": self.repository.get_instructor_stats(
                    instructor["id"]
                ),
            }

        if "student" in roles:
            student = self.student_service.get_student_by_user_id(user_id)
            return {
                "role": "student",
                "stats": self.repository.get_student_stats(
                    student["id"]
                ),
            }

        raise ValueError("User does not have a supported dashboard role")
