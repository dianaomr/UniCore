
from typing import Any

from app.repositories.instructor import InstructorRepository


class InstructorService:

    def __init__(self, repository: InstructorRepository):
        self.repository = repository

    def get_instructor_by_user_id(
        self,
        user_id: int,
    ) -> dict[str, Any]:
        instructor = self.repository.get_by_user_id(user_id)

        if instructor is None:
            raise ValueError("Instructor profile not found")

        return instructor
