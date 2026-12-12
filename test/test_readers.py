import tempfile
import unittest
from pathlib import Path

from csv_parser.readers import read_csv, read_jsonl


class ReaderTests(unittest.TestCase):
    def test_csv_reader_handles_utf8_bom(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "logs.csv"
            file_path.write_text(
                "\ufefftimestamp,level\n2026-01-01,INFO\n",
                encoding="utf-8",
            )

            rows = read_csv(str(file_path))

            self.assertEqual(
                next(rows),
                (2, {"timestamp": "2026-01-01", "level": "INFO"}),
            )
            rows.close()

    def test_csv_rows_are_yielded_with_file_line_numbers(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "logs.csv"
            file_path.write_text(
                "timestamp,level\n2026-01-01,INFO\n2026-01-02,ERROR\n",
                encoding="utf-8",
            )

            rows = read_csv(str(file_path))
            self.assertEqual(next(rows), (2, {"timestamp": "2026-01-01", "level": "INFO"}))
            self.assertEqual(next(rows), (3, {"timestamp": "2026-01-02", "level": "ERROR"}))
            rows.close()

    def test_jsonl_skips_bad_lines_and_continues(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "logs.jsonl"
            file_path.write_text(
                '{"level":"INFO"}\nnot-json\n42\n{"level":"ERROR"}\n',
                encoding="utf-8",
            )

            with self.assertLogs("csv_parser.readers", level="WARNING") as logs:
                rows = list(read_jsonl(str(file_path)))

            self.assertEqual(rows, [(1, {"level": "INFO"}), (4, {"level": "ERROR"})])
            self.assertEqual(len(logs.records), 2)


if __name__ == "__main__":
    unittest.main()