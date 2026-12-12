from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal


type LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
type RawRow = dict[str, Any]


@dataclass(frozen=True, slots=True)
class LogRecord:
    timestamp: datetime
    level: LogLevel
    service: str
    message: str


@dataclass(frozen=True, slots=True)
class ValidationError:
    line_number: int
    raw_data: str
    reason: str


