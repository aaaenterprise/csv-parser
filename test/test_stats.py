import unittest
from datetime import datetime

from csv_parser.models import LogRecord, ValidationError
from csv_parser.stats import ValidationSummary


class ValidationSummaryTests(unittest.TestCase):
    def test_update_counts_rows_and_groups_errors_by_reason(self) -> None:
        summary = ValidationSummary()
        results = (
            LogRecord(datetime(2026, 1, 1), "INFO", "api", "ok"),
            ValidationError(3, "bad row", "Invalid timestamp"),
            ValidationError(4, "bad row", "Invalid timestamp"),
            ValidationError(5, "bad row", "Missing message"),
        )

        for result in results:
            summary.update(result)

        self.assertEqual(summary.total_rows, 4)
        self.assertEqual(summary.valid_rows, 1)
        self.assertEqual(summary.invalid_rows, 3)
        self.assertEqual(
            summary.errors_by_reason,
            {"Invalid timestamp": 2, "Missing message": 1},
        )


if __name__ == "__main__":
    unittest.main()
