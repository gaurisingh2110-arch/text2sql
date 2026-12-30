"""Ask your database questions in English.

    python ask.py
    python ask.py --provider gemini
"""
import argparse

from app import llm
from app.engine import Result, ask
from app.models import Clarification


def print_table(columns: list[str], rows: list[tuple]) -> None:
    if not rows:
        print("(no rows)")
        return
    cells = [[str(value) for value in row] for row in rows]
    widths = [max(len(c), *(len(r[i]) for r in cells)) for i, c in enumerate(columns)]
    print(" | ".join(c.ljust(w) for c, w in zip(columns, widths)))
    print("-+-".join("-" * w for w in widths))
    for row in cells:
        print(" | ".join(v.ljust(w) for v, w in zip(row, widths)))


def get_reply(item: Clarification) -> str:
    """Show the options. The user types a number or their own answer."""
    print(f"\n? {item.question}")
    for number, option in enumerate(item.options, 1):
        print(f"  {number}. {option}")
    while True:
        reply = input("Your choice> ").strip()
        if reply.isdigit() and 1 <= int(reply) <= len(item.options):
            return item.options[int(reply) - 1]
        if reply and not reply.isdigit():
            return reply
        print("Type one of the numbers, or your own answer.")


def converse(question: str, provider: str) -> Result:
    answers: list[tuple[str, str]] = []
    rounds = 0
    while True:
        result = ask(question, provider, answers, rounds)
        if result.answer.status != "needs_clarification" or rounds > 2:
            return result
        answers += [(item.question, get_reply(item)) for item in result.answer.clarifications]
        rounds += 1


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", choices=list(llm.DEFAULT_MODELS), default="groq")
    provider = parser.parse_args().provider

    print(f"Using {provider}. Type a question, or 'exit' to quit.")
    while True:
        question = input("\nAsk> ").strip()
        if question.lower() in ("exit", "quit"):
            break
        if not question:
            continue
        try:
            result = converse(question, provider)
        except Exception as error:
            print(f"Error: {type(error).__name__}: {str(error)[:300]}")
            continue

        answer = result.answer
        print(f"\n{answer.explanation}")
        for assumption in answer.assumptions:
            print(f"  assumed: {assumption}")
        if result.fixes:
            print(f"  (the query was corrected {result.fixes} time(s))")
        if answer.status == "ready":
            print(f"\nSQL:\n{answer.sql}\n")
            print_table(result.columns, result.rows)


if __name__ == "__main__":
    main()
