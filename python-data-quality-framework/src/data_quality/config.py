import json
from pathlib import Path
from typing import Any

from data_quality.errors import DataQualityError

TYPES = {"integer", "number", "string", "boolean", "datetime"}
OPERATORS = {"eq", "ne", "gt", "ge", "lt", "le", "in", "not_in", "regex"}


def load_config(path: str | Path) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise DataQualityError(f"Cannot read config {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise DataQualityError("Config must be a JSON object")
    columns = data.get("columns", {})
    rules = data.get("rules", [])
    if not isinstance(columns, dict) or not isinstance(rules, list):
        raise DataQualityError("Config requires a columns object and rules array")
    for name, spec in columns.items():
        if not isinstance(name, str) or not isinstance(spec, dict):
            raise DataQualityError("Each column needs a name and specification object")
        if spec.get("type") not in TYPES:
            raise DataQualityError(f"Invalid type for {name}: {spec.get('type')}")
        if not isinstance(spec.get("nullable", True), bool) or not isinstance(
            spec.get("unique", False), bool
        ):
            raise DataQualityError(f"nullable and unique must be booleans for {name}")
    for rule in rules:
        if (
            not isinstance(rule, dict)
            or not isinstance(rule.get("column"), str)
            or rule.get("op") not in OPERATORS
            or "value" not in rule
        ):
            raise DataQualityError(f"Invalid rule: {rule!r}")
        if rule["op"] in {"in", "not_in"} and not isinstance(rule["value"], list):
            raise DataQualityError("in and not_in rules require a list value")
        if rule["op"] == "regex" and not isinstance(rule["value"], str):
            raise DataQualityError("regex rules require a string value")
    return data
