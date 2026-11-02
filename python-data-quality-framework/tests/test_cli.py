import json
from pathlib import Path

from data_quality.cli import main

EXAMPLES = Path(__file__).parents[1] / "examples"


def test_validate_cli_writes_json_and_csv(tmp_path, capsys):
    json_report = tmp_path / "reports" / "validation.json"
    csv_report = tmp_path / "reports" / "validation.csv"
    code = main(
        [
            "validate",
            "--input",
            str(EXAMPLES / "orders.json"),
            "--config",
            str(EXAMPLES / "orders_schema.json"),
            "--json-report",
            str(json_report),
            "--csv-report",
            str(csv_report),
        ]
    )
    assert code == 0
    assert json.loads(json_report.read_text(encoding="utf-8"))["ok"] is True
    assert "kind,code,column" in csv_report.read_text(encoding="utf-8")
    assert json.loads(capsys.readouterr().out)["stats"]["rows"] == 3


def test_compare_cli_exit_code_and_report(tmp_path):
    path = tmp_path / "comparison.json"
    code = main(
        [
            "compare",
            "--source",
            str(EXAMPLES / "orders.json"),
            "--target",
            str(EXAMPLES / "orders_target.csv"),
            "--key",
            "order_id",
            "--json-report",
            str(path),
        ]
    )
    assert code == 1
    report = json.loads(path.read_text(encoding="utf-8"))
    assert report["stats"]["source_only"] == 1
    assert report["stats"]["target_only"] == 1
    assert report["stats"]["value_differences"] == 1


def test_cli_input_error_returns_two():
    assert main(["validate", "--input", "missing.csv", "--config", "missing.json"]) == 2
