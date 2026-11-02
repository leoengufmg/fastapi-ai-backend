import pandas as pd

from data_quality.validate import validate

CONFIG = {
    "columns": {
        "id": {"type": "integer", "nullable": False, "unique": True},
        "amount": {"type": "number", "nullable": False},
        "date": {"type": "datetime", "nullable": False},
    },
    "rules": [{"column": "amount", "op": "ge", "value": 0}],
}


def test_valid_dataset():
    frame = pd.DataFrame(
        {"id": [1, 2], "amount": [10.0, 0.0], "date": ["2026-01-01", "2026-01-02"]}
    )
    report = validate(frame, CONFIG)
    assert report.ok
    assert report.stats["rows"] == 2


def test_empty_wrong_types_null_duplicates_and_dates():
    empty = pd.DataFrame(columns=["id", "amount", "date"])
    assert "empty_dataset" in {issue.code for issue in validate(empty, CONFIG).issues}
    frame = pd.DataFrame(
        {"id": [1, 1, None], "amount": [-1, -1, "wrong"], "date": ["bad", "bad", None]}
    )
    report = validate(frame, CONFIG)
    codes = {issue.code for issue in report.issues}
    assert {
        "null_value",
        "invalid_type",
        "duplicate_key",
        "duplicate_row",
        "business_rule",
    } <= codes


def test_missing_required_column():
    report = validate(pd.DataFrame({"id": [1]}), CONFIG)
    assert sum(issue.code == "missing_column" for issue in report.issues) == 2
