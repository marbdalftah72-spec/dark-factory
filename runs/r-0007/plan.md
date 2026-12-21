# Implementation Plan for RUN r-0007

## Files to create
1. `inventory_reorder.py` – command‑line tool (standard library only).
2. `tests/test_inventory_reorder.py` – unit tests covering all behaviours.
3. `requirements.txt` – empty (no external deps).

## CLI contract (`inventory_reorder.py`)
- Invocation: `python inventory_reorder.py --csv PATH`
- `--csv` is required; path must point to a readable CSV file.
- CSV header must be exactly: `sku,name,qty,unit_price,reorder_point` (case‑sensitive, order matters).
- Output: for each qualifying row (qty < reorder_point) write to **stdout**: `SKU<TAB>name<TAB>needed` where `needed = reorder_point - qty` (int).
- If any rows are skipped (missing field, non‑numeric qty/unit_price/reorder_point, or qty < 0) write a single line to **stderr** after all stdout lines: `skipped=N` where N is the count of skipped rows.
- Exit codes:
  * `0` – no rows skipped.
  * `1` – at least one row skipped.
  * `2` – file not found or header mismatch.
- The tool must never raise an uncaught exception.

## Test suite (`tests/test_inventory_reorder.py`)
- Use `unittest` (standard library).
- Tests:
  1. Valid CSV with no skips → correct stdout lines, exit code 0, no stderr.
  2. Rows where qty < reorder_point → correct needed values.
  3. Row with missing field → counted as skip, correct stderr and exit code 1.
  4. Non‑numeric qty/unit_price/reorder_point → counted as skip.
  5. Negative qty → counted as skip.
  6. Wrong header → program exits with code 2.
  7. Missing file → program exits with code 2.
  8. Mixed good and bad rows → stdout for good rows, stderr `skipped=N`, exit code 1.
- Helper to invoke the script via `subprocess.run([...], capture_output=True, text=True)`.
- Ensure the tool never crashes (no exception propagation).

## Execution command for verification
```bash
python -m unittest discover -s tests
```

## Acceptance Criteria (numbered for verifier)
1. Tool accepts `--csv` argument and validates existence.
2. Exits with code 2 if file missing.
3. Exits with code 2 if header does not match exactly.
4. Skips rows with missing fields, non‑numeric qty/unit_price/reorder_point, or negative qty, counting them.
5. Prints `skipped=N` to stderr only when N>0, and exits with code 1.
6. Prints correct lines to stdout for rows where qty < reorder_point, with needed = reorder_point‑qty.
7. Does not print any stderr line when no rows are skipped and exits with code 0.
8. Never raises an uncaught exception on any malformed input.
9. Test suite runs automatically and validates all above criteria.

*End of plan.*