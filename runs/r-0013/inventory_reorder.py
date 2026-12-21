#!/usr/bin/env python3
import argparse
import csv
import sys
from pathlib import Path

EXPECTED_HEADER = ["sku", "name", "qty", "unit_price", "reorder_point"]

def parse_args():
    parser = argparse.ArgumentParser(description="Inventory Reorder Tool")
    parser.add_argument("--csv", required=True, help="Path to CSV file")
    return parser.parse_args()

def main():
    args = parse_args()
    csv_path = Path(args.csv)
    try:
        with csv_path.open(newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != EXPECTED_HEADER:
                sys.stderr.write("Error: wrong header\n")
                sys.exit(2)
            skipped = 0
            for row in reader:
                # Skip if any field missing
                if any(row[field] == "" for field in EXPECTED_HEADER):
                    skipped += 1
                    continue
                try:
                    qty = int(row["qty"])
                    reorder_point = int(row["reorder_point"])
                except ValueError:
                    skipped += 1
                    continue
                if qty < 0:
                    skipped += 1
                    continue
                if qty < reorder_point:
                    needed = reorder_point - qty
                    sys.stdout.write(f"{row['sku']}\t{row['name']}\t{needed}\n")
            if skipped:
                sys.stderr.write(f"skipped={skipped}\n")
                sys.exit(1)
            sys.exit(0)
    except FileNotFoundError:
        sys.stderr.write("Error: file not found\n")
        sys.exit(2)

if __name__ == "__main__":
    main()
