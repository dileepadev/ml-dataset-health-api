"""Dataset profiling pipeline.

`build_report` runs the full analysis: profile, check, score, recommend.
"""

from datetime import UTC, datetime
from uuid import uuid4

import pandas as pd

from app.profiling.checks import build_issues
from app.profiling.loader import DatasetError, DatasetTooLargeError, load_dataset
from app.profiling.profiler import profile_dataframe
from app.profiling.scoring import build_recommendations, compute_health_score, readiness_band
from app.schemas import Report

__all__ = [
    "DatasetError",
    "DatasetTooLargeError",
    "build_report",
    "load_dataset",
]


def build_report(filename: str, df: pd.DataFrame) -> Report:
    """Profile a DataFrame and assemble the full health report."""
    profile = profile_dataframe(df)
    issues = build_issues(profile)
    health_score = compute_health_score(profile)

    return Report.model_validate(
        {
            "id": str(uuid4()),
            "filename": filename,
            "created_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "rows": profile["rows"],
            "columns": profile["columns"],
            "health_score": health_score,
            "ml_readiness": readiness_band(health_score),
            "duplicate_rows": profile["duplicate_rows"],
            "column_profiles": profile["column_profiles"],
            "correlations": profile["correlations"],
            "issues": issues,
            "recommendations": build_recommendations(issues, profile),
        }
    )
