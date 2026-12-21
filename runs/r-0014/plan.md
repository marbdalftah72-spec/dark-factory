# Implementation Plan for RUN r-0014

## Files to create
- `inventory_reorder.py` – single-file CLI tool.
- `tests/test_inventory_reorder.py` – pytest suite covering all rules.
- `tests/run_tests.sh` – script to run the suite and capture output.

## CLI contract
```
$ python inventory_reorder.py --csv PATH
```
- `--csv` is required.
- Exits with code 0, 1, or 2 as specified.
- Prints to stdout and stderr exactly as described.

## Error behaviour
- Missing file or wrong header → exit 2, no other output.
- Any malformed row → counted as skipped, no crash.
- Skipped rows count printed to stderr only if >0.

## Acceptance Criteria (10)
1. Correct output for rows needing reorder.
2. No output for rows not needing reorder.
3. Skipped rows counted when missing field.
4. Skipped rows counted when qty/unit_price/reorder_point non‑numeric.
5. Skipped rows counted when qty negative.
6. `skipped=N` printed to stderr when N>0.
7. Exit code 0 when no rows skipped.
8. Exit code 1 when at least one row skipped.
9. Exit code 2 for missing file.
10. Exit code 2 for incorrect header.

## Run
Execute `bash tests/run_tests.sh` to run the suite.
