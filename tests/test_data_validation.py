"""Test all 11 council voting data validation checks."""

import sys
import tempfile
import unittest
import warnings
from pathlib import Path

import pandas as pd

# Allow imports from the scripts directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from validate_data import (
    validate_file_format,
    validate_raw_data,
    validate_processed_data,
    validate_target_distribution,
    validate_correlations,
)


class TestDataValidation(unittest.TestCase):
    """Test valid and deliberately corrupted council voting data."""

    @classmethod
    def setUpClass(cls):
        """Load valid datasets once for all tests."""

        cls.raw = pd.read_csv(
            PROJECT_ROOT / "data/raw/council_voting_records.csv",
            sep=";",
        )

        cls.train = pd.read_csv(
            PROJECT_ROOT / "data/processed/council_voting_train.csv",
            parse_dates=["vote_date"],
        )

    def setUp(self):
        """Create independent copies for each test."""

        self.raw_data = self.raw.copy()
        self.train_data = self.train.copy()

    def test_00_valid_data(self):
        """Verify that valid data passes all applicable checks."""

        validate_raw_data(self.raw_data)
        validate_processed_data(self.train_data, "training data")
        validate_target_distribution(self.train_data)
        validate_correlations(self.train_data)

    def test_01_invalid_file_extension(self):
        """Check 1: Reject incorrect file extensions."""

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.txt"
            path.write_text("invalid data")

            with self.assertRaisesRegex(ValueError, "Check 1"):
                validate_file_format(path)

    def test_01_invalid_delimiter(self):
        """Check 1: Reject incorrectly separated CSV files."""

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.csv"

            self.raw_data.head(10).to_csv(
                path, index=False, sep=","
            )

            with self.assertRaisesRegex(ValueError, "Check 1"):
                validate_file_format(path)

    def test_02_missing_column(self):
        """Check 2: Reject missing columns."""

        corrupted = self.raw_data.drop(columns=["meeting_type"])

        with self.assertRaisesRegex(ValueError, "Check 2"):
            validate_raw_data(corrupted)

    def test_02_incorrect_column_name(self):
        """Check 2: Reject incorrect column names."""

        corrupted = self.raw_data.rename(
            columns={"meeting_type": "incorrect_name"}
        )

        with self.assertRaisesRegex(ValueError, "Check 2"):
            validate_raw_data(corrupted)

    def test_03_empty_dataset(self):
        """Check 3: Reject empty datasets."""

        corrupted = self.raw_data.iloc[0:0]

        with self.assertRaisesRegex(ValueError, "Check 3"):
            validate_raw_data(corrupted)

    def test_03_empty_observation(self):
        """Check 3: Reject completely empty observations."""

        corrupted = self.raw_data.astype(object)
        corrupted.iloc[0] = None

        with self.assertRaisesRegex(ValueError, "Check 3"):
            validate_raw_data(corrupted)

    def test_04_missing_values(self):
        """Check 4: Reject missing values."""

        self.raw_data.loc[0, "meeting_type"] = None

        with self.assertRaisesRegex(ValueError, "Check 4"):
            validate_raw_data(self.raw_data)

    def test_04_blank_text(self):
        """Check 4: Reject whitespace-only observations."""

        self.raw_data.loc[0, "council_member"] = " "

        with self.assertRaisesRegex(ValueError, "Check 4"):
            validate_raw_data(self.raw_data)

    def test_05_raw_data_types(self):
        """Check 5: Reject incorrect types in every raw column."""

        for column in self.raw_data.columns:
            with self.subTest(column=column):
                corrupted = self.raw_data.copy()

                if pd.api.types.is_integer_dtype(
                    corrupted[column]
                ):
                    corrupted[column] = (
                        corrupted[column].astype(str)
                    )
                else:
                    corrupted[column] = 123

                with self.assertRaisesRegex(
                    ValueError, "Schema validation failed"
                ):
                    validate_raw_data(corrupted)

    def test_05_processed_data_types(self):
        """Check 5: Reject incorrect processed column types."""

        for column in self.train_data.columns:
            with self.subTest(column=column):
                corrupted = self.train_data.copy()

                if pd.api.types.is_string_dtype(
                    corrupted[column]
                ):
                    corrupted[column] = 123
                else:
                    corrupted[column] = (
                        corrupted[column].astype(str)
                    )

                with self.assertRaisesRegex(
                    ValueError, "Schema validation failed"
                ):
                    validate_processed_data(
                        corrupted, "corrupted training data"
                    )

    def test_06_duplicate_raw_observation(self):
        """Check 6: Reject duplicate raw observations."""

        corrupted = pd.concat(
            [self.raw_data, self.raw_data.iloc[[0]]],
            ignore_index=True,
        )

        with self.assertRaisesRegex(
            ValueError, "Schema validation failed"
        ):
            validate_raw_data(corrupted)

    def test_06_duplicate_processed_observation(self):
        """Check 6: Reject duplicate council votes."""

        corrupted = pd.concat(
            [self.train_data, self.train_data.iloc[[0]]],
            ignore_index=True,
        )

        with self.assertRaisesRegex(
            ValueError, "Schema validation failed"
        ):
            validate_processed_data(
                corrupted, "corrupted training data"
            )

    def test_07_invalid_year(self):
        """Check 7: Reject years outside the expected range."""

        self.train_data.loc[0, "year"] = 1900

        with self.assertRaisesRegex(
            ValueError, "Schema validation failed"
        ):
            validate_processed_data(
                self.train_data, "corrupted training data"
            )

    def test_07_invalid_identifier(self):
        """Check 7: Reject negative identifiers."""

        self.raw_data.loc[0, "vote_number"] = -1

        with self.assertRaisesRegex(
            ValueError, "Schema validation failed"
        ):
            validate_raw_data(self.raw_data)

    def test_07_flagged_anomaly(self):
        """Check 7: Warn about potentially inconsistent decisions."""

        self.train_data.loc[0, "decision_anomaly_flag"] = True

        with self.assertWarnsRegex(UserWarning, "Check 7"):
            validate_processed_data(
                self.train_data, "training data"
            )

    def test_08_invalid_categories(self):
        """Check 8: Reject unexpected category levels."""

        for column in ["meeting_type", "vote", "decision"]:
            with self.subTest(column=column):
                corrupted = self.raw_data.copy()
                corrupted.loc[0, column] = "Invalid Category"

                with self.assertRaisesRegex(
                    ValueError, "Schema validation failed"
                ):
                    validate_raw_data(corrupted)

    def test_08_single_meeting_type(self):
        """Check 8: Reject a single-level meeting type feature."""

        self.train_data["meeting_type"] = "Council"

        with self.assertRaisesRegex(ValueError, "Check 8"):
            validate_target_distribution(self.train_data)

    def test_09_missing_target_class(self):
        """Check 9: Reject a single target class."""

        self.train_data["is_unanimous"] = 1

        with self.assertRaisesRegex(ValueError, "Check 9"):
            validate_target_distribution(self.train_data)

    def test_09_unexpected_target_distribution(self):
        """Check 9: Warn about unexpected target imbalance."""

        self.train_data["is_unanimous"] = 1
        self.train_data.loc[0, "is_unanimous"] = 0

        with self.assertWarnsRegex(UserWarning, "Check 9"):
            validate_target_distribution(self.train_data)

    def test_10_perfect_target_association(self):
        """Check 10: Detect perfect feature-target association."""

        self.train_data["meeting_type"] = (
            self.train_data["is_unanimous"].map(
                {0: "Council", 1: "Public Hearing"}
            )
        )

        with self.assertWarnsRegex(UserWarning, "Check 10"):
            validate_correlations(self.train_data)

    def test_11_perfect_feature_association(self):
        """Check 11: Detect perfect feature-feature association."""

        corrupted = pd.DataFrame(
            {
                "meeting_type": [
                    "Council",
                    "Council",
                    "Public Hearing",
                    "Public Hearing",
                ],
                "year": [2020, 2020, 2021, 2021],
                "is_unanimous": [0, 1, 0, 1],
            }
        )

        with self.assertWarnsRegex(UserWarning, "Check 11"):
            validate_correlations(corrupted)

    def test_11_undefined_association(self):
        """Reject associations involving a constant feature."""

        self.train_data["year"] = 2020

        with self.assertRaisesRegex(ValueError, "Check 10"):
            validate_correlations(self.train_data)


if __name__ == "__main__":
    unittest.main(verbosity=2)