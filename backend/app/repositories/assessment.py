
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
                c.title_fa AS course_title,
                c.department_id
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

    def get_by_department(
        self,
        department_id: int,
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
            WHERE c.department_id = ?
            ORDER BY a.id
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (department_id, limit, offset),
        )

    def get_section_weight_sum(
        self,
        section_id: int,
        exclude_assessment_id: int | None = None,
    ) -> float:
        query = """
            SELECT COALESCE(SUM(weight_percent), 0) AS total_weight
            FROM assessments
            WHERE section_id = ?
        """
        parameters: tuple = (section_id,)

        if exclude_assessment_id is not None:
            query += " AND id != ?"
            parameters += (exclude_assessment_id,)

        result = self.fetch_one(query, parameters)
        return float(result["total_weight"])

    def create(
        self,
        section_id: int,
        title: str,
        assessment_type: str,
        weight_percent: float,
        max_score: float,
        due_at: str | None = None,
    ) -> int:
        cursor = self.execute(
            """
            INSERT INTO assessments (
                section_id,
                title,
                assessment_type,
                weight_percent,
                max_score,
                due_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                section_id,
                title,
                assessment_type,
                weight_percent,
                max_score,
                due_at,
            ),
        )
        return cursor.lastrowid

    def update(
        self,
        assessment_id: int,
        data: dict[str, Any],
    ) -> bool:
        if not data:
            return False

        allowed_fields = {
            "title",
            "assessment_type",
            "weight_percent",
            "max_score",
            "due_at",
        }

        fields = {
            key: value
            for key, value in data.items()
            if key in allowed_fields
        }

        if not fields:
            return False

        assignments = ", ".join(
            f"{field} = ?" for field in fields
        )

        cursor = self.execute(
            f"""
            UPDATE assessments
            SET {assignments}
            WHERE id = ?
            """,
            (*fields.values(), assessment_id),
        )
        return cursor.rowcount > 0

    def delete(
        self,
        assessment_id: int,
    ) -> bool:
        cursor = self.execute(
            "DELETE FROM assessments WHERE id = ?",
            (assessment_id,),
        )
        return cursor.rowcount > 0

def has_grades(self, assessment_id: int) -> bool:
    query = """
        SELECT EXISTS (
            SELECT 1
            FROM grades
            WHERE assessment_id = ?
        ) AS has_grades
    """

    result = self.fetch_one(query, (assessment_id,))
    return bool(result["has_grades"])