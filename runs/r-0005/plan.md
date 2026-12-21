# Implementation Plan for `inventory_reorder.py`

## Files to create
1. **`inventory_reorder.py`** – command‑line tool.
2. **`tests/test_inventory_reorder.py`** – test suite.
3. **`requirements.txt`** – (empty, standard library only).

## CLI / API contract
- Executable: `python inventory_reorder.py --csv PATH`
- `--csv` (required) – path to a CSV file.
- CSV header must be exactly: `sku,name,qty,unit_price,reorder_point` (case‑sensitive, order matters).
- Output:
  - For each row where `qty < reorder_point` and the row is **valid**, print to **stdout**:
    `SKU<TAB>name<TAB>needed` where `needed = reorder_point - qty` (integer).
  - If any rows are **skipped**, after all normal lines print to **stderr**: `skipped=N` where N is the count of skipped rows.
- Exit codes:
  - `0` – no rows were skipped.
  - `1` – at least one row was skipped.
  - `2` – file not found or header mismatch.
- The program must never raise an uncaught exception.

## Error handling
- Missing file → print a short message to **stderr**, exit `2`.
- Header not exactly as required → print a short message to **stderr**, exit `2`.
- Row is skipped when:
  - Any field missing.
  - `qty`, `unit_price`, or `reorder_point` cannot be parsed as a number.
  - `qty` is negative.
- Skipped rows are counted; processing continues for remaining rows.

## Acceptance Criteria (mechanical tests)
1. Running with a non‑existent CSV returns exit code `2`.
2. Running with a CSV whose header differs from the required header returns exit code `2`.
3. Valid CSV with no rows needing reorder prints nothing to stdout, no stderr line, exit `0`.
4. Valid CSV with rows needing reorder prints correct `SKU<TAB>name<TAB>needed` lines, no stderr, exit `0`.
5. CSV containing rows that are invalid (missing fields, non‑numeric values, negative qty) results in those rows being omitted from stdout, a final `skipped=N` line on stderr, and exit code `1`.
6. When both reorder and skipped rows exist, stdout contains only reorder lines, stderr contains `skipped=N`, exit code `1`.
7. The tool never crashes (process exits cleanly) for malformed CSV content.
8. Test suite runs via `python -m unittest discover -s tests` and all tests pass.

## Test suite outline (`tests/test_inventory_reorder.py`)
- Use `subprocess.run` to invoke the script with `--csv`.
- Create temporary CSV files for each scenario using `tempfile.NamedTemporaryFile`.
- Assert stdout, stderr, and `returncode` against the criteria above.
- Include a test for header order sensitivity.
- Include a test for negative qty handling.

## Build / Run instructions
```bash
# Install (no external deps)
python -m venv .venv && source .venv/bin/activate
# Run tests
python -m unittest discover -s tests
```
