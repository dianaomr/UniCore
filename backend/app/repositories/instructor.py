
from typing import Any

from app.repositories.base import BaseRepository


class InstructorRepository(BaseRepository):

    def get_by_user_id(
        self,
        user_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                i.id,
                i.user_id,
                i.department_id,
                i.employee_number,
                i.academic_rank,
                i.hired_at,
                u.full_name,
                u.email
            FROM instructors AS i
            JOIN users AS u ON u.id = i.user_id
            WHERE i.user_id = ?
        """
        return self.fetch_one(query, (user_id,))
