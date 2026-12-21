#!/usr/bin/env python3
import argparse
import csv
import os
import sys

EXPECTED_HEADER = ["item", "qty", "unit_price", "reorder_point"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Path to CSV file")
    args = parser.parse_args()

    csv_path = args.csv
    if not os.path.isfile(csv_path):
        sys.exit(2)

    try:
        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != EXPECTED_HEADER:
                sys.exit(2)

            skipped = 0
            for row in reader:
                # Check all fields present
                if any(row.get(col) in (None, "") for col in EXPECTED_HEADER):
                    skipped += 1
                    continue
                try:
                    qty = float(row["qty"])
                    unit_price = float(row["unit_price"])
                    reorder_point = float(row["reorder_point"])
                except ValueError:
                    skipped += 1
                    continue
                if qty < 0:
                    skipped += 1
                    continue
                if qty < reorder_point:
                    print(f"Reorder {row['item']}")
            if skipped > 0:
                print(f"skipped={skipped}", file=sys.stderr)
            sys.exit(0 if skipped == 0 else 1)
    except Exception:
        sys.exit(2)

if __name__ == "__main__":
    main()
