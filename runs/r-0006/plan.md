# Implementation Plan for RUN r-0006

## Files to create
1. `inventory_reorder.py` – command‑line tool.
2. `tests/test_inventory_reorder.py` – unit‑test suite.

## CLI contract (`inventory_reorder.py`)
- Executable via `python inventory_reorder.py --csv PATH`.
- Uses only the Python standard library.
- Reads the CSV, validates header exactly `sku,name,qty,unit_price,reorder_point`.
- Prints qualifying lines to **stdout** as `SKU<TAB>name<TAB>needed`.
- If any row is skipped, prints `skipped=N` to **stderr** (last line).
- Exit codes: `0` (no skips), `1` (skips present), `2` (file missing or bad header).
- Must never raise uncaught exceptions.

## Error handling
- Missing file → exit code 2, error message to stderr.
- Header mismatch → exit code 2, error message to stderr.
- Row skipped when a required field missing, non‑numeric qty/unit_price/reorder_point, or qty < 0.

## Test suite (`tests/test_inventory_reorder.py`)
- Use `unittest` and `subprocess` to invoke the script.
- Test cases:
  1. Correct CSV, no skips → stdout lines correct, exit 0, no stderr.
  2. Rows with qty < reorder_point → correct stdout lines, exit 0.
  3. Row with missing field → counted as skip, stderr shows `skipped=1`, exit 1.
  4. Row with non‑numeric qty → counted as skip.
  5. Row with negative qty → counted as skip.
  6. Multiple skips → correct skip count.
  7. Missing file → exit 2.
  8. Wrong header → exit 2.
- Each test asserts stdout, stderr, and exit code.

## Acceptance Criteria (numbered)
1. Script runs without crashing on any input.
2. Correct header validation and exit 2 on mismatch.
3. Proper detection of missing file with exit 2.
4. Rows where `qty < reorder_point` produce exact `SKU<TAB>name<TAB>needed` lines.
5. Skipped rows are identified per rule 2 and not printed to stdout.
6. When any row is skipped, `skipped=N` appears as the final stderr line.
7. Exit code 0 when no rows skipped, 1 when at least one row skipped.
8. Test suite executes fully and all eight tests pass.

## Execution
Run the suite with:
```bash
python -m unittest discover -s tests
```
All tests must pass before hand‑off.
