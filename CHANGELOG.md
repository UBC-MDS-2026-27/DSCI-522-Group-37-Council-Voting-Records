
# Changelog

## Fixes from earlier feedback (Milestone 4)

- **Peer review (reviewer: `@MiHawkStackOverFlow`):** Reproducing the analysis required running scripts one by one instead of a single command. Added a root `Makefile` with `all`, `clean`, and `publish` targets and untracked `data/raw/` so `make clean` and `make all` reproduce the full pipeline cleanly. ([#87](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/87))

- **Peer review (reviewer: `@MiHawkStackOverFlow`):** Suggested extracting reusable helper functions from `scripts/` into `src/` with docstrings. Moved raw dataset download logic from `scripts/01_download_data.py` into `src/download_data.py` with full docstrings, input validation, and offline `pytest` unit tests in `tests/test_download_data.py`. ([#88](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/88))

- **TA, Milestone 1 (Question 4.4 / Issue [#77](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/issues/77)):** Deducted 1 point for broken links in `CONTRIBUTING.md`. Overhauled `CONTRIBUTING.md` in Milestone 2 ([#45](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/45)), audited and verified all internal and external links, added explicit links to `CODE_OF_CONDUCT.md`, `LICENSE.md`, and GitHub Issues, and added `make all` publishing instructions. ([#89](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/89))

- **TA, Milestone 1 (Question 4.3 / Issue [#76](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/issues/76)):** Deducted 0.5 points because the enforcement contact was not tied to a team member. Updated the Reporting and Enforcement section in `CODE_OF_CONDUCT.md` to include Priyanka Sodhi's name and UBC email address as the designated reporting contact. ([#99](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/99))

- **Peer review (reviewer: `@fifoooooo`):** Suggested moving data cleaning logic into `src/`, replacing assertions with `ValueError`, and splitting complex functions into smaller, testable functions. Refactored cleaning and vote-level aggregation into reusable modules, added docstrings and 10 unit tests, and updated the cleaning scripts to use the shared functions. Added `results/data_summary.csv` to support reproducible reporting. ([Peer review feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/32#issuecomment-7540537222)) ([#98](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/98))

- **TA, Milestone 1 (Question 5.2 / Issue [#78](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/issues/78)):** Strengthened the introduction by explaining the importance of council voting unanimity for civic transparency and understanding institutional voting patterns. Previously addressed in commit [16abeeb](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/commit/16abeeb) and verified in the current report.

- **TA, Milestone 1 (Question 5.6 / Issue #79) and peer review (@MiHawkStackOverFlow):** Migrated manual references to `references.bib`, verified academic DOIs, converted in-text citations to Quarto citation syntax, and confirmed that the bibliography renders correctly.

- **EDA refactoring and testing (#82):** Extracted duplicated aggregation logic into a reusable function, replaced the hardcoded minimum vote threshold with a named constant, and added four unit tests covering normal, edge, and error cases. All 57 project tests passed inside Docker, and checksum verification confirmed that all four EDA outputs remained unchanged.

- **Peer review (hyperparameter tuning / Issue [#94](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/issues/94)):** Updated the Quarto report to reflect GridSearchCV tuning, replaced hardcoded statistics with inline Python expressions, updated coefficient interpretations, and verified consistency between the rendered report and generated analytical outputs.

- **README improvements (Milestone 4):** Updated the project summary, simplified reproducibility instructions using GNU Make, documented cleaning and testing commands, and updated the AI use disclosure.

- **Peer review (Milestone 4 — report improvements):** Added author affiliations, publication date, table of contents, automatic figure and table numbering, captions, and cross-references. Restored the dataset coverage period using inline Python, clarified partial-year coverage for 2026, added meeting-type background with a supporting citation, and reduced repetitive performance discussion.

- **Peer review (reviewer: `@MiHawkStackOverFlow`):** Suggested extracting reusable functions from the modeling script into `src/` with docstrings to improve modularity and documentation. Extracted the logistic regression pipeline builder into `src/build_logistic_model.py`, added input validation and unit tests covering normal, edge, and error cases, and refactored `scripts/04_model_eval.py` to use the shared function. Added `results/model_confusion_matrix.csv` to support reproducible reporting. ([Peer review feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/32#issuecomment-7532405495)) ([#92](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/92))

- **Peer review (reviewer: `@itsluismario`):** Suggested tuning the logistic regression regularization parameter C rather than relying on its default value. Implemented GridSearchCV over six candidate C values for both logistic regression variants using five-fold stratified cross-validation. Selected configurations using balanced accuracy and ROC-AUC without using the held-out test set for tuning. Added `results/model_selected_params.csv` to support dynamic reporting of the selected model and regularization parameter. ([Peer review feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/32#issuecomment-7535994670)) ([#95](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/95))

- **Code of Conduct documentation improvement (follow-up to Issue [#76](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/issues/76)):** Updated the Contributor Covenant attribution in `CODE_OF_CONDUCT.md` to use a descriptive hyperlink, improving documentation readability. ([#96](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/96))

- **Peer review follow-up (reviewer: `@MiHawkStackOverFlow`):** Updated `CONTRIBUTING.md` with instructions for reproducing the complete analysis using GNU Make, cleaning generated outputs, publishing the report, and executing unit tests inside Docker. Clarified documentation and testing expectations for reusable functions. ([Peer review feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/32#issuecomment-7532405495)) ([#97](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/97))

- **Peer review follow-up (reviewer: `@MiHawkStackOverFlow` / Issues [#82](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/issues/82), [#94](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/issues/94), and [#106](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/issues/106)):** Extended the Makefile with explicit dependencies for reusable helper functions, the data summary, confusion matrix, selected model parameters, and bibliography. Replaced independent multiple-output rules with grouped targets and used `uv run --locked` throughout the pipeline to improve reproducibility and incremental execution. ([Peer review feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/32#issuecomment-7532405495)) ([#108](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/108))

## Additional evidence for previously documented fixes

The following links supplement the existing changelog entries:

- **Research motivation (TA Question 5.2):** [PR#100](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/100).
- **Bibliography and references (TA Question 5.6 and `@MiHawkStackOverFlow`):** [Issue#79](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/issues/79), [PR#101](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/101).
- **Dynamic report statistics and hyperparameter tuning (`@itsluismario`):** [Peer review feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/32#issuecomment-7535994670), [PR#103](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/103).
- **EDA refactoring and testing (`@fifoooooo`):** [Peer review feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/32#issuecomment-7540537222), [PR#104](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/104).
- **README reproducibility improvements:** [PR#105](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/105).
- **Final Quarto report improvements (`@itsluismario` and `@fifoooooo`):** [Peer review feedback - itsluismario](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/32#issuecomment-7535994670), [Peer review feedback - fifoooooo](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/32#issuecomment-7540537222), [PR#107](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/pull/107).

## Pending release verification

- **TA, Milestone 1 (Question 7.3 / Issue [#80](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-37-Council-Voting-Records/issues/80)):** Deducted 0.5 points because the GitHub release name deviated from the milestone instructions. The Milestone 4 release will use exactly `3.0.0` as both its name and tag. Final verification and supporting evidence will be recorded in Issue #80 once the release is published.


## Deferred peer review recommendations

The following optional modeling improvements suggested by `@tiger07860` were deferred to future work:

- **Temporal validation:** An additional time-based train/test split could assess generalization to future council votes. The existing stratified random split was retained to maintain consistency with the current evaluation framework.

- **Model interpretability:** Introducing explicit reference categories for one-hot encoded predictors could simplify coefficient interpretation. The existing encoding was retained, and its interpretability limitations are acknowledged in the report.

- **Classification threshold optimization:** Evaluating alternative classification thresholds using cross-validation predictions could improve balanced accuracy. The default threshold was retained to keep the current model comparison consistent and avoid introducing an additional tuning step.

These recommendations remain valuable extensions but were deferred to prioritize reproducibility, testing, hyperparameter tuning, and the completion of the Milestone 4 workflow.

([Peer review feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/32#issuecomment-7532941202))
