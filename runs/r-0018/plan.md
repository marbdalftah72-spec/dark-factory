# Implementation Plan for inventory_reorder.py

## File to create
- `inventory_reorder.py`

## CLI contract
```
python inventory_reorder.py --csv <path-to-csv>
```
- `--csv` is required.
- Exits with:
  - `0` if all rows processed and no malformed rows.
  - `1` if any row is malformed (skipped).
  - `2` if file missing or header invalid.

## Output
- **stdout**: tab‑separated lines `sku\tname\tneeded_qty` for rows where `qty < reorder_point`.
- **stderr**:
  - On malformed rows: `skipped=N` where N is count of skipped rows.
  - On file/header errors: descriptive message ending with `not found` or `header`.

## Acceptance Criteria (verifiable by tests)
1. Valid CSV with reorder rows prints only those rows, exit code 0, no stderr.
2. CSV with malformed rows prints valid reorder rows, exit code 1, stderr ends with `skipped=N`.
3. Non‑existent file returns exit code 2, stderr contains `not found`.
4. Incorrect header returns exit code 2, stderr contains `header`.

## Notes
- Use `csv.DictReader` with fieldnames `sku,name,qty,unit_price,reorder_point`.
- Convert `qty` and `reorder_point` to integers; skip rows with conversion errors or negative qty.
- Compute `needed = reorder_point - qty` and output if needed > 0.
- Count skipped rows and report on stderr.
- Ensure script is executable and uses `if __name__ == "__main__"` guard.

Run ID: r-0018
