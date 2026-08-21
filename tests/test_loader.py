"""Upload validation and parsing."""

import json

import pytest

from app.config import settings
from app.profiling.loader import (
    DatasetError,
    DatasetTooLargeError,
    load_dataset,
    validate_upload,
)


def test_loads_csv():
    df = load_dataset("data.csv", b"a,b\n1,x\n2,y\n")
    assert df.shape == (2, 2)
    assert list(df.columns) == ["a", "b"]


def test_loads_json_array_of_objects():
    payload = json.dumps([{"a": 1, "b": "x"}, {"a": 2, "b": "y"}]).encode()
    df = load_dataset("data.json", payload)
    assert df.shape == (2, 2)


def test_loads_json_object_of_column_arrays():
    payload = json.dumps({"a": [1, 2], "b": ["x", "y"]}).encode()
    df = load_dataset("data.json", payload)
    assert df.shape == (2, 2)


def test_rejects_unsupported_extension():
    with pytest.raises(DatasetError, match="Unsupported file type"):
        load_dataset("data.xlsx", b"anything")


def test_rejects_missing_extension():
    with pytest.raises(DatasetError, match="Unsupported file type"):
        load_dataset("data", b"anything")


def test_rejects_empty_file():
    with pytest.raises(DatasetError, match="empty"):
        load_dataset("data.csv", b"   \n  ")


def test_rejects_malformed_json():
    with pytest.raises(DatasetError, match="Could not parse JSON"):
        load_dataset("data.json", b"{not json")


def test_rejects_json_array_of_scalars():
    with pytest.raises(DatasetError, match="must contain objects"):
        load_dataset("data.json", b"[1, 2, 3]")


def test_rejects_oversized_upload(monkeypatch):
    monkeypatch.setattr(settings, "max_upload_bytes", 10)
    with pytest.raises(DatasetTooLargeError, match="upload limit"):
        validate_upload("data.csv", 999)


def test_validate_upload_returns_suffix():
    assert validate_upload("Data.CSV", 100) == ".csv"
