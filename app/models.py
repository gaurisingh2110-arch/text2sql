"""The exact shape we require from the LLM (structured output)."""
from pydantic import BaseModel, ConfigDict, Field


class SQLAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    can_answer: bool = Field(description="False if the tables cannot answer the question")
    sql: str = Field(description="One PostgreSQL SELECT query, or empty if can_answer is false")
    explanation: str = Field(description="One plain-English sentence on what the query returns, or why it cannot be answered")
    assumptions: list[str] = Field(description="Every choice made that the user did not state")
