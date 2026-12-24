# pgcheck

A small pre-maintenance check for PostgreSQL. It answers one question: is it safe to start maintenance right now?

## What it does

The script looks for active queries that have been running for more than 5 minutes.

| Exit code | Meaning |
|---|---|
| 0 | SAFE: no long-running queries |
| 1 | NOT SAFE: long-running queries are listed |
| 2 | CHECK FAILED: the check could not run |

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install "psycopg[binary]" pytest
export PGCHECK_DSN="host=localhost dbname=postgres user=postgres password=<your-password>"
python3 check.py
```

## How I tested it

- `pytest -v`: safe case, long-query case, multiple queries, and connection failure. These tests do not need a database.
- Manually: ran `select pg_sleep(600)` in another session and checked that it was reported.
- Manually: stopped PostgreSQL and checked for `CHECK FAILED` and exit code 2.

## How I used AI

## How I used AI

Claude generated the project skeleton, the initial tests and hints for each step. VS Code suggested the SQL query. I filled in the logic, ran each step against a real PostgreSQL database and checked the results with tests.