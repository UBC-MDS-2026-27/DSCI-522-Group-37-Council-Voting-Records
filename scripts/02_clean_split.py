"""Clean, validate, and split Vancouver council voting records."""

from pathlib import Path

import click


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

    click.echo(f"Input path: {input_path}")
    click.echo(f"Output path: {output_path}")
    click.echo(f"Random seed: {seed}")


if __name__ == "__main__":
    main()