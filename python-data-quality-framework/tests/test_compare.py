import pandas as pd

from data_quality.compare import compare


def test_missing_rows_and_changed_values():
    source = pd.DataFrame({"id": [1, 2], "value": ["same", "old"]})
    target = pd.DataFrame({"id": [1, 3], "value": ["changed", "new"]})
    report = compare(source, target, ["id"])
    assert report.stats["source_only"] == 1
    assert report.stats["target_only"] == 1
    assert report.differences == [
        {"key": {"id": 1}, "column": "value", "source": "same", "target": "changed"}
    ]


def test_duplicate_keys_do_not_create_cartesian_matches():
    source = pd.DataFrame({"id": [1, 1, 2], "value": ["a", "b", "same"]})
    target = pd.DataFrame({"id": [1, 2], "value": ["a", "same"]})
    report = compare(source, target, ["id"])
    assert any(issue.code == "duplicate_key" for issue in report.issues)
    assert report.stats["matched_keys"] == 1
    assert report.stats["target_only"] == 0
    assert report.differences == []


def test_null_values_compare_equal_and_null_keys_are_reported():
    source = pd.DataFrame({"id": [1, None], "value": [None, "a"]})
    target = pd.DataFrame({"id": [1], "value": [None]})
    report = compare(source, target, ["id"])
    assert report.stats["value_differences"] == 0
    assert any(issue.code == "null_key" for issue in report.issues)


def test_composite_keys():
    source = pd.DataFrame({"account": [1, 1], "day": [1, 2], "value": [10, 20]})
    target = pd.DataFrame({"account": [1, 1], "day": [1, 2], "value": [10, 21]})
    report = compare(source, target, ["account", "day"])
    assert report.differences[0]["key"] == {"account": 1, "day": 2}
