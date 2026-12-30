"""The exact shape we require from the LLM (structured output)."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Clarification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(description="One short question about one unclear point")
    options: list[str] = Field(description="2 to 4 possible answers in plain English")


class SQLAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ready", "needs_clarification", "cannot_answer"]
    clarifications: list[Clarification] = Field(description="Filled only when status is needs_clarification")
    sql: str = Field(description="One PostgreSQL SELECT query when status is ready, otherwise empty")
    explanation: str = Field(description="One plain-English sentence on what will be returned, or why it cannot be")
    assumptions: list[str] = Field(description="Minor choices made that the user did not state")
