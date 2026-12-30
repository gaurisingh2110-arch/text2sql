"""Ask your database questions in English.

    python ask.py
    python ask.py --provider gemini
"""
import argparse

from app import llm
from app.engine import ask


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
            result = ask(question, provider)
        except Exception as error:
            print(f"Error: {type(error).__name__}: {str(error)[:300]}")
            continue

        answer = result.answer
        print(f"\n{answer.explanation}")
        for assumption in answer.assumptions:
            print(f"  assumed: {assumption}")
        if answer.can_answer:
            print(f"\nSQL:\n{answer.sql}\n")
            print_table(result.columns, result.rows)


if __name__ == "__main__":
    main()
