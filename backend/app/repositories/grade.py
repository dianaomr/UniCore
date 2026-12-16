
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

    def get_by_student_and_department(
        self,
        student_id: int,
        department_id: int,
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
            JOIN students AS s ON s.id = e.student_id
            JOIN programs AS p ON p.id = s.program_id
            JOIN assessments AS a ON a.id = g.assessment_id
            JOIN course_sections AS cs ON cs.id = g.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE e.student_id = ?
              AND p.department_id = ?
              AND c.department_id = ?
            ORDER BY g.graded_at DESC
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (
                student_id,
                department_id,
                department_id,
                limit,
                offset,
            ),
        )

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
                g.section_id,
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

    def get_assessment_for_section(
        self,
        assessment_id: int,
        section_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT id, section_id, max_score, weight_percent
            FROM assessments
            WHERE id = ? AND section_id = ?
        """
        return self.fetch_one(query, (assessment_id, section_id))

    def get_enrollment_for_section(
        self,
        enrollment_id: int,
        section_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT id, student_id, section_id, status
            FROM enrollments
            WHERE id = ? AND section_id = ?
        """
        return self.fetch_one(query, (enrollment_id, section_id))

    def create(
        self,
        enrollment_id: int,
        assessment_id: int,
        section_id: int,
        score: float,
        feedback: str | None = None,
    ) -> int:
        cursor = self.execute(
            """
            INSERT INTO grades (
                enrollment_id,
                assessment_id,
                section_id,
                score,
                feedback
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                enrollment_id,
                assessment_id,
                section_id,
                score,
                feedback,
            ),
        )
        return cursor.lastrowid

    def update(
        self,
        grade_id: int,
        data: dict[str, Any],
    ) -> bool:
        if not data:
            return False

        fields = {
            key: value
            for key, value in data.items()
            if key in {"score", "feedback"}
        }

        if not fields:
            return False

        assignments = ", ".join(
            f"{field} = ?" for field in fields
        )

        cursor = self.execute(
            f"""
            UPDATE grades
            SET {assignments},
                graded_at = datetime('now')
            WHERE id = ?
            """,
            (*fields.values(), grade_id),
        )
        return cursor.rowcount > 0

    def get_enrollment_final_grade_data(
        self,
        enrollment_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                e.id,
                e.section_id,
                c.pass_mark,
                (
                    SELECT COALESCE(SUM(a.weight_percent), 0)
                    FROM assessments a
                    WHERE a.section_id = e.section_id
                ) AS total_weight,
                (
                    SELECT COUNT(*)
                    FROM assessments a
                    WHERE a.section_id = e.section_id
                ) AS assessment_count,
                (
                    SELECT COUNT(*)
                    FROM grades g
                    JOIN assessments a ON a.id = g.assessment_id
                    WHERE g.enrollment_id = e.id
                      AND g.section_id = e.section_id
                ) AS graded_count,
                (
                    SELECT COALESCE(
                        SUM(
                            (g.score / a.max_score)
                            * a.weight_percent
                        ),
                        0
                    )
                    FROM grades g
                    JOIN assessments a ON a.id = g.assessment_id
                    WHERE g.enrollment_id = e.id
                      AND g.section_id = e.section_id
                ) AS calculated_score
            FROM enrollments e
            JOIN course_sections cs ON cs.id = e.section_id
            JOIN courses c ON c.id = cs.course_id
            WHERE e.id = ?
        """
        return self.fetch_one(query, (enrollment_id,))

    def update_enrollment_final_score(
        self,
        enrollment_id: int,
        final_score: float | None,
        status: str | None,
    ) -> None:
        self.execute(
            """
            UPDATE enrollments
            SET final_score = ?,
                status = COALESCE(?, status)
            WHERE id = ?
            """,
            (final_score, status, enrollment_id),
        )
