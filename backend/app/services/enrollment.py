
from typing import Any

from app.repositories.enrollment import EnrollmentRepository


class EnrollmentService:

    def __init__(self, repository: EnrollmentRepository):
        self.repository = repository

    def get_enrollment_by_id(
        self,
        enrollment_id: int,
    ) -> dict[str, Any]:
        if enrollment_id < 1:
            raise ValueError("Invalid enrollment ID")

        enrollment = self.repository.get_by_id(enrollment_id)

        if enrollment is None:
            raise ValueError("Enrollment not found")

        return enrollment

    def get_student_enrollments(
        self,
        student_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if student_id < 1:
            raise ValueError("Invalid student ID")

        self._validate_pagination(limit, offset)

        return self.repository.get_by_student(
            student_id=student_id,
            limit=limit,
            offset=offset,
        )

    def get_section_enrollments(
        self,
        section_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if section_id < 1:
            raise ValueError("Invalid section ID")

        self._validate_pagination(limit, offset)

        return self.repository.get_by_section(
            section_id=section_id,
            limit=limit,
            offset=offset,
        )

    def get_student_section_enrollment(
        self,
        student_id: int,
        section_id: int,
    ) -> dict[str, Any] | None:
        if student_id < 1 or section_id < 1:
            raise ValueError("Invalid student or section ID")

        return self.repository.get_by_student_and_section(
            student_id=student_id,
            section_id=section_id,
        )

    @staticmethod
    def _validate_pagination(
        limit: int,
        offset: int,
    ) -> None:
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        if offset < 0:
            raise ValueError("Offset cannot be negative")
