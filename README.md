# Text-to-SQL with a Clarification Engine

Ask a question in English, get SQL and the results. When a question is
ambiguous, the system asks before it guesses.

**Stack:** Python, PostgreSQL, Gemini, Groq, OpenAI

## Setup

Requires Python 3.10+ and a running PostgreSQL server.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # Windows: copy .env.example .env
# edit .env: set your postgres password in ADMIN_DATABASE_URL
python scripts/setup_db.py
```

## Database

| Table | Holds |
|---|---|
| customers | shoppers and their home city |
| products | catalogue, category, list price |
| orders | status, dates, shipping city |
| order_items | quantity, price paid, discount |

## Built-in ambiguities

These are what the clarification engine has to catch.

| Question | What is unclear |
|---|---|
| "Top customers" | By amount spent or number of orders? |
| "Total sales" | Before or after discounts? Include cancelled and returned? |
| "Customers from Delhi" | Home city or shipping city? |
| "Recent orders" | Last 7 days, 30 days, or the latest 10? |
| "Best products" | By units sold or revenue? |

## Check the providers

Add your API keys to `.env`, then run:

```bash
python scripts/check_day2.py
```

## Ask a question

```bash
python ask.py                     # Groq
python ask.py --provider gemini
```

Generated SQL is checked before it runs: one SELECT only, known tables only,
and it runs as a read-only user. Test the checks with `pytest`.

## How clarification works

1. The model returns `ready`, `needs_clarification` or `cannot_answer`.
2. If unclear, you pick an option or type your own answer (at most two rounds).
3. If a query fails, the error goes back to the model to fix (at most two times).

## Progress (5-day build)

- [x] Day 1: schema, seed data, read-only role
- [x] Day 2: schema reader and Gemini, Groq, OpenAI provider layer
- [x] Day 3: structured outputs, text-to-SQL prompt, safe execution
- [x] Day 4: clarification engine and automatic error fixing
- [ ] Day 5: web UI, evaluation, tests and polish
