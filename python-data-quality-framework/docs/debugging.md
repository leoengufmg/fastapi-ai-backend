# Debugging cases

Each case uses a synthetic reproducer and a regression test in `tests/`. The snippets describe the faulty behavior; the shipped implementation contains the corrections.

## 1. Duplicate keys create false join matches

**Reproduce:** Run `pytest -q tests/test_compare.py::test_duplicate_keys_do_not_create_cartesian_matches`. The source has two records with `id=1` while the target has one. A direct `source.merge(target, on="id")` creates two matches for that key.

**Expected:** Report two duplicate source keys and compare only the unambiguous `id=2` row. **Incorrect result:** A many-to-many join counts `id=1` as matched and may report an arbitrary value difference. The test checks `matched_keys == 1` and no differences; it would fail with the direct join.

**Cause:** A relational join multiplies records when a key is not unique. **Correction:** Detect duplicate and null keys on each side, exclude any ambiguous key from both sides of alignment, and report them as issues. The regression test confirms the fix and checks that the target row is not mislabeled as target-only.

## 2. Inclusive incremental filters replay the watermark row

**Reproduce:** Run `pytest -q tests/test_incremental.py::test_date_watermark_is_exclusive_and_timezone_aware`. The first two timestamps represent the watermark instant, including one with a `-01:00` offset.

**Expected:** Only the later row remains. **Incorrect result:** `frame[frame["date"] >= since]` replays both watermark rows. Comparing timestamp strings directly can also order offsets incorrectly. The test asserts that only index `2` remains; it would fail with the inclusive string filter.

**Cause:** The watermark is the last processed value, and raw strings are not normalized instants. **Correction:** Parse timestamps in UTC and use `>` rather than `>=`. The regression test confirms both boundary and timezone behavior.

## 3. Invalid dates disappear silently

**Reproduce:** Run `pytest -q tests/test_incremental.py::test_invalid_dates_raise_instead_of_silently_dropping_rows`. One row contains `not-a-date`.

**Expected:** Fail the command with an input error so the row can be repaired. **Incorrect result:** `pd.to_datetime(..., errors="coerce")` followed immediately by a filter turns the date into `NaT` and drops the row without a finding. The test expects `DataQualityError`; it would fail if the filter silently dropped the row.

**Cause:** Coercion was treated as a successful parse. **Correction:** Check for `NaT` in every input date and the watermark before filtering. The regression test confirms the failure is explicit.

## 4. A wrong type aborts business-rule evaluation

**Reproduce:** Run `pytest -q tests/test_validate.py::test_empty_wrong_types_null_duplicates_and_dates`. The `amount` column contains numeric values and the string `wrong`.

**Expected:** Report an invalid type and still evaluate `amount >= 0` on the numeric rows. **Incorrect result observed during implementation:** Applying `Series.ge(0)` to the mixed column raised `TypeError`, terminating validation. The test initially failed with that exception.

**Cause:** The business rule ran over values already known to be invalid for the declared type. **Correction:** Select type-valid, non-null rows for the rule; report invalid types separately. The test now checks both findings and passes.
