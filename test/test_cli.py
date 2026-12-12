import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from csv_parser.cli import main


class CliTests(unittest.TestCase):
    def test_detects_csv_and_strictly_reports_invalid_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "logs.csv"
            errors_path = Path(directory) / "errors.jsonl"
            input_path.write_text(
                "timestamp,level,service,message\n"
                "2026-01-01T10:00:00+00:00,INFO,api,started\n"
                "not-a-date,ERROR,api,failed\n",
                encoding="utf-8",
            )
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                exit_code = main(
                    [
                        str(input_path),
                        "--errors-out",
                        str(errors_path),
                        "--strict",
                    ]
                )

            self.assertEqual(exit_code, 1)
            self.assertIn("Processed 2 rows: 1 valid, 1 invalid.", output.getvalue())
            error = json.loads(errors_path.read_text(encoding="utf-8"))
            self.assertEqual(error["line_number"], 3)
            self.assertIn("ISO-8601", error["reason"])

    def test_explicit_format_overrides_unknown_extension(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "logs.data"
            input_path.write_text(
                '{"timestamp":"2026-01-01T10:00:00+00:00",'
                '"level":"INFO","service":"api","message":"started"}\n',
                encoding="utf-8",
            )
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                exit_code = main([str(input_path), "--format", "jsonl"])

            self.assertEqual(exit_code, 0)
            self.assertIn("Processed 1 rows: 1 valid, 0 invalid.", output.getvalue())


if __name__ == "__main__":
    unittest.main()