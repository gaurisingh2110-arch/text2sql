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

## Progress

- [x] Day 1: schema, seed data, read-only role
- [ ] Day 2: database layer and schema introspection
- [ ] Day 3: Gemini, Groq and OpenAI provider layer
- [ ] Day 4: structured outputs and first text-to-SQL prompt
- [ ] Day 5: SQL validation and safe execution
- [ ] Day 6: ambiguity detection
- [ ] Day 7: clarification conversation loop
- [ ] Day 8: self-correction on SQL errors
- [ ] Day 9: evaluation set and provider comparison
- [ ] Day 10: web UI
- [ ] Day 11: tests and polish
