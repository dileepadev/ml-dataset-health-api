"""Pydantic models for the public API surface."""

from typing import Literal

from pydantic import BaseModel, Field

IssueType = Literal[
    "missing_values",
    "duplicate_values",
    "duplicate_rows",
    "outliers",
    "constant_column",
    "high_correlation",
    "mixed_types",
]

ReadinessBand = Literal["ready", "needs_minor_cleanup", "needs_work", "not_ready"]


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str


class ColumnStats(BaseModel):
    """Descriptive statistics. Only produced for numeric columns.

    A statistic is null when it is too large for a 64-bit float.
    """

    min: float | None
    max: float | None
    mean: float | None
    median: float | None
    std: float | None


class ColumnProfile(BaseModel):
    name: str
    dtype: str
    missing_count: int
    missing_percentage: float
    unique_count: int
    outlier_count: int | None = Field(default=None, description="Null for non-numeric columns.")
    stats: ColumnStats | None = Field(default=None, description="Null for non-numeric columns.")


class CorrelationPair(BaseModel):
    column_a: str
    column_b: str
    correlation: float


class Issue(BaseModel):
    column: str | None = Field(
        default=None, description="Null for dataset-level issues such as duplicate_rows."
    )
    issue: IssueType
    percentage: float


class Report(BaseModel):
    id: str
    filename: str
    created_at: str
    rows: int
    columns: int
    health_score: int = Field(ge=0, le=100)
    ml_readiness: ReadinessBand
    duplicate_rows: int
    column_profiles: list[ColumnProfile]
    correlations: list[CorrelationPair]
    issues: list[Issue]
    recommendations: list[str]
