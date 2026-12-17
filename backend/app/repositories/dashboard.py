
from app.repositories.base import BaseRepository


class DashboardRepository(BaseRepository):

    def get_admin_stats(self) -> dict[str, int]:
        queries = {
            "courses": """
                SELECT COUNT(*) AS total
                FROM courses
                WHERE is_active = 1
            """,
            "students": """
                SELECT COUNT(*) AS total
                FROM students
                WHERE status = 'active'
            """,
            "instructors": """
                SELECT COUNT(*) AS total
                FROM instructors
            """,
            "enrollments": """
                SELECT COUNT(*) AS total
                FROM enrollments
                WHERE status = 'enrolled'
            """,
        }

        return {
            key: self.fetch_one(query)["total"]
            for key, query in queries.items()
        }

    def get_department_stats(
        self,
        department_id: int,
    ) -> dict[str, int]:
        queries = {
            "courses": """
                SELECT COUNT(*) AS total
                FROM courses
                WHERE department_id = ? AND is_active = 1
            """,
            "students": """
                SELECT COUNT(*) AS total
                FROM students s
                JOIN programs p ON p.id = s.program_id
                WHERE p.department_id = ? AND s.status = 'active'
            """,
            "instructors": """
                SELECT COUNT(*) AS total
                FROM instructors
                WHERE department_id = ?
            """,
            "enrollments": """
                SELECT COUNT(*) AS total
                FROM enrollments e
                JOIN students s ON s.id = e.student_id
                JOIN programs p ON p.id = s.program_id
                JOIN course_sections cs ON cs.id = e.section_id
                JOIN courses c ON c.id = cs.course_id
                WHERE e.status = 'enrolled'
                  AND p.department_id = ?
                  AND c.department_id = ?
            """,
        }

        return {
            key: self.fetch_one(
                query,
                (department_id, department_id)
                if key == "enrollments"
                else (department_id,),
            )["total"]
            for key, query in queries.items()
        }

    def get_instructor_stats(
        self,
        instructor_id: int,
    ) -> dict[str, int]:
        query = """
            SELECT
                COUNT(DISTINCT cs.course_id) AS courses,
                COUNT(DISTINCT e.student_id) AS students,
                COUNT(DISTINCT cs.id) AS sections,
                COUNT(
                    CASE WHEN e.status = 'enrolled' THEN e.id END
                ) AS enrollments
            FROM course_sections cs
            LEFT JOIN enrollments e ON e.section_id = cs.id
            WHERE cs.instructor_id = ?
        """

        result = self.fetch_one(query, (instructor_id,))

        return {
            key: result[key]
            for key in ("courses", "students", "sections", "enrollments")
        }

    def get_student_stats(
        self,
        student_id: int,
    ) -> dict[str, int]:
        query = """
            WITH active_enrollments AS (
                SELECT cs.course_id
                FROM enrollments e
                JOIN course_sections cs ON cs.id = e.section_id
                WHERE e.student_id = ?
                  AND e.status = 'enrolled'
            ),
            active_courses AS (
                SELECT DISTINCT course_id
                FROM active_enrollments
            )
            SELECT
                (SELECT COUNT(*) FROM active_enrollments) AS enrollments,
                COUNT(ac.course_id) AS courses,
                COALESCE(SUM(c.credits), 0) AS credits
            FROM active_courses ac
            JOIN courses c ON c.id = ac.course_id
        """

        result = self.fetch_one(query, (student_id,))

        return {
            key: result[key]
            for key in ("enrollments", "courses", "credits")
        }
