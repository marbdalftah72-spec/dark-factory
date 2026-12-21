# Inventory Reorder Tool

## File Structure
```
.
├── inventory_reorder.py          # CLI tool
├── tests
│   ├── test_inventory_reorder.py # Test suite
│   └── data
│       ├── valid.csv
│       ├── missing_fields.csv
│       ├── bad_numbers.csv
│       └── negative_qty.csv
└── run_tests.sh                  # Execute tests
```

## CLI Contract
```
python inventory_reorder.py --csv PATH
```
* `--csv` is required and points to a CSV file.

## Behaviour
1. Read the CSV. Header must be exactly `sku,name,qty,unit_price,reorder_point`.
2. For each row where `qty < reorder_point`, output to **stdout**:
   `SKU<TAB>name<TAB>needed` where `needed = reorder_point - qty`.
3. Skip a row if:
   * any field is missing
   * `qty`, `unit_price`, or `reorder_point` cannot be parsed as a number
   * `qty` is negative
4. If any rows were skipped, write `skipped=N` to **stderr** (last line).
5. Exit codes:
   * `0` – no rows skipped
   * `1` – at least one row skipped
   * `2` – file missing or header wrong
6. The tool must never crash on bad input.

## Implementation Notes
* Use only the Python standard library.
* Use `argparse` for argument parsing.
* Use `csv.DictReader` for CSV handling.
* Convert numeric fields with `int()`; catch `ValueError`.
* Count skipped rows and print to `sys.stderr`.
* Use `sys.exit(exit_code)`.

## Test Suite
* Use `unittest` or `pytest`.
* Create temporary CSV files in `tests/data`.
* Verify stdout, stderr, and exit codes for each scenario.
* Include a test for missing file and wrong header.

## Run Script
`run_tests.sh` should execute the test suite and capture the exit status.

---
Run ID: r-0013
