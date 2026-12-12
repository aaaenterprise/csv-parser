import argparse
import json
from contextlib import ExitStack
from pathlib import Path
from typing import Literal

from csv_parser.models import ValidationError
from csv_parser.readers import read_csv, read_jsonl
from csv_parser.stats import ValidationSummary
from csv_parser.validator import validate_stream


InputFormat = Literal["csv", "jsonl"]


def _resolve_format(
    file_path: Path,
    requested_format: InputFormat | None,
    parser: argparse.ArgumentParser,
) -> InputFormat:
    if requested_format is not None:
        return requested_format

    extension = file_path.suffix.lower()
    if extension == ".csv":
        return "csv"
    if extension == ".jsonl":
        return "jsonl"

    parser.error(
        "cannot detect input format from the file extension; "
        "use --format csv or --format jsonl"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate CSV or JSONL log files.")
    parser.add_argument("file_path", type=Path, help="Path to the input file")
    parser.add_argument(
        "--format",
        choices=("csv", "jsonl"),
        help="Input format (detected from the file extension by default)",
    )
    parser.add_argument(
        "--errors-out",
        type=Path,
        default='.errors.jsonl',
        help="Write invalid rows as JSON Lines to this file",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with status 1 if any invalid rows are found",
    )
    args = parser.parse_args(argv)

    input_format = _resolve_format(args.file_path, args.format, parser)
    if (
        args.errors_out is not None
        and args.file_path.resolve() == args.errors_out.resolve()
    ):
        parser.error("--errors-out must not refer to the input file")

    reader = read_csv if input_format == "csv" else read_jsonl
    summary = ValidationSummary()

    with ExitStack() as stack:
        errors_file = (
            stack.enter_context(args.errors_out.open("w", encoding="utf-8"))
            if args.errors_out is not None
            else None
        )

        for result in validate_stream(reader(str(args.file_path))):
            summary.update(result)
            if isinstance(result, ValidationError) and errors_file is not None:
                errors_file.write(
                    json.dumps(
                        {
                            "line_number": result.line_number,
                            "raw_data": result.raw_data,
                            "reason": result.reason,
                        }
                    )
                    + "\n"
                )

    print(
        f"Processed {summary.total_rows} rows: "
        f"{summary.valid_rows} valid, {summary.invalid_rows} invalid."
    )
    for reason, count in summary.errors_by_reason.items():
        print(f"{count} row(s): {reason}")

    return 1 if args.strict and summary.invalid_rows else 0


if __name__ == "__main__":
    raise SystemExit(main())