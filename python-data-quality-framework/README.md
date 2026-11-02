# Python Data Quality Framework

A command line tool for checking dataset quality and comparing a source dataset with a target dataset. It reads CSV, JSON record arrays, and Parquet files, applies schema and business rules, and writes machine-readable reports. The project uses local synthetic data so it can run without external services.

## Requirements

- Python 3.12 or newer
- Docker for the container example

## Install

From this directory:

```bash
python -m venv .venv
```

On macOS or Linux, activate with `source .venv/bin/activate`. On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Then install:

```bash
python -m pip install -e '.[dev]'
```

The runtime dependencies are pandas and PyArrow. PyArrow provides Parquet support. Pytest, Ruff, Mypy, and pandas type stubs are development dependencies.

## Commands

Validate a dataset:

```bash
pdqf validate --input examples/orders.json --config examples/orders_schema.json \
  --json-report reports/validation.json --csv-report reports/validation.csv
```

The example returns exit code `0`. A local run produced `"rows": 3`, `"columns": 5`, and `"issues": 0` in the JSON result.

Compare two datasets on one or more keys:

```bash
pdqf compare --source examples/orders.json --target examples/orders_target.csv \
  --key order_id --json-report reports/comparison.json --csv-report reports/comparison.csv
```

This example returns exit code `1` because it finds one source-only row, one target-only row, and one changed `amount` value for `order_id=2`. The observed report contains `"source_only": 1`, `"target_only": 1`, and `"value_differences": 1`.

Filter records after an exclusive watermark before validating or comparing:

```bash
pdqf validate --input examples/orders.json --config examples/orders_schema.json \
  --incremental-column updated_at --incremental-kind date --since 2026-01-01T10:00:00Z
```

Use `--incremental-kind number` for numeric IDs. Supply `--since` and `--incremental-column` together. Invalid values fail with exit code `2` instead of disappearing from the batch. Comparison applies the same watermark to both datasets.

Compare pandas duplicate detection with a Python dictionary implementation on synthetic values:

```bash
pdqf benchmark --rows 100000
```

The command checks that both implementations agree and prints measured times in seconds. A local Windows run reported `100000` duplicate rows, `0.0175` seconds for pandas, and `0.0373` seconds for the Python dictionary implementation. Timing varies by machine and run; it is not a performance guarantee.

Exit codes are `0` for no quality issues, `1` for quality findings, and `2` for input, configuration, or report errors. The result JSON goes to stdout; structured log events go to stderr. JSON reports include statistics, findings, and individual value differences. CSV reports contain issue, difference, and statistic rows.

## Configuration

The schema is a JSON object with `columns` and `rules`. Each column has a `type` (`integer`, `number`, `string`, `boolean`, or `datetime`) and optional `nullable` and `unique` flags. Rules specify a `column`, an operator, and a `value`. Supported operators are `eq`, `ne`, `gt`, `ge`, `lt`, `le`, `in`, `not_in`, and `regex`. See [the example schema](examples/orders_schema.json).

For example:

```json
{
  "columns": {"order_id": {"type": "integer", "nullable": false, "unique": true}},
  "rules": [{"column": "order_id", "op": "gt", "value": 0}]
}
```

## Tests and quality checks

```bash
pytest -q
ruff check .
ruff format --check .
mypy src
```

During local verification with Python 3.12, Pytest reported `19 passed`; Ruff checks and formatting passed; Mypy reported no issues in 11 source files. The tests cover file formats, corrupt input, empty datasets, nulls, wrong types, duplicates, invalid dates, incremental boundaries, composite keys, CLI exit codes, reports, and a 100,000-row synthetic benchmark input. GitHub Actions runs these checks and a container smoke test on changes to this directory.

Build and run the container from this directory:

```bash
docker build -t pdqf .
docker run --rm pdqf validate --input examples/orders.json --config examples/orders_schema.json
```

To write reports from a container, mount a host directory at `/app/reports` and pass a path under `reports/` to a report flag.

## Architecture and debugging

`src/data_quality/io.py` loads files; `validate.py` applies checks; `compare.py` aligns unique keys; `incremental.py` filters by watermark; `reporting.py` writes reports; `cli.py` handles command behavior. [Architecture notes](docs/architecture.md) explain the boundaries and tradeoffs. [Debugging cases](docs/debugging.md) document duplicate-key joins, inclusive watermarks, invalid dates, and a type error found during development, each with a reproducer and regression test.

## Decisions and limitations

The implementation uses pandas for vectorized checks and explicit key alignment. Ambiguous duplicate keys are reported and excluded from comparison on both sides. The in-memory approach keeps the code small and easy to test but requires datasets to fit in memory. Incremental filtering happens after reading a file, so it does not reduce file I/O. JSON input must be an array of flat records; nested value comparison and JSON Lines are not supported. Reports aggregate validation findings by check, while comparisons list individual changed values. The benchmark compares one operation on one synthetic distribution; it is not a general pandas versus Python performance claim.
