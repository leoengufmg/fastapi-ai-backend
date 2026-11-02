from pathlib import Path

import pandas as pd

from data_quality.errors import DataQualityError


def read_dataset(path: str | Path) -> pd.DataFrame:
    source = Path(path)
    if not source.is_file():
        raise DataQualityError(f"Dataset does not exist: {source}")
    try:
        suffix = source.suffix.lower()
        if suffix == ".csv":
            return pd.read_csv(source)
        if suffix == ".json":
            frame = pd.read_json(source, orient="records")
            if not isinstance(frame, pd.DataFrame):
                raise ValueError("JSON must contain an array of records")
            return frame
        if suffix == ".parquet":
            return pd.read_parquet(source)
        raise DataQualityError(f"Unsupported dataset format: {suffix or '<none>'}")
    except DataQualityError:
        raise
    except Exception as exc:
        raise DataQualityError(f"Cannot read {source}: {exc}") from exc
