
from typing import Any

from app.repositories.base import BaseRepository


class CourseSectionRepository(BaseRepository):

    def get_by_id(
        self,
        section_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                cs.id,
                cs.course_id,
                cs.term_id,
                cs.instructor_id,
                cs.section_code,
                cs.capacity,
                cs.delivery_mode,
                cs.location,
                cs.status,
                c.course_code,
                c.title_fa AS course_title,
                c.is_active AS course_is_active,
                t.status AS term_status,
                t.code AS term_code,
                i.employee_number
            FROM course_sections AS cs
            JOIN courses AS c ON c.id = cs.course_id
            JOIN academic_terms AS t ON t.id = cs.term_id
            LEFT JOIN instructors AS i ON i.id = cs.instructor_id
            WHERE cs.id = ?
        """
        return self.fetch_one(query, (section_id,))

    def get_by_course_and_term(
        self,
        course_id: int,
        term_id: int,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                cs.id,
                cs.course_id,
                cs.term_id,
                cs.instructor_id,
                cs.section_code,
                cs.capacity,
                cs.delivery_mode,
                cs.location,
                cs.status,
                c.course_code,
                c.title_fa AS course_title,
                t.code AS term_code,
                i.employee_number
            FROM course_sections AS cs
            JOIN courses AS c ON c.id = cs.course_id
            JOIN academic_terms AS t ON t.id = cs.term_id
            LEFT JOIN instructors AS i ON i.id = cs.instructor_id
            WHERE cs.course_id = ?
              AND cs.term_id = ?
            ORDER BY cs.section_code
        """
        return self.fetch_all(query, (course_id, term_id))

    def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                cs.id,
                cs.course_id,
                cs.term_id,
                cs.instructor_id,
                cs.section_code,
                cs.capacity,
                cs.delivery_mode,
                cs.location,
                cs.status,
                c.course_code,
                c.title_fa AS course_title,
                t.code AS term_code,
                i.employee_number
            FROM course_sections AS cs
            JOIN courses AS c ON c.id = cs.course_id
            JOIN academic_terms AS t ON t.id = cs.term_id
            LEFT JOIN instructors AS i ON i.id = cs.instructor_id
            ORDER BY t.starts_on DESC, c.course_code, cs.section_code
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
                cs.id,
                cs.course_id,
                cs.term_id,
                cs.instructor_id,
                cs.section_code,
                cs.capacity,
                cs.delivery_mode,
                cs.location,
                cs.status,
                c.course_code,
                c.title_fa AS course_title,
                t.code AS term_code,
                i.employee_number
            FROM course_sections AS cs
            JOIN courses AS c ON c.id = cs.course_id
            JOIN academic_terms AS t ON t.id = cs.term_id
            LEFT JOIN instructors AS i ON i.id = cs.instructor_id
            WHERE c.department_id = ?
            ORDER BY t.starts_on DESC, c.course_code, cs.section_code
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (department_id, limit, offset),
        )

    def get_by_instructor(
        self,
        instructor_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                cs.id,
                cs.course_id,
                cs.term_id,
                cs.instructor_id,
                cs.section_code,
                cs.capacity,
                cs.delivery_mode,
                cs.location,
                cs.status,
                c.course_code,
                c.title_fa AS course_title,
                t.code AS term_code,
                i.employee_number
            FROM course_sections AS cs
            JOIN courses AS c ON c.id = cs.course_id
            JOIN academic_terms AS t ON t.id = cs.term_id
            LEFT JOIN instructors AS i ON i.id = cs.instructor_id
            WHERE cs.instructor_id = ?
            ORDER BY t.starts_on DESC, c.course_code, cs.section_code
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (instructor_id, limit, offset),
        )