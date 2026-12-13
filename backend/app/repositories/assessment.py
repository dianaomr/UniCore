
from typing import Any

from app.repositories.base import BaseRepository


class AssessmentRepository(BaseRepository):

    def get_by_id(
        self,
        assessment_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                a.id,
                a.section_id,
                a.title,
                a.assessment_type,
                a.weight_percent,
                a.max_score,
                a.due_at,
                cs.section_code,
                c.course_code,
                c.title_fa AS course_title
            FROM assessments AS a
            JOIN course_sections AS cs ON cs.id = a.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE a.id = ?
        """
        return self.fetch_one(query, (assessment_id,))

    def get_by_section(
        self,
        section_id: int,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                id,
                section_id,
                title,
                assessment_type,
                weight_percent,
                max_score,
                due_at
            FROM assessments
            WHERE section_id = ?
            ORDER BY due_at, id
        """
        return self.fetch_all(query, (section_id,))

    def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                a.id,
                a.section_id,
                a.title,
                a.assessment_type,
                a.weight_percent,
                a.max_score,
                a.due_at,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code
            FROM assessments AS a
            JOIN course_sections AS cs ON cs.id = a.section_id
            JOIN courses AS c ON c.id = cs.course_id
            ORDER BY a.id
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (limit, offset))
