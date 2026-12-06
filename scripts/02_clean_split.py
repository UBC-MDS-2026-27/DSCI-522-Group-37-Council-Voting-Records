"""Clean, validate, and split Vancouver council voting records."""

from pathlib import Path

import click
import pandas as pd

from clean_data import clean_data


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

    # Load raw data
    df = pd.read_csv(input_path, sep=";")
    click.echo(f"Original dataset shape: {df.shape}")

    # Clean and preprocess data
    cleaned = clean_data(df)

    click.echo(f"Cleaned dataset shape: {cleaned.shape}")
    click.echo(f"Records removed: {len(df) - len(cleaned)}")


if __name__ == "__main__":
    main()