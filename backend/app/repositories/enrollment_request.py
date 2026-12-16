
from typing import Any

from app.repositories.base import BaseRepository


class EnrollmentRequestRepository(BaseRepository):

    def get_by_id(
        self,
        request_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                er.id,
                er.student_id,
                er.section_id,
                er.request_type,
                er.reason,
                er.status,
                er.reviewed_by,
                er.created_at,
                er.reviewed_at,
                s.student_number,
                u.full_name AS student_name,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code,
                p.department_id AS student_department_id,
                c.department_id AS course_department_id
            FROM enrollment_requests AS er
            JOIN students AS s ON s.id = er.student_id
            JOIN programs AS p ON p.id = s.program_id
            JOIN users AS u ON u.id = s.user_id
            JOIN course_sections AS cs ON cs.id = er.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE er.id = ?
        """
        return self.fetch_one(query, (request_id,))

    def get_by_student(
        self,
        student_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                er.id,
                er.student_id,
                er.section_id,
                er.request_type,
                er.reason,
                er.status,
                er.created_at,
                er.reviewed_at,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code
            FROM enrollment_requests AS er
            JOIN course_sections AS cs ON cs.id = er.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE er.student_id = ?
            ORDER BY er.created_at DESC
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
                er.id,
                er.student_id,
                er.section_id,
                er.request_type,
                er.reason,
                er.status,
                er.created_at,
                er.reviewed_at,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code
            FROM enrollment_requests AS er
            JOIN students AS s ON s.id = er.student_id
            JOIN programs AS p ON p.id = s.program_id
            JOIN course_sections AS cs ON cs.id = er.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE er.student_id = ?
              AND p.department_id = ?
              AND c.department_id = ?
            ORDER BY er.created_at DESC
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (student_id, department_id, department_id, limit, offset),
        )

    def get_pending(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                er.id,
                er.student_id,
                er.section_id,
                er.request_type,
                er.reason,
                er.created_at,
                s.student_number,
                u.full_name AS student_name,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code
            FROM enrollment_requests AS er
            JOIN students AS s ON s.id = er.student_id
            JOIN users AS u ON u.id = s.user_id
            JOIN course_sections AS cs ON cs.id = er.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE er.status = 'pending'
            ORDER BY er.created_at ASC
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (limit, offset))

    def get_pending_by_department(
        self,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                er.id,
                er.student_id,
                er.section_id,
                er.request_type,
                er.reason,
                er.created_at,
                s.student_number,
                u.full_name AS student_name,
                c.course_code,
                c.title_fa AS course_title,
                cs.section_code
            FROM enrollment_requests AS er
            JOIN students AS s ON s.id = er.student_id
            JOIN programs AS p ON p.id = s.program_id
            JOIN users AS u ON u.id = s.user_id
            JOIN course_sections AS cs ON cs.id = er.section_id
            JOIN courses AS c ON c.id = cs.course_id
            WHERE er.status = 'pending'
              AND p.department_id = ?
              AND c.department_id = ?
            ORDER BY er.created_at ASC
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (department_id, department_id, limit, offset),
        )
