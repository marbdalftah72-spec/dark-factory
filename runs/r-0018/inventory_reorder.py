#!/usr/bin/env python3
import argparse
import csv
import sys
from pathlib import Path

EXPECTED_HEADER = ["sku", "name", "qty", "unit_price", "reorder_point"]

def process(csv_path: Path):
    skipped = 0
    try:
        with csv_path.open(newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != EXPECTED_HEADER:
                sys.stderr.write(f"Error: header must be {','.join(EXPECTED_HEADER)}\n")
                sys.exit(2)
            for row in reader:
                try:
                    sku = row["sku"]
                    name = row["name"]
                    qty = int(row["qty"])
                    unit_price = float(row["unit_price"])
                    reorder_point = int(row["reorder_point"])
                    if qty < 0:
                        raise ValueError
                except Exception:
                    skipped += 1
                    continue
                if qty < reorder_point:
                    needed = reorder_point - qty
                    print(f"{sku}\t{name}\t{needed}")
    except FileNotFoundError:
        sys.stderr.write(f"Error: file {csv_path} not found\n")
        sys.exit(2)
    except Exception as e:
        sys.stderr.write(f"Error: {e}\n")
        sys.exit(2)

    if skipped:
        sys.stderr.write(f"skipped={skipped}\n")
        sys.exit(1)
    sys.exit(0)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Path to CSV file")
    args = parser.parse_args()
    process(Path(args.csv))

if __name__ == "__main__":
    main()
