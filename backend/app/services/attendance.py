
from typing import Any

from app.repositories.attendance import AttendanceRepository


class AttendanceService:

    def __init__(self, repository: AttendanceRepository):
        self.repository = repository

    def get_session_by_id(
        self,
        session_id: int,
    ) -> dict[str, Any]:
        if session_id < 1:
            raise ValueError("Invalid session ID")

        session = self.repository.get_session_by_id(session_id)

        if session is None:
            raise ValueError("Attendance session not found")

        return session

    def get_section_sessions(
        self,
        section_id: int,
    ) -> list[dict[str, Any]]:
        if section_id < 1:
            raise ValueError("Invalid section ID")

        return self.repository.get_sessions_by_section(section_id)

    def get_session_records(
        self,
        session_id: int,
    ) -> list[dict[str, Any]]:
        if session_id < 1:
            raise ValueError("Invalid session ID")

        return self.repository.get_records_by_session(session_id)

    def get_student_attendance(
        self,
        student_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if student_id < 1:
            raise ValueError("Invalid student ID")

        self._validate_pagination(limit, offset)

        return self.repository.get_student_records(
            student_id=student_id,
            limit=limit,
            offset=offset,
        )

    @staticmethod
    def _validate_pagination(
        limit: int,
        offset: int,
    ) -> None:
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        if offset < 0:
            raise ValueError("Offset cannot be negative")
