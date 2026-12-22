#!/usr/bin/env python3
"""
Process an inventory CSV file and output only the valid rows.

A row is considered valid if it has exactly three tab-separated fields:
  1. Item code (non‑empty string)
  2. Description (non‑empty string)
  3. Quantity (positive integer)

If any row is invalid, the script prints only the valid rows and exits with
status code 1.  If all rows are valid, it prints them all and exits with
status code 0.
"""

import sys
import csv

def is_valid_row(row):
    """Return True if row has 3 fields and quantity is a positive integer."""
    if len(row) != 3:
        return False
    code, desc, qty = row
    if not code or not desc:
        return False
    try:
        q = int(qty)
        return q > 0
    except ValueError:
        return False

def main(argv):
    if len(argv) != 2:
        print("Usage: inventory_reorder.py <file>", file=sys.stderr)
        sys.exit(2)

    path = argv[1]
    bad_found = False
    out_lines = []

    try:
        with open(path, newline="") as f:
            # Detect delimiter: if file contains commas, use csv; otherwise tab
            sample = f.read(1024)
            f.seek(0)
            dialect = csv.Sniffer().sniff(sample, delimiters=",\t")
            reader = csv.reader(f, dialect)
            for row in reader:
                if is_valid_row(row):
                    out_lines.append("\t".join(row))
                else:
                    bad_found = True
    except Exception as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(2)

    if out_lines:
        print("\n".join(out_lines))
    if bad_found:
        sys.exit(1)
    sys.exit(0)

if __name__ == "__main__":
    main(sys.argv)
