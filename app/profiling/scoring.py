"""Health score, ML readiness band, and recommendations.

The score starts at 100 and subtracts a penalty per category, capped at that
category's weight, so the result is always bounded to 0-100.

Two kinds of problem are penalised differently:

* Prevalence-scaled - missing values, duplicate rows, and outliers affect some
  rows and not others, so the penalty scales with how widespread they are.
  Missing values and outliers are measured on the *worst affected column*: a
  column that is 90% empty is a serious problem even in a wide dataset, and
  averaging over every cell would hide it.
* Fixed-cost - a constant column, a redundant correlated pair, or a column with
  inconsistent types is a structural defect that is either present or not.
  Charging a share of the column count would let a wide dataset hide any number
  of them, so each instance costs a flat amount instead.
"""

WEIGHTS = {
    "missing_values": 30,
    "duplicate_rows": 20,
    "outliers": 15,
    "constant_column": 15,
    "high_correlation": 10,
    "mixed_types": 10,
}

#: Penalty charged per structural defect, before the category cap applies.
STRUCTURAL_COST = 8

READINESS_BANDS = (
    (85, "ready"),
    (70, "needs_minor_cleanup"),
    (50, "needs_work"),
    (0, "not_ready"),
)


def compute_penalties(profile: dict) -> dict[str, float]:
    """Points deducted per category, each capped at that category's weight."""
    profiles = profile["column_profiles"]
    rows = profile["rows"]

    worst_missing = max((column["missing_percentage"] for column in profiles), default=0.0)
    worst_outliers = max(
        (_outlier_rate(column, rows) for column in profiles if column["stats"]), default=0.0
    )
    constant_columns = sum(1 for column in profiles if column["is_constant"])
    mixed_columns = sum(1 for column in profiles if column["is_mixed_type"])

    return {
        "missing_values": _capped("missing_values", worst_missing / 100),
        "duplicate_rows": _capped("duplicate_rows", profile["duplicate_row_percentage"] / 100),
        "outliers": _capped("outliers", worst_outliers / 100),
        "constant_column": _structural("constant_column", constant_columns),
        "high_correlation": _structural("high_correlation", len(profile["correlations"])),
        "mixed_types": _structural("mixed_types", mixed_columns),
    }


def compute_health_score(profile: dict) -> int:
    """Weighted dataset health score between 0 and 100."""
    penalty = sum(compute_penalties(profile).values())
    return round(max(0.0, 100.0 - penalty))


def readiness_band(score: int) -> str:
    """Map a health score onto its ML readiness band."""
    for minimum, band in READINESS_BANDS:
        if score >= minimum:
            return band
    return "not_ready"


def build_recommendations(issues: list[dict], profile: dict) -> list[str]:
    """Plain-language next steps, in the same order as the issues."""
    # A column can be in several pairs. Issues and pairs are both sorted strongest
    # first, so taking the next pair for the column keeps them matched.
    pairs_by_column: dict[str, list[dict]] = {}
    for pair in profile["correlations"]:
        pairs_by_column.setdefault(pair["column_a"], []).append(pair)
    recommendations: list[str] = []

    for issue in issues:
        column, kind = issue["column"], issue["issue"]

        if kind == "missing_values":
            text = f"Handle missing values in {column}"
        elif kind == "duplicate_values":
            text = f"Investigate duplicate {column}"
        elif kind == "duplicate_rows":
            text = f"Remove {profile['duplicate_rows']} duplicate rows"
        elif kind == "outliers":
            text = f"Review outliers in {column}"
        elif kind == "constant_column":
            text = f"Drop {column} - it has a single value"
        elif kind == "mixed_types":
            text = f"Normalise value types in {column}"
        elif kind == "high_correlation":
            pair = pairs_by_column[column].pop(0)
            text = (
                f"Consider dropping {pair['column_a']} or {pair['column_b']} "
                f"- correlation {pair['correlation']}"
            )
        else:
            continue

        if text not in recommendations:
            recommendations.append(text)

    return recommendations


def _outlier_rate(column: dict, rows: int) -> float:
    """Outliers as a percentage of the column's non-null values."""
    non_null = rows - column["missing_count"]
    return (column["outlier_count"] or 0) / non_null * 100 if non_null else 0.0


def _capped(category: str, severity: float) -> float:
    """Weight scaled by a severity between 0 and 1."""
    return WEIGHTS[category] * min(1.0, max(0.0, severity))


def _structural(category: str, count: int) -> float:
    """Flat cost per defect, capped at the category weight."""
    return float(min(WEIGHTS[category], STRUCTURAL_COST * count))
