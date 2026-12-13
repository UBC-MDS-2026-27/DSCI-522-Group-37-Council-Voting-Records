"""Reusable functions for aggregating council voting records."""

import pandas as pd


def aggregate_votes(df_clean: pd.DataFrame) -> pd.DataFrame:
    """Aggregate individual voting records into one row per council vote.

    Validate consistency within each vote, extract the calendar year,
    and create a binary target indicating unanimous decisions.

    Parameters
    ----------
    df_clean : pandas.DataFrame
        Cleaned individual council voting records containing vote_number,
        meeting_id, meeting_type, vote_date, decision, and
        decision_anomaly_flag.

    Returns
    -------
    pandas.DataFrame
        Vote-level dataset containing vote_number, meeting_type,
        vote_date, decision, decision_anomaly_flag, year,
        and is_unanimous.

    Raises
    ------
    ValueError
        If vote numbers are missing, records within a vote are
        inconsistent, decision categories are invalid, or duplicate
        council votes remain.
    KeyError
        If a required input column is missing.
    """
    # Check that vote identifiers are not missing.
    if not df_clean["vote_number"].notna().all():
        raise ValueError("Missing vote numbers found.")

    # Check consistency within each council vote.
    consistency = df_clean.groupby("vote_number")[
        ["meeting_id", "meeting_type", "vote_date", "decision"]
    ].nunique(dropna=False)

    if not consistency.eq(1).all().all():
        raise ValueError("Inconsistent records found within a council vote.")

    # Construct one observation per council vote.
    df_votes = df_clean.groupby("vote_number", as_index=False).agg(
        meeting_type=("meeting_type", "first"),
        vote_date=("vote_date", "first"),
        decision=("decision", "first"),
        decision_anomaly_flag=("decision_anomaly_flag", "any"),
    )

    # Extract the calendar year.
    df_votes["year"] = df_votes["vote_date"].dt.year.astype("int64")

    # Validate decision categories.
    valid_decisions = {"Carried Unanimously", "Carried", "Lost"}

    if not df_votes["decision"].isin(valid_decisions).all():
        raise ValueError("Unexpected or missing decision categories found.")

    # Create the binary target variable.
    df_votes["is_unanimous"] = (df_votes["decision"] == "Carried Unanimously").astype(
        int
    )

    if not df_votes["vote_number"].is_unique:
        raise ValueError("Duplicate council votes found.")

    return df_votes
