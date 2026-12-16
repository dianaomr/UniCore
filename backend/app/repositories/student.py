
from typing import Any

from app.repositories.base import BaseRepository


class StudentRepository(BaseRepository):

    def get_by_id(self, student_id: int) -> dict[str, Any] | None:
        query = """
            SELECT
                s.id,
                s.user_id,
                s.program_id,
                p.department_id,
                s.student_number,
                s.entry_year,
                s.status,
                u.full_name,
                u.email
            FROM students AS s
            JOIN users AS u ON u.id = s.user_id
            JOIN programs AS p ON p.id = s.program_id
            WHERE s.id = ?
        """
        return self.fetch_one(query, (student_id,))

    def get_by_student_number(
        self,
        student_number: str,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                s.id,
                s.user_id,
                s.program_id,
                p.department_id,
                s.student_number,
                s.entry_year,
                s.status,
                u.full_name,
                u.email
            FROM students AS s
            JOIN users AS u ON u.id = s.user_id
            JOIN programs AS p ON p.id = s.program_id
            WHERE s.student_number = ?
        """
        return self.fetch_one(query, (student_number,))

    def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                s.id,
                s.user_id,
                s.program_id,
                p.department_id,
                s.student_number,
                s.entry_year,
                s.status,
                u.full_name,
                u.email
            FROM students AS s
            JOIN users AS u ON u.id = s.user_id
            JOIN programs AS p ON p.id = s.program_id
            ORDER BY s.id
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (limit, offset))

    def get_by_user_id(
        self,
        user_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                s.id,
                s.user_id,
                s.program_id,
                p.department_id,
                s.student_number,
                s.entry_year,
                s.status,
                u.full_name,
                u.email
            FROM students AS s
            JOIN users AS u ON u.id = s.user_id
            JOIN programs AS p ON p.id = s.program_id
            WHERE s.user_id = ?
        """
        return self.fetch_one(query, (user_id,))

    def get_all_by_department(
        self,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                s.id,
                s.user_id,
                s.program_id,
                p.department_id,
                s.student_number,
                s.entry_year,
                s.status,
                u.full_name,
                u.email
            FROM students AS s
            JOIN users AS u ON u.id = s.user_id
            JOIN programs AS p ON p.id = s.program_id
            WHERE p.department_id = ?
            ORDER BY s.id
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (department_id, limit, offset),
        )
