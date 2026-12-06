"""Clean, validate, and split Vancouver council voting records."""

from pathlib import Path

import click
from sklearn.model_selection import train_test_split

from clean_data import clean_data
from validate_data import (
    validate_file_format,
    validate_raw_data,
    validate_processed_data,
    validate_target_distribution,
    validate_correlations,
)


def aggregate_votes(df_clean):
    """Aggregate individual voting records into one row per council vote."""

    # Check that vote identifiers are not missing.
    assert df_clean["vote_number"].notna().all(), (
        "Missing vote numbers found."
    )

    # Check consistency within each council vote.
    consistency = (
        df_clean.groupby("vote_number")[
            ["meeting_id", "meeting_type", "vote_date", "decision"]
        ]
        .nunique(dropna=False)
    )

    assert consistency.eq(1).all().all(), (
        "Inconsistent records found within a council vote."
    )

    # Construct one observation per council vote.
    df_votes = (
        df_clean.groupby("vote_number", as_index=False)
        .agg(
            meeting_type=("meeting_type", "first"),
            vote_date=("vote_date", "first"),
            decision=("decision", "first"),
            decision_anomaly_flag=("decision_anomaly_flag", "any"),
        )
    )

    # Extract the calendar year.
    df_votes["year"] = df_votes["vote_date"].dt.year.astype("int64")

    # Validate decision categories.
    valid_decisions = {"Carried Unanimously", "Carried", "Lost"}

    assert df_votes["decision"].isin(valid_decisions).all(), (
        "Unexpected or missing decision categories found."
    )

    # Create the binary target variable.
    df_votes["is_unanimous"] = (
        df_votes["decision"] == "Carried Unanimously"
    ).astype(int)

    assert df_votes["vote_number"].is_unique, (
        "Duplicate council votes found."
    )

    return df_votes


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
    shared_votes = (
        set(train_votes["vote_number"])
        & set(test_votes["vote_number"])
    )

    assert len(shared_votes) == 0, "Train/test overlap detected."

    # Verify that all observations are retained.
    assert len(train_votes) + len(test_votes) == len(df_votes)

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

    # Print split summary.
    click.echo("\n--- Train/Test Split Summary ---")

    click.echo(f"Training dataset shape: {train_votes.shape}")
    click.echo(f"Testing dataset shape: {test_votes.shape}")
    click.echo(f"Shared council votes: {len(shared_votes)}")

    click.echo(
        f"Training unanimous proportion: "
        f"{train_votes['is_unanimous'].mean():.3f}"
    )

    click.echo(
        f"Testing unanimous proportion: "
        f"{test_votes['is_unanimous'].mean():.3f}"
    )

    click.echo(f"Training data saved to: {train_path}")
    click.echo(f"Testing data saved to: {test_path}")

    click.echo("\nCleaning, validation, and splitting completed.")


if __name__ == "__main__":
    main()