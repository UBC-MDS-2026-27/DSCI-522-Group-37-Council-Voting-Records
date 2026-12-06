"""Download raw Vancouver City Council voting records from a public URL."""

from pathlib import Path

import click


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
    # Confirm parsed command-line options for the CLI scaffold
    click.echo(f"Configured download from {url} to {output_path}")


if __name__ == "__main__":
    main()
