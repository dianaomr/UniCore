
import json
import sqlite3
from typing import Any

from app.repositories.course import CourseRepository
from app.repositories.audit_log import AuditLogRepository


class CourseService:

    def __init__(
        self,
        repository: CourseRepository,
        audit_repository: AuditLogRepository,
    ):
        self.repository = repository
        self.audit_repository = audit_repository

    def get_course_by_id(self, course_id: int) -> dict[str, Any]:
        if course_id < 1:
            raise ValueError("Invalid course ID")

        course = self.repository.get_by_id(course_id)
        if course is None:
            raise ValueError("Course not found")

        return course

    def get_course_by_code(self, course_code: str) -> dict[str, Any]:
        course_code = course_code.strip()
        if not course_code:
            raise ValueError("Course code is required")

        course = self.repository.get_by_course_code(course_code)
        if course is None:
            raise ValueError("Course not found")

        return course

    def get_all_courses(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        self._validate_pagination(limit, offset)
        return self.repository.get_all(limit=limit, offset=offset)

    def get_courses_by_department(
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

    def ensure_course_is_active(
        self,
        course_id: int,
    ) -> dict[str, Any]:
        course = self.get_course_by_id(course_id)
        if not course["is_active"]:
            raise ValueError("Course is inactive")
        return course

    def get_course_prerequisites(
        self,
        course_id: int,
    ) -> list[dict[str, Any]]:
        self.get_course_by_id(course_id)
        return self.repository.get_prerequisites(course_id)

    def get_prerequisite_eligibility(
        self,
        course_id: int,
        student_id: int,
    ) -> dict[str, Any]:
        if student_id < 1:
            raise ValueError("Invalid student ID")

        self.ensure_course_is_active(course_id)
        prerequisites = self.repository.get_prerequisite_eligibility(
            course_id,
            student_id,
        )
        missing = [
            prerequisite
            for prerequisite in prerequisites
            if not prerequisite["is_passed"]
        ]

        return {
            "eligible": not missing,
            "prerequisites": prerequisites,
            "missing_prerequisites": missing,
        }

    def add_prerequisite(
        self,
        course_id: int,
        prerequisite_course_id: int,
        actor_user_id: int,
    ) -> None:
        if actor_user_id < 1:
            raise ValueError("Invalid actor user ID")

        self.get_course_by_id(course_id)
        self.get_course_by_id(prerequisite_course_id)

        if course_id == prerequisite_course_id:
            raise ValueError("A course cannot be its own prerequisite")

        existing = self.repository.get_prerequisites(course_id)
        if any(item["id"] == prerequisite_course_id for item in existing):
            raise ValueError("Prerequisite already exists")

        if self._would_create_cycle(course_id, prerequisite_course_id):
            raise ValueError("Prerequisite relationship would create a cycle")

        connection = self.repository.connection
        try:
            connection.execute("BEGIN IMMEDIATE")
            self.repository.add_prerequisite(
                course_id,
                prerequisite_course_id,
            )
            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="course_prerequisite_added",
                entity_type="course",
                entity_id=course_id,
                details=json.dumps(
                    {"prerequisite_course_id": prerequisite_course_id}
                ),
            )
            connection.commit()
        except sqlite3.IntegrityError as exc:
            connection.rollback()
            raise ValueError(
                "Invalid or duplicate prerequisite relationship"
            ) from exc
        except Exception:
            connection.rollback()
            raise

    def remove_prerequisite(
        self,
        course_id: int,
        prerequisite_course_id: int,
        actor_user_id: int,
    ) -> None:
        if actor_user_id < 1:
            raise ValueError("Invalid actor user ID")

        self.get_course_by_id(course_id)
        self.get_course_by_id(prerequisite_course_id)

        connection = self.repository.connection
        try:
            connection.execute("BEGIN IMMEDIATE")

            removed = self.repository.remove_prerequisite(
                course_id,
                prerequisite_course_id,
            )
            if not removed:
                raise ValueError("Prerequisite relationship not found")

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="course_prerequisite_removed",
                entity_type="course",
                entity_id=course_id,
                details=json.dumps(
                    {"prerequisite_course_id": prerequisite_course_id}
                ),
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise

    def _would_create_cycle(
        self,
        course_id: int,
        prerequisite_course_id: int,
    ) -> bool:
        # If the proposed prerequisite already depends on this course,
        # adding the relationship would create a cycle.
        visited: set[int] = set()
        pending = [prerequisite_course_id]

        while pending:
            current_id = pending.pop()

            if current_id == course_id:
                return True

            if current_id in visited:
                continue

            visited.add(current_id)

            pending.extend(
                item["id"]
                for item in self.repository.get_prerequisites(current_id)
            )

        return False

    @staticmethod
    def _validate_pagination(limit: int, offset: int) -> None:
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")
        if offset < 0:
            raise ValueError("Offset cannot be negative")
