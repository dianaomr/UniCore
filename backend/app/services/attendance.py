import json
import sqlite3
from datetime import date
from typing import Any

from app.repositories.attendance import AttendanceRepository
from app.repositories.audit_log import AuditLogRepository


class AttendanceService:

    def __init__(
        self,
        repository: AttendanceRepository,
        audit_repository: AuditLogRepository,
    ):
        self.repository = repository
        self.audit_repository = audit_repository
        self.connection = repository.connection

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

    def create_session(
        self,
        section_id: int,
        session_date: date,
        topic: str | None,
        actor_user_id: int,
    ) -> dict[str, Any]:
        if section_id < 1 or actor_user_id < 1:
            raise ValueError("Invalid section or user ID")

        if not isinstance(session_date, date):
            raise ValueError("Invalid session date")

        try:
            self.connection.execute("BEGIN IMMEDIATE")

            session_id = self.repository.create_session(
                section_id=section_id,
                session_date=session_date.isoformat(),
                topic=topic,
            )

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="attendance_session_created",
                entity_type="attendance_session",
                entity_id=session_id,
                details=json.dumps({
                    "section_id": section_id,
                    "session_date": session_date.isoformat(),
                }, ensure_ascii=False),
            )

            self.connection.commit()

        except sqlite3.IntegrityError as exc:
            self.connection.rollback()
            raise ValueError(
                "Attendance session already exists or section is invalid"
            ) from exc
        except Exception:
            self.connection.rollback()
            raise

        return self.get_session_by_id(session_id)

    def create_attendance_record(
        self,
        session_id: int,
        student_id: int,
        status: str,
        note: str | None,
        actor_user_id: int,
    ) -> dict[str, Any]:
        if min(session_id, student_id, actor_user_id) < 1:
            raise ValueError("Invalid ID")

        if hasattr(status, "value"):
            status = status.value

        allowed_statuses = {"present", "absent", "late", "excused"}
        if status not in allowed_statuses:
            raise ValueError("Invalid attendance status")

        try:
            self.connection.execute("BEGIN IMMEDIATE")

            session = self.repository.get_session_by_id(session_id)
            if session is None:
                raise ValueError("Attendance session not found")

            enrollment = self.repository.get_enrollment_for_attendance(
                session_id=session_id,
                student_id=student_id,
            )
            if enrollment is None:
                raise ValueError(
                    "Student is not enrolled in this course section"
                )

            record_id = self.repository.create_record(
                session_id=session_id,
                student_id=student_id,
                status=status,
                note=note,
            )

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="attendance_record_created",
                entity_type="attendance_record",
                entity_id=record_id,
                details=json.dumps({
                    "session_id": session_id,
                    "student_id": student_id,
                    "status": status,
                }, ensure_ascii=False),
            )

            self.connection.commit()

        except sqlite3.IntegrityError as exc:
            self.connection.rollback()
            raise ValueError(
                "Attendance record already exists or violates a database constraint"
            ) from exc
        except Exception:
            self.connection.rollback()
            raise

        record = self.repository.get_record_by_id(record_id)
        if record is None:
            raise ValueError("Attendance record not found")

        return record

    def update_attendance_record(
        self,
        record_id: int,
        data: dict[str, Any],
        actor_user_id: int,
    ) -> dict[str, Any]:
        if record_id < 1 or actor_user_id < 1:
            raise ValueError("Invalid record or user ID")

        if not data:
            raise ValueError("No attendance data provided")

        updates = dict(data)

        if "status" in updates:
            if updates["status"] is None:
                raise ValueError("Attendance status cannot be null")

            if hasattr(updates["status"], "value"):
                updates["status"] = updates["status"].value

            if updates["status"] not in {
                "present",
                "absent",
                "late",
                "excused",
            }:
                raise ValueError("Invalid attendance status")

        try:
            self.connection.execute("BEGIN IMMEDIATE")

            record = self.repository.get_record_by_id(record_id)
            if record is None:
                raise ValueError("Attendance record not found")

            updated = self.repository.update_record(
                record_id=record_id,
                data=updates,
            )

            if not updated:
                raise ValueError("Attendance record could not be updated")

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="attendance_record_updated",
                entity_type="attendance_record",
                entity_id=record_id,
                details=json.dumps({
                    "session_id": record["session_id"],
                    "student_id": record["student_id"],
                    "updated_fields": list(updates.keys()),
                }, ensure_ascii=False),
            )

            self.connection.commit()

        except Exception:
            self.connection.rollback()
            raise

        updated_record = self.repository.get_record_by_id(record_id)
        if updated_record is None:
            raise ValueError("Attendance record not found")

        return updated_record

    def get_session_records(
        self,
        session_id: int,
    ) -> list[dict[str, Any]]:
        if session_id < 1:
            raise ValueError("Invalid session ID")

        return self.repository.get_records_by_session(session_id)

    def get_session_records_by_department(
        self,
        session_id: int,
        department_id: int,
    ) -> list[dict[str, Any]]:
        if session_id < 1:
            raise ValueError("Invalid session ID")

        if department_id < 1:
            raise ValueError("Invalid department ID")

        return self.repository.get_records_by_session_and_department(
            session_id=session_id,
            department_id=department_id,
        )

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

    def get_student_attendance_by_department(
        self,
        student_id: int,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if student_id < 1:
            raise ValueError("Invalid student ID")

        if department_id < 1:
            raise ValueError("Invalid department ID")

        self._validate_pagination(limit, offset)

        return self.repository.get_student_records_by_department(
            student_id=student_id,
            department_id=department_id,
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