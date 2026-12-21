# Inventory Reorder Tool

## File Structure
- `code/inventory_reorder.py` – CLI tool.
- `tests/test_inventory_reorder.py` – unittest suite.
- `tests/run_tests.sh` – shell script to run tests and capture exit codes.

## CLI Contract
```
$ python inventory_reorder.py --csv path/to/file.csv
```
- `--csv PATH` is required.
- Prints to stdout lines: `SKU<TAB>name<TAB>needed` for rows where `qty < reorder_point`.
- Skipped rows are counted; if any, prints `skipped=N` to stderr.
- Exit codes: 0 – no skips, 1 – at least one skip, 2 – file missing or header wrong.

## Implementation Notes
- Use `csv.DictReader` with `fieldnames` check.
- Validate numeric fields with `int()`; catch `ValueError`.
- Negative `qty` triggers skip.
- Use `sys.stderr.write` for skipped count.
- Ensure graceful exit on any exception.

## Test Suite
- Test normal operation with no skips.
- Test rows that should be skipped (missing field, bad number, negative qty).
- Test header mismatch.
- Test missing file.
- Verify exit codes and stderr output.
- Use `subprocess` to invoke the script.

## Acceptance Criteria
1. Correct output for rows needing reorder.
2. Skipped rows counted and reported.
3. Exit code 0 when no skips.
4. Exit code 1 when any skip.
5. Exit code 2 for missing file or header error.
6. No crash on malformed CSV.
7. `--csv` argument required; missing argument yields usage error.
8. Skipped count printed only once.
9. Output lines are tab-separated.
10. Script handles large files efficiently.
