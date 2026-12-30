"""Per-column and dataset-level metrics."""

import numpy as np
import pandas as pd
import pytest

from app.profiling.profiler import profile_dataframe


def column(profile: dict, name: str) -> dict:
    return next(c for c in profile["column_profiles"] if c["name"] == name)


def test_reports_shape(messy_frame):
    profile = profile_dataframe(messy_frame)
    assert profile["rows"] == 11
    assert profile["columns"] == 4


def test_counts_duplicate_rows(messy_frame):
    profile = profile_dataframe(messy_frame)
    assert profile["duplicate_rows"] == 1
    assert profile["duplicate_row_percentage"] == 9.1


def test_counts_missing_values(messy_frame):
    age = column(profile_dataframe(messy_frame), "age")
    assert age["missing_count"] == 1
    assert age["missing_percentage"] == 9.1


def test_flags_constant_column(messy_frame):
    profile = profile_dataframe(messy_frame)
    assert column(profile, "constant")["is_constant"] is True
    assert column(profile, "age")["is_constant"] is False


def test_detects_outliers(messy_frame):
    assert column(profile_dataframe(messy_frame), "age")["outlier_count"] == 1


def test_flags_high_correlation(messy_frame):
    correlations = profile_dataframe(messy_frame)["correlations"]
    assert len(correlations) == 1
    assert {correlations[0]["column_a"], correlations[0]["column_b"]} == {"age", "double_age"}
    assert correlations[0]["correlation"] > 0.95


def test_numeric_stats_are_populated(messy_frame):
    stats = column(profile_dataframe(messy_frame), "age")["stats"]
    assert stats["min"] == 18.0
    assert stats["max"] == 900.0
    assert stats["std"] > 0


def test_non_numeric_columns_have_no_stats_or_outliers(messy_frame):
    label = column(profile_dataframe(messy_frame), "label")
    assert label["stats"] is None
    assert label["outlier_count"] is None


def test_detects_mixed_types():
    df = pd.DataFrame({"mixed": [1, "two", 3.0, "four", "five"]})
    mixed = column(profile_dataframe(df), "mixed")
    assert mixed["is_mixed_type"] is True
    assert mixed["mixed_type_percentage"] == 40.0


def test_pure_string_column_is_not_mixed():
    """pandas 3 gives real string columns the `str` dtype, not `object`."""
    df = pd.DataFrame({"name": ["a", "b", "c"]})
    name = column(profile_dataframe(df), "name")
    assert name["dtype"] == "str"
    assert name["is_mixed_type"] is False


def test_flags_duplicate_values_in_identifier_like_column():
    emails = [f"user{i}@x.com" for i in range(18)] + ["user0@x.com", "user1@x.com"]
    df = pd.DataFrame({"email": emails})
    email = column(profile_dataframe(df), "email")
    assert email["duplicate_value_count"] == 2


def test_ignores_duplicates_in_low_cardinality_column():
    """Repeats in a category column are expected, not a defect."""
    df = pd.DataFrame({"country": ["LK", "US", "LK", "US", "GB"] * 4})
    assert column(profile_dataframe(df), "country")["duplicate_value_count"] == 0


def test_ignores_duplicates_in_numeric_column():
    df = pd.DataFrame({"score": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 1.0]})
    assert column(profile_dataframe(df), "score")["duplicate_value_count"] == 0


# --- edge cases ---


def test_single_row_dataset_has_zero_std():
    """pandas returns NaN for the standard deviation of one value."""
    stats = column(profile_dataframe(pd.DataFrame({"a": [5.0]})), "a")["stats"]
    assert stats["std"] == 0.0


def test_all_null_column():
    profile = profile_dataframe(pd.DataFrame({"empty": [None, None, None]}))
    empty = column(profile, "empty")
    assert empty["missing_percentage"] == 100.0
    assert empty["unique_count"] == 0
    assert empty["is_constant"] is False


def test_non_numeric_only_dataset_has_no_correlations():
    df = pd.DataFrame({"a": ["x", "y"], "b": ["p", "q"]})
    assert profile_dataframe(df)["correlations"] == []


def test_constant_numeric_column_yields_no_outliers():
    """A zero-width IQR must not flag every value as an outlier."""
    df = pd.DataFrame({"a": [7.0] * 10})
    assert column(profile_dataframe(df), "a")["outlier_count"] == 0


def test_empty_dataset_does_not_divide_by_zero():
    profile = profile_dataframe(pd.DataFrame({"a": pd.Series(dtype="float64")}))
    assert profile["rows"] == 0
    assert column(profile, "a")["missing_percentage"] == 0.0


def test_infinite_values_count_as_missing():
    df = pd.DataFrame({"a": [1.0, np.inf, 3.0, -np.inf], "b": [1, 2, 3, 4]})
    profile = profile_dataframe(df)
    a = column(profile, "a")
    assert a["missing_count"] == 2
    assert a["stats"]["max"] == 3.0
    assert a["stats"]["mean"] == 2.0
    # The caller's frame is left alone.
    assert np.isinf(df["a"]).sum() == 2


@pytest.mark.filterwarnings("ignore:overflow:RuntimeWarning")
def test_statistic_that_overflows_is_none():
    stats = column(profile_dataframe(pd.DataFrame({"a": [1.7e308, 1.6e308]})), "a")["stats"]
    assert stats["max"] == 1.7e308
    assert stats["mean"] is None


def test_all_values_are_json_safe(messy_frame):
    """NaN and numpy scalars are not valid JSON, so nothing may leak through."""
    profile = profile_dataframe(messy_frame)
    for col in profile["column_profiles"]:
        if col["stats"]:
            for value in col["stats"].values():
                assert isinstance(value, float) and not np.isnan(value)
