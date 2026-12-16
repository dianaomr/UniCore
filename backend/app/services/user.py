
from typing import Any

from app.repositories.user import UserRepository


class UserService:

    def __init__(self, repository: UserRepository):
        self.repository = repository

    def get_user_by_id(
        self,
        user_id: int,
    ) -> dict[str, Any]:
        user = self.repository.get_by_id(user_id)

        if user is None:
            raise ValueError("User not found")

        return user

    def get_user_by_email(
        self,
        email: str,
    ) -> dict[str, Any]:
        user = self.repository.get_by_email(email)

        if user is None:
            raise ValueError("User not found")

        return user

    def get_all_users(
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

    def ensure_user_is_active(
        self,
        user_id: int,
    ) -> dict[str, Any]:
        user = self.get_user_by_id(user_id)

        if not user["is_active"]:
            raise ValueError("User account is inactive")

        return user
    
    def get_user_roles(
        self,
        user_id: int,
    ) -> list[str]:
        return self.repository.get_roles_by_user_id(user_id)