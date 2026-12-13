"""Clean, validate, and split Vancouver council voting records."""

import os
import sys
from pathlib import Path

import click
import pandas as pd
from sklearn.model_selection import train_test_split

# Let Python find the src folder, one level up from this script.
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from src.clean_data import clean_data
from src.aggregate_votes import aggregate_votes
from validate_data import (
    validate_file_format,
    validate_raw_data,
    validate_processed_data,
    validate_target_distribution,
    validate_correlations,
)


@click.command()
@click.option(
    "--input-path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the raw council voting records CSV file.",
)
@click.option(
    "--output-path",
    type=click.Path(file_okay=False, path_type=Path),
    required=True,
    help="Directory where processed datasets will be saved.",
)
@click.option(
    "--seed",
    type=int,
    default=123,
    show_default=True,
    help="Random seed for reproducible train/test splitting.",
)
def main(input_path, output_path, seed):
    """Clean, validate, and split council voting records."""

    output_path.mkdir(parents=True, exist_ok=True)

    # Load and validate raw data.
    click.echo("\n--- Raw Data Validation ---")

    df = validate_file_format(input_path)
    validate_raw_data(df)

    click.echo(f"Original dataset shape: {df.shape}")

    # Clean and preprocess data.
    click.echo("\n--- Data Cleaning ---")

    cleaned = clean_data(df)

    click.echo(f"Cleaned dataset shape: {cleaned.shape}")
    click.echo(f"Records removed: {len(df) - len(cleaned)}")

    # Aggregate individual records into council votes.
    click.echo("\n--- Vote-Level Aggregation ---")

    df_votes = aggregate_votes(cleaned)

    click.echo(f"Vote-level dataset shape: {df_votes.shape}")
    click.echo(f"One row per vote: {df_votes['vote_number'].is_unique}")

    click.echo("\nVote-level columns:")
    click.echo(df_votes.columns.tolist())

    click.echo("\nTarget distribution:")
    click.echo(df_votes["is_unanimous"].value_counts().to_string())

    # Validate aggregated data before splitting.
    click.echo("\n--- Vote-Level Data Validation ---")

    validate_processed_data(df_votes, "vote-level data")

    # Perform stratified 80/20 train-test split.
    train_votes, test_votes = train_test_split(
        df_votes,
        test_size=0.20,
        random_state=seed,
        stratify=df_votes["is_unanimous"],
    )

    # Verify that no council vote appears in both datasets.
    shared_votes = set(train_votes["vote_number"]) & set(test_votes["vote_number"])

    if shared_votes:
        raise ValueError("Train/test overlap detected.")

    # Verify that all observations are retained.
    if len(train_votes) + len(test_votes) != len(df_votes):
        raise ValueError("Train/test split did not retain all observations.")

    # Validate training dataset.
    click.echo("\n--- Training Data Validation ---")

    validate_processed_data(train_votes, "training data")

    # Check target distribution using training data only.
    validate_target_distribution(train_votes)

    # Checks 10 and 11: Training-only association validation.
    click.echo("\n--- Training Association Validation ---")

    validate_correlations(train_votes)

    # Validate testing dataset schema.
    click.echo("\n--- Testing Data Validation ---")

    validate_processed_data(test_votes, "testing data")

    # Save datasets only after validation succeeds.
    train_path = output_path / "council_voting_train.csv"
    test_path = output_path / "council_voting_test.csv"

    train_votes.to_csv(train_path, index=False)
    test_votes.to_csv(test_path, index=False)

    # Save record-level cleaning summary for the report.
    summary_path = (
        Path(__file__).resolve().parent.parent / "results" / "data_summary.csv"
    )

    summary_path.parent.mkdir(parents=True, exist_ok=True)

    data_summary = pd.DataFrame(
        {
            "raw_count": [len(df)],
            "removed_count": [len(df) - len(cleaned)],
            "cleaned_count": [len(cleaned)],
        }
    )

    data_summary.to_csv(summary_path, index=False)

    # Print split summary.
    click.echo("\n--- Train/Test Split Summary ---")

    click.echo(f"Training dataset shape: {train_votes.shape}")
    click.echo(f"Testing dataset shape: {test_votes.shape}")
    click.echo(f"Shared council votes: {len(shared_votes)}")

    click.echo(
        f"Training unanimous proportion: " f"{train_votes['is_unanimous'].mean():.3f}"
    )

    click.echo(
        f"Testing unanimous proportion: " f"{test_votes['is_unanimous'].mean():.3f}"
    )

    click.echo(f"Training data saved to: {train_path}")
    click.echo(f"Testing data saved to: {test_path}")
    click.echo(f"Data summary saved to: {summary_path}")

    click.echo("\nCleaning, validation, and splitting completed.")


if __name__ == "__main__":
    main()
