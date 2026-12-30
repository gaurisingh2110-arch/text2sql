"""Check generated SQL before it reaches the database."""
import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

ALLOWED_TABLES = {"customers", "products", "orders", "order_items"}
FORBIDDEN_NODES = (
    exp.Insert, exp.Update, exp.Delete, exp.Merge, exp.Create,
    exp.Drop, exp.Alter, exp.Command, exp.Into, exp.Lock,
)
FORBIDDEN_FUNCTION_PREFIXES = ("pg_", "set_config", "dblink", "lo_", "query_to_xml")


class UnsafeSQLError(Exception):
    pass


def validate_sql(query: str) -> str:
    """Return the query if it is a single safe SELECT, otherwise raise."""
    try:
        statements = [s for s in sqlglot.parse(query, read="postgres") if s is not None]
    except SqlglotError as error:
        raise UnsafeSQLError(f"Could not parse the SQL: {error}") from error

    if len(statements) != 1:
        raise UnsafeSQLError("Exactly one statement is allowed")
    tree = statements[0]
    if not isinstance(tree, exp.Query):
        raise UnsafeSQLError("Only SELECT queries are allowed")
    if any(tree.find_all(*FORBIDDEN_NODES)):
        raise UnsafeSQLError("The query tries to change or lock data")

    temporary_names = {cte.alias_or_name for cte in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        if table.db not in ("", "public"):
            raise UnsafeSQLError(f"Schema not allowed: {table.db}")
        # A function used in FROM has no name here; it is checked below.
        if table.name and table.name not in ALLOWED_TABLES | temporary_names:
            raise UnsafeSQLError(f"Table not allowed: {table.name}")

    for function in tree.find_all(exp.Func):
        name = (function.name if isinstance(function, exp.Anonymous) else function.sql_name()).lower()
        if name.startswith(FORBIDDEN_FUNCTION_PREFIXES):
            raise UnsafeSQLError(f"Function not allowed: {name}")

    return query.strip().rstrip(";")
