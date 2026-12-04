
from typing import Any

from app.repositories.base import BaseRepository


class GradeRepository(BaseRepository):

    def get_by_id(
        self,
        grade_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                g.id,
                g.enrollment_id,
                g.assessment_id,
                g.section_id,
                g.score,
                g.feedback,
                g.graded_at,
                s.student_number,
                u.full_name AS student_name,
                a.title AS assessment_title,
                a.max_score,
                c.course_code,
                c.title_fa AS course_title
            FROM grades AS g
            JOIN enrollments AS e ON e.id = g.enrollment_id
            JOIN students AS s ON s.id = e.student_id
            JOIN users AS u ON u.id = s.user_id
            JOIN assessments AS a ON a.id = g.assessment_id
            JOIN course_sections AS cs ON cs.id = g.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE g.id = ?
        """
        return self.fetch_one(query, (grade_id,))

    def get_by_enrollment(
        self,
        enrollment_id: int,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                g.id,
                g.enrollment_id,
                g.assessment_id,
                g.section_id,
                g.score,
                g.feedback,
                g.graded_at,
                a.title AS assessment_title,
                a.assessment_type,
                a.weight_percent,
                a.max_score
            FROM grades AS g
            JOIN assessments AS a ON a.id = g.assessment_id
            WHERE g.enrollment_id = ?
            ORDER BY g.graded_at, g.id
        """
        return self.fetch_all(query, (enrollment_id,))

    def get_by_student(
        self,
        student_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                g.id,
                g.enrollment_id,
                g.assessment_id,
                g.score,
                g.feedback,
                g.graded_at,
                a.title AS assessment_title,
                a.max_score,
                c.course_code,
                c.title_fa AS course_title
            FROM grades AS g
            JOIN enrollments AS e ON e.id = g.enrollment_id
            JOIN assessments AS a ON a.id = g.assessment_id
            JOIN course_sections AS cs ON cs.id = g.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE e.student_id = ?
            ORDER BY g.graded_at DESC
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
                g.id,
                g.enrollment_id,
                g.assessment_id,
                g.score,
                g.feedback,
                g.graded_at,
                s.student_number,
                u.full_name AS student_name,
                a.title AS assessment_title,
                a.max_score
            FROM grades AS g
            JOIN enrollments AS e ON e.id = g.enrollment_id
            JOIN students AS s ON s.id = e.student_id
            JOIN users AS u ON u.id = s.user_id
            JOIN assessments AS a ON a.id = g.assessment_id
            WHERE g.section_id = ?
            ORDER BY s.student_number, a.id
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (section_id, limit, offset))
