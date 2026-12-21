from typing import Any

from app.repositories.base import BaseRepository


class InstructorRepository(BaseRepository):

    def get_by_user_id(self, user_id: int) -> dict[str, Any] | None:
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

    def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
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
            ORDER BY i.id
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (limit, offset))

    def get_all_by_department(
        self,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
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
            WHERE i.department_id = ?
            ORDER BY i.id
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (department_id, limit, offset),
        )