import csv
import tempfile
import tracemalloc
import unittest
from pathlib import Path

from csv_parser.readers import read_csv
from csv_parser.stats import ValidationSummary
from csv_parser.validator import validate_stream


class StreamingMemoryTests(unittest.TestCase):
    def test_processing_many_rows_uses_bounded_memory(self) -> None:
        row_count = 100_000
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "logs.csv"
            with file_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(("timestamp", "level", "service", "message"))
                for _ in range(row_count):
                    writer.writerow(
                        (
                            "2026-01-01T10:00:00+00:00",
                            "INFO",
                            "api",
                            "request completed",
                        )
                    )

            summary = ValidationSummary()
            tracemalloc.start()
            try:
                for result in validate_stream(read_csv(str(file_path))):
                    summary.update(result)
                _, peak_bytes = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()

        self.assertEqual(summary.total_rows, row_count)
        self.assertEqual(summary.valid_rows, row_count)
        self.assertEqual(summary.invalid_rows, 0)
        self.assertLess(peak_bytes, 2 * 1024 * 1024)


if __name__ == "__main__":
    unittest.main()