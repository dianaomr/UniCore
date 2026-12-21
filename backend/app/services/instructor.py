from typing import Any

from app.repositories.instructor import InstructorRepository


class InstructorService:

    def __init__(self, repository: InstructorRepository):
        self.repository = repository

    def get_instructor_by_user_id(self, user_id: int) -> dict[str, Any]:
        instructor = self.repository.get_by_user_id(user_id)

        if instructor is None:
            raise ValueError("Instructor profile not found")

        return instructor

    def get_all_instructors(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        self._validate_pagination(limit, offset)
        return self.repository.get_all(limit=limit, offset=offset)

    def get_instructors_by_department(
        self,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if department_id <= 0:
            raise ValueError("Invalid department ID")

        self._validate_pagination(limit, offset)

        return self.repository.get_all_by_department(
            department_id=department_id,
            limit=limit,
            offset=offset,
        )

    @staticmethod
    def _validate_pagination(limit: int, offset: int) -> None:
        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100")

        if offset < 0:
            raise ValueError("Offset cannot be negative")