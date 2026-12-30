"""The pipeline: question -> LLM -> safety check -> database."""
from dataclasses import dataclass, field

from app import llm
from app.db import run_query
from app.models import SQLAnswer
from app.prompts import build_system_prompt
from app.safety import validate_sql
from app.schema import get_schema_text

MAX_ROWS = 100


@dataclass
class Result:
    answer: SQLAnswer
    columns: list[str] = field(default_factory=list)
    rows: list[tuple] = field(default_factory=list)


def ask(question: str, provider: str = "groq") -> Result:
    system = build_system_prompt(get_schema_text())
    answer = llm.generate_structured(provider, system, question, SQLAnswer)
    if not answer.can_answer:
        return Result(answer)
    columns, rows = run_query(validate_sql(answer.sql), max_rows=MAX_ROWS)
    return Result(answer, columns, rows)
