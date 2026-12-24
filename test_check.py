"""Run: pytest -v
These tests need no real database. All failing at the start is expected;
they turn green as you finish the TODOs.
"""
import psycopg

import check


def test_safe_when_no_long_queries():
    code, text = check.build_report([])
    assert code == 0
    assert "SAFE" in text and "NOT SAFE" not in text


def test_not_safe_when_long_query():
    code, text = check.build_report([(123, "shop", 600, "SELECT pg_sleep(900)")])
    assert code == 1
    assert "NOT SAFE" in text
    assert "123" in text


def test_connection_failure(monkeypatch, capsys):
    # monkeypatch: temporarily replace psycopg.connect with a fake that always fails
    def fail(*args, **kwargs):
        raise psycopg.OperationalError("connection refused")

    monkeypatch.setattr(check.psycopg, "connect", fail)

    assert check.main() == 2
    assert "CHECK FAILED" in capsys.readouterr().out


# TODO 5: add your own test: with two long queries, both pids appear in the output
def test_two_long_queries():
    long_queries = [
        (111, "db1", 600, "SELECT pg_sleep(900)"),
        (222, "db2", 1200, "SELECT pg_sleep(1800)"),
    ]
    code, text = check.build_report(long_queries)
    assert code == 1
    assert "NOT SAFE" in text
    assert "111" in text
    assert "222" in text    