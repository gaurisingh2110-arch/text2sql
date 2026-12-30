"""Test the conversation logic with a pretend LLM, so no API key is needed."""
import psycopg
import pytest

from app import engine
from app.models import Clarification, SQLAnswer


def reply(status="ready", sql="SELECT full_name FROM customers", clarifications=()):
    return SQLAnswer(
        status=status, sql=sql, explanation="x", assumptions=[],
        clarifications=list(clarifications),
    )


@pytest.fixture
def fake(monkeypatch):
    state = {"replies": [], "prompts": [], "db_errors": []}

    def generate(provider, system, prompt, schema):
        state["prompts"].append(prompt)
        return state["replies"].pop(0)

    def run(query, max_rows=None):
        if state["db_errors"]:
            raise state["db_errors"].pop(0)
        return ["full_name"], [("Diya",)]

    monkeypatch.setattr(engine, "get_schema_text", lambda: "schema")
    monkeypatch.setattr(engine.llm, "generate_structured", generate)
    monkeypatch.setattr(engine, "run_query", run)
    return state


def test_ambiguous_question_does_not_touch_database(fake):
    question = Clarification(question="Top by what?", options=["Spend", "Orders"])
    fake["replies"] = [reply("needs_clarification", "", [question])]
    result = engine.ask("top customers")
    assert result.answer.status == "needs_clarification"
    assert result.rows == []


def test_answers_are_sent_back_to_the_model(fake):
    fake["replies"] = [reply()]
    engine.ask("top customers", answers=[("Top by what?", "Spend")], rounds=1)
    assert "Top by what? -> Spend" in fake["prompts"][0]


def test_stops_asking_after_the_limit(fake):
    fake["replies"] = [reply()]
    engine.ask("top customers", rounds=engine.MAX_CLARIFY_ROUNDS)
    assert "Do not ask anything else" in fake["prompts"][0]


def test_database_error_is_fed_back_and_fixed(fake):
    fake["replies"] = [reply(sql="SELECT nme FROM customers"), reply()]
    fake["db_errors"] = [psycopg.errors.UndefinedColumn('column "nme" does not exist')]
    result = engine.ask("names")
    assert result.fixes == 1
    assert 'column "nme" does not exist' in fake["prompts"][1]


def test_unsafe_sql_is_never_run(fake):
    fake["replies"] = [reply(sql="DELETE FROM orders")] * 3
    with pytest.raises(engine.UnsafeSQLError):
        engine.ask("delete orders")
