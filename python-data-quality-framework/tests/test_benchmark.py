from data_quality.benchmark import benchmark_duplicates


def test_large_synthetic_input_agrees():
    result = benchmark_duplicates(100000)
    assert result["rows"] == 100000
    assert result["duplicate_rows"] == 100000
    assert result["pandas_seconds"] >= 0
    assert result["python_seconds"] >= 0
