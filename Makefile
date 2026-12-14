
# Makefile for the Vancouver City Council Unanimous Vote Prediction pipeline.
#
# Run inside Docker from the repository root:
# docker compose run --rm analysis-env make all

.PHONY: all clean publish

# Default target: reproduce all outputs and publish the report.
all: publish

# 1. Download raw council voting records.
data/raw/council_voting_records.csv: \
    scripts/01_download_data.py \
    src/download_data.py
	uv run --locked python scripts/01_download_data.py \
		--url https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/council-voting-records/exports/csv \
		--output-path data/raw/council_voting_records.csv

# 2. Clean, validate, aggregate, and split the data.
data/processed/council_voting_train.csv \
data/processed/council_voting_test.csv \
results/data_summary.csv &: \
    data/raw/council_voting_records.csv \
    scripts/02_clean_split.py \
    scripts/validate_data.py \
    src/clean_data.py \
    src/aggregate_votes.py
	uv run --locked python scripts/02_clean_split.py \
		--input-path data/raw/council_voting_records.csv \
		--output-path data/processed \
		--seed 123

# 3. Generate exploratory summaries and visualization.
results/target_distribution.csv \
results/unanimity_by_meeting_type.csv \
results/unanimity_by_year.csv \
results/unanimity_eda.png &: \
    data/processed/council_voting_train.csv \
    scripts/03_exploratory_data_analysis.py \
    src/summarize_unanimity.py
	uv run --locked python scripts/03_exploratory_data_analysis.py \
		--input-path data/processed/council_voting_train.csv \
		--output-path results

# 4. Train, tune, select, and evaluate the models.
results/model_cv_results.csv \
results/model_test_summary.csv \
results/model_top_coefs.csv \
results/model_diagnostics.png \
results/model_fitted.pkl \
results/model_confusion_matrix.csv \
results/model_selected_params.csv &: \
    data/processed/council_voting_train.csv \
    data/processed/council_voting_test.csv \
    scripts/04_model_eval.py \
    src/build_logistic_model.py
	uv run --locked python scripts/04_model_eval.py \
		--train-path data/processed/council_voting_train.csv \
		--test-path data/processed/council_voting_test.csv \
		--output-path results \
		--seed 123

# 5. Render the self-contained Quarto report.
analysis/council-voting-analysis.html: \
    analysis/council-voting-analysis.qmd \
    analysis/references.bib \
    data/processed/council_voting_train.csv \
    data/processed/council_voting_test.csv \
    results/data_summary.csv \
    results/target_distribution.csv \
    results/unanimity_by_meeting_type.csv \
    results/unanimity_by_year.csv \
    results/unanimity_eda.png \
    results/model_cv_results.csv \
    results/model_test_summary.csv \
    results/model_top_coefs.csv \
    results/model_diagnostics.png \
    results/model_fitted.pkl \
    results/model_confusion_matrix.csv \
    results/model_selected_params.csv
	uv run --locked quarto render analysis/council-voting-analysis.qmd

# 6. Publish the rendered report to GitHub Pages.
publish: docs/index.html docs/.nojekyll

docs/index.html: analysis/council-voting-analysis.html
	mkdir -p docs
	cp analysis/council-voting-analysis.html docs/index.html

docs/.nojekyll:
	mkdir -p docs
	touch docs/.nojekyll

# Remove generated analysis artifacts while preserving docs/.
clean:
	rm -rf data/raw data/processed
	rm -rf results
	rm -f analysis/council-voting-analysis.html
	rm -rf analysis/council-voting-analysis_files
