import unittest
from datetime import datetime, timezone

from csv_parser.models import LogRecord, ValidationError
from csv_parser.validator import validate_row, validate_stream


VALID_ROW = {
    "timestamp": "2026-12-12T10:00:00+00:00",
    "level": "INFO",
    "service": "api",
    "message": "Request completed",
}


class ValidatorTests(unittest.TestCase):
    def test_valid_row_becomes_log_record(self) -> None:
        result = validate_row(2, VALID_ROW)

        self.assertEqual(
            result,
            LogRecord(
                datetime(2026, 12, 12, 10, 0, tzinfo=timezone.utc),
                "INFO",
                "api",
                "Request completed",
            ),
        )

    def test_invalid_rows_return_validation_errors(self) -> None:
        invalid_rows = (
            ({key: value for key, value in VALID_ROW.items() if key != "service"},
             "Missing required field"),
            ({**VALID_ROW, "timestamp": "not-a-date"}, "ISO-8601"),
            ({**VALID_ROW, "level": "TRACE"}, "Invalid log level"),
            ({**VALID_ROW, "message": "  "}, "non-empty"),
        )

        for row, expected_reason in invalid_rows:
            with self.subTest(row=row):
                result = validate_row(7, row)
                self.assertIsInstance(result, ValidationError)
                self.assertEqual(result.line_number, 7)
                self.assertIn(expected_reason, result.reason)
                self.assertEqual(result.raw_data, repr(row))

    def test_stream_yields_each_validation_result_in_order(self) -> None:
        rows = iter(
            [
                (2, VALID_ROW),
                (3, {**VALID_ROW, "level": "TRACE"}),
            ]
        )

        results = list(validate_stream(rows))

        self.assertIsInstance(results[0], LogRecord)
        self.assertIsInstance(results[1], ValidationError)
        self.assertEqual(results[1].line_number, 3)


if __name__ == "__main__":
    unittest.main()