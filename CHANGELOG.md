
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

