# CSV Parser

## Validate a log file

Run the CLI with a CSV or JSONL file. The format is detected from `.csv` or
`.jsonl`; specify `--format` when the file has another extension:

```powershell
uv run csv-parser logs.csv
uv run csv-parser logs.data --format jsonl
```

Write invalid rows to a JSON Lines file and return a non-zero status if any
validation errors are found:

```powershell
uv run csv-parser logs.csv --errors-out invalid_rows.jsonl --strict
```

## Generate sample log data

From the project directory, generate the default 1,000,000-row `large_logs.csv`:

```powershell
uv run python scripts\generate_data.py
```

Choose any row count from 1,000,000 to 5,000,000 with `--rows`. For example:

```powershell
uv run python scripts\generate_data.py --rows 5000000
```

About 5% of the generated rows contain an invalid timestamp, log level, or missing field.