import re
from typing import Any

import pandas as pd
from pandas.api.types import is_bool_dtype, is_integer_dtype, is_numeric_dtype

from data_quality.errors import DataQualityError
from data_quality.model import Issue, Report


def _valid_type(series: pd.Series, expected: str) -> pd.Series:
    nonnull = series.notna()
    if expected == "integer":
        if is_integer_dtype(series):
            return nonnull
        return nonnull & series.map(
            lambda value: isinstance(value, int) and not isinstance(value, bool)
        )
    if expected == "number":
        if is_numeric_dtype(series) and not is_bool_dtype(series):
            return nonnull
        return nonnull & series.map(
            lambda value: isinstance(value, (int, float)) and not isinstance(value, bool)
        )
    if expected == "boolean":
        if is_bool_dtype(series):
            return nonnull
        return nonnull & series.map(lambda value: isinstance(value, bool))
    if expected == "string":
        return nonnull & series.map(lambda value: isinstance(value, str))
    return nonnull & pd.to_datetime(series, errors="coerce", utc=True, format="mixed").notna()


def _rule_mask(series: pd.Series, op: str, value: Any) -> pd.Series:
    if op == "regex":
        try:
            re.compile(value)
            return series.astype("string").str.fullmatch(value).fillna(False).astype(bool)
        except re.error as exc:
            raise DataQualityError(f"Invalid regular expression: {exc}") from exc
    if op == "in":
        return series.isin(value)
    if op == "not_in":
        return ~series.isin(value)
    operators = {
        "eq": series.eq,
        "ne": series.ne,
        "gt": series.gt,
        "ge": series.ge,
        "lt": series.lt,
        "le": series.le,
    }
    try:
        return operators[op](value).fillna(False).astype(bool)
    except (TypeError, ValueError) as exc:
        raise DataQualityError(f"Cannot apply {op} rule to {series.name}: {exc}") from exc


def validate(frame: pd.DataFrame, config: dict[str, Any]) -> Report:
    report = Report("validate", {"rows": len(frame), "columns": len(frame.columns)})
    if frame.empty:
        report.issues.append(Issue("empty_dataset", "Dataset has no rows"))
    for name, spec in config.get("columns", {}).items():
        if name not in frame.columns:
            report.issues.append(Issue("missing_column", f"Required column {name} is absent", name))
            continue
        series = frame[name]
        nulls = int(series.isna().sum())
        if not spec.get("nullable", True) and nulls:
            report.issues.append(Issue("null_value", f"{nulls} null values", name, count=nulls))
        invalid = int((series.notna() & ~_valid_type(series, spec["type"])).sum())
        if invalid:
            report.issues.append(
                Issue(
                    "invalid_type", f"{invalid} values are not {spec['type']}", name, count=invalid
                )
            )
        if spec.get("unique", False):
            duplicates = int(series[series.notna()].duplicated(keep=False).sum())
            if duplicates:
                report.issues.append(
                    Issue("duplicate_key", f"{duplicates} rows share a key", name, count=duplicates)
                )
    duplicate_rows = int(frame.duplicated(keep=False).sum())
    if duplicate_rows:
        report.issues.append(
            Issue(
                "duplicate_row", f"{duplicate_rows} rows are exact duplicates", count=duplicate_rows
            )
        )
    for rule in config.get("rules", []):
        name = rule["column"]
        if name not in frame.columns:
            report.issues.append(
                Issue("missing_rule_column", f"Rule column {name} is absent", name)
            )
            continue
        series = frame[name]
        spec = config.get("columns", {}).get(name)
        eligible = series.notna() & _valid_type(series, spec["type"]) if spec else series.notna()
        valid = _rule_mask(series[eligible], rule["op"], rule["value"])
        failed = int((~valid).sum())
        if failed:
            report.issues.append(
                Issue(
                    "business_rule",
                    f"{failed} values fail {name} {rule['op']} {rule['value']!r}",
                    name,
                    count=failed,
                )
            )
    report.stats["issues"] = len(report.issues)
    report.stats["affected_values"] = sum(issue.count for issue in report.issues)
    return report
