# Implementation Plan for r-0004

## Files
- `inventory_reorder.py` – command line tool.
- `tests/test_inventory_reorder.py` – pytest suite.

## CLI/API Contract
```
python inventory_reorder.py --csv PATH
```
- `--csv` required, path to CSV file.
- CSV header must be exactly: `sku,name,qty,unit_price,reorder_point` (case‑sensitive, order matters).
- Output: for each qualifying row `SKU<TAB>name<TAB>needed` to **stdout**.
- If any rows are skipped, print `skipped=N` to **stderr** (last line).
- Exit codes: 0 = no skips, 1 = at least one skip, 2 = file missing or bad header.

## Error Behaviour
- Missing file → exit 2, no stdout, error message to stderr.
- Wrong header → exit 2, no stdout, error message to stderr.
- Row with missing field, non‑numeric qty/unit_price/reorder_point, or negative qty → row counted as skipped, not printed.
- Never raise uncaught exceptions.

## Acceptance Criteria (mechanical tests)
1. Tool runs with a correct CSV and prints only rows where `qty < reorder_point` with correct needed value.
2. Rows with `qty >= reorder_point` produce no output.
3. Row with missing field is counted as skipped; `skipped=N` appears on stderr and exit code 1.
4. Row with non‑numeric `qty`, `unit_price`, or `reorder_point` is counted as skipped.
5. Row with negative `qty` is counted as skipped.
6. When any row is skipped, stdout contains only valid rows; stderr ends with `skipped=N` where N matches skipped count.
7. When no rows are skipped, stderr is empty and exit code is 0.
8. When CSV file does not exist, tool exits 2 with appropriate stderr message.
9. When CSV header is incorrect (missing column or wrong order), tool exits 2 with appropriate stderr message.
10. The test suite executes all above scenarios and asserts exit codes, stdout, and stderr.

## Test Suite
- Use `pytest` and `subprocess.run` to invoke the script.
- Provide fixture CSV strings written to temporary files.
- Verify stdout, stderr, and returncode per criteria.

## Deliverables
- Implement `inventory_reorder.py` according to spec.
- Implement `tests/test_inventory_reorder.py` covering all 10 criteria.
- Run `pytest -q` and capture output as part of the run.
