# Architecture

The CLI owns argument parsing, exit codes, and structured messages on stderr. The reader converts CSV, JSON record arrays, and Parquet into pandas DataFrames. Validation checks a JSON schema and business rules. Comparison aligns datasets on unique keys before checking missing rows and changed values. Incremental filtering runs before validation or comparison. The reporting layer writes JSON and CSV while the CLI prints a compact JSON result to stdout.

The functions accept DataFrames so tests can exercise domain behavior without file I/O. Filesystem errors and malformed configuration become `DataQualityError` and exit code 2. Quality findings stay in a `Report` and produce exit code 1. This keeps an invalid dataset distinct from a failed command.

Comparison excludes null and duplicate keys from alignment and reports them separately. A key duplicated on either side is excluded on both sides, so it cannot create a false missing-row finding. A many-to-many join would otherwise create extra rows and unreliable value comparisons. Null values compare equal when both sides are null. Only scalar columns are supported for value comparison; nested JSON values are outside the current contract.

The in-memory design is appropriate for moderate datasets. Pandas DataFrames and the difference list both grow with input size. For data that cannot fit in memory, partitioning and streaming would be needed. Incremental filtering selects rows after reading the complete file, so it reduces downstream work but not read memory or I/O. Date watermarks use UTC and strict greater-than semantics. Numeric watermarks require numeric input.
