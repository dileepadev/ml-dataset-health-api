"""Compute dataset-level and per-column metrics from a DataFrame.

Returns plain dictionaries so the analysis stays independent of the API layer.
"""

from itertools import combinations

import numpy as np
import pandas as pd

from app.config import settings


def profile_dataframe(df: pd.DataFrame) -> dict:
    """Produce the full metric set for a dataset.

    Infinite values count as missing: no model can train on them, and they would
    make the mean and standard deviation of the column meaningless.
    """
    df = _infinite_to_missing(df)
    rows, columns = int(df.shape[0]), int(df.shape[1])
    duplicate_rows = int(df.duplicated().sum()) if rows else 0

    return {
        "rows": rows,
        "columns": columns,
        "duplicate_rows": duplicate_rows,
        "duplicate_row_percentage": _percentage(duplicate_rows, rows),
        "column_profiles": [_profile_column(df[name], name, rows) for name in df.columns],
        "correlations": _correlations(df),
    }


def _infinite_to_missing(df: pd.DataFrame) -> pd.DataFrame:
    floats = df.select_dtypes(include=["float"]).columns
    if floats.empty:
        return df
    return df.assign(**{name: df[name].where(np.isfinite(df[name])) for name in floats})


def _profile_column(series: pd.Series, name: str, rows: int) -> dict:
    non_null = series.dropna()
    missing_count = int(series.isna().sum())
    unique_count = int(non_null.nunique())
    is_numeric = pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(
        series
    )

    profile = {
        "name": str(name),
        "dtype": str(series.dtype),
        "missing_count": missing_count,
        "missing_percentage": _percentage(missing_count, rows),
        "unique_count": unique_count,
        "outlier_count": _count_outliers(non_null) if is_numeric else None,
        "stats": _stats(non_null) if is_numeric else None,
        # Internal signals consumed by checks.py; not part of the API response.
        "is_constant": unique_count == 1,
        "mixed_type_percentage": _mixed_type_share(series, non_null),
        "duplicate_value_count": _duplicate_values(non_null, is_numeric),
    }
    profile["is_mixed_type"] = profile["mixed_type_percentage"] > 0
    profile["duplicate_value_percentage"] = _percentage(profile["duplicate_value_count"], rows)
    return profile


def _stats(non_null: pd.Series) -> dict | None:
    """Descriptive statistics for a numeric column."""
    if non_null.empty:
        return None
    return {
        "min": _rounded(non_null.min()),
        "max": _rounded(non_null.max()),
        "mean": _rounded(non_null.mean()),
        "median": _rounded(non_null.median()),
        # A single value has no spread; pandas returns NaN, which is not valid JSON.
        "std": _rounded(non_null.std()) if len(non_null) > 1 else 0.0,
    }


def _rounded(value: float) -> float | None:
    """Round a statistic, or return None when it overflowed the float range."""
    return round(float(value), 4) if np.isfinite(value) else None


def _count_outliers(non_null: pd.Series) -> int:
    """Count values outside the IQR fence.

    A zero-width interquartile range means the middle half of the data is a
    single value, so the fence would flag ordinary variation as outliers.
    """
    if len(non_null) < 4:
        return 0
    q1, q3 = non_null.quantile(0.25), non_null.quantile(0.75)
    iqr = q3 - q1
    if not np.isfinite(iqr) or iqr == 0:
        return 0
    margin = settings.outlier_iqr_multiplier * iqr
    return int(((non_null < q1 - margin) | (non_null > q3 + margin)).sum())


def _mixed_type_share(series: pd.Series, non_null: pd.Series) -> float:
    """Share of values that do not match the column's dominant Python type.

    pandas 3 gives real string columns the `str` dtype, so a column left as
    `object` is already a strong signal. Confirm it by inspecting value types.
    Returns 0.0 for consistent columns.
    """
    if series.dtype != object or non_null.empty:
        return 0.0
    type_counts = non_null.map(type).value_counts()
    if len(type_counts) < 2:
        return 0.0
    return _percentage(int(len(non_null) - type_counts.iloc[0]), len(non_null))


def _duplicate_values(non_null: pd.Series, is_numeric: bool) -> int:
    """Count repeated values in columns that look like identifiers.

    Restricted to non-numeric, near-unique columns: repeats in a low-cardinality
    column such as `country` are expected, and repeats in a numeric measurement
    are not evidence of a data problem.
    """
    if is_numeric or non_null.empty:
        return 0
    unique_count = non_null.nunique()
    unique_ratio = unique_count / len(non_null)
    if unique_ratio < settings.identifier_unique_ratio or unique_ratio == 1.0:
        return 0
    return int(len(non_null) - unique_count)


def _correlations(df: pd.DataFrame) -> list[dict]:
    """Numeric column pairs at or above the high-correlation threshold."""
    numeric = df.select_dtypes(include=[np.number])
    if numeric.shape[1] < 2:
        return []

    matrix = numeric.corr(numeric_only=True)
    threshold = settings.high_correlation_threshold
    pairs = []
    for a, b in combinations(matrix.columns, 2):
        value = matrix.loc[a, b]
        # Constant columns have no variance, so their correlation is undefined.
        if pd.notna(value) and abs(value) >= threshold:
            pairs.append(
                {"column_a": str(a), "column_b": str(b), "correlation": round(float(value), 4)}
            )
    return sorted(pairs, key=lambda pair: abs(pair["correlation"]), reverse=True)


def _percentage(part: int, whole: int) -> float:
    return round(part / whole * 100, 1) if whole else 0.0
