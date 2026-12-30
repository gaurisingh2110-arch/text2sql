"""Database access. The app only ever uses the read-only connection."""
import psycopg

from app import config


def run_query(query: str, max_rows: int | None = None) -> tuple[list[str], list[tuple]]:
    """Run a query and return (column names, rows)."""
    with psycopg.connect(config.require("DATABASE_URL")) as conn:
        cursor = conn.execute(query)
        columns = [col.name for col in cursor.description]
        rows = cursor.fetchall() if max_rows is None else cursor.fetchmany(max_rows)
        return columns, rows
