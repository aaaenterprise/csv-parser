import csv
import json
import logging
from collections.abc import Iterator

from csv_parser.models import RawRow


logger = logging.getLogger(__name__)




def read_csv(file_path: str) -> Iterator[tuple[int, RawRow]]:
    with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        for row in reader:
            yield reader.line_num, row


def read_jsonl(file_path: str) -> Iterator[tuple[int, RawRow]]:
    with open(file_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                logger.warning(
                    "Skipping invalid JSON on line %d: %s",
                    line_number,
                    error.msg,
                )
                continue

            if not isinstance(row, dict):
                logger.warning(
                    "Skipping non-object JSON value on line %d",
                    line_number,
                )
                continue

            yield line_number, row