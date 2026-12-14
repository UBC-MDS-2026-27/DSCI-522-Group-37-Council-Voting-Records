# Predicting Unanimous Approval in Vancouver City Council Votes

**Authors:** Adnan Ali Syed, Chloe Surbeck, Priyanka Sodhi, and Sam Xu (Group 37, UBC Master of Data Science — DSCI 522)

## Summary

This project investigates whether meeting type and calendar year can predict whether a Vancouver City Council vote will be carried unanimously. Using publicly available council voting records, we compare tuned logistic regression models against a majority-class dummy classifier.

Our findings suggest that meeting type and year provide modest predictive signal, although relying solely on institutional metadata limits predictive performance. The published report contains the detailed methodology, visualizations, model performance, and discussion.

## Published Report

You can read the full rendered analysis, including exploratory visualizations, model diagnostics, and discussion, on GitHub Pages: [Vancouver City Council Voting Analysis Report](https://ubc-mds-2026-27.github.io/DSCI-522-Group-37-Council-Voting-Records/).

## How to Run the Analysis

To reproduce the analysis, you need [Git](https://git-scm.com/), [Docker Desktop](https://www.docker.com/products/docker-desktop/) running, and an internet connection.

### Setup

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records.git
cd DSCI-522-Group-37-Council-Voting-Records
```

Ensure that an SSH public key exists at `~/.ssh/id_ed25519.pub`. If you do not already have one, generate it using:

```bash
ssh-keygen -t ed25519
```

Ensure your global Git name and email are configured, then download the published Docker image:

```bash
docker compose pull
```

### Run the Analysis

From the repository root, run:

```bash
docker compose run --rm analysis-env make all
```

This command downloads the data, cleans and splits it, generates exploratory outputs, trains and evaluates the models, renders the Quarto report, and copies the rendered report to `docs/index.html`.

The pipeline downloads data from a live public source, so results may change as new voting records become available.

Open `analysis/council-voting-analysis.html` in your browser to view the rendered report.

### Clean Generated Outputs

To remove generated analysis outputs and reproduce the analysis from scratch, run:

```bash
docker compose run --rm analysis-env make clean
docker compose run --rm analysis-env make all
```

The `clean` target preserves the published report in `docs/`.

### Run Tests

To run the complete test suite inside Docker:

```bash
docker compose run --rm analysis-env uv run --locked python -m pytest -v
```

For interactive development, SSH configuration, package updates, and contribution guidelines, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Dependencies

Running the analysis locally requires Git and Docker Desktop. Inside the container, the project uses Ubuntu Linux (`rocker/r-ver:4.6.2`), Quarto `1.11.9`, and Python `3.14` with packages managed and pinned via `uv`. All system and Python dependencies are defined in [Dockerfile](Dockerfile), [pyproject.toml](pyproject.toml), and [uv.lock](uv.lock).

## Licenses

This repository uses the MIT License for all software and code, and the Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0) license for the written report and documentation. Full license texts are provided in [LICENSE.md](LICENSE.md).

## AI Use Statement

Our team used generative AI tools (ChatGPT and Google Gemini) to assist with documentation, troubleshooting, code refactoring, unit test development, Quarto formatting, consistency checks, and GitHub issue tracking. AI also directly updated Issue #82 at a team member's request. Team members reviewed and verified AI-assisted contributions and take full responsibility for the submitted work. Example prompts we used include:

- *"Check our Quarto report prose to make sure no code-style variable names appear in text and all acronyms are spelled out on first use."*
- *"Help troubleshoot why `ssh` into our Docker container returns `Permission denied (publickey)` on Windows Docker Desktop."*
- *"Tighten this Results and Discussion draft so it is more concise while keeping all exact test-set metrics."*
- *"Extract duplicated EDA aggregation logic into a reusable function and develop unit tests."*