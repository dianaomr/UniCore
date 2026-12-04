import sqlite3
from pathlib import Path
from typing import Generator

from app.core.config import settings


BACKEND_DIR = Path(__file__).resolve().parents[2]


def get_database_path() -> Path:
    database_path = Path(settings.database_path)

    if not database_path.is_absolute():
        database_path = BACKEND_DIR / database_path

    return database_path.resolve()


def get_connection() -> sqlite3.Connection:
    database_path = get_database_path()

    if not database_path.is_file():
        raise FileNotFoundError(
            f"Database file not found: {database_path}"
        )

    connection = sqlite3.connect(
        database_path,
        timeout=10,
        check_same_thread=False,
    )

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 10000")

    return connection


def get_db() -> Generator[sqlite3.Connection, None, None]:
    connection = get_connection()

    try:
        yield connection
    finally:
        connection.close()