import argparse
import csv
import random
from datetime import datetime, timedelta, timezone


DEFAULT_ROWS = 1_000_000
MIN_ROWS = 1_000_000
MAX_ROWS = 5_000_000
OUTPUT_FILE = "large_logs.csv"

LOG_LEVELS = ("INFO", "WARNING", "ERROR", "DEBUG", "CRITICAL")
SERVICES = ("auth-service", "billing-api", "csv-worker", "web-frontend")
MESSAGES = (
    "Request completed successfully",
    "Connection timed out",
    "User authentication succeeded",
    "Failed to process uploaded file",
    "Retrying request after temporary failure",
)


def generate_data(row_count: int, output_path: str = OUTPUT_FILE) -> int:
    malformed_rows = 0
    now = datetime.now(timezone.utc)

    with open(output_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("timestamp", "level", "service", "message"))

        for _ in range(row_count):
            timestamp = (
                now - timedelta(seconds=random.randint(0, 30 * 24 * 60 * 60))
            ).isoformat(timespec="seconds")
            level = random.choice(LOG_LEVELS)
            service = random.choice(SERVICES)
            message = random.choice(MESSAGES)

            if random.random() < 0.05:
                malformed_rows += 1
                corruption = random.choice(("timestamp", "level", "missing_field"))
                if corruption == "timestamp":
                    timestamp = "not-a-timestamp"
                elif corruption == "level":
                    level = "INVALID"
                else:
                    writer.writerow((timestamp, level, service))
                    continue

            writer.writerow((timestamp, level, service, message))

    return malformed_rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate sample CSV log data.")
    parser.add_argument(
        "--rows",
        type=int,
        default=DEFAULT_ROWS,
        help=f"Number of log rows ({MIN_ROWS:,} to {MAX_ROWS:,}; default: {DEFAULT_ROWS:,})",
    )
    args = parser.parse_args()

    if not MIN_ROWS <= args.rows <= MAX_ROWS:
        parser.error(f"--rows must be between {MIN_ROWS:,} and {MAX_ROWS:,}")

    malformed_rows = generate_data(args.rows)
    print(
        f"Wrote {args.rows:,} log rows to {OUTPUT_FILE} "
        f"({malformed_rows:,} intentionally malformed)."
    )


if __name__ == "__main__":
    main()
