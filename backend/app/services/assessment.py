
import json
import sqlite3
from typing import Any

from app.repositories.assessment import AssessmentRepository
from app.repositories.audit_log import AuditLogRepository


class AssessmentService:

    def __init__(
        self,
        repository: AssessmentRepository,
        audit_repository: AuditLogRepository,
    ):
        self.repository = repository
        self.audit_repository = audit_repository
        self.connection = repository.connection

    def get_assessment_by_id(
        self,
        assessment_id: int,
    ) -> dict[str, Any]:
        if assessment_id < 1:
            raise ValueError("Invalid assessment ID")

        assessment = self.repository.get_by_id(assessment_id)

        if assessment is None:
            raise ValueError("Assessment not found")

        return assessment

    def get_section_assessments(
        self,
        section_id: int,
    ) -> list[dict[str, Any]]:
        if section_id < 1:
            raise ValueError("Invalid section ID")

        return self.repository.get_by_section(section_id)

    def get_all_assessments(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        self._validate_pagination(limit, offset)

        return self.repository.get_all(
            limit=limit,
            offset=offset,
        )

    def get_department_assessments(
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

    def create_assessment(
        self,
        data: dict[str, Any],
        actor_user_id: int,
    ) -> dict[str, Any]:
        if actor_user_id < 1:
            raise ValueError("Invalid actor ID")

        section_id = data["section_id"]

        self.connection.execute("BEGIN IMMEDIATE")

        try:
            total_weight = self.repository.get_section_weight_sum(
                section_id
            )

            if total_weight + data["weight_percent"] > 100.000001:
                raise ValueError(
                    "Total assessment weight cannot exceed 100 percent"
                )

            assessment_id = self.repository.create(
                section_id=section_id,
                title=data["title"],
                assessment_type=data["assessment_type"],
                weight_percent=data["weight_percent"],
                max_score=data["max_score"],
                due_at=data.get("due_at"),
            )

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="assessment_created",
                entity_type="assessment",
                entity_id=assessment_id,
                details=json.dumps(data, ensure_ascii=False),
            )

            self.connection.commit()

            return self.get_assessment_by_id(assessment_id)

        except sqlite3.IntegrityError as exc:
            self.connection.rollback()
            raise ValueError("Invalid assessment data") from exc

        except Exception:
            self.connection.rollback()
            raise

    def update_assessment(
        self,
        assessment_id: int,
        data: dict[str, Any],
        actor_user_id: int,
    ) -> dict[str, Any]:
        if assessment_id < 1 or actor_user_id < 1:
            raise ValueError("Invalid ID")

        self.connection.execute("BEGIN IMMEDIATE")

        try:
            assessment = self.get_assessment_by_id(assessment_id)

            total_weight = self.repository.get_section_weight_sum(
                assessment["section_id"],
                exclude_assessment_id=assessment_id,
            )

            new_weight = data.get(
                "weight_percent",
                assessment["weight_percent"],
            )

            if total_weight + new_weight > 100.000001:
                raise ValueError(
                    "Total assessment weight cannot exceed 100 percent"
                )

            self.repository.update(assessment_id, data)

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="assessment_updated",
                entity_type="assessment",
                entity_id=assessment_id,
                details=json.dumps(data, ensure_ascii=False),
            )

            self.connection.commit()

            return self.get_assessment_by_id(assessment_id)

        except Exception:
            self.connection.rollback()
            raise

    def delete_assessment(
        self,
        assessment_id: int,
        actor_user_id: int,
    ) -> None:
        if assessment_id < 1 or actor_user_id < 1:
            raise ValueError("Invalid ID")

        self.connection.execute("BEGIN IMMEDIATE")

        try:
            assessment = self.get_assessment_by_id(assessment_id)

            if self.repository.has_grades(assessment_id):
                raise ValueError(
                    "Cannot delete an assessment that already has grades"
                )

            deleted = self.repository.delete(assessment_id)

            if not deleted:
                raise ValueError("Assessment could not be deleted")

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="assessment_deleted",
                entity_type="assessment",
                entity_id=assessment_id,
                details=json.dumps(
                    {
                        "section_id": assessment["section_id"],
                        "title": assessment["title"],
                    },
                    ensure_ascii=False,
                ),
            )

            self.connection.commit()

        except Exception:
            self.connection.rollback()
            raise

    @staticmethod
    def _validate_pagination(
        limit: int,
        offset: int,
    ) -> None:
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        if offset < 0:
            raise ValueError("Offset cannot be negative")
