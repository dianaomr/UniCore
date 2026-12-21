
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
                s.program_id,
                sp.department_id AS student_department_id,
                c.department_id AS course_department_id,
                s.student_number,
                u.full_name AS student_name,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code
            FROM enrollments AS e
            JOIN students AS s ON s.id = e.student_id
            JOIN programs AS sp ON sp.id = s.program_id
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

    def get_by_student_and_department(
        self,
        student_id: int,
        department_id: int,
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
            JOIN students AS s ON s.id = e.student_id
            JOIN programs AS p ON p.id = s.program_id
            WHERE e.student_id = ?
              AND p.department_id = ?
              AND c.department_id = ?
            ORDER BY e.enrolled_at DESC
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

    def get_by_department(
        self,
        department_id: int,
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
                s.student_number,
                u.full_name AS student_name,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code,
                t.code AS term_code
            FROM enrollments AS e
            JOIN students AS s ON s.id = e.student_id
            JOIN programs AS p ON p.id = s.program_id
            JOIN users AS u ON u.id = s.user_id
            JOIN course_sections AS cs ON cs.id = e.section_id
            JOIN courses AS c ON c.id = cs.course_id
            JOIN academic_terms AS t ON t.id = cs.term_id
            WHERE p.department_id = ?
              AND c.department_id = ?
            ORDER BY e.enrolled_at DESC
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (department_id, department_id, limit, offset),
        )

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

    def get_by_section_and_department(
        self,
        section_id: int,
        department_id: int,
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
            JOIN programs AS p ON p.id = s.program_id
            JOIN users AS u ON u.id = s.user_id
            JOIN course_sections AS cs ON cs.id = e.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE e.section_id = ?
              AND p.department_id = ?
              AND c.department_id = ?
            ORDER BY s.student_number
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (
                section_id,
                department_id,
                department_id,
                limit,
                offset,
            ),
        )

    def get_by_student_and_section(
        self,
        student_id: int,
        section_id: int,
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
                p.department_id AS student_department_id,
                c.department_id AS course_department_id
            FROM enrollments AS e
            JOIN students AS s ON s.id = e.student_id
            JOIN programs AS p ON p.id = s.program_id
            JOIN course_sections AS cs ON cs.id = e.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE e.student_id = ?
              AND e.section_id = ?
            ORDER BY e.id DESC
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

    def create(
        self,
        student_id: int,
        section_id: int,
    ) -> int:
        cursor = self.execute(
            """
            INSERT INTO enrollments (
                student_id,
                section_id,
                status
            )
            VALUES (?, ?, 'enrolled')
            """,
            (student_id, section_id),
        )
        return cursor.lastrowid

    def exists_for_course_title(
        self,
        student_id: int,
        section_id: int,
    ) -> bool:
        def normalize_sql(column: str) -> str:
            return f"""
                REPLACE(
                    REPLACE(
                        REPLACE(
                            REPLACE(
                                REPLACE(
                                    REPLACE(
                                        REPLACE(
                                            REPLACE(
                                                {column},
                                                'ي', 'ی'
                                            ),
                                            'ك', 'ک'
                                        ),
                                        char(32), ''
                                    ),
                                    char(160), ''
                                ),
                                char(8204), ''
                            ),
                            char(9), ''
                        ),
                        char(10), ''
                    ),
                    char(13), ''
                )
            """

        query = f"""
            SELECT 1
            FROM enrollments AS e
            JOIN course_sections AS existing_section
                ON existing_section.id = e.section_id
            JOIN courses AS existing_course
                ON existing_course.id = existing_section.course_id
            JOIN course_sections AS target_section
                ON target_section.id = ?
            JOIN courses AS target_course
                ON target_course.id = target_section.course_id
            WHERE e.student_id = ?
              AND e.status IN ('enrolled', 'completed')
              AND {normalize_sql("existing_course.title_fa")}
                  = {normalize_sql("target_course.title_fa")}
            LIMIT 1
        """

        return self.fetch_one(
            query,
            (section_id, student_id),
        ) is not None

    def get_student_schedule(
        self,
        student_id: int,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                e.id AS enrollment_id,
                e.student_id,
                e.section_id,
                e.status AS enrollment_status,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code,
                t.code AS term_code,
                sm.id AS meeting_id,
                sm.day_of_week,
                sm.starts_at,
                sm.ends_at,
                sm.room
            FROM enrollments AS e
            JOIN course_sections AS cs ON cs.id = e.section_id
            JOIN courses AS c ON c.id = cs.course_id
            JOIN academic_terms AS t ON t.id = cs.term_id
            JOIN section_meetings AS sm ON sm.section_id = cs.id
            WHERE e.student_id = ?
              AND e.status = 'enrolled'
            ORDER BY
                sm.day_of_week,
                sm.starts_at,
                c.course_code
        """
        return self.fetch_all(query, (student_id,))

    def drop_for_student(
        self,
        enrollment_id: int,
        student_id: int,
    ) -> bool:
        cursor = self.execute(
            """
            UPDATE enrollments
            SET status = 'dropped'
            WHERE id = ?
              AND student_id = ?
              AND status = 'enrolled'
            """,
            (enrollment_id, student_id),
        )
        return cursor.rowcount == 1
