
from typing import Any

from app.repositories.student import StudentRepository


class StudentService:

    def __init__(self, repository: StudentRepository):
        self.repository = repository

    def get_student_by_id(
        self,
        student_id: int,
    ) -> dict[str, Any]:
        if student_id < 1:
            raise ValueError("Invalid student ID")

        student = self.repository.get_by_id(student_id)

        if student is None:
            raise ValueError("Student not found")

        return student

    def get_student_by_number(
        self,
        student_number: str,
    ) -> dict[str, Any]:
        student_number = student_number.strip()

        if not student_number:
            raise ValueError("Student number is required")

        student = self.repository.get_by_student_number(
            student_number
        )

        if student is None:
            raise ValueError("Student not found")

        return student

    def get_all_students(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        self._validate_pagination(limit, offset)

        return self.repository.get_all(
            limit=limit,
            offset=offset,
        )

    def get_students_by_department(
        self,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if department_id < 1:
            raise ValueError("Invalid department ID")

        self._validate_pagination(limit, offset)

        return self.repository.get_all_by_department(
            department_id=department_id,
            limit=limit,
            offset=offset,
        )

    def _validate_pagination(
        self,
        limit: int,
        offset: int,
    ) -> None:
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        if offset < 0:
            raise ValueError("Offset cannot be negative")

    def ensure_student_is_active(
        self,
        student_id: int,
    ) -> dict[str, Any]:
        student = self.get_student_by_id(student_id)

        if student["status"] != "active":
            raise ValueError("Student is not active")

        return student

    def get_student_by_user_id(
        self,
        user_id: int,
    ) -> dict[str, Any]:
        if user_id < 1:
            raise ValueError("Invalid user ID")

        student = self.repository.get_by_user_id(user_id)

        if student is None:
            raise ValueError("Student profile not found")

        return student