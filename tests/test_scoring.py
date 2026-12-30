"""Health score, readiness bands, and recommendations."""

import pandas as pd
import pytest

from app.profiling.checks import build_issues
from app.profiling.profiler import profile_dataframe
from app.profiling.scoring import (
    STRUCTURAL_COST,
    WEIGHTS,
    build_recommendations,
    compute_health_score,
    compute_penalties,
    readiness_band,
)


def test_clean_dataset_scores_100():
    df = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0], "b": ["w", "x", "y", "z"]})
    assert compute_health_score(profile_dataframe(df)) == 100


def test_score_is_bounded_below_at_zero():
    """Enough stacked defects must not push the score negative."""
    df = pd.DataFrame({f"c{i}": [None] * 5 for i in range(12)})
    score = compute_health_score(profile_dataframe(df))
    assert 0 <= score <= 100


@pytest.mark.parametrize(
    ("score", "band"),
    [
        (100, "ready"),
        (85, "ready"),
        (84, "needs_minor_cleanup"),
        (70, "needs_minor_cleanup"),
        (69, "needs_work"),
        (50, "needs_work"),
        (49, "not_ready"),
        (0, "not_ready"),
    ],
)
def test_readiness_band_boundaries(score, band):
    assert readiness_band(score) == band


def test_missing_values_measured_on_worst_column_not_diluted():
    """One badly broken column must not be hidden by many healthy ones."""
    data = {f"ok{i}": list(range(10)) for i in range(9)}
    data["broken"] = [None] * 9 + [1]
    penalties = compute_penalties(profile_dataframe(pd.DataFrame(data)))
    # 90% of the worst column is empty, so nearly the whole weight is charged.
    assert penalties["missing_values"] == pytest.approx(WEIGHTS["missing_values"] * 0.9)


def test_structural_defects_charge_a_flat_cost():
    df = pd.DataFrame({"a": ["x"] * 5, "b": [1, 2, 3, 4, 5]})
    penalties = compute_penalties(profile_dataframe(df))
    assert penalties["constant_column"] == STRUCTURAL_COST


def test_structural_penalty_is_capped_at_the_category_weight():
    df = pd.DataFrame({f"const{i}": ["x"] * 5 for i in range(10)})
    penalties = compute_penalties(profile_dataframe(df))
    assert penalties["constant_column"] == WEIGHTS["constant_column"]


def test_every_penalty_stays_within_its_weight(messy_frame):
    for category, penalty in compute_penalties(profile_dataframe(messy_frame)).items():
        assert 0 <= penalty <= WEIGHTS[category]


def test_messy_frame_scores_below_clean_frame(messy_frame):
    clean = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0], "b": ["w", "x", "y", "z"]})
    assert compute_health_score(profile_dataframe(messy_frame)) < compute_health_score(
        profile_dataframe(clean)
    )


def test_recommendations_cover_every_issue(messy_frame):
    profile = profile_dataframe(messy_frame)
    issues = build_issues(profile)
    recommendations = build_recommendations(issues, profile)
    assert recommendations
    assert len(recommendations) == len(set(recommendations))
    assert any("constant" in text for text in recommendations)
    assert any("Remove" in text and "duplicate rows" in text for text in recommendations)


def test_clean_dataset_has_no_recommendations():
    df = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0], "b": ["w", "x", "y", "z"]})
    profile = profile_dataframe(df)
    assert build_recommendations(build_issues(profile), profile) == []


def test_every_correlated_pair_gets_a_recommendation():
    """`a` is in two pairs, and neither may hide the other."""
    df = pd.DataFrame({"a": [1, 2, 3, 4], "b": [2, 4, 6, 8], "c": [3, 6, 9.1, 12]})
    profile = profile_dataframe(df)
    text = " ".join(build_recommendations(build_issues(profile), profile))
    assert len(profile["correlations"]) == 3
    for pair in ("a or b", "a or c", "b or c"):
        assert pair in text
