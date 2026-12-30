"""The pipeline: question -> clarify? -> SQL -> safety check -> database -> fix if it failed."""
from dataclasses import dataclass, field

import psycopg

from app import llm
from app.db import run_query
from app.models import SQLAnswer
from app.prompts import build_system_prompt, build_user_prompt
from app.safety import UnsafeSQLError, validate_sql
from app.schema import get_schema_text

MAX_ROWS = 100
MAX_CLARIFY_ROUNDS = 2
MAX_FIXES = 2


@dataclass
class Result:
    answer: SQLAnswer
    columns: list[str] = field(default_factory=list)
    rows: list[tuple] = field(default_factory=list)
    fixes: int = 0


def ask(question: str, provider: str = "groq", answers: list[tuple[str, str]] | None = None, rounds: int = 0) -> Result:
    """One step of the conversation.

    If the result's status is needs_clarification, collect the user's replies
    and call again with them in `answers` and `rounds` increased by one.
    """
    answers = answers or []
    system = build_system_prompt(get_schema_text())
    must_answer = rounds >= MAX_CLARIFY_ROUNDS
    failed_sql = error = ""

    for attempt in range(MAX_FIXES + 1):
        prompt = build_user_prompt(question, answers, must_answer, failed_sql, error)
        answer = llm.generate_structured(provider, system, prompt, SQLAnswer)

        if answer.status != "ready":
            return Result(answer, fixes=attempt)
        try:
            columns, rows = run_query(validate_sql(answer.sql), max_rows=MAX_ROWS)
            return Result(answer, columns, rows, fixes=attempt)
        except (UnsafeSQLError, psycopg.ProgrammingError, psycopg.DataError) as problem:
            if attempt == MAX_FIXES:
                raise
            failed_sql, error = answer.sql, str(problem)
