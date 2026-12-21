# Implementation Plan for RUN r-0009

## Files to create
1. `inventory_reorder.py` – command‑line tool.
2. `tests/test_inventory_reorder.py` – pytest suite.
3. `pyproject.toml` (optional) – test runner config.

## CLI contract (`inventory_reorder.py`)
- **Argument**: `--csv PATH` (required).
- Reads CSV with header exactly `sku,name,qty,unit_price,reorder_point`.
- Prints to **stdout** lines `SKU<TAB>name<TAB>needed` for rows where `qty < reorder_point`.
- Prints to **stderr** `skipped=N` if any rows are skipped (last line).
- Exit codes: `0` (no skips), `1` (skips present), `2` (file missing or header mismatch).
- Must never raise uncaught exceptions.

## Error handling
- Missing file → exit 2, message to stderr.
- Header not exactly as required → exit 2, message to stderr.
- Row skipped when any field missing, non‑numeric `qty`, `unit_price`, `reorder_point`, or negative `qty`.
- Skipped rows are counted; processing continues.

## Acceptance Criteria (mechanical tests)
1. Tool exits with code 2 and appropriate stderr when CSV path does not exist.
2. Tool exits with code 2 when header differs from required order.
3. For a well‑formed row with `qty < reorder_point`, correct line printed to stdout.
4. For a well‑formed row with `qty >= reorder_point`, no output line.
5. Row with missing field is counted as skipped; no stdout line.
6. Row with non‑numeric `qty`, `unit_price`, or `reorder_point` is counted as skipped.
7. Row with negative `qty` is counted as skipped.
8. When any row is skipped, `skipped=N` appears as the final stderr line and exit code is 1.
9. When no rows are skipped, no `skipped=` line and exit code is 0.
10. Tool never crashes on malformed CSV (e.g., extra commas, empty lines).

## Test suite (`tests/test_inventory_reorder.py`)
- Use `subprocess.run` to invoke the script with various CSV fixtures.
- Verify stdout, stderr, and exit codes per criteria above.
- Include fixtures for each edge case.

## Execution
Run `pytest -q` from the repository root; all 10 tests must pass.
