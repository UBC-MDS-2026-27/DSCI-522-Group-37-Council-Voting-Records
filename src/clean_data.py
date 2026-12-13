"""Reusable functions for cleaning Vancouver council voting records."""

import pandas as pd


def convert_dates(df):
    """Convert voting dates and timestamps to datetime values."""
    df["vote_date"] = pd.to_datetime(df["vote_date"], errors="raise")

    df["vote_start_date_time"] = pd.to_datetime(
        df["vote_start_date_time"], errors="raise", utc=True
    )

    return df


def resolve_redundant_records(df):
    """Remove redundant records and preserve conflicting voting statuses."""
    status_counts = df.groupby(["vote_number", "council_member"])["vote"].transform(
        "nunique"
    )

    df["conflicting_vote_flag"] = status_counts > 1

    redundant = ~df["conflicting_vote_flag"] & df.duplicated(
        subset=["vote_number", "council_member"], keep="first"
    )

    return df.loc[~redundant].copy()


def flag_date_mismatches(df):
    """Flag discrepancies between recorded and Vancouver local dates."""
    local_dates = df["vote_start_date_time"].dt.tz_convert("America/Vancouver").dt.date

    df["date_mismatch_flag"] = local_dates != df["vote_date"].dt.date

    return df


def flag_decision_anomalies(df):
    """Flag potentially inconsistent council voting decisions."""
    vote_counts = df.groupby(["vote_number", "vote"]).size().unstack(fill_value=0)

    vote_counts = vote_counts.reindex(
        columns=["In Favour", "In Opposition"], fill_value=0
    )

    decisions = df.groupby("vote_number")["decision"].first()

    unanimous_conflict = (decisions == "Carried Unanimously") & (
        vote_counts["In Opposition"] > 0
    )

    lost_conflict = (
        (decisions == "Lost")
        & (vote_counts["In Favour"] > 0)
        & (vote_counts["In Opposition"] == 0)
    )

    suspicious_votes = decisions.index[unanimous_conflict | lost_conflict]

    df["decision_anomaly_flag"] = df["vote_number"].isin(suspicious_votes)

    return df


def flag_low_coverage(df):
    """Flag council votes containing fewer than 11 unique members."""
    unique_members = df.groupby("vote_number")["council_member"].transform("nunique")

    df["low_coverage_flag"] = unique_members < 11

    return df


def validate_cleaned_data(df):
    """Raise ValueError when cleaned records violate validation rules."""
    if not df["vote_detail_id"].is_unique:
        raise ValueError("Duplicate vote detail IDs remain.")

    if not df["vote_date"].notna().all():
        raise ValueError("Missing or invalid vote dates found.")

    if not df["vote_start_date_time"].notna().all():
        raise ValueError("Missing or invalid timestamps found.")

    remaining_duplicates = df.duplicated(
        subset=["vote_number", "council_member"], keep=False
    )

    if not df.loc[remaining_duplicates, "conflicting_vote_flag"].all():
        raise ValueError("Unexpected repeated councillor-vote records remain.")


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean council voting records and flag potential data quality issues.

    Convert date columns, remove redundant voting records, and flag
    conflicting votes, date mismatches, inconsistent decisions,
    and low council member coverage.

    Parameters
    ----------
    df : pandas.DataFrame
        Raw council voting records containing vote identifiers,
        council members, voting statuses, dates, and decisions.

    Returns
    -------
    pandas.DataFrame
        Cleaned voting records with data quality flags.
        The original input DataFrame is not modified.

    Raises
    ------
    ValueError
        If duplicate vote detail IDs, invalid or missing dates,
        or unexpected repeated voting records are detected.
    KeyError
        If a required input column is missing.
    """
    df = df.copy()

    df = convert_dates(df)

    if not df["vote_detail_id"].is_unique:
        raise ValueError("Duplicate vote_detail_id values found.")

    df = resolve_redundant_records(df)
    df = flag_date_mismatches(df)
    df = flag_decision_anomalies(df)
    df = flag_low_coverage(df)

    validate_cleaned_data(df)

    return df
