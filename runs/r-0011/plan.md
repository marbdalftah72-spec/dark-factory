# Implementation Plan for RUN r-0011

## Files to create
1. `inventory_reorder.py` – command line tool.
2. `tests/test_inventory_reorder.py` – pytest suite covering all rules.

## CLI / API contract (`inventory_reorder.py`)
- Uses `argparse` with a required `--csv PATH` argument.
- Reads the CSV using `csv.DictReader`.
- Expected header columns: `sku`, `name`, `qty`, `unit_price`, `reorder_point` (case‑sensitive).
- For each row:
  * Skip and count the row if any column missing, or if `qty`, `unit_price`, or `reorder_point` cannot be parsed as a number, or if `qty` < 0.
  * Otherwise, if `qty < reorder_point`, compute `needed = int(reorder_point) - int(qty)` and print `sku<TAB>name<TAB>needed` to **stdout**.
- After processing all rows, if any rows were skipped, print `skipped=N` to **stderr** (where N is the count) as the last line.
- Exit codes:
  * `0` – no rows skipped.
  * `1` – at least one row skipped.
  * `2` – file not found or header mismatch.
- The script must catch all exceptions and exit with the appropriate code; never raise uncaught exceptions.

## Test suite (`tests/test_inventory_reorder.py`)
- Use `subprocess.run` to invoke the script.
- Test cases:
  1. Valid CSV with no rows needing reorder → stdout empty, exit 0, no stderr.
  2. Valid CSV with rows needing reorder → correct lines printed, exit 0, no stderr.
  3. CSV with rows that should be skipped (missing field, non‑numeric, negative qty) → correct `skipped=N` on stderr, exit 1, valid lines for non‑skipped rows.
  4. Missing file → exit 2, stderr contains error message.
  5. Wrong header → exit 2.
  6. Ensure the tool never crashes on malformed CSV (e.g., extra commas).
- Each test asserts stdout, stderr, and exit code.

## Acceptance Criteria (numbered)
1. Script runs without uncaught exceptions on any input.
2. Correct parsing of required header; mismatched header yields exit code 2.
3. Missing CSV file yields exit code 2.
4. Rows with missing fields are counted as skipped.
5. Rows with non‑numeric `qty`, `unit_price`, or `reorder_point` are counted as skipped.
6. Rows with negative `qty` are counted as skipped.
7. For non‑skipped rows where `qty < reorder_point`, output line format matches `SKU<TAB>name<TAB>needed`.
8. `needed` is computed as integer difference.
9. No output for rows where `qty >= reorder_point`.
10. If any rows are skipped, `skipped=N` is printed to stderr as the last line.
11. Exit code 0 when no rows skipped.
12. Exit code 1 when at least one row skipped.
13. Exit code 2 for missing file or header error.
14. Test suite executes with `pytest -q` and all tests pass.

## Execution
- After implementation, run `pytest -q` from the repository root; the CI should report 0 failures.
