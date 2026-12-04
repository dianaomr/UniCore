
from typing import Any

from app.repositories.base import BaseRepository


class CourseRepository(BaseRepository):

    def get_by_id(self, course_id: int) -> dict[str, Any] | None:
        query = """
            SELECT
                c.id,
                c.department_id,
                c.course_code,
                c.title_fa,
                c.title_en,
                c.credits,
                c.pass_mark,
                c.description_fa,
                c.description_en,
                c.is_active,
                d.name_fa AS department_name
            FROM courses AS c
            JOIN departments AS d ON d.id = c.department_id
            WHERE c.id = ?
        """
        return self.fetch_one(query, (course_id,))

    def get_by_course_code(
        self,
        course_code: str,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                c.id,
                c.department_id,
                c.course_code,
                c.title_fa,
                c.title_en,
                c.credits,
                c.pass_mark,
                c.description_fa,
                c.description_en,
                c.is_active,
                d.name_fa AS department_name
            FROM courses AS c
            JOIN departments AS d ON d.id = c.department_id
            WHERE c.course_code = ?
        """
        return self.fetch_one(query, (course_code,))

    def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                c.id,
                c.department_id,
                c.course_code,
                c.title_fa,
                c.title_en,
                c.credits,
                c.pass_mark,
                c.is_active,
                d.name_fa AS department_name
            FROM courses AS c
            JOIN departments AS d ON d.id = c.department_id
            ORDER BY c.course_code
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (limit, offset))

    def get_by_department(
        self,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                id,
                department_id,
                course_code,
                title_fa,
                title_en,
                credits,
                pass_mark,
                is_active
            FROM courses
            WHERE department_id = ?
            ORDER BY course_code
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (department_id, limit, offset))
