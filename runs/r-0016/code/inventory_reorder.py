#!/usr/bin/env python3
import argparse, csv, sys, os

EXPECTED_FIELDS = ["sku", "name", "qty", "reorder_point"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="CSV file path")
    args = parser.parse_args()

    if not os.path.isfile(args.csv):
        sys.stderr.write("file missing\n")
        sys.exit(2)

    try:
        with open(args.csv, newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != EXPECTED_FIELDS:
                sys.stderr.write("header mismatch\n")
                sys.exit(2)

            skipped = 0
            for row in reader:
                try:
                    qty = int(row["qty"])
                    reorder = int(row["reorder_point"])
                except (ValueError, KeyError):
                    skipped += 1
                    continue
                if qty < 0:
                    skipped += 1
                    continue
                if qty < reorder:
                    print(f"{row['sku']}\t{row['name']}\t{qty}")
            if skipped:
                sys.stderr.write(f"skipped={skipped}\n")
                sys.exit(1)
    except Exception:
        sys.stderr.write("error\n")
        sys.exit(2)

if __name__ == "__main__":
    main()
