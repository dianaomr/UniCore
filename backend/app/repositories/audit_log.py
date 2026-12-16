
from typing import Any

from app.repositories.base import BaseRepository


class AuditLogRepository(BaseRepository):

    def get_by_id(self, log_id: int) -> dict[str, Any] | None:
        query = """
            SELECT
                al.id,
                al.actor_user_id,
                al.action,
                al.entity_type,
                al.entity_id,
                al.details,
                al.created_at,
                u.full_name AS actor_name
            FROM audit_logs AS al
            LEFT JOIN users AS u ON u.id = al.actor_user_id
            WHERE al.id = ?
        """
        return self.fetch_one(query, (log_id,))

    def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                al.id,
                al.actor_user_id,
                al.action,
                al.entity_type,
                al.entity_id,
                al.details,
                al.created_at,
                u.full_name AS actor_name
            FROM audit_logs AS al
            LEFT JOIN users AS u ON u.id = al.actor_user_id
            ORDER BY al.created_at DESC, al.id DESC
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(query, (limit, offset))

    def get_by_entity(
        self,
        entity_type: str,
        entity_id: int,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                al.id,
                al.actor_user_id,
                al.action,
                al.entity_type,
                al.entity_id,
                al.details,
                al.created_at,
                u.full_name AS actor_name
            FROM audit_logs AS al
            LEFT JOIN users AS u ON u.id = al.actor_user_id
            WHERE al.entity_type = ?
              AND al.entity_id = ?
            ORDER BY al.created_at DESC, al.id DESC
        """
        return self.fetch_all(query, (entity_type, entity_id))

    def get_by_actor(
        self,
        actor_user_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = """
            SELECT
                al.id,
                al.actor_user_id,
                al.action,
                al.entity_type,
                al.entity_id,
                al.details,
                al.created_at,
                u.full_name AS actor_name
            FROM audit_logs AS al
            LEFT JOIN users AS u ON u.id = al.actor_user_id
            WHERE al.actor_user_id = ?
            ORDER BY al.created_at DESC, al.id DESC
            LIMIT ? OFFSET ?
        """
        return self.fetch_all(
            query,
            (actor_user_id, limit, offset),
        )


    def create(
        self,
        actor_user_id: int,
        action: str,
        entity_type: str,
        entity_id: int,
        details: str | None = None,
    ) -> int:
        cursor = self.execute(
            """
            INSERT INTO audit_logs (
                actor_user_id,
                action,
                entity_type,
                entity_id,
                details
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                actor_user_id,
                action,
                entity_type,
                entity_id,
                details,
            ),
        )
        return cursor.lastrowid
