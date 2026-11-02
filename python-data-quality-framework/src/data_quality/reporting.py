import csv
import json
from pathlib import Path

from data_quality.errors import DataQualityError
from data_quality.model import Report


def write_reports(report: Report, json_path: str | None, csv_path: str | None) -> None:
    try:
        if json_path:
            path = Path(json_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps(report.to_dict(), indent=2, default=str) + "\n", encoding="utf-8"
            )
        if csv_path:
            path = Path(csv_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(
                    stream,
                    fieldnames=[
                        "kind",
                        "code",
                        "column",
                        "row",
                        "count",
                        "message",
                        "key",
                        "source",
                        "target",
                    ],
                )
                writer.writeheader()
                for issue in report.issues:
                    writer.writerow(
                        {
                            "kind": "issue",
                            "code": issue.code,
                            "column": issue.column,
                            "row": issue.row,
                            "count": issue.count,
                            "message": issue.message,
                        }
                    )
                for difference in report.differences:
                    writer.writerow(
                        {
                            "kind": "difference",
                            "column": difference["column"],
                            "key": json.dumps(difference["key"], default=str),
                            "source": difference["source"],
                            "target": difference["target"],
                        }
                    )
                for name, value in report.stats.items():
                    writer.writerow({"kind": "stat", "code": name, "count": value})
    except OSError as exc:
        raise DataQualityError(f"Cannot write report: {exc}") from exc
