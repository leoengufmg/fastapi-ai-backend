import pandas as pd
import pytest

from data_quality.errors import DataQualityError
from data_quality.incremental import filter_incremental


def test_date_watermark_is_exclusive_and_timezone_aware():
    frame = pd.DataFrame(
        {"date": ["2026-01-01T23:00:00-01:00", "2026-01-02T00:00:00Z", "2026-01-03T00:00:00Z"]}
    )
    result = filter_incremental(frame, "date", "2026-01-02T00:00:00Z", "date")
    assert result.index.tolist() == [2]


def test_invalid_dates_raise_instead_of_silently_dropping_rows():
    frame = pd.DataFrame({"date": ["2026-01-02", "not-a-date"]})
    with pytest.raises(DataQualityError, match="Invalid date"):
        filter_incremental(frame, "date", "2026-01-01", "date")


def test_numeric_watermark_and_invalid_value():
    frame = pd.DataFrame({"id": [1, 2, 3]})
    assert filter_incremental(frame, "id", "2", "number")["id"].tolist() == [3]
    with pytest.raises(DataQualityError, match="Invalid number"):
        filter_incremental(frame, "id", "oops", "number")
