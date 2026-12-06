"""Validate raw and processed council voting datasets."""

import warnings

import pandas as pd
import pandera.pandas as pa
from pandera.pandas import Check, Column, DataFrameSchema


# Expected category levels.
VALID_VOTES = {
    "In Favour",
    "In Opposition",
    "Absent",
    "Abstain",
    "No Vote",
    "Declared Conflict",
    "Ineligible",
}

VALID_DECISIONS = {
    "Carried Unanimously",
    "Carried",
    "Lost",
}

VALID_MEETING_TYPES = {
    "Council",
    "Policy & Strategic Priorities",
    "City Finance & Services",
    "Regular Council",
    "Public Hearing",
    "Special Council",
    "Auditor General Committee",
    "Courts of Revision",
}

# Expected historical year range.
MIN_YEAR = 2016
MAX_YEAR = 2026

# Expected target distribution based on training data.
MIN_UNANIMOUS_RATE = 0.60
MAX_UNANIMOUS_RATE = 0.80


# Check 1: Correct file format.
def validate_file_format(input_path):
    """Verify that the input is a readable CSV file."""

    if input_path.suffix.lower() != ".csv":
        raise ValueError("Check 1 failed: Input must be a CSV file.")

    try:
        df = pd.read_csv(input_path, sep=";", on_bad_lines="error")
    except (ValueError, OSError) as error:
        raise ValueError(
            f"Check 1 failed: Unable to read CSV file: {error}"
        ) from error

    if len(df.columns) == 1:
        raise ValueError(
            "Check 1 failed: Expected a semicolon-separated CSV."
        )

    print("Check 1 passed: Correct file format.")

    return df


# Checks 3 and 4: Empty observations and missing values.
def validate_completeness(df, dataset_name):
    """Check for empty observations and missing values."""

    if df.empty:
        raise ValueError(
            f"Check 3 failed: {dataset_name} is empty."
        )

    if df.isna().all(axis=1).any():
        raise ValueError(
            f"Check 3 failed: {dataset_name} contains empty rows."
        )

    print(f"Check 3 passed: No empty observations in {dataset_name}.")

    missing = df.isna().sum()

    if missing.sum() > 0:
        raise ValueError(
            f"Check 4 failed: Missing values in {dataset_name}:\n"
            f"{missing[missing > 0]}"
        )

    print(f"Check 4 passed: No missing values in {dataset_name}.")


# Raw data schema.
RAW_SCHEMA = DataFrameSchema(
    {
        "meeting_id": Column(int, Check.gt(0)),
        "meeting_type": Column(
            str, Check.isin(VALID_MEETING_TYPES)
        ),
        "vote_date": Column(str),
        "vote_number": Column(int, Check.gt(0)),
        "agenda_description": Column(str),
        "vote_start_date_time": Column(str),
        "council_member": Column(str),
        "vote": Column(str, Check.isin(VALID_VOTES)),
        "decision": Column(str, Check.isin(VALID_DECISIONS)),
        "vote_detail_id": Column(
            int, Check.gt(0), unique=True
        ),
    },
    strict=True,
)


# Processed vote-level schema.
PROCESSED_SCHEMA = DataFrameSchema(
    {
        "vote_number": Column(
            int, Check.gt(0), unique=True
        ),
        "meeting_type": Column(
            str, Check.isin(VALID_MEETING_TYPES)
        ),
        "vote_date": Column(pa.DateTime),
        "decision": Column(
            str, Check.isin(VALID_DECISIONS)
        ),
        "decision_anomaly_flag": Column(bool),
        "year": Column(
            int, Check.in_range(MIN_YEAR, MAX_YEAR)
        ),
        "is_unanimous": Column(
            int, Check.isin([0, 1])
        ),
    },
    strict=True,
)


def validate_schema(df, schema, dataset_name):
    """Validate column names, data types, categories and identifiers."""

    expected_columns = set(schema.columns)
    actual_columns = set(df.columns)

    if expected_columns != actual_columns:
        raise ValueError(
            f"Check 2 failed for {dataset_name}. "
            f"Missing columns: {expected_columns - actual_columns}. "
            f"Unexpected columns: {actual_columns - expected_columns}."
        )

    print(f"Check 2 passed: Correct columns in {dataset_name}.")

    validate_completeness(df, dataset_name)

    try:
        schema.validate(df, lazy=True)
    except pa.errors.SchemaErrors as error:
        raise ValueError(
            f"Schema validation failed for {dataset_name}:\n"
            f"{error.failure_cases.to_string(index=False)}"
        ) from error

    print(f"Check 5 passed: Correct data types in {dataset_name}.")
    print(f"Check 6 passed: Unique identifiers in {dataset_name}.")
    print(f"Check 7 passed: Valid schema ranges in {dataset_name}.")
    print(f"Check 8 passed: Recognized categories in {dataset_name}.")


def validate_raw_data(df):
    """Validate raw council voting records before cleaning."""

    validate_schema(df, RAW_SCHEMA, "raw data")

    # Validate date and timestamp formats.
    dates = pd.to_datetime(df["vote_date"], errors="raise")

    pd.to_datetime(
        df["vote_start_date_time"],
        errors="raise",
        utc=True,
    )

    if not dates.dt.year.between(MIN_YEAR, MAX_YEAR).all():
        raise ValueError(
            "Check 7 failed: Vote dates outside the expected year range."
        )

    # Reject whitespace-only text values.
    text_columns = [
        "meeting_type",
        "agenda_description",
        "council_member",
        "vote",
        "decision",
    ]

    for column in text_columns:
        if df[column].str.strip().eq("").any():
            raise ValueError(
                f"Check 4 failed: Blank values in {column}."
            )

    print("Raw data validation passed.")


def validate_processed_data(df, dataset_name):
    """Validate the processed vote-level dataset."""

    validate_schema(df, PROCESSED_SCHEMA, dataset_name)

    # Check consistency between year and vote date.
    if not df["year"].eq(df["vote_date"].dt.year).all():
        raise ValueError(
            f"Check 7 failed: Year/date mismatch in {dataset_name}."
        )

    # Check consistency between decision and binary target.
    expected_target = (
        df["decision"] == "Carried Unanimously"
    ).astype(int)

    if not df["is_unanimous"].eq(expected_target).all():
        raise ValueError(
            f"Check 8 failed: Incorrect target labels in {dataset_name}."
        )

    # Retain flagged anomalies but notify the user.
    anomaly_count = df["decision_anomaly_flag"].sum()

    if anomaly_count > 0:
        warnings.warn(
            f"Check 7 warning: {anomaly_count} potentially "
            f"inconsistent decisions in {dataset_name}. "
            "These observations are retained.",
            UserWarning,
        )

    print(f"Processed data validation passed: {dataset_name}.")


# Check 9: Target distribution.
def validate_target_distribution(df):
    """Validate the target distribution using training data only."""

    if set(df["is_unanimous"].unique()) != {0, 1}:
        raise ValueError(
            "Check 9 failed: Both target classes must be present."
        )

    if df["meeting_type"].nunique() < 2:
        raise ValueError(
            "Check 8 failed: Training data has only one meeting type."
        )

    unanimous_rate = df["is_unanimous"].mean()

    if not MIN_UNANIMOUS_RATE <= unanimous_rate <= MAX_UNANIMOUS_RATE:
        warnings.warn(
            f"Check 9 warning: Unanimous proportion "
            f"{unanimous_rate:.2%} is outside the expected "
            f"range of {MIN_UNANIMOUS_RATE:.0%}–"
            f"{MAX_UNANIMOUS_RATE:.0%}.",
            UserWarning,
        )
    else:
        print(
            f"Check 9 passed: Unanimous proportion "
            f"is {unanimous_rate:.2%}."
        )


# Checks 10 and 11: Training-only association validation.
import numpy as np
from scipy.stats.contingency import association

ASSOCIATION_THRESHOLD = 0.90


def validate_correlations(train_df):
    """Check potentially anomalous associations in training data.

    Cramer's V is used because meeting type and year are
    treated as categorical predictors in the model.
    """

    pairs = [
        (10, "meeting_type", "is_unanimous"),
        (10, "year", "is_unanimous"),
        (11, "meeting_type", "year"),
    ]

    for check_number, first, second in pairs:
        contingency = pd.crosstab(
            train_df[first],
            train_df[second],
        )

        if min(contingency.shape) < 2:
            raise ValueError(
                f"Check {check_number} failed: Association between "
                f"{first} and {second} is undefined."
            )

        score = association(
            contingency.to_numpy(),
            method="cramer",
        )

        if not np.isfinite(score):
            raise ValueError(
                f"Check {check_number} failed: Undefined association "
                f"between {first} and {second}."
            )

        message = (
            f"{first} vs {second}: "
            f"Cramer's V = {score:.4f}"
        )

        if score >= ASSOCIATION_THRESHOLD:
            warnings.warn(
                f"Check {check_number} warning: {message}. "
                f"Association meets or exceeds the threshold "
                f"of {ASSOCIATION_THRESHOLD}. "
                "Investigate potential leakage or redundancy.",
                UserWarning,
            )
        else:
            print(f"Check {check_number} passed: {message}")