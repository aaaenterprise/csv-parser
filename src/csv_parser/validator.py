from collections.abc import Iterator
from datetime import datetime

from csv_parser.models import LogLevel, LogRecord, RawRow, ValidationError


REQUIRED_FIELDS = ("timestamp", "level", "service", "message")
VALID_LEVELS: dict[str, LogLevel] = {
    "DEBUG": "DEBUG",
    "INFO": "INFO",
    "WARNING": "WARNING",
    "ERROR": "ERROR",
    "CRITICAL": "CRITICAL",
}


def _validation_error(
    line_number: int,
    row: RawRow,
    reason: str,
) -> ValidationError:
    return ValidationError(line_number, repr(row), reason)


def validate_row(line_number: int, row: RawRow) -> LogRecord | ValidationError:
    missing_fields = [field for field in REQUIRED_FIELDS if field not in row]
    if missing_fields:
        return _validation_error(
            line_number,
            row,
            f"Missing required field(s): {', '.join(missing_fields)}",
        )

    raw_timestamp = row["timestamp"]
    if not isinstance(raw_timestamp, str):
        return _validation_error(line_number, row, "Timestamp must be a string")
    try:
        timestamp = datetime.fromisoformat(raw_timestamp)
    except ValueError:
        return _validation_error(
            line_number,
            row,
            "Timestamp must be a valid ISO-8601 datetime",
        )

    raw_level = row["level"]
    if not isinstance(raw_level, str) or raw_level not in VALID_LEVELS:
        return _validation_error(
            line_number,
            row,
            f"Invalid log level: {raw_level!r}",
        )
    level = VALID_LEVELS[raw_level]

    service = row["service"]
    if not isinstance(service, str):
        return _validation_error(line_number, row, "Service must be a string")

    message = row["message"]
    if not isinstance(message, str) or not message.strip():
        return _validation_error(
            line_number,
            row,
            "Message must be a non-empty string",
        )

    return LogRecord(
        timestamp=timestamp,
        level=level,
        service=service,
        message=message,
    )


def validate_stream(
    rows: Iterator[tuple[int, RawRow]],
) -> Iterator[LogRecord | ValidationError]:
    for line_number, row in rows:
        yield validate_row(line_number, row)