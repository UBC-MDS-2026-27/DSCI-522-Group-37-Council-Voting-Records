"""Clean Vancouver council voting records and flag potential data quality issues."""

import os
import sys
from pathlib import Path

import pandas as pd

# Let Python find the src folder.
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from src.clean_data import clean_data


PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW = PROJECT_ROOT / "data/raw/council_voting_records.csv"
PROCESSED = PROJECT_ROOT / "data/processed/council_voting_clean.parquet"
REVIEW = PROJECT_ROOT / "data/processed/votes_to_review.csv"


def main():
    """Clean raw voting records and save cleaned and flagged datasets."""

    df = pd.read_csv(RAW, sep=";")

    print("Original dataset shape:", df.shape)

    cleaned = clean_data(df)

    print("Cleaned dataset shape:", cleaned.shape)

    flag_columns = [
        "conflicting_vote_flag",
        "date_mismatch_flag",
        "decision_anomaly_flag",
        "low_coverage_flag",
    ]

    review_records = cleaned.loc[cleaned[flag_columns].any(axis=1)].copy()

    PROCESSED.parent.mkdir(parents=True, exist_ok=True)

    cleaned.to_parquet(PROCESSED, index=False)
    review_records.to_csv(REVIEW, index=False)

    print("\n--- Cleaning Summary ---")

    print("Original records:", len(df))
    print("Cleaned records:", len(cleaned))
    print("Records removed:", len(df) - len(cleaned))

    print(
        "Conflicting councillor-vote combinations:",
        cleaned.loc[
            cleaned["conflicting_vote_flag"],
            ["vote_number", "council_member"],
        ]
        .drop_duplicates()
        .shape[0],
    )

    print("Date mismatch records:", cleaned["date_mismatch_flag"].sum())

    print(
        "Potentially inconsistent decisions:",
        cleaned.loc[
            cleaned["decision_anomaly_flag"], "vote_number"
        ].nunique(),
    )

    print(
        "Votes with fewer than 11 members:",
        cleaned.loc[
            cleaned["low_coverage_flag"], "vote_number"
        ].nunique(),
    )

    print("\nCleaned data saved to:", PROCESSED)
    print("Review records saved to:", REVIEW)


if __name__ == "__main__":
    main()