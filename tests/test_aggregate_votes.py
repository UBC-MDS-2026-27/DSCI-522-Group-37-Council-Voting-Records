"""Unit tests for council vote-level aggregation."""

import pandas as pd
import pytest

from src.aggregate_votes import aggregate_votes


@pytest.fixture
def sample_votes():
    """Create synthetic cleaned council voting records."""
    return pd.DataFrame(
        {
            "vote_number": [101, 101, 102, 102],
            "meeting_id": [1, 1, 2, 2],
            "meeting_type": ["Regular Council"] * 4,
            "vote_date": pd.to_datetime(
                ["2024-01-10", "2024-01-10", "2025-02-15", "2025-02-15"]
            ),
            "decision": [
                "Carried Unanimously",
                "Carried Unanimously",
                "Lost",
                "Lost",
            ],
            "decision_anomaly_flag": [False, False, False, True],
        }
    )


def test_aggregate_multiple_records(sample_votes):
    """Normal case: produce one row per council vote."""
    result = aggregate_votes(sample_votes)

    assert len(result) == 2
    assert result["vote_number"].is_unique
    assert list(result.columns) == [
        "vote_number",
        "meeting_type",
        "vote_date",
        "decision",
        "decision_anomaly_flag",
        "year",
        "is_unanimous",
    ]


def test_target_year_and_anomaly(sample_votes):
    """Normal case: derive target, year and anomaly flag correctly."""
    result = aggregate_votes(sample_votes).set_index("vote_number")

    assert result.loc[101, "is_unanimous"] == 1
    assert result.loc[102, "is_unanimous"] == 0

    assert result.loc[101, "year"] == 2024
    assert result.loc[102, "year"] == 2025

    assert not result.loc[101, "decision_anomaly_flag"]
    assert result.loc[102, "decision_anomaly_flag"]


def test_single_record_vote(sample_votes):
    """Edge case: aggregate a vote containing only one record."""
    data = sample_votes.iloc[[0]].copy()

    result = aggregate_votes(data)

    assert len(result) == 1
    assert result.iloc[0]["vote_number"] == 101
    assert result.iloc[0]["is_unanimous"] == 1


def test_inconsistent_vote_records(sample_votes):
    """Error case: inconsistent decisions raise ValueError."""
    sample_votes.loc[1, "decision"] = "Lost"

    with pytest.raises(ValueError, match="Inconsistent records"):
        aggregate_votes(sample_votes)


def test_missing_vote_number(sample_votes):
    """Error case: missing vote identifiers raise ValueError."""
    sample_votes.loc[0, "vote_number"] = None

    with pytest.raises(ValueError, match="Missing vote numbers"):
        aggregate_votes(sample_votes)


def test_invalid_decision(sample_votes):
    """Error case: unexpected decision categories raise ValueError."""
    sample_votes.loc[sample_votes["vote_number"] == 101, "decision"] = "Unknown"

    with pytest.raises(ValueError, match="Unexpected or missing decision"):
        aggregate_votes(sample_votes)
