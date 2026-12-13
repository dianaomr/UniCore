
from typing import Any

from app.repositories.assessment import AssessmentRepository


class AssessmentService:

    def __init__(self, repository: AssessmentRepository):
        self.repository = repository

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
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        if offset < 0:
            raise ValueError("Offset cannot be negative")

        return self.repository.get_all(
            limit=limit,
            offset=offset,
        )
