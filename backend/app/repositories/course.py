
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
            WHERE c.department_id = ?
            ORDER BY c.course_code
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (department_id, limit, offset),
        )

    def get_prerequisites(self, course_id: int) -> list[dict[str, Any]]:
        query = """
            SELECT
                c.id,
                c.course_code,
                c.title_fa,
                c.title_en,
                c.pass_mark
            FROM course_prerequisites cp
            JOIN courses c ON c.id = cp.prerequisite_course_id
            WHERE cp.course_id = ?
            ORDER BY c.course_code
        """
        return self.fetch_all(query, (course_id,))

    def add_prerequisite(
        self,
        course_id: int,
        prerequisite_course_id: int,
    ) -> None:
        query = """
            INSERT INTO course_prerequisites (
                course_id,
                prerequisite_course_id
            )
            VALUES (?, ?)
        """
        self.execute(query, (course_id, prerequisite_course_id))

    def remove_prerequisite(
        self,
        course_id: int,
        prerequisite_course_id: int,
    ) -> bool:
        cursor = self.execute(
            """
            DELETE FROM course_prerequisites
            WHERE course_id = ?
              AND prerequisite_course_id = ?
            """,
            (course_id, prerequisite_course_id),
        )
        return cursor.rowcount > 0

    def get_prerequisite_eligibility(
        self,
        course_id: int,
        student_id: int,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                c.id,
                c.course_code,
                c.title_fa,
                c.title_en,
                c.pass_mark,
                EXISTS (
                    SELECT 1
                    FROM enrollments e
                    JOIN course_sections cs ON cs.id = e.section_id
                    WHERE e.student_id = ?
                      AND cs.course_id = c.id
                      AND e.status = 'completed'
                      AND e.final_score IS NOT NULL
                      AND e.final_score >= c.pass_mark
                ) AS is_passed
            FROM course_prerequisites cp
            JOIN courses c ON c.id = cp.prerequisite_course_id
            WHERE cp.course_id = ?
            ORDER BY c.course_code
        """
        return self.fetch_all(query, (student_id, course_id))
