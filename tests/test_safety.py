import pytest

from app.safety import UnsafeSQLError, validate_sql

SAFE = [
    "SELECT * FROM customers;",
    "WITH t AS (SELECT customer_id, COUNT(*) n FROM orders GROUP BY 1) SELECT * FROM t",
    "SELECT city FROM customers UNION SELECT shipping_city FROM orders",
    "SELECT date_trunc('month', ordered_at), SUM(1) FROM orders GROUP BY 1",
]

UNSAFE = [
    "DELETE FROM orders",
    "SELECT 1; DROP TABLE orders",
    "WITH d AS (DELETE FROM orders RETURNING *) SELECT * FROM d",
    "SELECT * INTO copy FROM orders",
    "SELECT * FROM orders FOR UPDATE",
    "SELECT * FROM pg_roles",
    "SELECT * FROM information_schema.tables",
    "SELECT pg_sleep(10)",
    "SELECT set_config('default_transaction_read_only', 'off', false)",
    "not sql at all (",
]


@pytest.mark.parametrize("query", SAFE)
def test_safe_queries_pass(query):
    assert validate_sql(query)


@pytest.mark.parametrize("query", UNSAFE)
def test_unsafe_queries_are_blocked(query):
    with pytest.raises(UnsafeSQLError):
        validate_sql(query)
