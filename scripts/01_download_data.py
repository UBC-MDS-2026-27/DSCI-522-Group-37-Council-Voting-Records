"""Download raw Vancouver City Council voting records from a public URL."""

from pathlib import Path

import click
import requests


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
    # Ensure parent directories exist on a fresh clone
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Fetch raw dataset bytes over HTTP with a timeout and status check
    try:
        response = requests.get(url, timeout=120)
        response.raise_for_status()
    except requests.RequestException as error:
        raise click.ClickException(f"Failed to download dataset: {error}") from error

    # Guard against an unexpectedly empty response body
    if not response.content:
        raise click.ClickException("Downloaded dataset is empty.")

    # Write raw semicolon-separated bytes untouched to disk
    output_path.write_bytes(response.content)
    click.echo(
        f"Downloaded raw dataset ({len(response.content):,} bytes) to {output_path}"
    )


if __name__ == "__main__":
    main()
