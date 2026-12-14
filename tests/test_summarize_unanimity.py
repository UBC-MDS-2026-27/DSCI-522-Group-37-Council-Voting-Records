"""Unit tests for the unanimity summary function."""

import pandas as pd
import pytest

from src.summarize_unanimity import summarize_unanimity


def test_summarize_by_meeting_type():
    """Normal case: summarize votes by meeting type."""
    votes = pd.DataFrame({
        "meeting_type": ["Council", "Council", "Public Hearing"],
        "is_unanimous": [1, 0, 1],
    })

    expected = pd.DataFrame({
        "meeting_type": ["Council", "Public Hearing"],
        "number_of_votes": [2, 1],
        "unanimous_rate": [0.5, 1.0],
    })

    result = summarize_unanimity(votes, "meeting_type")

    pd.testing.assert_frame_equal(result, expected)


def test_summarize_by_year():
    """Normal case: summarize votes by calendar year."""
    votes = pd.DataFrame({
        "year": [2023, 2023, 2024, 2024],
        "is_unanimous": [1, 0, 1, 1],
    })

    expected = pd.DataFrame({
        "year": [2023, 2024],
        "number_of_votes": [2, 2],
        "unanimous_rate": [0.5, 1.0],
    })

    result = summarize_unanimity(votes, "year")

    pd.testing.assert_frame_equal(result, expected)


def test_single_non_unanimous_vote():
    """Edge case: one vote with a zero unanimity rate."""
    votes = pd.DataFrame({
        "meeting_type": ["Council"],
        "is_unanimous": [0],
    })

    expected = pd.DataFrame({
        "meeting_type": ["Council"],
        "number_of_votes": [1],
        "unanimous_rate": [0.0],
    })

    result = summarize_unanimity(votes, "meeting_type")

    pd.testing.assert_frame_equal(result, expected)


def test_missing_required_column():
    """Error case: input is missing the target column."""
    votes = pd.DataFrame({
        "meeting_type": ["Council"],
    })

    with pytest.raises(ValueError, match="is_unanimous"):
        summarize_unanimity(votes, "meeting_type")