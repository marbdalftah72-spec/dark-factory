#!/usr/bin/env python3
import argparse
import csv
import sys
import os

EXPECTED_HEADER = ["sku", "name", "qty", "unit_price", "reorder_point"]

def main():
    parser = argparse.ArgumentParser(description="Inventory Reorder Tool")
    parser.add_argument("--csv", required=True, help="Path to CSV file")
    args = parser.parse_args()

    csv_path = args.csv
    if not os.path.isfile(csv_path):
        sys.exit(2)

    skipped = 0
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
            except StopIteration:
                sys.exit(2)
            if header != EXPECTED_HEADER:
                sys.exit(2)

            for row in reader:
                if len(row) != 5:
                    skipped += 1
                    continue
                sku, name, qty_str, unit_price_str, reorder_point_str = row
                try:
                    qty = float(qty_str)
                    unit_price = float(unit_price_str)
                    reorder_point = float(reorder_point_str)
                except ValueError:
                    skipped += 1
                    continue
                if qty < 0:
                    skipped += 1
                    continue
                if qty < reorder_point:
                    needed = reorder_point - qty
                    print(f"{sku}\t{name}\t{needed}")
    except Exception:
        sys.exit(2)

    if skipped > 0:
        print(f"skipped={skipped}", file=sys.stderr)
        sys.exit(1)
    sys.exit(0)

if __name__ == "__main__":
    main()
