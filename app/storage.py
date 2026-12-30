"""SQLite persistence for generated reports.

Reports are written once and read back whole by ID, so the report body is
stored as a JSON blob. The scalar columns are duplicated out of it so reports
can be listed or filtered later without parsing every blob.
"""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

from app.config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS reports (
    id           TEXT PRIMARY KEY,
    filename     TEXT NOT NULL,
    created_at   TEXT NOT NULL,
    rows         INTEGER NOT NULL,
    columns      INTEGER NOT NULL,
    health_score INTEGER NOT NULL,
    report       TEXT NOT NULL
);
"""


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    """Open a connection, commit on success, and always close it.

    A fresh connection per call keeps this safe across the threadpool FastAPI
    uses to run synchronous endpoints. The connection's own context manager
    commits or rolls back, but leaves it open.
    """
    connection = sqlite3.connect(settings.database_path)
    try:
        connection.row_factory = sqlite3.Row
        with connection:
            yield connection
    finally:
        connection.close()


def init_db() -> None:
    """Create the reports table if it does not exist."""
    with _connect() as connection:
        connection.executescript(SCHEMA)


def save_report(report: dict) -> None:
    """Persist a report, replacing any existing row with the same ID."""
    with _connect() as connection:
        connection.execute(
            """
            INSERT OR REPLACE INTO reports
                (id, filename, created_at, rows, columns, health_score, report)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                report["id"],
                report["filename"],
                report["created_at"],
                report["rows"],
                report["columns"],
                report["health_score"],
                json.dumps(report),
            ),
        )


def get_report(report_id: str) -> dict | None:
    """Fetch a stored report by ID, or None when it does not exist."""
    with _connect() as connection:
        row = connection.execute(
            "SELECT report FROM reports WHERE id = ?", (report_id,)
        ).fetchone()
    return json.loads(row["report"]) if row else None
