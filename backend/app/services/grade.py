
from typing import Any

from app.repositories.grade import GradeRepository


class GradeService:

    def __init__(self, repository: GradeRepository):
        self.repository = repository

    def get_grade_by_id(
        self,
        grade_id: int,
    ) -> dict[str, Any]:
        if grade_id < 1:
            raise ValueError("Invalid grade ID")

        grade = self.repository.get_by_id(grade_id)

        if grade is None:
            raise ValueError("Grade not found")

        return grade

    def get_enrollment_grades(
        self,
        enrollment_id: int,
    ) -> list[dict[str, Any]]:
        if enrollment_id < 1:
            raise ValueError("Invalid enrollment ID")

        return self.repository.get_by_enrollment(enrollment_id)

    def get_student_grades(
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

    def get_section_grades(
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

    @staticmethod
    def _validate_pagination(
        limit: int,
        offset: int,
    ) -> None:
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        if offset < 0:
            raise ValueError("Offset cannot be negative")
