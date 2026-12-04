import sqlite3

from fastapi import APIRouter, HTTPException

from app.database.connection import get_connection

router = APIRouter()


@router.get("/health", tags=["Health"])
def health_check():
    connection = None

    try:
        connection = get_connection()
        connection.execute("SELECT 1")

        return {
            "status": "ok",
            "database": "connected",
        }

    except (sqlite3.Error, OSError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        ) from exc

    finally:
        if connection is not None:
            connection.close()