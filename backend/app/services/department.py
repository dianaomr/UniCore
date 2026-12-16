
from typing import Any

from app.repositories.department import DepartmentRepository


class DepartmentService:

    def __init__(self, repository: DepartmentRepository):
        self.repository = repository

    def get_department_by_manager_user_id(
        self,
        user_id: int,
    ) -> dict[str, Any]:
        department = self.repository.get_by_manager_user_id(user_id)

        if department is None:
            raise ValueError("Department not found for this manager")

        return department
