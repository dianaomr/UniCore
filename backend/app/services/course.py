
from typing import Any

from app.repositories.course import CourseRepository

class CourseService:

    def __init__(self, repository: CourseRepository):
        self.repository = repository

    def get_course_by_id(
        self,
        course_id: int,
    ) -> dict[str, Any]:
        if course_id < 1:
            raise ValueError("Invalid course ID")

        course = self.repository.get_by_id(course_id)

        if course is None:
            raise ValueError("Course not found")

        return course

    def get_course_by_code(
        self,
        course_code: str,
    ) -> dict[str, Any]:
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
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        if offset < 0:
            raise ValueError("Offset cannot be negative")

        return self.repository.get_all(
            limit=limit,
            offset=offset,
        )

    def get_courses_by_department(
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

    def ensure_course_is_active(
        self,
        course_id: int,
    ) -> dict[str, Any]:
        course = self.get_course_by_id(course_id)

        if not course["is_active"]:
            raise ValueError("Course is inactive")

        return course