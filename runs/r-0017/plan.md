# Implementation Plan for inventory_reorder.py

## File Structure
- `inventory_reorder.py` – command line tool.
- `tests/test_inventory_reorder.py` – pytest suite.
- `tests/run_tests.sh` – script to run tests and capture output.

## CLI Contract
```
python inventory_reorder.py --csv PATH
```
- `--csv` is required.
- Exits with code 0, 1, or 2 as specified.
- Prints to stdout and stderr exactly as described.

## Error Behaviour
- Missing file or wrong header → exit code 2, no other output.
- Any row with missing field, non‑numeric qty/unit_price/reorder_point, or negative qty → counted as skipped.
- Skipped rows are counted; if count>0, print `skipped=N` to stderr after all valid rows.
- Tool never raises uncaught exceptions.

## Acceptance Criteria (automatically testable)
1. Valid rows with qty < reorder_point produce correct `SKU<TAB>name<TAB>needed` line.
2. Rows with qty >= reorder_point produce no output.
3. Rows with missing fields are skipped and counted.
4. Rows with non‑numeric qty/unit_price/reorder_point are skipped and counted.
5. Rows with negative qty are skipped and counted.
6. When at least one row skipped, stderr contains `skipped=N` and exit code 1.
7. When no rows skipped, no stderr output and exit code 0.
8. Missing CSV file or header mismatch results in exit code 2 and no stdout/stderr.
9. Tool does not crash on any malformed input.

## Test Suite Outline
- Use `pytest` with `subprocess` to invoke the script.
- Provide CSV fixtures covering each rule.
- Assert stdout, stderr, and exit codes.

## Run Script
`tests/run_tests.sh` will execute `pytest -q` and exit with the same code.
