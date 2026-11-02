from typing import Any

import pandas as pd

from data_quality.errors import DataQualityError
from data_quality.model import Issue, Report


def _json_value(value: Any) -> Any:
    if pd.isna(value):
        return None
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    if hasattr(value, "item"):
        return value.item()
    return value


def compare(source: pd.DataFrame, target: pd.DataFrame, keys: list[str]) -> Report:
    if not keys or len(keys) != len(set(keys)):
        raise DataQualityError("Provide one or more distinct key columns")
    for label, frame in (("source", source), ("target", target)):
        missing = set(keys) - set(frame.columns)
        if missing:
            raise DataQualityError(f"{label} is missing key columns: {sorted(missing)}")
    report = Report("compare", {"source_rows": len(source), "target_rows": len(target)})
    ambiguous_keys: pd.Index[Any] | None = None
    for label, frame in (("source", source), ("target", target)):
        null_keys = int(frame[keys].isna().any(axis=1).sum())
        if null_keys:
            report.issues.append(
                Issue("null_key", f"{label} has {null_keys} null keys", count=null_keys)
            )
        nonnull_keys = frame.loc[~frame[keys].isna().any(axis=1), keys]
        duplicated = nonnull_keys.duplicated(keep=False)
        duplicate_keys = int(duplicated.sum())
        if duplicate_keys:
            duplicated_index = nonnull_keys.loc[duplicated].set_index(keys).index
            ambiguous_keys = (
                duplicated_index
                if ambiguous_keys is None
                else ambiguous_keys.union(duplicated_index, sort=False)
            )
            report.issues.append(
                Issue(
                    "duplicate_key",
                    f"{label} has {duplicate_keys} duplicate keys",
                    count=duplicate_keys,
                )
            )
    source_values = set(source.columns) - set(keys)
    target_values = set(target.columns) - set(keys)
    for name in sorted(source_values ^ target_values):
        report.issues.append(Issue("missing_column", f"Column {name} occurs on one side", name))

    # Ambiguous keys must not enter a join; they can otherwise inflate or hide differences.
    clean_source = source.loc[
        ~source[keys].isna().any(axis=1) & ~source[keys].duplicated(keep=False)
    ]
    clean_target = target.loc[
        ~target[keys].isna().any(axis=1) & ~target[keys].duplicated(keep=False)
    ]
    left = clean_source.set_index(keys)
    right = clean_target.set_index(keys)
    if ambiguous_keys is not None:
        left = left.loc[~left.index.isin(ambiguous_keys)]
        right = right.loc[~right.index.isin(ambiguous_keys)]
    source_only = left.index.difference(right.index, sort=False)
    target_only = right.index.difference(left.index, sort=False)
    for label, missing_keys in (("source_only", source_only), ("target_only", target_only)):
        if len(missing_keys):
            report.issues.append(
                Issue(
                    label,
                    f"{len(missing_keys)} rows occur only on {label.split('_')[0]}",
                    count=len(missing_keys),
                )
            )
    common = left.index.intersection(right.index, sort=False)
    for name in sorted(source_values & target_values):
        a = left.loc[common, name]
        b = right.loc[common, name]
        unequal = ~(a.eq(b).fillna(False) | (a.isna() & b.isna()))
        for key in common[unequal.to_numpy()]:
            key_tuple = key if isinstance(key, tuple) else (key,)
            report.differences.append(
                {
                    "key": {
                        col: _json_value(value) for col, value in zip(keys, key_tuple, strict=True)
                    },
                    "column": name,
                    "source": _json_value(left.at[key, name]),
                    "target": _json_value(right.at[key, name]),
                }
            )
    if report.differences:
        report.issues.append(
            Issue(
                "value_difference",
                f"{len(report.differences)} values differ",
                count=len(report.differences),
            )
        )
    report.stats.update(
        {
            "matched_keys": len(common),
            "source_only": len(source_only),
            "target_only": len(target_only),
            "value_differences": len(report.differences),
            "issues": len(report.issues),
        }
    )
    return report
