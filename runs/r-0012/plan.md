# Implementation Plan for RUN r-0012

## Files to create
1. **inventory_reorder.py** – the command‑line tool.
2. **tests/test_inventory_reorder.py** – unit‑tests covering all behaviours.
3. **requirements.txt** – (empty, standard‑library only).

## CLI contract (inventory_reorder.py)
- Executable via `python inventory_reorder.py --csv <path>`.
- Accepts a single required option `--csv` pointing to a CSV file.
- Prints matching rows to **stdout** as `SKU<TAB>name<TAB>needed`.
- If any rows are skipped, prints a single line `skipped=N` to **stderr** (N = count of skipped rows) as the *last* output line.
- Exit codes:
  - `0` – no rows skipped.
  - `1` – at least one row skipped.
  - `2` – file not found or header does not match exactly `sku,name,qty,unit_price,reorder_point`.
- Must never raise uncaught exceptions.

## Error handling
- Missing file → exit code 2, error message to stderr.
- Header mismatch → exit code 2, error message to stderr.
- Row skipped when any field missing, non‑numeric `qty`, `unit_price`, or `reorder_point`, or negative `qty`.
- Skipped rows are counted; processing continues for remaining rows.

## Acceptance Criteria (mechanical tests)
1. Tool exits with code 2 and appropriate stderr when CSV file does not exist.
2. Tool exits with code 2 and appropriate stderr when header differs from required order.
3. For a well‑formed CSV where no row meets `qty < reorder_point`, tool outputs nothing on stdout, no `skipped=` line, and exits 0.
4. For rows where `qty < reorder_point`, tool prints correct `SKU<TAB>name<TAB>needed` lines for each qualifying row.
5. Rows with missing fields are skipped and counted.
6. Rows where `qty`, `unit_price`, or `reorder_point` are non‑numeric are skipped and counted.
7. Rows where `qty` is negative are skipped and counted.
8. When any rows are skipped, tool prints `skipped=N` to stderr as the *last* line and exits with code 1.
9. The tool never crashes (no unhandled exception) for any malformed input.
10. Test suite runs via `python -m unittest discover -s tests` and all tests pass.

## Test suite outline (tests/test_inventory_reorder.py)
- Use `subprocess.run` to invoke the script with various CSV fixtures.
- Verify stdout, stderr, and exit codes per criteria above.
- Include fixtures for:
  * missing file
  * bad header
  * all rows valid, none needing reorder
  * rows needing reorder
  * rows with each type of skip condition.

## Deliverables
- `inventory_reorder.py`
- `tests/test_inventory_reorder.py`
- `requirements.txt` (empty)
- `plan.md` (this document)

The coder should implement exactly as described.
