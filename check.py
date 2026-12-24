"""Pre-maintenance check: is it safe to do database maintenance right now?

Exit codes: 0 = SAFE, 1 = NOT SAFE, 2 = check could not run (e.g. cannot connect)

Run: python3 check.py
Work through TODO 1 -> 4 in order.
"""
import os
import sys

import psycopg  # install: pip install "psycopg[binary]" pytest

# Read connection info from an environment variable.
# Never put passwords in the code (and never commit them to Git).
DSN = os.environ.get("PGCHECK_DSN", "host=localhost dbname=postgres user=postgres")


def find_long_queries(conn, minutes=5):
    """Return queries running longer than `minutes`, as a list of (pid, database, seconds, sql)."""
    # TODO 2: write the SQL
    #   - FROM pg_stat_activity (alias a) JOIN pg_database (alias d) ON a.datid = d.oid
    #   - only state = 'active'
    #   - exclude your own connection: a.pid <> pg_backend_pid()
    #   - running longer than `minutes`: now() - a.query_start
    #     hint: make_interval(mins => %s)
    #   - seconds: EXTRACT(EPOCH FROM now() - a.query_start)::int
    # Run it with: conn.execute(sql, (minutes,)).fetchall()
    # Note: pass parameters with %s, do not build SQL with f-strings
    sql = """
    SELECT a.pid, d.datname, EXTRACT(EPOCH FROM now() - a.query_start)::int AS seconds, a.query
    FROM pg_stat_activity a
    JOIN pg_database d ON a.datid = d.oid
    WHERE a.state = 'active'
      AND a.pid <> pg_backend_pid()
      AND now() - a.query_start > make_interval(mins => %s)
    """
    return conn.execute(sql, (minutes,)).fetchall()


def build_report(long_queries):
    """Return (exit code, text to print). No database access here, so it is easy to test."""
    # TODO 3:
    #   - empty list: return 0 and a text containing "SAFE"
    #   - otherwise: return 1, first line contains "NOT SAFE", then one line per query
    #     hint: for pid, db, seconds, sql in long_queries:
    if not long_queries:
        return 0, "SAFE: no long-running queries found."
    else:
        lines = ["NOT SAFE: long-running queries found:"]
        for pid, db, seconds, sql in long_queries:
            lines.append(f"pid={pid}, db={db}, seconds={seconds}, sql={sql}")
        return 1, "\n".join(lines)


def main():
    # TODO 1: just connect first
    #   with psycopg.connect(DSN, connect_timeout=5) as conn:
    #       print(conn.execute("SELECT 1").fetchone())
    #   Once that works, remove the print and instead:
    #   call find_long_queries -> build_report -> print the text -> return the exit code
    #
    # TODO 4: handle failures
    #   use try / except psycopg.OperationalError
    #   print a readable message (include "CHECK FAILED" and the reason), return 2
    try:
        with psycopg.connect(DSN, connect_timeout=5) as conn:
        # print(conn.execute("SELECT 1").fetchone())
            print(find_long_queries(conn, minutes=0))
    except psycopg.OperationalError as e:
        print(f"CHECK FAILED: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
