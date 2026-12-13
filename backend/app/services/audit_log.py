
class AuditLogService:
    def __init__(self, audit_log_repository):
        self.audit_log_repository = audit_log_repository

    def get_log_by_id(self, log_id: int):
        if log_id <= 0:
            raise ValueError("Log ID must be positive.")

        log = self.audit_log_repository.get_by_id(log_id)

        if log is None:
            raise ValueError("Audit log not found.")

        return log

    def get_all_logs(self, limit: int = 100, offset: int = 0):
        self._validate_pagination(limit, offset)
        return self.audit_log_repository.get_all(
            limit=limit,
            offset=offset,
        )

    def get_logs_by_entity(self, entity_type: str, entity_id: int):
        if not entity_type or not entity_type.strip():
            raise ValueError("Entity type is required.")

        if entity_id <= 0:
            raise ValueError("Entity ID must be positive.")

        return self.audit_log_repository.get_by_entity(
            entity_type.strip(),
            entity_id,
        )

    def get_logs_by_actor(
        self,
        actor_user_id: int,
        limit: int = 100,
        offset: int = 0,
    ):
        if actor_user_id <= 0:
            raise ValueError("Actor user ID must be positive.")

        self._validate_pagination(limit, offset)

        return self.audit_log_repository.get_by_actor(
            actor_user_id,
            limit=limit,
            offset=offset,
        )

    @staticmethod
    def _validate_pagination(limit: int, offset: int):
        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        if offset < 0:
            raise ValueError("Offset cannot be negative.")
