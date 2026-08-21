"""Shared fixtures.

Every test runs against its own SQLite file so stored reports never leak
between tests.
"""

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import storage
from app.config import settings
from app.main import app


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", tmp_path / "test.db")
    storage.init_db()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def messy_frame():
    """A small frame carrying one of every detectable problem."""
    frame = pd.DataFrame(
        {
            "age": [18.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 900.0, None, 26.0],
            "double_age": [36.0, 40.0, 42.0, 44.0, 46.0, 48.0, 50.0, 1800.0, None, 52.0],
            "label": ["a", "b", "c", "d", "e", "f", "g", "h", "i", "a"],
            "constant": ["x"] * 10,
        }
    )
    # Append a duplicate of the first row.
    return pd.concat([frame, frame.iloc[[0]]], ignore_index=True)


def csv_upload(text: str, name: str = "data.csv"):
    return {"file": (name, text.encode(), "text/csv")}
