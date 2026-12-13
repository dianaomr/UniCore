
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
                c.course_code,
                c.title_fa AS course_title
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
