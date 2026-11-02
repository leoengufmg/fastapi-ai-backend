import argparse
import json
import logging
import sys
from typing import Any

from data_quality.benchmark import benchmark_duplicates
from data_quality.compare import compare
from data_quality.config import load_config
from data_quality.errors import DataQualityError
from data_quality.incremental import filter_incremental
from data_quality.io import read_dataset
from data_quality.reporting import write_reports
from data_quality.validate import validate


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps(
            {"level": record.levelname, "event": record.getMessage(), "logger": record.name}
        )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pdqf", description="Validate and compare datasets")
    sub = parser.add_subparsers(dest="command", required=True)
    validation = sub.add_parser("validate", help="Check a dataset against a JSON configuration")
    validation.add_argument("--input", required=True)
    validation.add_argument("--config", required=True)
    comparison = sub.add_parser("compare", help="Compare source and target datasets")
    comparison.add_argument("--source", required=True)
    comparison.add_argument("--target", required=True)
    comparison.add_argument(
        "--key", required=True, action="append", help="Repeat for composite keys"
    )
    for command in (validation, comparison):
        command.add_argument("--since", help="Exclusive incremental watermark")
        command.add_argument("--incremental-column")
        command.add_argument("--incremental-kind", choices=["date", "number"], default="date")
        command.add_argument("--json-report")
        command.add_argument("--csv-report")
    benchmark = sub.add_parser("benchmark", help="Compare duplicate detection implementations")
    benchmark.add_argument("--rows", type=int, default=100000)
    return parser


def _incremental(frame: Any, args: argparse.Namespace) -> Any:
    if bool(args.since) != bool(args.incremental_column):
        raise DataQualityError("--since and --incremental-column must be supplied together")
    if args.since:
        return filter_incremental(frame, args.incremental_column, args.since, args.incremental_kind)
    return frame


def main(argv: list[str] | None = None) -> int:
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(JsonFormatter())
    logger = logging.getLogger("pdqf")
    logger.handlers.clear()
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    args = _parser().parse_args(argv)
    try:
        if args.command == "benchmark":
            try:
                result = benchmark_duplicates(args.rows)
            except ValueError as exc:
                raise DataQualityError(str(exc)) from exc
            print(json.dumps(result))
            return 0
        if args.command == "validate":
            report = validate(
                _incremental(read_dataset(args.input), args), load_config(args.config)
            )
        else:
            report = compare(
                _incremental(read_dataset(args.source), args),
                _incremental(read_dataset(args.target), args),
                args.key,
            )
        write_reports(report, args.json_report, args.csv_report)
        print(json.dumps(report.to_dict(), default=str))
        logger.info("completed with %s issue(s)", len(report.issues))
        return 0 if report.ok else 1
    except DataQualityError as exc:
        logger.error("%s", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
