
import json
from typing import Any

from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):

    def _parse_roles(
        self,
        user: dict[str, Any] | None,
    ) -> dict[str, Any] | None:
        if user is None:
            return None

        user["roles"] = json.loads(user["roles"])
        return user

    def get_by_id(self, user_id: int) -> dict[str, Any] | None:
        query = """
            SELECT
                u.id,
                u.email,
                u.full_name,
                u.phone,
                u.preferred_locale,
                u.is_active,
                u.created_at,
                u.updated_at,
                COALESCE(
                    (
                        SELECT json_group_array(r.code)
                        FROM user_roles AS ur
                        JOIN roles AS r ON r.id = ur.role_id
                        WHERE ur.user_id = u.id
                    ),
                    '[]'
                ) AS roles
            FROM users AS u
            WHERE u.id = ?
        """
        user = self.fetch_one(query, (user_id,))
        return self._parse_roles(user)

    def get_by_email(self, email: str) -> dict[str, Any] | None:
        query = """
            SELECT
                u.id,
                u.email,
                u.full_name,
                u.phone,
                u.preferred_locale,
                u.is_active,
                u.created_at,
                u.updated_at,
                COALESCE(
                    (
                        SELECT json_group_array(r.code)
                        FROM user_roles AS ur
                        JOIN roles AS r ON r.id = ur.role_id
                        WHERE ur.user_id = u.id
                    ),
                    '[]'
                ) AS roles
            FROM users AS u
            WHERE u.email = ? COLLATE NOCASE
        """
        user = self.fetch_one(query, (email,))
        return self._parse_roles(user)

    def get_by_email_for_auth(
        self,
        email: str,
    ) -> dict[str, Any] | None:
        query = """
            SELECT
                id,
                email,
                password_hash,
                full_name,
                is_active
            FROM users
            WHERE email = ? COLLATE NOCASE
        """
        return self.fetch_one(query, (email,))

    def get_roles_by_user_id(
        self,
        user_id: int,
    ) -> list[str]:
        query = """
            SELECT r.code
            FROM user_roles AS ur
            JOIN roles AS r ON r.id = ur.role_id
            WHERE ur.user_id = ?
            ORDER BY r.code
        """
        rows = self.fetch_all(query, (user_id,))
        return [row["code"] for row in rows]

    def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                u.id,
                u.email,
                u.full_name,
                u.phone,
                u.preferred_locale,
                u.is_active,
                u.created_at,
                u.updated_at,
                COALESCE(
                    (
                        SELECT json_group_array(r.code)
                        FROM user_roles AS ur
                        JOIN roles AS r ON r.id = ur.role_id
                        WHERE ur.user_id = u.id
                    ),
                    '[]'
                ) AS roles
            FROM users AS u
            ORDER BY u.id
            LIMIT ? OFFSET ?
        """
        users = self.fetch_all(query, (limit, offset))

        return [
            self._parse_roles(user)
            for user in users
        ]
