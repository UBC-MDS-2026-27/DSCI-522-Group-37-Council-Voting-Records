"""Reusable functions for exploratory analysis of council voting data."""

import pandas as pd


def summarize_unanimity(
    votes: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """Summarize vote counts and unanimity rates by a grouping column.

    Parameters
    ----------
    votes : pd.DataFrame
        Vote-level data containing the grouping column and is_unanimous.
    group_col : str
        Column used to group the votes.

    Returns
    -------
    pd.DataFrame
        Grouped summary containing the grouping column,
        number_of_votes, and unanimous_rate.

    Raises
    ------
    ValueError
        If required columns are missing.
    """
    required_cols = [group_col, "is_unanimous"]

    missing_cols = [
        col for col in required_cols if col not in votes.columns
    ]

    if missing_cols:
        raise ValueError(
            f"Missing required columns: {', '.join(missing_cols)}"
        )

    return (
        votes.groupby(group_col, dropna=False)["is_unanimous"]
        .agg(
            number_of_votes="size",
            unanimous_rate="mean",
        )
        .reset_index()
    )