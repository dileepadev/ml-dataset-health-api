"""Issue records built from profiler metrics."""

import pandas as pd

from app.profiling.checks import build_issues
from app.profiling.profiler import profile_dataframe


def issue_types(df: pd.DataFrame) -> set[str]:
    return {issue["issue"] for issue in build_issues(profile_dataframe(df))}


def test_clean_dataset_reports_no_issues():
    df = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0], "b": ["w", "x", "y", "z"]})
    assert build_issues(profile_dataframe(df)) == []


def test_detects_each_issue_type(messy_frame):
    found = issue_types(messy_frame)
    assert {"missing_values", "duplicate_rows", "outliers", "constant_column"} <= found


def test_duplicate_rows_issue_has_no_column(messy_frame):
    issues = build_issues(profile_dataframe(messy_frame))
    duplicate = next(i for i in issues if i["issue"] == "duplicate_rows")
    assert duplicate["column"] is None


def test_issues_are_sorted_worst_first(messy_frame):
    percentages = [i["percentage"] for i in build_issues(profile_dataframe(messy_frame))]
    assert percentages == sorted(percentages, reverse=True)
