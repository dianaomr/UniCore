
from typing import Any

from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):

    def get_by_id(self, user_id: int) -> dict[str, Any] | None:
        query = """
            SELECT
                id,
                email,
                full_name,
                phone,
                preferred_locale,
                is_active,
                created_at,
                updated_at
            FROM users
            WHERE id = ?
        """
        return self.fetch_one(query, (user_id,))

    def get_by_email(self, email: str) -> dict[str, Any] | None:
        query = """
            SELECT
                id,
                email,
                full_name,
                phone,
                preferred_locale,
                is_active,
                created_at,
                updated_at
            FROM users
            WHERE email = ? COLLATE NOCASE
        """
        return self.fetch_one(query, (email,))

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

    def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                id,
                email,
                full_name,
                phone,
                preferred_locale,
                is_active,
                created_at,
                updated_at
            FROM users
            ORDER BY id
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (limit, offset))
