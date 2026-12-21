
import json
import sqlite3
from typing import Any

from app.repositories.enrollment import EnrollmentRepository
from app.repositories.course_section import CourseSectionRepository
from app.repositories.course import CourseRepository
from app.repositories.audit_log import AuditLogRepository


class EnrollmentService:

    def __init__(
        self,
        repository: EnrollmentRepository,
        section_repository: CourseSectionRepository,
        course_repository: CourseRepository,
        audit_repository: AuditLogRepository,
    ):
        self.repository = repository
        self.section_repository = section_repository
        self.course_repository = course_repository
        self.audit_repository = audit_repository

    def get_enrollment_by_id(
        self,
        enrollment_id: int,
    ) -> dict[str, Any]:
        if enrollment_id < 1:
            raise ValueError("Invalid enrollment ID")

        enrollment = self.repository.get_by_id(enrollment_id)
        if enrollment is None:
            raise ValueError("Enrollment not found")

        return enrollment

    def get_student_enrollments(
        self,
        student_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if student_id < 1:
            raise ValueError("Invalid student ID")

        self._validate_pagination(limit, offset)
        return self.repository.get_by_student(
            student_id=student_id,
            limit=limit,
            offset=offset,
        )

    def get_student_enrollments_by_department(
        self,
        student_id: int,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if student_id < 1 or department_id < 1:
            raise ValueError("Invalid student or department ID")

        self._validate_pagination(limit, offset)
        return self.repository.get_by_student_and_department(
            student_id=student_id,
            department_id=department_id,
            limit=limit,
            offset=offset,
        )

    def get_department_enrollments(
        self,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if department_id < 1:
            raise ValueError("Invalid department ID")

        self._validate_pagination(limit, offset)
        return self.repository.get_by_department(
            department_id=department_id,
            limit=limit,
            offset=offset,
        )

    def get_section_enrollments(
        self,
        section_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if section_id < 1:
            raise ValueError("Invalid section ID")

        self._validate_pagination(limit, offset)
        return self.repository.get_by_section(
            section_id=section_id,
            limit=limit,
            offset=offset,
        )

    def get_section_enrollments_by_department(
        self,
        section_id: int,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if section_id < 1 or department_id < 1:
            raise ValueError("Invalid section or department ID")

        self._validate_pagination(limit, offset)
        return self.repository.get_by_section_and_department(
            section_id=section_id,
            department_id=department_id,
            limit=limit,
            offset=offset,
        )

    def get_student_section_enrollment(
        self,
        student_id: int,
        section_id: int,
    ) -> dict[str, Any] | None:
        if student_id < 1 or section_id < 1:
            raise ValueError("Invalid student or section ID")

        return self.repository.get_by_student_and_section(
            student_id=student_id,
            section_id=section_id,
        )

    def register_student(
        self,
        student_id: int,
        actor_user_id: int,
        section_id: int,
    ) -> dict[str, Any]:
        if student_id < 1 or actor_user_id < 1 or section_id < 1:
            raise ValueError("Invalid registration information")

        connection = self.repository.connection

        try:
            # Lock the database for the duration of validation and registration.
            connection.execute("BEGIN IMMEDIATE")

            section = self.section_repository.get_by_id(section_id)
            if section is None:
                raise ValueError("Course section not found")

            if section["status"] != "open":
                raise ValueError("Course section is not open")

            if section["term_status"] != "registration_open":
                raise ValueError("Registration is not open for this term")

            if not section["course_is_active"]:
                raise ValueError("Course is inactive")

            existing = self.repository.get_by_student_and_section(
                student_id,
                section_id,
            )
            if existing and existing["status"] in ("enrolled", "completed"):
                raise ValueError("Student is already enrolled in this section")

            if self.repository.exists_for_course_title(
                student_id,
                section_id,
            ):
                raise ValueError(
                    "Student already has an active or completed course "
                    "with the same title"
                )

            prerequisites = self.course_repository.get_prerequisite_eligibility(
                section["course_id"],
                student_id,
            )
            missing = [
                item for item in prerequisites if not item["is_passed"]
            ]

            if missing:
                codes = ", ".join(item["course_code"] for item in missing)
                raise ValueError(
                    f"Prerequisites not completed: {codes}"
                )

            enrolled_count = self.repository.count_enrolled_by_section(
                section_id
            )
            if enrolled_count >= section["capacity"]:
                raise ValueError("Course section is full")

            enrollment_id = self.repository.create(
                student_id=student_id,
                section_id=section_id,
            )

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="enrollment_created",
                entity_type="enrollment",
                entity_id=enrollment_id,
                details=json.dumps(
                    {
                        "student_id": student_id,
                        "section_id": section_id,
                        "course_id": section["course_id"],
                    }
                ),
            )

            connection.commit()

            enrollment = self.repository.get_by_id(enrollment_id)
            if enrollment is None:
                raise RuntimeError("Created enrollment could not be retrieved")

            return enrollment

        except sqlite3.IntegrityError as exc:
            connection.rollback()
            raise ValueError(
                "Registration conflicts with an existing enrollment"
            ) from exc
        except Exception:
            connection.rollback()
            raise

    @staticmethod
    def _validate_pagination(limit: int, offset: int) -> None:
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")
        if offset < 0:
            raise ValueError("Offset cannot be negative")

    def get_student_schedule(
        self,
        student_id: int,
    ) -> list[dict[str, Any]]:
        if student_id < 1:
            raise ValueError("Invalid student ID")

        return self.repository.get_student_schedule(student_id)

    def drop_student_enrollment(
        self,
        enrollment_id: int,
        student_id: int,
        actor_user_id: int,
    ) -> dict[str, Any]:
        if enrollment_id < 1 or student_id < 1 or actor_user_id < 1:
            raise ValueError("Invalid enrollment information")

        connection = self.repository.connection

        try:
            connection.execute("BEGIN IMMEDIATE")

            enrollment = self.repository.get_by_id(enrollment_id)

            if enrollment is None:
                raise ValueError("Enrollment not found")

            if enrollment["student_id"] != student_id:
                raise ValueError("You can only drop your own enrollment")

            if enrollment["status"] != "enrolled":
                raise ValueError("Only active enrollments can be dropped")

            if not self.repository.drop_for_student(
                enrollment_id,
                student_id,
            ):
                raise ValueError("Enrollment could not be dropped")

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="enrollment_dropped",
                entity_type="enrollment",
                entity_id=enrollment_id,
                details=json.dumps({
                    "student_id": student_id,
                    "section_id": enrollment["section_id"],
                    "course_code": enrollment["course_code"],
                }),
            )

            connection.commit()

            updated_enrollment = self.repository.get_by_id(enrollment_id)

            if updated_enrollment is None:
                raise RuntimeError("Updated enrollment could not be retrieved")

            return updated_enrollment

        except Exception:
            connection.rollback()
            raise
