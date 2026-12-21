# Inventory Reorder Tool

## File Structure
- `inventory_reorder.py` – command‑line tool.
- `tests/test_inventory_reorder.py` – unittest test suite.
- `tests/run_tests.sh` – optional shell script to run tests.

## CLI Contract
```
python inventory_reorder.py --csv PATH
```
- `--csv PATH` is required.
- Exits with code 0 if no rows skipped, 1 if any rows skipped, 2 if file missing or header wrong.
- Prints to stdout: `SKU<TAB>name<TAB>needed` for each row where `qty < reorder_point`.
- Prints to stderr: `skipped=N` if any rows were skipped.

## Error Behaviour
- Missing file or unreadable file → exit code 2, no output.
- Header not exactly `sku,name,qty,unit_price,reorder_point` (case‑sensitive) → exit code 2.
- Any row with missing field, non‑numeric `qty`, `unit_price`, or `reorder_point`, or negative `qty` → counted as skipped, no output for that row.
- The program never raises an exception on bad input.

## Acceptance Criteria
1. Correct output for rows where `qty < reorder_point`.
2. No output for rows where `qty >= reorder_point`.
3. Skipped rows counted when a field is missing.
4. Skipped rows counted when `qty`, `unit_price`, or `reorder_point` is not a number.
5. Skipped rows counted when `qty` is negative.
6. `skipped=N` printed to stderr when N>0.
7. Exit code 0 when no rows skipped.
8. Exit code 1 when at least one row skipped.
9. Exit code 2 when CSV file is missing.
10. Exit code 2 when header is wrong.
11. Program does not crash on malformed CSV.
12. Test suite covers all above scenarios.
