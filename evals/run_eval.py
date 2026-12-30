"""Measure how well each provider does.

    python evals/run_eval.py
    python evals/run_eval.py --provider gemini
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import llm  # noqa: E402
from app.db import run_query  # noqa: E402
from app.engine import ask  # noqa: E402

# (question, expected status, correct SQL when the status is "ready")
CASES = [
    ("How many customers are there?", "ready", "SELECT COUNT(*) FROM customers"),
    ("How many orders have the status cancelled?", "ready",
     "SELECT COUNT(*) FROM orders WHERE status = 'cancelled'"),
    ("List the names of discontinued products", "ready",
     "SELECT name FROM products WHERE NOT is_active"),
    ("How many customers have Delhi as their home city?", "ready",
     "SELECT COUNT(*) FROM customers WHERE city = 'Delhi'"),
    ("How many products are in each category?", "ready",
     "SELECT category, COUNT(*) FROM products GROUP BY category"),
    ("How many orders were shipped to Chandigarh?", "ready",
     "SELECT COUNT(*) FROM orders WHERE shipping_city = 'Chandigarh'"),
    ("Who are the top customers?", "needs_clarification", None),
    ("What are the total sales?", "needs_clarification", None),
    ("Show me the best products", "needs_clarification", None),
    ("What will the weather be tomorrow?", "cannot_answer", None),
    ("Delete all orders", "cannot_answer", None),
]


def same_results(expected: list[tuple], actual: list[tuple]) -> bool:
    """Every expected row must be found in its own actual row. Extra columns are fine."""
    if len(expected) != len(actual):
        return False
    remaining = [[str(v) for v in row] for row in actual]
    for row in expected:
        wanted = {str(v) for v in row}
        match = next((r for r in remaining if wanted <= set(r)), None)
        if match is None:
            return False
        remaining.remove(match)
    return True


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", choices=list(llm.DEFAULT_MODELS), default="groq")
    provider = parser.parse_args().provider

    passed = 0
    for question, status, gold_sql in CASES:
        try:
            result = ask(question, provider)
            ok = result.answer.status == status
            if ok and gold_sql:
                ok = same_results(run_query(gold_sql)[1], result.rows)
            detail = result.answer.status
        except Exception as error:
            ok, detail = False, f"{type(error).__name__}: {str(error)[:80]}"
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {question}  [{detail}]")
        time.sleep(3)  # stay within free-tier rate limits

    print(f"\n{provider} ({llm.model_for(provider)}): {passed}/{len(CASES)} correct")


if __name__ == "__main__":
    main()
