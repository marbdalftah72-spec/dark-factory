#!/usr/bin/env python3
import argparse
import csv
import sys
from pathlib import Path

EXPECTED_HEADER = ["SKU", "name", "qty", "unit_price", "reorder_point"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Path to CSV file")
    args = parser.parse_args()

    csv_path = Path(args.csv)
    if not csv_path.is_file():
        sys.exit(2)

    try:
        with csv_path.open(newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != EXPECTED_HEADER:
                sys.exit(2)

            skipped = 0
            for row in reader:
                try:
                    sku = row["SKU"]
                    name = row["name"]
                    qty = int(row["qty"])
                    unit_price = float(row["unit_price"])
                    reorder_point = int(row["reorder_point"])
                except (KeyError, ValueError, TypeError):
                    skipped += 1
                    continue

                if qty < 0:
                    skipped += 1
                    continue

                if qty < reorder_point:
                    needed = reorder_point - qty
                    print(f"{sku}\t{name}\t{needed}")
            if skipped > 0:
                print(f"skipped={skipped}", file=sys.stderr)
                sys.exit(1)
            sys.exit(0)
    except Exception:
        sys.exit(2)

if __name__ == "__main__":
    main()
