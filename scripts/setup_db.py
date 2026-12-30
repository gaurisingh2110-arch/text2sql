"""Create the database (if missing), then load schema, seed data and the read-only role."""
import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo

ROOT = Path(__file__).resolve().parent.parent


def create_database_if_missing(url: str) -> None:
    name = conninfo_to_dict(url)["dbname"]
    with psycopg.connect(make_conninfo(url, dbname="postgres"), autocommit=True) as conn:
        exists = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (name,)
        ).fetchone()
        if not exists:
            conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
            print(f"Created database {name}")


def main() -> None:
    load_dotenv(ROOT / ".env")
    url = os.getenv("ADMIN_DATABASE_URL")
    if not url:
        sys.exit("ADMIN_DATABASE_URL is missing. Copy .env.example to .env first.")

    create_database_if_missing(url)

    with psycopg.connect(url) as conn:
        for path in sorted((ROOT / "db").glob("*.sql")):
            conn.execute(path.read_text(encoding="utf-8"))
            print(f"Ran {path.name}")

        for table in ("customers", "products", "orders", "order_items"):
            query = sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table))
            print(f"  {table}: {conn.execute(query).fetchone()[0]} rows")


if __name__ == "__main__":
    main()
