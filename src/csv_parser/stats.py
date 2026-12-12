from dataclasses import dataclass, field

from csv_parser.models import LogRecord, ValidationError


@dataclass(slots=True)
class ValidationSummary:
    total_rows: int = 0
    valid_rows: int = 0
    invalid_rows: int = 0
    errors_by_reason: dict[str, int] = field(default_factory=dict)

    def update(self, result: LogRecord | ValidationError) -> None:
        self.total_rows += 1

        if isinstance(result, ValidationError):
            self.invalid_rows += 1
            self.errors_by_reason[result.reason] = (
                self.errors_by_reason.get(result.reason, 0) + 1
            )
        else:
            self.valid_rows += 1