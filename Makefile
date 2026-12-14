# Makefile for the Vancouver City Council Unanimous Vote Prediction pipeline.
#
# Run inside the Docker container from the repository root:
#     docker compose run --rm analysis-env make all

.PHONY : all clean publish

# Default target: run the full analysis, render the report, and publish to docs/
all : publish

# 1. Download raw council voting records from the City of Vancouver Open Data Portal
data/raw/council_voting_records.csv : scripts/01_download_data.py $(wildcard src/download_data.py)
	uv run python scripts/01_download_data.py \
		--url https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/council-voting-records/exports/csv \
		--output-path data/raw/council_voting_records.csv

# 2. Clean, validate, and split raw records into stratified 80/20 train and test sets
# TODO (Issue #82): Add results/data_summary.csv to targets once PR adding it merges
data/processed/council_voting_train.csv data/processed/council_voting_test.csv : \
    data/raw/council_voting_records.csv \
    scripts/02_clean_split.py \
    scripts/clean_data.py \
    scripts/validate_data.py \
    $(wildcard src/*.py)
	uv run python scripts/02_clean_split.py \
		--input-path data/raw/council_voting_records.csv \
		--output-path data/processed \
		--seed 123

# 3. Exploratory data analysis tables and figure (training set only)
results/target_distribution.csv \
results/unanimity_by_meeting_type.csv \
results/unanimity_by_year.csv \
results/unanimity_eda.png : \
    data/processed/council_voting_train.csv \
    scripts/03_exploratory_data_analysis.py \
    $(wildcard src/*.py)
	uv run python scripts/03_exploratory_data_analysis.py \
		--input-path data/processed/council_voting_train.csv \
		--output-path results

# 4. Model cross-validation, selection, test-set evaluation, and serialization
# TODO (Issue #82): Add results/model_confusion_matrix.csv to targets once PR adding it merges
results/model_cv_results.csv \
results/model_test_summary.csv \
results/model_top_coefs.csv \
results/model_diagnostics.png \
results/model_fitted.pkl : \
    data/processed/council_voting_train.csv \
    data/processed/council_voting_test.csv \
    scripts/04_model_eval.py \
    $(wildcard src/*.py)
	uv run python scripts/04_model_eval.py \
		--train-path data/processed/council_voting_train.csv \
		--test-path data/processed/council_voting_test.csv \
		--output-path results \
		--seed 123

# 5. Render the self-contained Quarto HTML report from saved results
# TODO (Issue #82): Add results/data_summary.csv and results/model_confusion_matrix.csv once merged
analysis/council-voting-analysis.html : \
    analysis/council-voting-analysis.qmd \
    $(wildcard analysis/references.bib) \
    data/processed/council_voting_train.csv \
    data/processed/council_voting_test.csv \
    results/target_distribution.csv \
    results/unanimity_by_meeting_type.csv \
    results/unanimity_by_year.csv \
    results/unanimity_eda.png \
    results/model_cv_results.csv \
    results/model_test_summary.csv \
    results/model_top_coefs.csv \
    results/model_diagnostics.png
	uv run quarto render analysis/council-voting-analysis.qmd

# 6. Copy the rendered HTML report to docs/index.html for GitHub Pages
publish : docs/index.html

docs/index.html : analysis/council-voting-analysis.html
	mkdir -p docs
	cp analysis/council-voting-analysis.html docs/index.html
	touch docs/.nojekyll

# Remove pipeline-generated artifacts while preserving docs/ for GitHub Pages
clean :
	rm -rf data/raw data/processed
	rm -rf results
	rm -f analysis/council-voting-analysis.html
	rm -rf analysis/council-voting-analysis_files
