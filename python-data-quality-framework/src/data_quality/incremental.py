import pandas as pd

from data_quality.errors import DataQualityError


def filter_incremental(frame: pd.DataFrame, column: str, since: str, kind: str) -> pd.DataFrame:
    if column not in frame.columns:
        raise DataQualityError(f"Incremental column is missing: {column}")
    if kind == "date":
        dates = pd.to_datetime(frame[column], errors="coerce", utc=True, format="mixed")
        date_watermark = pd.to_datetime(since, errors="coerce", utc=True)
        if pd.isna(date_watermark) or dates.isna().any():
            raise DataQualityError(f"Invalid date value in {column} or watermark {since!r}")
        # A watermark is exclusive: reprocessing its row would duplicate a prior batch.
        return frame.loc[dates > date_watermark].copy()
    if kind == "number":
        numbers = pd.to_numeric(frame[column], errors="coerce")
        number_watermark = pd.to_numeric(since, errors="coerce")
        if pd.isna(number_watermark) or numbers.isna().any():
            raise DataQualityError(f"Invalid number value in {column} or watermark {since!r}")
        return frame.loc[numbers > number_watermark].copy()
    raise DataQualityError(f"Unsupported incremental kind: {kind}")
