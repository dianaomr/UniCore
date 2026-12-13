
import sqlite3
from typing import Any, Mapping, Sequence


class BaseRepository:
    def __init__(self, connection: sqlite3.Connection):
        self.connection = connection

    def execute(
        self,
        query: str,
        parameters: Sequence[Any] | Mapping[str, Any] = (),
    ) -> sqlite3.Cursor:
        return self.connection.execute(query, parameters)

    def fetch_one(
        self,
        query: str,
        parameters: Sequence[Any] | Mapping[str, Any] = (),
    ) -> dict[str, Any] | None:
        row = self.execute(query, parameters).fetchone()
        return dict(row) if row is not None else None

    def fetch_all(
        self,
        query: str,
        parameters: Sequence[Any] | Mapping[str, Any] = (),
    ) -> list[dict[str, Any]]:
        rows = self.execute(query, parameters).fetchall()
        return [dict(row) for row in rows]
