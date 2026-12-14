"""Generate exploratory data analysis outputs from council voting training data."""

import sys
from pathlib import Path

import click
import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Allow direct execution from scripts/ while importing project helpers.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.summarize_unanimity import summarize_unanimity

MIN_MEETING_VOTES = 30

@click.command()
@click.option(
    "--input-path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the processed training CSV file.",
)
@click.option(
    "--output-path",
    type=click.Path(file_okay=False, path_type=Path),
    required=True,
    help="Directory in which to save EDA tables and figures.",
)
def main(input_path, output_path):
    """Generate EDA tables and figures using training data only."""
    train_votes = pd.read_csv(input_path)

    # Check that the input satisfies the EDA data contract.
    required_cols = ["meeting_type", "year", "is_unanimous"]

    missing_cols = [col for col in required_cols if col not in train_votes.columns]

    if missing_cols:
        raise click.ClickException(
            f"Missing required columns: {', '.join(missing_cols)}"
        )

    if train_votes.empty:
        raise click.ClickException("Training dataset is empty.")

    if train_votes[required_cols].isna().any().any():
        raise click.ClickException("Required columns contain missing values.")

    if not pd.api.types.is_string_dtype(train_votes["meeting_type"]):
        raise click.ClickException("meeting_type must contain strings.")

    if not pd.api.types.is_integer_dtype(train_votes["year"]):
        raise click.ClickException("year must contain integers.")

    if (
        not pd.api.types.is_integer_dtype(train_votes["is_unanimous"])
        or not train_votes["is_unanimous"].isin([0, 1]).all()
    ):
        raise click.ClickException("is_unanimous must contain only integers 0 or 1.")

    output_path.mkdir(parents=True, exist_ok=True)

    # Summarize the binary target using training data only.
    target_counts = (
        train_votes["is_unanimous"].value_counts().reindex([0, 1], fill_value=0)
    )

    target_distribution = pd.DataFrame(
        {
            "is_unanimous": [0, 1],
            "label": ["Not unanimous", "Unanimous"],
            "number_of_votes": target_counts.to_numpy(),
            "proportion": target_counts.to_numpy() / len(train_votes),
        }
    )

    target_distribution.to_csv(
        output_path / "target_distribution.csv",
        index=False,
    )

    # Summarize unanimity by meeting type using training data only.
    meeting_summary = (
    summarize_unanimity(train_votes, "meeting_type")
    .sort_values("number_of_votes", ascending=False)
    .reset_index(drop=True)
    )

    meeting_summary.to_csv(
        output_path / "unanimity_by_meeting_type.csv",
        index=False,
    )

    # Summarize unanimity by year using training data only.
    year_summary = (
    summarize_unanimity(train_votes, "year")
    .sort_values("year")
    .reset_index(drop=True)
    )

    year_summary.to_csv(
        output_path / "unanimity_by_year.csv",
        index=False,
    )

    # Visualize unanimity patterns using training data only.
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(6.8, 3.5),
        gridspec_kw={"width_ratios": [1, 1.15]},
        constrained_layout=True,
    )

    # Left plot: unanimity rate by calendar year.
    overall_rate = train_votes["is_unanimous"].mean() * 100

    axes[0].plot(
        year_summary["year"],
        year_summary["unanimous_rate"] * 100,
        marker="o",
        markersize=4.5,
        linewidth=1.8,
        color="#2b6cb0",
    )

    axes[0].axhline(
        overall_rate,
        linestyle="--",
        linewidth=1.2,
        color="#64748b",
        label=f"Training Mean ({overall_rate:.1f}%)",
    )

    axes[0].set_title("By Calendar Year", fontsize=10.5)
    axes[0].set_xlabel("Calendar Year", fontsize=9.5)
    axes[0].set_ylabel("Unanimous Votes (%)", fontsize=9.5)
    axes[0].set_xticks(
        range(
            year_summary["year"].min(),
            year_summary["year"].max() + 1,
            2,
        )
    )
    axes[0].set_ylim(0, 100)
    axes[0].tick_params(labelsize=8.5)
    axes[0].grid(axis="y", linestyle=":", alpha=0.35)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)
    axes[0].legend(
        frameon=False,
        fontsize=8.5,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.24),
    )

    # Right plot: unanimity rate by meeting type with sufficient votes.
    top_meetings = meeting_summary[
        meeting_summary["number_of_votes"] >= MIN_MEETING_VOTES
    ].sort_values("unanimous_rate")

    if top_meetings.empty:
        axes[1].text(
            0.5,
            0.5,
            f"No meeting types with\nat least {MIN_MEETING_VOTES} votes",
            ha="center",
            va="center",
            transform=axes[1].transAxes,
            fontsize=9,
        )
        axes[1].set_yticks([])
    else:
        bars = axes[1].barh(
            top_meetings["meeting_type"],
            top_meetings["unanimous_rate"] * 100,
            color="#2b6cb0",
        )

        for bar in bars:
            val = bar.get_width()
            axes[1].text(
                val + 1.5,
                bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%",
                va="center",
                fontsize=8,
            )

    axes[1].set_title(
    f"By Meeting Type (n ≥ {MIN_MEETING_VOTES})",
    fontsize=10.5,
    )
    axes[1].set_xlabel("Unanimous Votes (%)", fontsize=9.5)
    axes[1].set_xlim(0, 105)
    axes[1].tick_params(labelsize=8.5)
    axes[1].grid(axis="x", linestyle=":", alpha=0.35)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)

    # Save the EDA figure for use in the Quarto report.
    fig.savefig(output_path / "unanimity_eda.png", dpi=300)
    plt.close(fig)

    click.echo(f"Training observations: {len(train_votes)}")
    click.echo(f"Output directory: {output_path}")


if __name__ == "__main__":
    main()
