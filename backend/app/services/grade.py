
import json
import sqlite3
from typing import Any

from app.repositories.grade import GradeRepository
from app.repositories.audit_log import AuditLogRepository


class GradeService:

    def __init__(
        self,
        repository: GradeRepository,
        audit_repository: AuditLogRepository,
    ):
        self.repository = repository
        self.audit_repository = audit_repository
        self.connection = repository.connection

    def get_grade_by_id(
        self,
        grade_id: int,
    ) -> dict[str, Any]:
        if grade_id < 1:
            raise ValueError("Invalid grade ID")

        grade = self.repository.get_by_id(grade_id)

        if grade is None:
            raise ValueError("Grade not found")

        return grade

    def get_enrollment_grades(
        self,
        enrollment_id: int,
    ) -> list[dict[str, Any]]:
        if enrollment_id < 1:
            raise ValueError("Invalid enrollment ID")

        return self.repository.get_by_enrollment(enrollment_id)

    def get_student_grades(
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

    def get_student_grades_by_department(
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

        return self.repository.get_by_student_and_department(
            student_id=student_id,
            department_id=department_id,
            limit=limit,
            offset=offset,
        )

    def get_section_grades(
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

    def create_grade(
        self,
        enrollment_id: int,
        assessment_id: int,
        section_id: int,
        score: float,
        feedback: str | None,
        actor_user_id: int,
    ) -> dict[str, Any]:
        if min(enrollment_id, assessment_id, section_id, actor_user_id) < 1:
            raise ValueError("IDs must be positive")

        if score is None or score < 0:
            raise ValueError("Score must be zero or greater")

        self.connection.execute("BEGIN IMMEDIATE")

        try:
            assessment = self.repository.get_assessment_for_section(
                assessment_id,
                section_id,
            )

            if assessment is None:
                raise ValueError("Assessment does not belong to this section")

            enrollment = self.repository.get_enrollment_for_section(
                enrollment_id,
                section_id,
            )

            if enrollment is None:
                raise ValueError("Enrollment does not belong to this section")

            if enrollment["status"] != "enrolled":
                raise ValueError("Student is not actively enrolled")

            if score > assessment["max_score"]:
                raise ValueError(
                    "Score must be between zero and assessment maximum score"
                )

            grade_id = self.repository.create(
                enrollment_id=enrollment_id,
                assessment_id=assessment_id,
                section_id=section_id,
                score=score,
                feedback=feedback,
            )

            self._recalculate_final_score(enrollment_id)

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="grade_created",
                entity_type="grade",
                entity_id=grade_id,
                details=json.dumps(
                    {
                        "enrollment_id": enrollment_id,
                        "assessment_id": assessment_id,
                        "score": score,
                    },
                    ensure_ascii=False,
                ),
            )

            self.connection.commit()

            return self.get_grade_by_id(grade_id)

        except sqlite3.IntegrityError as exc:
            self.connection.rollback()
            raise ValueError(
                "A grade already exists for this enrollment and assessment"
            ) from exc

        except Exception:
            self.connection.rollback()
            raise

    def update_grade(
        self,
        grade_id: int,
        data: dict[str, Any],
        actor_user_id: int,
    ) -> dict[str, Any]:
        if grade_id < 1 or actor_user_id < 1:
            raise ValueError("Invalid ID")

        if not data:
            raise ValueError("No fields provided for update")

        if "score" in data and data["score"] is None:
            raise ValueError("Score cannot be null")

        self.connection.execute("BEGIN IMMEDIATE")

        try:
            grade = self.repository.get_by_id(grade_id)

            if grade is None:
                raise ValueError("Grade not found")

            if "score" in data:
                if data["score"] < 0 or data["score"] > grade["max_score"]:
                    raise ValueError(
                        "Score must be between zero and assessment maximum score"
                    )

            self.repository.update(grade_id, data)

            self._recalculate_final_score(grade["enrollment_id"])

            self.audit_repository.create(
                actor_user_id=actor_user_id,
                action="grade_updated",
                entity_type="grade",
                entity_id=grade_id,
                details=json.dumps(data, ensure_ascii=False),
            )

            self.connection.commit()

            return self.get_grade_by_id(grade_id)

        except Exception:
            self.connection.rollback()
            raise

    def _recalculate_final_score(
        self,
        enrollment_id: int,
    ) -> None:
        data = self.repository.get_enrollment_final_grade_data(
            enrollment_id
        )

        if data is None:
            raise ValueError("Enrollment not found")

        total_weight = float(data["total_weight"])
        assessment_count = int(data["assessment_count"])
        graded_count = int(data["graded_count"])

        if assessment_count == 0 or abs(total_weight - 100) > 0.000001:
            self.repository.update_enrollment_final_score(
                enrollment_id,
                None,
                None,
            )
            return

        if graded_count != assessment_count:
            self.repository.update_enrollment_final_score(
                enrollment_id,
                None,
                None,
            )
            return

        final_score = round(float(data["calculated_score"]), 2)

        status = "completed"

        self.repository.update_enrollment_final_score(
            enrollment_id,
            final_score,
            status,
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
