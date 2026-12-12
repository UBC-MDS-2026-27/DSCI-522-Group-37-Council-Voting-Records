"""Download raw Vancouver City Council voting records from a public URL."""

import os
import sys
from pathlib import Path

import click
import requests

# Let Python find the src folder, one level up from this script
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.download_data import download_data


@click.command()
@click.option(
    "--url",
    type=str,
    required=True,
    help="Public URL of the raw council voting records CSV dataset.",
)
@click.option(
    "--output-path",
    type=click.Path(dir_okay=False, path_type=Path),
    required=True,
    help="File path where the unmodified raw CSV dataset will be saved.",
)
def main(url, output_path):
    """Download the raw council voting dataset without modifying its contents."""
    # Delegate download and validation to reusable src.download_data helper
    try:
        saved_path = download_data(url, output_path)
    except (requests.RequestException, ValueError) as error:
        raise click.ClickException(f"Failed to download dataset: {error}") from error

    click.echo(
        f"Downloaded raw dataset ({saved_path.stat().st_size:,} bytes) to {saved_path}"
    )


if __name__ == "__main__":
    main()
