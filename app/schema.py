"""Read the database schema and turn it into text an LLM can understand."""
import psycopg
from psycopg import sql

from app import config
from app.db import run_query

COLUMNS = """
SELECT c.relname,
       obj_description(c.oid, 'pg_class'),
       a.attname,
       format_type(a.atttypid, a.atttypmod),
       col_description(c.oid, a.attnum)
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_attribute a ON a.attrelid = c.oid
WHERE n.nspname = 'public' AND c.relkind = 'r'
  AND a.attnum > 0 AND NOT a.attisdropped
ORDER BY c.relname, a.attnum
"""

FOREIGN_KEYS = """
SELECT conrelid::regclass::text, pg_get_constraintdef(oid)
FROM pg_constraint
WHERE contype = 'f' AND connamespace = 'public'::regnamespace
ORDER BY 1, 2
"""

# Text columns with this many distinct values or fewer are listed in full,
# so the model writes 'delivered' and not 'Delivered' or 'complete'.
MAX_SAMPLE_VALUES = 15


def _distinct_values(table: str, column: str) -> list[str]:
    query = sql.SQL("SELECT DISTINCT {c} FROM {t} ORDER BY 1 LIMIT {n}").format(
        c=sql.Identifier(column),
        t=sql.Identifier(table),
        n=sql.Literal(MAX_SAMPLE_VALUES + 1),
    )
    with psycopg.connect(config.require("DATABASE_URL")) as conn:
        values = [row[0] for row in conn.execute(query).fetchall()]
    return values if len(values) <= MAX_SAMPLE_VALUES else []


def get_schema_text() -> str:
    _, columns = run_query(COLUMNS)
    _, foreign_keys = run_query(FOREIGN_KEYS)

    lines: list[str] = []
    current = None
    for table, table_note, column, col_type, col_note in columns:
        if table != current:
            current = table
            lines.append(f"\nTABLE {table}" + (f"  -- {table_note}" if table_note else ""))
        line = f"  {column} {col_type}"
        notes = [col_note] if col_note else []
        if col_type == "text":
            values = _distinct_values(table, column)
            if values:
                notes.append("values: " + ", ".join(values))
        if notes:
            line += "  -- " + "; ".join(notes)
        lines.append(line)

    lines.append("\nRELATIONSHIPS")
    lines.extend(f"  {table}: {definition}" for table, definition in foreign_keys)
    return "\n".join(lines).strip()
