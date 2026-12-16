from typing import Any

from app.repositories.base import BaseRepository


class AttendanceRepository(BaseRepository):

    def get_session_by_id(
        self,
        session_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                ats.id,
                ats.section_id,
                ats.session_date,
                ats.topic,
                cs.section_code,
                cs.instructor_id,
                c.course_code,
                c.title_fa AS course_title,
                c.department_id
            FROM attendance_sessions AS ats
            JOIN course_sections AS cs ON cs.id = ats.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE ats.id = ?
        """
        return self.fetch_one(query, (session_id,))

    def get_sessions_by_section(
        self,
        section_id: int,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                id,
                section_id,
                session_date,
                topic
            FROM attendance_sessions
            WHERE section_id = ?
            ORDER BY session_date DESC
        """
        return self.fetch_all(query, (section_id,))

    def create_session(
        self,
        section_id: int,
        session_date: str,
        topic: str | None,
    ) -> int:
        query = """
            INSERT INTO attendance_sessions (
                section_id,
                session_date,
                topic
            )
            VALUES (?, ?, ?)
        """
        cursor = self.execute(query, (section_id, session_date, topic))
        return cursor.lastrowid

    def get_enrollment_for_attendance(
        self,
        session_id: int,
        student_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT e.id, e.status
            FROM attendance_sessions AS ats
            JOIN enrollments AS e ON e.section_id = ats.section_id
            WHERE ats.id = ?
              AND e.student_id = ?
              AND e.status IN ('enrolled', 'completed')
        """
        return self.fetch_one(query, (session_id, student_id))

    def create_record(
        self,
        session_id: int,
        student_id: int,
        status: str,
        note: str | None,
    ) -> int:
        query = """
            INSERT INTO attendance_records (
                session_id,
                student_id,
                status,
                note
            )
            VALUES (?, ?, ?, ?)
        """
        cursor = self.execute(
            query,
            (session_id, student_id, status, note),
        )
        return cursor.lastrowid

    def get_record_by_id(
        self,
        record_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                ar.id,
                ar.session_id,
                ar.student_id,
                ar.status,
                ar.note,
                ats.section_id
            FROM attendance_records AS ar
            JOIN attendance_sessions AS ats ON ats.id = ar.session_id
            WHERE ar.id = ?
        """
        return self.fetch_one(query, (record_id,))

    def update_record(
        self,
        record_id: int,
        data: dict[str, Any],
    ) -> bool:
        allowed_fields = {"status", "note"}
        updates = {
            key: value
            for key, value in data.items()
            if key in allowed_fields
        }

        if not updates:
            return False

        set_clause = ", ".join(
            f"{column} = ?" for column in updates
        )
        values = list(updates.values())
        values.append(record_id)

        query = f"""
            UPDATE attendance_records
            SET {set_clause}
            WHERE id = ?
        """
        cursor = self.execute(query, values)
        return cursor.rowcount > 0

    def get_records_by_session(
        self,
        session_id: int,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                ar.id,
                ar.session_id,
                ar.student_id,
                ar.status,
                ar.note,
                s.student_number,
                u.full_name AS student_name
            FROM attendance_records AS ar
            JOIN students AS s ON s.id = ar.student_id
            JOIN users AS u ON u.id = s.user_id
            WHERE ar.session_id = ?
            ORDER BY s.student_number
        """
        return self.fetch_all(query, (session_id,))

    def get_records_by_session_and_department(
        self,
        session_id: int,
        department_id: int,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                ar.id,
                ar.session_id,
                ar.student_id,
                ar.status,
                ar.note,
                s.student_number,
                u.full_name AS student_name
            FROM attendance_records AS ar
            JOIN attendance_sessions AS ats ON ats.id = ar.session_id
            JOIN course_sections AS cs ON cs.id = ats.section_id
            JOIN courses AS c ON c.id = cs.course_id
            JOIN students AS s ON s.id = ar.student_id
            JOIN programs AS p ON p.id = s.program_id
            JOIN users AS u ON u.id = s.user_id
            WHERE
                ar.session_id = ?
                AND p.department_id = ?
                AND c.department_id = ?
            ORDER BY s.student_number
        """
        return self.fetch_all(
            query,
            (session_id, department_id, department_id),
        )

    def get_student_records(
        self,
        student_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                ar.id,
                ar.session_id,
                ar.student_id,
                ar.status,
                ar.note,
                ats.session_date,
                ats.topic,
                c.course_code,
                c.title_fa AS course_title
            FROM attendance_records AS ar
            JOIN attendance_sessions AS ats ON ats.id = ar.session_id
            JOIN course_sections AS cs ON cs.id = ats.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE ar.student_id = ?
            ORDER BY ats.session_date DESC
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (student_id, limit, offset))

    def get_student_records_by_department(
        self,
        student_id: int,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                ar.id,
                ar.session_id,
                ar.student_id,
                ar.status,
                ar.note,
                ats.session_date,
                ats.topic,
                c.course_code,
                c.title_fa AS course_title
            FROM attendance_records AS ar
            JOIN attendance_sessions AS ats ON ats.id = ar.session_id
            JOIN course_sections AS cs ON cs.id = ats.section_id
            JOIN courses AS c ON c.id = cs.course_id
            JOIN students AS s ON s.id = ar.student_id
            JOIN programs AS p ON p.id = s.program_id
            WHERE
                ar.student_id = ?
                AND p.department_id = ?
                AND c.department_id = ?
            ORDER BY ats.session_date DESC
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