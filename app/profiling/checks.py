"""Turn profiler metrics into normalised issue records.

Each record is `{"column": ..., "issue": ..., "percentage": ...}`, where
`percentage` is the share of rows affected in that column. Dataset-level
issues carry a `column` of `None`.
"""


def build_issues(profile: dict) -> list[dict]:
    """Collect every quality issue found in a profile, worst first."""
    issues: list[dict] = []

    if profile["duplicate_rows"] > 0:
        issues.append(
            {
                "column": None,
                "issue": "duplicate_rows",
                "percentage": profile["duplicate_row_percentage"],
            }
        )

    for column in profile["column_profiles"]:
        name = column["name"]

        if column["missing_count"] > 0:
            issues.append(
                {
                    "column": name,
                    "issue": "missing_values",
                    "percentage": column["missing_percentage"],
                }
            )
        if column["duplicate_value_count"] > 0:
            issues.append(
                {
                    "column": name,
                    "issue": "duplicate_values",
                    "percentage": column["duplicate_value_percentage"],
                }
            )
        if column["outlier_count"]:
            issues.append(
                {
                    "column": name,
                    "issue": "outliers",
                    "percentage": _percentage(column["outlier_count"], profile["rows"]),
                }
            )
        if column["is_constant"]:
            issues.append({"column": name, "issue": "constant_column", "percentage": 100.0})
        if column["is_mixed_type"]:
            issues.append(
                {
                    "column": name,
                    "issue": "mixed_types",
                    "percentage": column["mixed_type_percentage"],
                }
            )

    # Correlation is a property of a pair, reported against the first column.
    # `percentage` carries the correlation strength rather than a row share.
    for pair in profile["correlations"]:
        issues.append(
            {
                "column": pair["column_a"],
                "issue": "high_correlation",
                "percentage": round(abs(pair["correlation"]) * 100, 1),
            }
        )

    return sorted(issues, key=lambda issue: issue["percentage"], reverse=True)


def _percentage(part: int, whole: int) -> float:
    return round(part / whole * 100, 1) if whole else 0.0
