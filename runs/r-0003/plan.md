# Implementation Plan for RUN r-0003

## Files to create
1. `inventory_reorder.py` – command‑line tool.
2. `tests/test_inventory_reorder.py` – pytest suite covering all rules.

## CLI / API contract (`inventory_reorder.py`)
- Executable entry: `python -m inventory_reorder --csv <path>`
- Required option `--csv PATH` pointing to a CSV file.
- CSV must have header exactly `sku,name,qty,unit_price,reorder_point` (case‑sensitive).
- Output:
  * For each valid row where `qty < reorder_point`, write to **stdout**: `SKU<TAB>name<TAB>needed` where `needed = reorder_point - qty` (int).
  * If any rows are skipped, after processing write to **stderr**: `skipped=N` where N is count of skipped rows.
- Exit codes:
  * `0` – no rows skipped.
  * `1` – one or more rows skipped.
  * `2` – file not found or header mismatch.
- The program must never raise an uncaught exception.

## Error handling
- Missing file → print error to stderr, exit 2.
- Header mismatch → print error to stderr, exit 2.
- Row skipped when:
  * Any field missing.
  * `qty`, `unit_price`, or `reorder_point` cannot be parsed as a number.
  * `qty` is negative.
  * Skipped rows are counted but produce no stdout line.

## Acceptance Criteria (mechanical tests)
1. Valid CSV with no rows needing reorder → stdout empty, exit 0.
2. Valid CSV with rows needing reorder → correct stdout lines, exit 0.
3. Row with missing field is skipped, counted, exit 1, stderr shows `skipped=1`.
4. Row with non‑numeric `qty`/`unit_price`/`reorder_point` is skipped, counted.
5. Row with negative `qty` is skipped, counted.
6. Multiple skipped rows produce correct total in stderr and exit 1.
7. Missing CSV file → exit 2, appropriate error message.
8. Incorrect header → exit 2, appropriate error message.
9. Tool never crashes on malformed CSV (e.g., extra commas, empty lines).

## Test suite expectations (`tests/test_inventory_reorder.py`)
- Use `subprocess.run` to invoke the script with `--csv`.
- Capture `stdout`, `stderr`, and `returncode`.
- Provide temporary CSV files for each scenario.
- Assert exact output strings and exit codes per criteria above.

## Deliverables
- `inventory_reorder.py` with only a `if __name__ == "__main__":` guard and function signatures.
- `tests/test_inventory_reorder.py` implementing the above tests.
- All files placed under the run directory.
