from time import perf_counter

import pandas as pd


def benchmark_duplicates(rows: int) -> dict[str, float | int]:
    if rows < 1:
        raise ValueError("rows must be positive")
    values = [index % max(1, rows // 2) for index in range(rows)]
    frame = pd.DataFrame({"id": values})
    start = perf_counter()
    pandas_count = int(frame.duplicated(subset=["id"], keep=False).sum())
    pandas_seconds = perf_counter() - start
    start = perf_counter()
    counts: dict[int, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    python_count = sum(counts[value] > 1 for value in values)
    python_seconds = perf_counter() - start
    if pandas_count != python_count:
        raise RuntimeError("Benchmark implementations disagree")
    return {
        "rows": rows,
        "duplicate_rows": pandas_count,
        "pandas_seconds": pandas_seconds,
        "python_seconds": python_seconds,
    }
