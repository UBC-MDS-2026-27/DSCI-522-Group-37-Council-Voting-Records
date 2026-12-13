"""Unit tests for the council voting data cleaning function."""

import pandas as pd
import pytest

from src.clean_data import clean_data


@pytest.fixture
def sample_data():
    """Create a small synthetic council voting dataset."""
    return pd.DataFrame(
        {
            "vote_detail_id": [1, 2, 3],
            "vote_number": [101, 101, 102],
            "council_member": ["Member A", "Member B", "Member A"],
            "vote": ["In Favour", "In Favour", "In Opposition"],
            "vote_date": ["2024-01-10"] * 3,
            "vote_start_date_time": ["2024-01-10T18:00:00Z"] * 3,
            "decision": ["Carried Unanimously", "Carried Unanimously", "Lost"],
        }
    )


def test_clean_valid_records(sample_data):
    """Normal case: valid records are retained and flagged correctly."""
    result = clean_data(sample_data)

    assert len(result) == 3
    assert pd.api.types.is_datetime64_any_dtype(result["vote_date"])
    assert not result["conflicting_vote_flag"].any()
    assert not result["date_mismatch_flag"].any()
    assert not result["decision_anomaly_flag"].any()
    assert result["low_coverage_flag"].all()

    # Verify that the original input is unchanged.
    assert "conflicting_vote_flag" not in sample_data.columns


def test_remove_redundant_records(sample_data):
    """Normal case: repeated records with matching statuses are removed."""
    duplicate = sample_data.iloc[[0]].copy()
    duplicate["vote_detail_id"] = 4

    data = pd.concat([sample_data, duplicate], ignore_index=True)

    result = clean_data(data)

    assert len(result) == 3
    assert 4 not in result["vote_detail_id"].values


def test_preserve_conflicting_votes(sample_data):
    """Edge case: conflicting voting statuses are preserved and flagged."""
    conflict = sample_data.iloc[[0]].copy()
    conflict["vote_detail_id"] = 4
    conflict["vote"] = "In Opposition"

    data = pd.concat([sample_data, conflict], ignore_index=True)

    result = clean_data(data)

    assert len(result) == 4
    assert result["conflicting_vote_flag"].sum() == 2

    vote_101 = result.loc[result["vote_number"] == 101]
    assert vote_101["decision_anomaly_flag"].all()


def test_duplicate_vote_detail_id(sample_data):
    """Error case: duplicate vote detail IDs raise ValueError."""
    sample_data.loc[1, "vote_detail_id"] = 1

    with pytest.raises(ValueError, match="Duplicate vote_detail_id"):
        clean_data(sample_data)
