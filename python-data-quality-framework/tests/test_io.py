import json

import pandas as pd
import pytest

from data_quality.errors import DataQualityError
from data_quality.io import read_dataset


@pytest.mark.parametrize("extension", ["csv", "json", "parquet"])
def test_read_supported_formats(tmp_path, extension):
    frame = pd.DataFrame({"id": [1, 2], "name": ["Ada", "Grace"]})
    path = tmp_path / f"records.{extension}"
    if extension == "csv":
        frame.to_csv(path, index=False)
    elif extension == "json":
        path.write_text(frame.to_json(orient="records"), encoding="utf-8")
    else:
        frame.to_parquet(path, index=False)
    pd.testing.assert_frame_equal(read_dataset(path), frame)


def test_missing_and_corrupt_files(tmp_path):
    with pytest.raises(DataQualityError, match="does not exist"):
        read_dataset(tmp_path / "missing.csv")
    corrupt = tmp_path / "bad.json"
    corrupt.write_text("{broken", encoding="utf-8")
    with pytest.raises(DataQualityError, match="Cannot read"):
        read_dataset(corrupt)
    corrupt_parquet = tmp_path / "bad.parquet"
    corrupt_parquet.write_bytes(b"not a parquet file")
    with pytest.raises(DataQualityError, match="Cannot read"):
        read_dataset(corrupt_parquet)
    unsupported = tmp_path / "data.txt"
    unsupported.write_text(json.dumps([{"id": 1}]), encoding="utf-8")
    with pytest.raises(DataQualityError, match="Unsupported"):
        read_dataset(unsupported)


def test_empty_json_is_a_quality_finding(tmp_path):
    empty = tmp_path / "empty.json"
    empty.write_text("[]", encoding="utf-8")
    assert read_dataset(empty).empty
