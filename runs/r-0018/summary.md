# Summary of Run r-0018

## Built Components
- `inventory_reorder.py`: CLI tool that reads a CSV and outputs rows needing reorder.

## Acceptance Criteria (from verification/test_acceptance.py)
1. **Valid CSV** – rows where `qty < reorder_point` are printed as `sku\tname\tqty`, exit code `0`, no stderr.
2. **Malformed rows** – non‑numeric or negative `qty`, missing `reorder_point` column are counted and skipped; exit code `1`; stderr ends with `skipped=N`.
3. **Missing file** – non‑existent CSV file results in exit code `2` and an error message on stderr.
4. **Wrong header** – header not exactly `sku,name,qty,unit_price,reorder_point` results in exit code `2` and an error message on stderr.

## Test Results
All four tests passed:
- `test_valid_csv` – ✅
- `test_bad_rows` – ✅
- `test_missing_file` – ✅
- `test_wrong_header` – ✅

## Defects Found
None.

## Final Status
DONE
