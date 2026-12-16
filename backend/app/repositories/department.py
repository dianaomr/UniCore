
from typing import Any

from app.repositories.base import BaseRepository


class DepartmentRepository(BaseRepository):

    def get_by_manager_user_id(
        self,
        user_id: int,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                id,
                parent_department_id,
                manager_user_id,
                code,
                name_fa,
                name_en
            FROM departments
            WHERE manager_user_id = ?
        """

        return self.fetch_one(query, (user_id,))
