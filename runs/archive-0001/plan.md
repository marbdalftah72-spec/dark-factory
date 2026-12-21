# Implementation Plan for `inventory_reorder.py`

## Files
- `inventory_reorder.py` – the command‑line tool.
- `tests/test_inventory_reorder.py` – pytest test suite exercising every rule.

## CLI / API contract
- Invocation: `python inventory_reorder.py --csv PATH`
- `--csv` (required) – path to a CSV file.
- Output:
  * For each row where `qty < reorder_point`, write to **stdout** a line:
    `SKU<TAB>name<TAB>needed` where `needed = reorder_point - qty` (integer).
  * If any rows are skipped, write a final line to **stderr**: `skipped=N` where `N` is the count of skipped rows.
- Exit codes:
  * `0` – no rows were skipped.
  * `1` – at least one row was skipped.
  * `2` – file missing or header does not exactly match `sku,name,qty,unit_price,reorder_point`.
- The tool must never raise an uncaught exception; all errors are handled and result in the appropriate exit code.

## Error behaviour
- Missing file → exit code 2, no stdout/stderr output.
- Header mismatch → exit code 2, no stdout/stderr output.
- Row is *skipped* (and counted) when:
  * any required field is absent,
  * `qty`, `unit_price`, or `reorder_point` cannot be parsed as a number,
  * `qty` is negative.
- Skipped rows do **not** produce stdout lines.

## Acceptance Criteria (mechanical tests)
1. Running the tool with a non‑existent CSV returns exit code 2.
2. Running the tool with a CSV whose header differs from `sku,name,qty,unit_price,reorder_point` returns exit code 2.
3. For a well‑formed row where `qty < reorder_point`, stdout contains exactly `sku<TAB>name<TAB>needed`.
4. For a well‑formed row where `qty >= reorder_point`, no stdout line is produced.
5. A row missing any column is counted as skipped; no stdout line for it.
6. A row where `qty`, `unit_price`, or `reorder_point` is non‑numeric is counted as skipped.
7. A row where `qty` is negative is counted as skipped.
8. When at least one row is skipped, stderr ends with `skipped=N` where `N` matches the number of skipped rows.
9. When no rows are skipped, stderr is empty and exit code is 0.
10. When rows are skipped, exit code is 1.
11. The tool never crashes (no traceback) for any malformed CSV input.

## Test suite outline (for coder)
- Use `pytest` and `subprocess.run([...], capture_output=True, text=True)`.
- Provide CSV fixtures covering:
  * missing file, bad header, good rows, rows needing reorder, rows to skip for each skip condition.
- Assert stdout lines, stderr line, and exit codes per the criteria above.

## Implementation hints (coder only)
- Parse arguments with `argparse`.
- Read CSV via `csv.DictReader`.
- Verify header set equality.
- Iterate rows, validate fields, compute `needed`, track `skipped` count.
- Use `print(..., file=sys.stdout)` and `print(..., file=sys.stderr)`.
- Call `sys.exit(code)` at the end.
