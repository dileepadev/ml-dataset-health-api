"""Report persistence."""

import sqlite3

import pytest

from app import storage


def test_connections_are_closed_after_use(monkeypatch):
    opened = []
    connect = sqlite3.connect

    def spy(*args, **kwargs):
        opened.append(connect(*args, **kwargs))
        return opened[-1]

    monkeypatch.setattr(sqlite3, "connect", spy)
    storage.init_db()
    storage.get_report("missing")

    assert len(opened) == 2
    for connection in opened:
        with pytest.raises(sqlite3.ProgrammingError, match="closed"):
            connection.execute("SELECT 1")


def test_failed_write_is_rolled_back():
    with pytest.raises(sqlite3.OperationalError), storage._connect() as connection:
        connection.execute("INSERT INTO reports VALUES ('x', 'f', 't', 1, 1, 1, '{}')")
        connection.execute("not sql")
    assert storage.get_report("x") is None
