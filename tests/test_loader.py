"""Upload validation and parsing."""

import json

import pandas as pd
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


# --- JSON that parses but is awkward to tabulate ---


def test_nested_json_values_become_text():
    payload = b'[{"tags": [1, 2], "meta": {"a": 1, "b": 2}}, {"tags": null, "meta": {"b": 2, "a": 1}}]'
    df = load_dataset("data.json", payload)
    assert df["tags"].iloc[0] == "[1, 2]"
    assert pd.isna(df["tags"].iloc[1])
    # Key order does not make two objects different.
    assert df["meta"].nunique() == 1


def test_rejects_deeply_nested_json():
    with pytest.raises(DatasetError, match="nested too deeply"):
        load_dataset("data.json", b"[" * 200_000)


def test_rejects_json_integer_too_long_to_convert():
    with pytest.raises(DatasetError, match="Could not parse JSON"):
        load_dataset("data.json", b'[{"a": ' + b"9" * 5000 + b"}]")


def test_rejects_column_name_that_is_not_valid_unicode():
    with pytest.raises(DatasetError, match="not valid Unicode"):
        load_dataset("data.json", b'[{"\\ud800": 1}]')
