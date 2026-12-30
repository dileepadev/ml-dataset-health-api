"""Validate uploaded files and load them into a DataFrame.

This module deliberately avoids FastAPI imports. It raises plain domain
exceptions, which the router layer maps onto HTTP status codes.
"""

import io
import json
from pathlib import Path

import pandas as pd

from app.config import settings


class DatasetError(Exception):
    """The upload could not be read as a dataset."""


class DatasetTooLargeError(DatasetError):
    """The upload exceeds the configured size limit."""


def validate_upload(filename: str, size: int | None) -> str:
    """Check the name and size of an upload, returning its lowercased suffix."""
    suffix = Path(filename or "").suffix.lower()
    if suffix not in settings.allowed_extensions:
        expected = " or ".join(settings.allowed_extensions)
        raise DatasetError(
            f"Unsupported file type: {suffix or filename!r}. Expected {expected}."
        )
    if size is not None and size > settings.max_upload_bytes:
        limit_mb = settings.max_upload_bytes / (1024 * 1024)
        raise DatasetTooLargeError(f"File exceeds the {limit_mb:.0f} MB upload limit.")
    return suffix


def load_dataset(filename: str, content: bytes) -> pd.DataFrame:
    """Parse raw upload bytes into a DataFrame."""
    suffix = validate_upload(filename, len(content))
    if not content.strip():
        raise DatasetError("File is empty.")

    df = _read_csv(content) if suffix == ".csv" else _read_json(content)

    if df.empty and df.shape[1] == 0:
        raise DatasetError("Dataset contains no columns.")
    if df.empty:
        raise DatasetError("Dataset contains no rows.")
    return df


def _read_csv(content: bytes) -> pd.DataFrame:
    try:
        # When rows have more values than the header, pandas uses the first ones
        # as an index and reports every column under the wrong name. Reading the
        # start of the file without a header makes that an error instead.
        pd.read_csv(io.BytesIO(content), header=None, nrows=2)
        return pd.read_csv(io.BytesIO(content))
    except pd.errors.EmptyDataError as exc:
        raise DatasetError("CSV file contains no data.") from exc
    except (pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise DatasetError(f"Could not parse CSV file: {exc}") from exc


def _read_json(content: bytes) -> pd.DataFrame:
    try:
        payload = json.loads(content)
    # ValueError covers malformed JSON, bad encoding, and integers too long for
    # Python to convert.
    except ValueError as exc:
        raise DatasetError(f"Could not parse JSON file: {exc}") from exc
    except RecursionError as exc:
        raise DatasetError("JSON is nested too deeply.") from exc

    if not isinstance(payload, (list, dict)):
        raise DatasetError("JSON must be an array of objects or an object of column arrays.")
    if isinstance(payload, list) and not all(isinstance(row, dict) for row in payload):
        raise DatasetError("JSON array must contain objects.")

    try:
        df = pd.DataFrame(payload)
        _check_column_names(df)
        return _flatten_nested_values(df)
    except (ValueError, OverflowError) as exc:
        raise DatasetError(f"Could not build a table from JSON: {exc}") from exc
    except RecursionError as exc:
        raise DatasetError("JSON is nested too deeply.") from exc


def _check_column_names(df: pd.DataFrame) -> None:
    """Reject names that JSON can escape but UTF-8 cannot encode, such as "\\ud800"."""
    for name in df.columns:
        try:
            str(name).encode()
        except UnicodeEncodeError as exc:
            raise DatasetError(f"Column name {name!r} is not valid Unicode.") from exc


def _flatten_nested_values(df: pd.DataFrame) -> pd.DataFrame:
    """Replace arrays and objects inside cells with their JSON text.

    Lists and dictionaries cannot be hashed, so unique values and duplicate rows
    could not be counted. Keys are sorted so that equal objects stay equal.
    """
    for name in df.columns[df.dtypes == object]:
        nested = df[name].map(lambda value: isinstance(value, (list, dict)))
        if nested.any():
            df[name] = df[name].map(_to_json_text)
    return df


def _to_json_text(value: object) -> object:
    if isinstance(value, (list, dict)):
        return json.dumps(value, sort_keys=True)
    return value
