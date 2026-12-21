
from typing import Any

from app.repositories.course_section import CourseSectionRepository
from app.repositories.enrollment import EnrollmentRepository


class CourseSectionService:

    def __init__(
        self,
        repository: CourseSectionRepository,
        enrollment_repository: EnrollmentRepository,
    ):
        self.repository = repository
        self.enrollment_repository = enrollment_repository

    def get_section_by_id(
        self,
        section_id: int,
    ) -> dict[str, Any]:
        if section_id < 1:
            raise ValueError("Invalid section ID")

        section = self.repository.get_by_id(section_id)

        if section is None:
            raise ValueError("Course section not found")

        return section

    def get_sections_by_course_and_term(
        self,
        course_id: int,
        term_id: int,
    ) -> list[dict[str, Any]]:
        if course_id < 1 or term_id < 1:
            raise ValueError("Invalid course or term ID")

        return self.repository.get_by_course_and_term(
            course_id=course_id,
            term_id=term_id,
        )

    def get_all_sections(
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


    def get_sections_by_department(
        self,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if department_id < 1:
            raise ValueError("Invalid department ID")

        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        if offset < 0:
            raise ValueError("Offset cannot be negative")

        return self.repository.get_by_department(
            department_id=department_id,
            limit=limit,
            offset=offset,
        )

    def get_sections_by_instructor(
        self,
        instructor_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if instructor_id < 1:
            raise ValueError("Invalid instructor ID")
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")
        if offset < 0:
            raise ValueError("Offset cannot be negative")

        return self.repository.get_by_instructor(
            instructor_id=instructor_id,
            limit=limit,
            offset=offset,
        )

    def ensure_section_is_open(
        self,
        section_id: int,
    ) -> dict[str, Any]:
        section = self.get_section_by_id(section_id)

        if section["status"] != "open":
            raise ValueError("Course section is not open")

        return section

    def ensure_section_has_capacity(
        self,
        section_id: int,
    ) -> dict[str, Any]:
        section = self.ensure_section_is_open(section_id)

        enrolled_count = (
            self.enrollment_repository.count_enrolled_by_section(
                section_id
            )
        )

        if enrolled_count >= section["capacity"]:
            raise ValueError("Course section is full")

        return section

    def ensure_section_belongs_to_instructor(
        self,
        section_id: int,
        instructor_id: int,
    ) -> dict[str, Any]:
        section = self.get_section_by_id(section_id)

        if section["instructor_id"] != instructor_id:
            raise PermissionError(
                "You do not have access to this course section"
            )

        return section