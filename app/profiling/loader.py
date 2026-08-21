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
    return df


def _read_csv(content: bytes) -> pd.DataFrame:
    try:
        return pd.read_csv(io.BytesIO(content))
    except pd.errors.EmptyDataError as exc:
        raise DatasetError("CSV file contains no data.") from exc
    except (pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise DatasetError(f"Could not parse CSV file: {exc}") from exc


def _read_json(content: bytes) -> pd.DataFrame:
    try:
        payload = json.loads(content)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise DatasetError(f"Could not parse JSON file: {exc}") from exc

    if not isinstance(payload, (list, dict)):
        raise DatasetError("JSON must be an array of objects or an object of column arrays.")
    if isinstance(payload, list) and not all(isinstance(row, dict) for row in payload):
        raise DatasetError("JSON array must contain objects.")

    try:
        return pd.DataFrame(payload)
    except ValueError as exc:
        raise DatasetError(f"Could not build a table from JSON: {exc}") from exc
