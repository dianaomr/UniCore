
from typing import Any

from app.repositories.base import BaseRepository


class EnrollmentRepository(BaseRepository):

    def get_by_id(
        self,
        enrollment_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                e.id,
                e.student_id,
                e.section_id,
                e.enrolled_at,
                e.status,
                e.final_score,
                e.letter_grade,
                s.student_number,
                u.full_name AS student_name,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code
            FROM enrollments AS e
            JOIN students AS s ON s.id = e.student_id
            JOIN users AS u ON u.id = s.user_id
            JOIN course_sections AS cs ON cs.id = e.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE e.id = ?
        """
        return self.fetch_one(query, (enrollment_id,))

    def get_by_student(
        self,
        student_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                e.id,
                e.student_id,
                e.section_id,
                e.enrolled_at,
                e.status,
                e.final_score,
                e.letter_grade,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code,
                t.code AS term_code
            FROM enrollments AS e
            JOIN course_sections AS cs ON cs.id = e.section_id
            JOIN courses AS c ON c.id = cs.course_id
            JOIN academic_terms AS t ON t.id = cs.term_id
            WHERE e.student_id = ?
            ORDER BY e.enrolled_at DESC
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (student_id, limit, offset))

    def get_by_section(
        self,
        section_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                e.id,
                e.student_id,
                e.section_id,
                e.enrolled_at,
                e.status,
                s.student_number,
                u.full_name AS student_name
            FROM enrollments AS e
            JOIN students AS s ON s.id = e.student_id
            JOIN users AS u ON u.id = s.user_id
            WHERE e.section_id = ?
            ORDER BY s.student_number
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (section_id, limit, offset))

    def get_by_student_and_section(
        self,
        student_id: int,
        section_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                id,
                student_id,
                section_id,
                enrolled_at,
                status,
                final_score,
                letter_grade
            FROM enrollments
            WHERE student_id = ?
              AND section_id = ?
            ORDER BY id DESC
            LIMIT 1
        """
        return self.fetch_one(query, (student_id, section_id))

    def count_enrolled_by_section(
        self,
        section_id: int,
    ) -> int:
        query = """
            SELECT COUNT(*) AS enrolled_count
            FROM enrollments
            WHERE section_id = ?
              AND status = 'enrolled'
        """
        result = self.fetch_one(query, (section_id,))
        return result["enrolled_count"]

