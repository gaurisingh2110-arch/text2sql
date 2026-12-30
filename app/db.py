"""Database access. The app only ever uses the read-only connection."""
import psycopg

from app import config


def run_query(query: str, params: tuple | None = None) -> tuple[list[str], list[tuple]]:
    """Run a query and return (column names, rows)."""
    with psycopg.connect(config.require("DATABASE_URL")) as conn:
        cursor = conn.execute(query, params)
        columns = [col.name for col in cursor.description]
        return columns, cursor.fetchall()
