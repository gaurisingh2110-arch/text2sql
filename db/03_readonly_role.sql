-- LLM-generated SQL must never be able to change data. This role can only read.
-- The password is for local development only.

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'text2sql_reader') THEN
        CREATE ROLE text2sql_reader LOGIN PASSWORD 'reader_pass';
    END IF;
END $$;

GRANT USAGE ON SCHEMA public TO text2sql_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO text2sql_reader;
ALTER ROLE text2sql_reader SET default_transaction_read_only = on;
ALTER ROLE text2sql_reader SET statement_timeout = '5s';
