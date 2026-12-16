

from typing import Any

from app.repositories.enrollment_request import EnrollmentRequestRepository


class EnrollmentRequestService:

    def __init__(self, repository: EnrollmentRequestRepository):
        self.repository = repository

    def get_request_by_id(
        self,
        request_id: int,
    ) -> dict[str, Any]:
        if request_id < 1:
            raise ValueError("Invalid request ID")

        request = self.repository.get_by_id(request_id)

        if request is None:
            raise ValueError("Enrollment request not found")

        return request

    def get_student_requests(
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

    def get_student_requests_by_department(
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

    def get_pending_requests(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        self._validate_pagination(limit, offset)

        return self.repository.get_pending(
            limit=limit,
            offset=offset,
        )

    def get_pending_requests_by_department(
        self,
        department_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if department_id < 1:
            raise ValueError("Invalid department ID")

        self._validate_pagination(limit, offset)

        return self.repository.get_pending_by_department(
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
